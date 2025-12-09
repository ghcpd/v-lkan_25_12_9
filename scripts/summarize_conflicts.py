import json
import sys
from collections import Counter

if len(sys.argv) < 3:
    print("Usage: summarize_conflicts.py <input_jsonl> <output_md>")
    sys.exit(1)

inp = sys.argv[1]
out = sys.argv[2]

samples = []
with open(inp, "r", encoding="utf-8") as f:
    for line in f:
        if line.strip():
            samples.append(json.loads(line))

total = len(samples)
conflicts = [s for s in samples if s.get("is_conflict")]
conflict_count = len(conflicts)
reasons = Counter()
for c in conflicts:
    r = c.get("conflict_reason")
    if r:
        for part in r.split("; "):
            reasons[part.strip()] += 1

with open(out, "w", encoding="utf-8") as f:
    f.write(f"# Conflict Analysis Report\n\n")
    f.write(f"Total samples: {total}\n")
    f.write(f"Conflict samples: {conflict_count}\n\n")
    f.write("## Breakdown by reason\n\n")
    for k, v in reasons.most_common():
        f.write(f"- {k}: {v}\n")
    f.write("\n## Conflicting IDs\n\n")
    for c in conflicts:
        f.write(f"- {c['id']}: suggested={c.get('suggested_label')} confidence={c.get('suggestion_confidence')} reason={c.get('conflict_reason')}\n")

print(f"Wrote summary to {out}")
