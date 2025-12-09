import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.processor import load_jsonl, extract_labels, is_conflict

s = load_jsonl('tickets_label.jsonl')
conf = []
for sample in s:
    labels = extract_labels(sample)
    if is_conflict(labels):
        conf.append((sample['id'], labels))
print('Conflict count:', len(conf))
for cid, labs in conf:
    print(cid, '->', [l['label'] + '(' + (l.get('urgency') or 'None') + ')' for l in labs])
