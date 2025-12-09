import json
from typing import List, Dict, Any


def load_jsonl(path: str) -> List[Dict[str, Any]]:
    with open(path, 'r', encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]


def extract_labels(sample: Dict[str, Any]) -> List[Dict[str, str]]:
    labels = []
    for ann in sample.get('annotations', []):
        labels.append({'annotator': ann.get('annotator'), 'label': ann.get('intent'), 'urgency': ann.get('urgency')})
    return labels


def is_conflict(labels: List[Dict[str, str]]) -> bool:
    # Conflict if annotators disagree on intent or urgency
    intents = [l['label'] for l in labels]
    urgencies = [l.get('urgency') for l in labels]
    return (len(set(intents)) > 1) or (len(set(urgencies)) > 1)


def build_conflict_record(sample: Dict[str, Any], reason: str, suggested_label: str) -> Dict[str, Any]:
    record = {
        'id': sample.get('id'),
        'text': sample.get('text'),
        'labels': [{'annotator': l['annotator'], 'label': l['label']} for l in extract_labels(sample)],
        'is_conflict': True,
        'conflict_reason': reason,
        'suggested_label': suggested_label,
    }
    return record


def extract_conflicts(samples: List[Dict[str, Any]], reasoner) -> List[Dict[str, Any]]:
    conflicts = []
    for s in samples:
        labels = extract_labels(s)
        # core conflict if annotators disagree
        conflict_flag = is_conflict(labels)
        # also consider ambiguous / multi-aspect text signals even if annotators agreed
        kw_scores = reasoner._keyword_match(s.get('text', ''))
        multi_aspect = sum(1 for v in kw_scores.values() if v > 0) >= 2
        if conflict_flag or multi_aspect:
            reason, suggestion = reasoner.analyze(s, labels)
            conflicts.append(build_conflict_record(s, reason, suggestion))
    return conflicts
