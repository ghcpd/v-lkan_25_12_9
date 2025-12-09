# Conflict detection and analyzer

This project detects annotation conflicts, extracts conflict samples, analyzes reasons for disagreement and provides suggested resolved labels with reasoning.

Usage
- Run the quick script:

```bash
python scripts/run_detector.py
```

Output will be written to `conflicts_extracted.jsonl`.

Run tests:

```bash
python -m pytest -q
```
