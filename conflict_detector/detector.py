import json
import re
from collections import Counter, defaultdict
from typing import List, Dict, Any

KEYWORD_MAPPING = {
    "bug_report": ["crash", "crashes", "crashed", "won't open", "blank screen", "unknown error", "app won't open", "doesn't open"],
    "billing_issue": ["refund", "charged", "payment failed", "payment", "refund request", "charged for"],
    "subscription_issue": ["subscription", "auto-renewal", "renewal", "cancel subscription", "started"],
    "account_issue": ["account", "locked", "delete my account", "verification code", "email linked", "login failed", "incorrect password"],
    "general_inquiry": ["promotion", "phone number", "return policy", "product", "features", "return process", "customer service"],
}


def load_jsonl(path: str) -> List[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def annotator_label_repr(ann: Dict[str, Any]) -> Dict[str, str]:
    # Keep intent and urgency as the label object
    return {"intent": ann.get("intent"), "urgency": ann.get("urgency")}


def text_keywords(text: str) -> Dict[str, int]:
    text_low = text.lower()
    counts = Counter()
    for label, kws in KEYWORD_MAPPING.items():
        for kw in kws:
            if kw in text_low:
                counts[label] += 1
    return counts


def detect_conflicts(samples: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    results = []
    for s in samples:
        anns = s.get("annotations", [])
        labels_list = []
        intents = []
        urgencies = []
        annotators = []
        for a in anns:
            annotators.append(a.get("annotator"))
            intents.append(a.get("intent"))
            urgencies.append(a.get("urgency"))
            labels_list.append({"annotator": a.get("annotator"), "label": annotator_label_repr(a)})

        intent_set = set(intents)
        urgency_set = set(urgencies)
        is_conflict = len(intent_set) > 1 or len(urgency_set) > 1

        # Reasons
        reasons = []
        if len(intent_set) > 1:
            reasons.append("intent disagreement")
        if len(urgency_set) > 1:
            reasons.append("urgency disagreement")

        # Analyze text for mixed aspects
        text = s.get("text", "")
        kw_counts = text_keywords(text)
        if len(kw_counts) > 1:
            reasons.append("mixed aspects detected in text: " + ",".join(sorted(kw_counts.keys())))

        # If no syntactic reason found but conflict exists, mark unclear guidelines
        if is_conflict and not reasons:
            reasons.append("annotation inconsistency; possible unclear guidelines")

        conflict_reason = None if not is_conflict else "; ".join(reasons)

        # Suggest a label (reasoned): first try simple rules, then fallback to majority
        suggested_label, explanation, confidence = suggest_label(text, intents)

        result = {
            "id": s.get("id"),
            "text": text,
            "labels": labels_list,
            "is_conflict": is_conflict,
            "conflict_reason": conflict_reason,
            "suggested_label": suggested_label,
            "suggestion_explanation": explanation,
            "suggestion_confidence": confidence,
        }
        results.append(result)
    return results


def suggest_label(text: str, intents: List[str]) -> tuple[str, str, float]:
    text_low = text.lower()
    kw_counts = text_keywords(text)

    # If certain keywords are present, use targeted rules (refund preference)
    if "refund" in text_low:
        explanation = "Rule: text explicitly mentions refund; prefer 'billing_issue'."
        return "billing_issue", explanation, 0.95

    # If certain keywords dominate, use that
    if kw_counts:
        # pick the label with most keyword hits
        label, cnt = kw_counts.most_common(1)[0]
        explanation = f"Rule: detected keywords matched for '{label}' ({cnt} hits)."
        return label, explanation, min(0.95, 0.5 + cnt * 0.15)

    # Else, majority vote on intent
    count = Counter(intents)
    if not intents:
        return "unknown", "No annotations provided.", 0.0
    most_common = count.most_common()
    top_label, top_count = most_common[0]
    # If there's a clear majority
    if len(most_common) == 1 or top_count > most_common[1][1]:
        explanation = f"Majority: label '{top_label}' with {top_count}/{len(intents)} votes."
        confidence = 0.6 + (top_count / len(intents)) * 0.3
        return top_label, explanation, min(confidence, 0.99)

    # Tie or close: examine text heuristics
    if "refund" in text_low or "charged" in text_low or "payment" in text_low:
        explanation = "Tie-breaker: text mentions payment/refund, prefer 'billing_issue'."
        return "billing_issue", explanation, 0.55
    if "crash" in text_low or "crashes" in text_low or "won't open" in text_low:
        explanation = "Tie-breaker: text mentions crash behavior, prefer 'bug_report'."
        return "bug_report", explanation, 0.55

    # otherwise fallback to first top
    explanation = f"Fallback: selected top label '{top_label}' from annotations."
    return top_label, explanation, 0.5


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        print("Usage: python -m conflict_detector.detector <input.jsonl> <output.jsonl>")
        sys.exit(1)
    inp = sys.argv[1]
    out = sys.argv[2]
    samples = load_jsonl(inp)
    results = detect_conflicts(samples)
    with open(out, "w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Processed {len(results)} samples -> {out}")
