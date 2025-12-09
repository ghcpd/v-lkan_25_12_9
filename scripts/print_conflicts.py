import json
from pathlib import Path
p = Path('conflicts.jsonl')
if not p.exists():
    print('conflicts.jsonl not found')
    raise SystemExit(1)
lines = p.read_text(encoding='utf-8').splitlines()
print('Total conflict records:', len(lines))
for i, l in enumerate(lines[:10]):
    j = json.loads(l)
    print('\nRecord', i+1)
    print('id:', j['id'])
    print('text:', j['text'])
    print('labels:', j['labels'])
    print('conflict_reason:', j['conflict_reason'])
    print('suggested_label:', j['suggested_label'])
