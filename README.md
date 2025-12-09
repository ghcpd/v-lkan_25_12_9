# Annotation Conflict Resolution System

This system processes a dataset of annotated tickets to identify label conflicts among annotators, analyze causes of disagreements, and suggest resolved labels.

## Features

- **Conflict Detection**: Identifies samples where annotators disagree on intent or urgency labels.
- **Reason Analysis**: Provides explanations for disagreements based on text content.
- **Label Suggestion**: Suggests a final label using reasoning rather than simple majority vote.
- **Automated Testing**: Includes tests to verify correctness.
- **Reproducible Environment**: Docker and setup scripts for easy deployment.

## Input Format

JSONL file where each line is:
```json
{"id": "TICK-0001", "text": "Sample text", "annotations": [{"annotator": "A1", "intent": "billing_issue", "urgency": "high"}, ...]}
```

## Output Format

JSONL output with:
```json
{"id": "TICK-0001", "text": "Sample text", "labels": [{"annotator": "A1", "label": "billing_issue:high"}], "is_conflict": false, "conflict_reason": null, "suggested_label": "billing_issue:high"}
```

## Usage

### Local Setup
```bash
./setup.sh
python main.py tickets_label.jsonl > output.jsonl
```

### Docker
```bash
docker build -t conflict-resolver .
docker run conflict-resolver > output.jsonl
```

### Testing
```bash
python test.py
```

## Evaluation

- **Correctness & Fidelity (50%)**: Accurate conflict detection and reasonable label suggestions.
- **Completeness (30%)**: Thorough analysis of disagreement causes.
- **Smoothness & Developer Experience (10%)**: Maintainable, testable code.
- **Documentation & Clarity (10%)**: Clear outputs and explanations.