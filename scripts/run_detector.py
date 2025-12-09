#!/usr/bin/env python
"""Simple runner script to detect conflicts in the default dataset path."""
from pathlib import Path
import sys
import json

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'tickets_label.jsonl'
OUT = ROOT / 'conflicts_extracted.jsonl'

def main():
    try:
        from src.conflict_detector import parse_jsonl, ConflictDetector
    except Exception as e:
        print('Error importing package:', e)
        sys.exit(2)

    if not DATA.exists():
        print('dataset not found at', DATA)
        sys.exit(1)

    items = parse_jsonl(str(DATA))
    det = ConflictDetector()
    results = det.process(items)

    with open(OUT, 'w', encoding='utf-8') as fh:
        for r in results:
            if r['is_conflict']:
                fh.write(json.dumps(r, ensure_ascii=False) + '\n')

    print('Wrote conflicts to', OUT)

if __name__ == '__main__':
    main()
