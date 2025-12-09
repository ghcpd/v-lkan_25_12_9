Conflict Detector
=================

A small toolkit to detect annotation conflicts in JSONL datasets and suggest a resolved label with reasoning.

Usage
-----

- Install dependencies: pip install -r requirements.txt
- Run CLI: python -m conflict_detector.cli tickets_label.jsonl conflicts_output.jsonl
- Or run helper script: python scripts/generate_conflicts.py tickets_label.jsonl conflicts_output.jsonl

Testing
-------
Run the automated tests to verify detection and suggestion logic:

- python -m pytest -q

The output JSONL lists per-sample results including suggested_label, suggestion_explanation and suggestion_confidence.

Output
------
Each output line is a JSON object with fields:
- id, text
- labels: list of {annotator, label: {intent, urgency}}
- is_conflict: bool
- conflict_reason: string or null
- suggested_label: final suggestion (intent)
- suggestion_explanation: short reasoning
- suggestion_confidence: numerical confidence

Testing
-------
Run: pytest -q

Reproducibility
---------------
A Dockerfile and setup.sh are provided to run in a consistent environment.
