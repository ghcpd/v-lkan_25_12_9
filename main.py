import json
import sys
from collections import Counter

def analyze_conflict_reason(text, intents, urgencies, labels):
    text_lower = text.lower()
    reasons = []
    
    if len(intents) > 1:
        reasons.append("Multiple intents detected among annotators.")
        # Analyze based on text content
        if any(word in text_lower for word in ['crash', 'error', 'bug', 'won\'t open', 'shows wrong']):
            reasons.append("Text contains technical issue keywords (crash, error, bug), which may lead to 'bug_report' intent.")
        if any(word in text_lower for word in ['refund', 'payment', 'billing']):
            reasons.append("Text mentions payment or refund issues, suggesting 'billing_issue' intent.")
        if any(word in text_lower for word in ['subscription', 'activate']):
            reasons.append("Text refers to subscription matters, indicating 'subscription_issue' intent.")
        if any(word in text_lower for word in ['account', 'login', 'password']):
            reasons.append("Text involves account or login problems, pointing to 'account_issue' intent.")
        if any(word in text_lower for word in ['inquire', 'how can', 'when will', 'policy']):
            reasons.append("Text appears to be a general inquiry, leading to 'general_inquiry' intent.")
    
    if len(urgencies) > 1:
        reasons.append("Disagreement on urgency levels.")
        # Possible reasons for urgency disagreement
        reasons.append("Urgency may vary based on perceived impact: critical for app crashes, high for payment issues, medium/low for inquiries.")
    
    if not reasons:
        reasons.append("Ambiguous text leading to inconsistent interpretations.")
    
    return " ".join(reasons)

def suggest_label(text, labels):
    text_lower = text.lower()
    label_counts = Counter([l['label'] for l in labels])
    majority_label = label_counts.most_common(1)[0][0]
    
    # Reasoning-based adjustment
    if 'crash' in text_lower or 'error' in text_lower or 'won\'t open' in text_lower:
        # Prefer bug_report if present
        bug_labels = [l for l in label_counts if l.startswith('bug_report')]
        if bug_labels:
            return bug_labels[0], "High confidence: Text indicates technical failure, overriding majority for bug_report."
    
    if 'refund' in text_lower or 'payment failed' in text_lower:
        # Prefer billing_issue
        billing_labels = [l for l in label_counts if l.startswith('billing_issue')]
        if billing_labels:
            return billing_labels[0], "High confidence: Core issue is payment-related, suggesting billing_issue."
    
    if 'subscription' in text_lower:
        sub_labels = [l for l in label_counts if l.startswith('subscription_issue')]
        if sub_labels:
            return sub_labels[0], "High confidence: Subscription mentioned, indicating subscription_issue."
    
    if 'account' in text_lower or 'login' in text_lower:
        acc_labels = [l for l in label_counts if l.startswith('account_issue')]
        if acc_labels:
            return acc_labels[0], "High confidence: Account/login issue, suggesting account_issue."
    
    # If no strong signal, use majority
    return majority_label, f"Majority vote: {majority_label} appears most frequently."

def process_sample(sample):
    annotations = sample['annotations']
    labels = []
    intents = set()
    urgencies = set()
    
    for ann in annotations:
        intent = ann['intent']
        urgency = ann['urgency']
        label = f"{intent}:{urgency}"
        labels.append({"annotator": ann['annotator'], "label": label})
        intents.add(intent)
        urgencies.add(urgency)
    
    is_conflict = len(intents) > 1 or len(urgencies) > 1
    
    if not is_conflict:
        conflict_reason = None
        suggested_label = labels[0]['label']
    else:
        conflict_reason = analyze_conflict_reason(sample['text'], intents, urgencies, labels)
        suggested_label, _ = suggest_label(sample['text'], labels)
    
    return {
        "id": sample['id'],
        "text": sample['text'],
        "labels": labels,
        "is_conflict": is_conflict,
        "conflict_reason": conflict_reason,
        "suggested_label": suggested_label
    }

def main():
    input_file = sys.argv[1] if len(sys.argv) > 1 else 'tickets_label.jsonl'
    with open(input_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                sample = json.loads(line)
                result = process_sample(sample)
                print(json.dumps(result, ensure_ascii=False))

if __name__ == "__main__":
    main()