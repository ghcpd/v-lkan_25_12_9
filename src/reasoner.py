from typing import List, Dict, Tuple
import re

KEYWORDS = {
    'bug_report': ['crash', 'error', "won't open", 'blank', 'failed', 'doesn\'t open', 'bug', 'issue', 'unknown error', 'stuck'],
    'billing_issue': ['refund', 'charged', 'payment', 'billing', 'paid', 'payment failed', 'auto-renewal'],
    'account_issue': ['password', 'account', 'unlock', 'locked', 'delete', 'verification', 'email', 'login'],
    'subscription_issue': ['subscription', 'auto-renewal', 'renewal', 'plan', 'activate', "didn't start"],
    'general_inquiry': ['phone number', 'promotions', 'return', 'product update', 'features', 'how to']
}


class Reasoner:
    def __init__(self):
        pass

    def _keyword_match(self, text: str) -> Dict[str, int]:
        text_l = text.lower()
        scores = {k: 0 for k in KEYWORDS}
        for label, kws in KEYWORDS.items():
            for kw in kws:
                if kw in text_l:
                    scores[label] += 1
        return scores

    def analyze(self, sample: Dict, labels: List[Dict[str, str]]) -> Tuple[str, str]:
        # labels: list of annotator dicts with 'annotator' and 'label'
        intents = [l['label'] for l in labels]
        unique = set(intents)

        text = sample.get('text', '')
        scores = self._keyword_match(text)

        # Determine causes
        if len(unique) == 3:
            cause = 'annotator_inconsistency_or_ambiguous_text'
        elif len(unique) == 2:
            # If urgency differs but intents differ too, maybe mixed aspects
            cause = 'mixed_aspects_or_ambiguous_text'
        else:
            cause = 'unknown'

        # Suggest label using heuristics, not raw majority only
        # Priority: exact keyword matches -> strong match; else majority; else fallback to most common label
        best_kw_label = max(scores.items(), key=lambda kv: kv[1])
        if best_kw_label[1] >= 1:
            suggested = best_kw_label[0]
            confidence = 'high' if intents.count(suggested) >= 2 or best_kw_label[1] >= 2 else 'medium'
            explanation = f"Keyword evidence found for '{suggested}' ({best_kw_label[1]} matches)."
        else:
            # fallback to majority with confidence
            from collections import Counter
            c = Counter(intents)
            suggested, count = c.most_common(1)[0]
            if count == 3:
                confidence = 'high'
                explanation = f"Unanimous agreement among annotators for '{suggested}'."
            elif count == 2:
                confidence = 'medium'
                explanation = f"Majority (2/3) agreement for '{suggested}'."
            else:
                confidence = 'low'
                explanation = f"No majority; equal disagreement — choosing '{suggested}' as fallback."

        # Combine confidence, explanation into suggested label field
        suggested_label = f"{suggested} (confidence: {confidence}) — {explanation}"

        # Enhance conflict_reason with more detailed analysis
        # If keywords indicate different labels than annotators, mention guideline inconsistency
        annotator_common = None
        if len(unique) == 1:
            annotator_common = list(unique)[0]
        else:
            from collections import Counter
            c = Counter(intents)
            annotator_common = c.most_common(1)[0][0]

        # If keyword suggestion differs from annotator majority, mark as ambiguous or guideline issue
        if best_kw_label[1] >= 1 and best_kw_label[0] != annotator_common:
            cause = cause + '; possible guideline_misalignment'
        # If the text contains multiple aspects (e.g., both 'refund' and 'crash') annotate
        # detect multiple label keywords
        multi = sum(1 for v in scores.values() if v > 0)
        if multi >= 2:
            cause = cause + '; multiple_aspects_detected'

        return cause, suggested_label
