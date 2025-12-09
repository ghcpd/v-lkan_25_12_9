Conflict detection and resolution system for annotator labels

This project scans a JSONL dataset of annotated support tickets, identifies samples where annotators disagree on the "intent" label, and produces a conflict report with suggested final labels and reasoning.

Structure:
- src/
  - processor.py   # parsing and conflict detection
  - reasoner.py    # heuristics for analyzing disagreements and suggesting labels
  - cli.py         # CLI to run on JSONL input and produce output JSONL
- tests/
  - test_processor.py
  - test_reasoner.py
- requirements.txt
- Dockerfile
- setup.sh

Run locally:
python -m src.cli --input tickets_label.jsonl --output conflicts.jsonl

Run tests:
pytest -q
