import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.processor import load_jsonl, extract_labels

s = load_jsonl('tickets_label.jsonl')
count=0
cases=[]
for sample in s:
    labels = extract_labels(sample)
    intents = [l['label'] for l in labels]
    urgencies = [l.get('urgency') for l in labels]
    if len(set(intents))==1 and len(set(urgencies))>1:
        count+=1
        cases.append((sample['id'], intents[0], urgencies))
print('Urgency disagreement cases:', count)
for c in cases:
    print(c)
