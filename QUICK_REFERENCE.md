# Quick Reference Guide

## Installation (Choose One)

### Windows
```cmd
setup.bat
venv\Scripts\activate.bat
```

### Linux/Mac
```bash
./setup.sh
source venv/bin/activate
```

### Docker
```bash
docker build -t analyzer .
docker run -v $(pwd):/app analyzer tickets_label.jsonl
```

---

## Basic Usage

```bash
python main.py tickets_label.jsonl
```

Outputs:
- `output/analyzed_annotations.jsonl` - Full analysis
- `output/conflict_report.json` - Conflict details
- `output/resolved_labels.jsonl` - Suggestions only
- `output/conflict_summary.json` - Statistics

---

## Python API

```python
from src.analyzer import AnnotationAnalyzer

# Analyze file
analyzer = AnnotationAnalyzer()
results = analyzer.analyze_file("data.jsonl")

# Get statistics
summary = analyzer.get_conflict_summary()
conflicts = analyzer.get_conflict_samples()

# Export reports
analyzer.export_conflict_analysis_report("report.json")
analyzer.export_resolved_labels("labels.jsonl")
```

---

## Input Format

```json
{
  "id": "unique-id",
  "text": "User message or ticket",
  "annotations": [
    {
      "annotator": "ann_01",
      "intent": "bug_report",
      "urgency": "critical"
    },
    {
      "annotator": "ann_02",
      "intent": "billing_issue",
      "urgency": "high"
    }
  ]
}
```

---

## Output Sample

```json
{
  "id": "TICK-0027",
  "text": "The app crashes and payment didn't go through.",
  "labels": [
    {"annotator": "ann_01", "label": "bug_report|critical"},
    {"annotator": "ann_02", "label": "billing_issue|high"}
  ],
  "is_conflict": true,
  "conflict_reason": "Intent disagreement: bug_report(1) vs billing_issue(1)...",
  "suggested_label": "bug_report|critical"
}
```

---

## Interpret Results

| Field | Meaning |
|-------|---------|
| `is_conflict` | true = disagreement detected |
| `conflict_reason` | Why disagreement occurred |
| `suggested_label` | Recommended label (intent\|urgency) |

---

## Test Suite

```bash
# Run all tests
pytest tests/test_analysis.py -v

# With coverage
pytest tests/test_analysis.py -v --cov=src

# Specific test
pytest tests/test_analysis.py::TestConflictDetection -v
```

**Result**: 17/17 PASSED ✅

---

## Statistics from Sample Data

**Dataset**: tickets_label.jsonl (50 samples)

```
Total samples:       50
Conflicts found:     7 (14%)

Conflict types:
  Intent mismatch:   7
  Urgency mismatch:  6

Conflict IDs:
  TICK-0026, TICK-0027, TICK-0028
  TICK-0046, TICK-0047, TICK-0048, TICK-0049
```

---

## Key Concepts

### Conflict Types

1. **Intent Mismatch**: Annotators assign different primary issues
   - Example: One says "bug_report", another says "billing_issue"

2. **Urgency Mismatch**: Different severity levels assigned
   - Example: One says "critical", another says "high"

### Resolution Strategy

1. **Context Analysis**: Examine text for multiple issues
2. **Priority Rules**: Apply domain-specific rules
   - Billing + Bug: Prioritize billing if refund mentioned
   - Subscription + Bug: Prioritize bug if crash mentioned
3. **Keyword Escalation**: Raise urgency for critical keywords
   - "crash", "won't open" → critical
   - "locked" → high

### Confidence Score

- **1.0** = Perfect agreement
- **0.5** = Some disagreement  
- **0.0** = Complete disagreement

---

## Common Tasks

### Find All Conflicts
```python
conflicts = analyzer.get_conflict_samples()
for c in conflicts:
    print(f"{c.id}: {c.conflict_reason}")
```

### Export Conflict Report
```python
analyzer.export_conflict_analysis_report("report.json")
```

### Check Statistics
```python
summary = analyzer.get_conflict_summary()
print(f"{summary['conflict_percentage']}% conflicts")
```

### Process Large Files
```python
# Process in batches
for batch_file in ["batch1.jsonl", "batch2.jsonl"]:
    analyzer.analyze_file(batch_file)
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` |
| Output folder missing | Create it: `mkdir output` |
| Tests fail | Run from project root directory |
| Slow processing | Process large files in batches |

---

## Files Overview

| File | Purpose |
|------|---------|
| `main.py` | CLI entry point |
| `src/analyzer.py` | Main engine |
| `src/conflict_detector.py` | Conflict detection |
| `src/label_resolver.py` | Resolution logic |
| `src/models.py` | Data structures |
| `tests/test_analysis.py` | Test suite (17 tests) |
| `config/intent_categories.json` | Configuration |

---

## Documentation

- **README.md** - Complete reference
- **USAGE_GUIDE.md** - Detailed examples
- **TEST_REPORT.md** - Test results
- **QUICK_REFERENCE.md** - This file

---

## Next Steps

1. Install: `setup.bat` (Windows) or `./setup.sh` (Linux)
2. Analyze: `python main.py your_file.jsonl`
3. Review: Check `output/conflict_report.json`
4. Take action: Update guidelines based on findings

---

**Version**: 1.0.0  
**Last Updated**: December 2025  
**Status**: Production Ready ✅
