"""Lightweight conflict detection and analysis for annotation datasets.

Functions:
- parse_jsonl: read the dataset
- ConflictDetector: class that finds conflicts, reasons, and offers suggestions

This is intentionally dependency-free to make testing and reproducibility easy.
"""
from collections import Counter, defaultdict
import json
from typing import List, Dict, Any, Tuple, Optional


def parse_jsonl(path: str) -> List[Dict[str, Any]]:
    items = []
    with open(path, 'r', encoding='utf-8') as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            items.append(json.loads(line))
    return items


class ConflictDetector:
    """Detect conflicts among annotators and provide analysis + suggested labels.

    The detector produces, for each input sample, an output dict in the required
    format:

    {"id": ..., "text": ..., "labels": [...], "is_conflict": bool,
     "conflict_reason": str or None, "suggested_label": str }

    The implementation uses combined labels of the form
    "intent=<intent>|urgency=<urgency>" so that multi-field labels are handled
    uniformly.
    """

    # keyword maps for lightweight semantic checks - extendable
    INTENT_KEYWORDS = {
        'refund': ['refund', 'money back', 'return', 'charged incorrectly'],
        'cancel': ['cancel', 'stop subscription', 'terminate'],
        'bug_report': ['bug', 'error', 'crash', 'issue', 'fail'],
        'question': ['how', 'what', 'why', 'question'],
        'feature_request': ['feature', 'would like', 'please add', 'support'],
        'other': []
    }

    URGENCY_KEYWORDS = {
        'high': ['urgent', 'asap', 'immediately', 'right away', 'now'],
        'medium': ['soon', 'in a bit', 'when possible', 'please'],
        'low': ['whenever', 'no rush', 'low'],
        'none': []
    }

    def __init__(self, keyword_boost: float = 1.2):
        self.keyword_boost = float(keyword_boost)

    @staticmethod
    def _combined_label(annotation: Dict[str, Any]) -> str:
        # join multiple label fields into a compact single string
        intent = annotation.get('intent', '').strip() if annotation else ''
        urgency = annotation.get('urgency', '').strip() if annotation else ''
        return f"intent={intent}|urgency={urgency}"

    def _text_score(self, text: str, candidate_label: str) -> float:
        # simple heuristic: reward presence of keywords found in the text
        score = 0.0
        try:
            intent, urgency = candidate_label.split('|')
            intent = intent.split('=', 1)[1]
            urgency = urgency.split('=', 1)[1]
        except Exception:
            intent, urgency = '', ''

        lowered = text.lower()
        for kw in self.INTENT_KEYWORDS.get(intent, []):
            if kw in lowered:
                score += 1.0

        for kw in self.URGENCY_KEYWORDS.get(urgency, []):
            if kw in lowered:
                score += 0.7

        return score

    def _explain_conflict(self, text: str, label_counts: Counter, annotations: List[Tuple[str, str]]) -> str:
        """Return a short explanation for why annotators disagreed.

        Uses simple heuristics such as:
        - Short/underspecified text -> ambiguous
        - Presence of keywords pointing to multiple choices -> mixed aspects
        - Multiple different intents/urgencies present (label diversity)
        - Possible inconsistent guidelines if labels vary but text lacks evidence
        """
        text_short = len(text.strip().split()) < 6
        distinct = len(label_counts)

        # check keyword evidence counts per label
        evidence = defaultdict(float)
        for annotator, label in annotations:
            evidence[label] += self._text_score(text, label)

        # find labels with significant keyword evidence
        candidates_with_evidence = [l for l, s in evidence.items() if s > 0.0]

        if text_short and distinct > 1:
            return 'Ambiguous/short text; not enough context for consistent labeling.'

        if len(candidates_with_evidence) >= 2:
            return 'Text contains multiple topical cues — annotators targeted different aspects.'

        if distinct > 2:
            return 'Annotators strongly disagree (more than two different labels) — possible unclear guidelines.'

        # default fallback: labels differ but text lacks clear evidence
        return 'Differing interpretations; text lacks clear signals or guidelines are inconsistent.'

    def suggest_label(self, text: str, annotations_raw: List[Dict[str, Any]]) -> Tuple[str, Dict[str, Any]]:
        """Return (suggested_label, reasoning_meta)

        The suggestion is computed by scoring each candidate label with:
        score = votes + keyword_score*keyword_boost

        reasoning_meta contains details used to make the decision for transparency.
        """
        labels = [self._combined_label(a) for a in annotations_raw]
        vote_counts = Counter(labels)

        # compute keyword-based evidence
        key_scores = {label: self._text_score(text, label) for label in vote_counts}

        final_scores = {label: vote_counts[label] + key_scores[label] * self.keyword_boost
                        for label in vote_counts}

        best_label, best_score = None, -1.0
        for label, score in final_scores.items():
            if score > best_score:
                best_label, best_score = label, score

        # compute confidence: normalized difference between best and runner-up
        sorted_scores = sorted(final_scores.items(), key=lambda x: x[1], reverse=True)
        if len(sorted_scores) == 1:
            confidence = 1.0
        else:
            top, second = sorted_scores[0][1], sorted_scores[1][1]
            confidence = 0.5 + 0.5 * max(0.0, (top - second) / (abs(second) + 1e-6))
            confidence = min(1.0, confidence)

        # produce natural-language reasoning
        reasoning = {
            'top_candidates': sorted_scores[:3],
            'vote_counts': vote_counts,
            'keyword_evidence': key_scores,
            'final_scores': final_scores,
            'confidence': round(float(confidence), 3)
        }

        # if best_score ties with others and low evidence -> low confidence
        if sum(1 for _, s in final_scores.items() if abs(s - best_score) < 1e-6) > 1:
            reasoning['note'] = 'Tie between candidates; selected by deterministic tie-breaker (first by score).'

        # format suggested label nicely
        suggested_label = best_label if best_label is not None else 'unknown'
        return suggested_label, reasoning

    def analyze_sample(self, sample: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze one sample and return the structured output.

        Output fields as requested by the user.
        """
        sid = sample.get('id')
        text = sample.get('text', '')
        annotations = sample.get('annotations', [])

        labels_list = []
        labels = []
        for a in annotations:
            labels_list.append({'annotator': a.get('annotator', '?'), 'label': self._combined_label(a)})
            labels.append(self._combined_label(a))

        is_conflict = len(set(labels)) > 1

        conflict_reason = None
        suggested_label = None

        if is_conflict:
            cnt = Counter(labels)
            # store annotator label tuples
            ann_tuples = [(a.get('annotator', '?'), self._combined_label(a)) for a in annotations]
            conflict_reason = self._explain_conflict(text, cnt, ann_tuples)

            suggested_label, reasoning = self.suggest_label(text, annotations)
            # add human readable reasoning summary
            suggested_label = suggested_label

            # include some form of reasoning in the conflict_reason if not very specific
            if 'Ambiguous' in conflict_reason or 'Differing' in conflict_reason:
                conflict_reason += ' ' + f"(suggestion confidence={reasoning['confidence']})"

        else:
            suggested_label = labels[0] if labels else 'unknown'

        out = {
            'id': sid,
            'text': text,
            'labels': labels_list,
            'is_conflict': bool(is_conflict),
            'conflict_reason': conflict_reason if is_conflict else None,
            'suggested_label': suggested_label
        }

        return out

    def process(self, samples: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [self.analyze_sample(s) for s in samples]


if __name__ == '__main__':
    import sys
    import argparse

    parser = argparse.ArgumentParser(prog='conflict_detector')
    parser.add_argument('input', help='input jsonl file')
    parser.add_argument('output', help='output jsonl file for conflicts only')
    args = parser.parse_args()

    items = parse_jsonl(args.input)
    detector = ConflictDetector()
    results = detector.process(items)

    # write only conflicts
    with open(args.output, 'w', encoding='utf-8') as fh:
        for r in results:
            if r['is_conflict']:
                fh.write(json.dumps(r, ensure_ascii=False) + '\n')
