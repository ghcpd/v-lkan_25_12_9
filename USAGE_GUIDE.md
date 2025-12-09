# Usage Guide - Annotation Conflict Analysis System

## Quick Start (5 minutes)

### 1. Windows Setup
```cmd
# Navigate to project directory
cd path\to\v-lkan_25_12_9

# Run setup script
setup.bat

# Activate environment
venv\Scripts\activate.bat

# Run analysis
python main.py tickets_label.jsonl
```

### 2. Linux/Mac Setup
```bash
cd path/to/v-lkan_25_12_9
chmod +x setup.sh
./setup.sh
source venv/bin/activate
python main.py tickets_label.jsonl
```

### 3. Docker Setup
```bash
docker build -t annotation-analyzer .
docker run -v $(pwd):/app annotation-analyzer tickets_label.jsonl
```

---

## Understanding Output Files

### 1. analyzed_annotations.jsonl
Full analysis with all details for each sample.

**Example**:
```json
{
  "id": "TICK-0027",
  "text": "The app crashes and payment didn't go through.",
  "labels": [
    {"annotator": "ann_01", "label": "bug_report|critical"},
    {"annotator": "ann_02", "label": "billing_issue|high"},
    {"annotator": "ann_03", "label": "bug_report|critical"}
  ],
  "is_conflict": true,
  "conflict_reason": "Intent disagreement detected: bug_report(2), billing_issue(1). The text contains multiple aspects or is ambiguous about primary issue. Urgency disagreement detected: critical(2), high(1). Annotators may interpret severity differently.",
  "suggested_label": "bug_report|critical"
}
```

**Use Case**: Data scientists, annotation review teams  
**Format**: JSONL (one JSON object per line)  
**Size**: Same as input + analysis fields

---

### 2. conflict_report.json
Detailed report with statistics and only conflict samples.

**Structure**:
```json
{
  "summary": {
    "total_samples": 50,
    "conflict_samples": 7,
    "conflict_percentage": 14.0,
    "conflict_types": {
      "intent_mismatch": 7,
      "urgency_mismatch": 6
    },
    "conflict_sample_ids": ["TICK-0026", "TICK-0027", ...]
  },
  "conflicts": [
    { /* full sample analysis */ }
  ]
}
```

**Use Case**: Reports, presentations, stakeholder communication  
**Format**: Structured JSON  
**Key Insight**: Quickly identify which samples need review

---

### 3. resolved_labels.jsonl
Minimal output with just ID, text, and suggested label.

**Example**:
```json
{"id": "TICK-0027", "text": "The app crashes and payment didn't go through.", "suggested_label": "bug_report|critical"}
```

**Use Case**: Feeding back to annotation system, retraining models  
**Format**: JSONL  
**Size**: Minimal for efficient processing

---

### 4. conflict_summary.json
Quick statistics without detailed sample information.

**Example**:
```json
{
  "total_samples": 50,
  "conflict_samples": 7,
  "conflict_percentage": 14.0,
  "conflict_types": {
    "intent_mismatch": 7,
    "urgency_mismatch": 6
  },
  "conflict_sample_ids": ["TICK-0026", "TICK-0027", "TICK-0028", "TICK-0046", "TICK-0047", "TICK-0048", "TICK-0049"]
}
```

**Use Case**: Dashboards, quick metrics, monitoring  
**Format**: Compact JSON  
**Benefit**: Easy to parse and display

---

## API Usage Examples

### Example 1: Basic Analysis
```python
from src.analyzer import AnnotationAnalyzer

# Create analyzer
analyzer = AnnotationAnalyzer()

# Analyze your data
results = analyzer.analyze_file("tickets_label.jsonl")

# Check results
print(f"Total samples: {len(results)}")
conflict_samples = [r for r in results if r.is_conflict]
print(f"Conflicts found: {len(conflict_samples)}")
```

### Example 2: Analyze Single Sample
```python
from src.models import InputSample, Annotation
from src.analyzer import AnnotationAnalyzer

# Create sample
sample = InputSample(
    id="custom-001",
    text="I want a refund but the app crashed.",
    annotations=[
        Annotation(annotator="A1", intent="billing_issue", urgency="high"),
        Annotation(annotator="A2", intent="bug_report", urgency="critical"),
        Annotation(annotator="A3", intent="billing_issue", urgency="high"),
    ]
)

# Analyze
analyzer = AnnotationAnalyzer()
result = analyzer.analyze_sample(sample)

print(f"Conflict: {result.is_conflict}")
print(f"Suggested: {result.suggested_label}")
print(f"Reason: {result.conflict_reason}")
```

### Example 3: Get Conflict Statistics
```python
from src.analyzer import AnnotationAnalyzer

analyzer = AnnotationAnalyzer()
analyzer.analyze_file("tickets_label.jsonl")

# Get summary
summary = analyzer.get_conflict_summary()
print(f"Total: {summary['total_samples']}")
print(f"Conflicts: {summary['conflict_samples']} ({summary['conflict_percentage']}%)")
print(f"Types: {summary['conflict_types']}")
```

### Example 4: Process Batches
```python
from src.analyzer import AnnotationAnalyzer
import jsonlines

analyzer = AnnotationAnalyzer()

# Process multiple files
files = ["batch1.jsonl", "batch2.jsonl", "batch3.jsonl"]
all_results = []

for file in files:
    results = analyzer.analyze_file(file)
    all_results.extend(results)

# Get combined summary
print(f"Total across batches: {len(all_results)}")
```

---

## Interpreting Conflict Reasons

The `conflict_reason` field explains why a conflict occurred:

### Intent Disagreement Message

```
Intent disagreement detected: billing_issue(2), bug_report(1). 
The text contains multiple aspects or is ambiguous about primary issue.
```

**Interpretation**:
- 2 annotators chose billing_issue
- 1 annotator chose bug_report
- Text likely addresses multiple issues

**Action**: Review text for clarity, consider updating guidelines

---

### Urgency Disagreement Message

```
Urgency disagreement detected: critical(2), high(1). 
Annotators may interpret severity differently.
```

**Interpretation**:
- Annotators disagree on severity level
- Could be due to unclear escalation criteria

**Action**: Clarify urgency guidelines with team

---

### Mixed Aspects Message

```
Possible cause: Text mentions mixed billing and technical issues 
and mixed account and billing issues. 
This may justify different interpretations.
```

**Interpretation**:
- Text addresses multiple problem categories
- Different annotators prioritized different aspects

**Action**: Consider if primary category should be clearer

---

## Handling Different Scenarios

### Scenario 1: High Conflict Rate (>20%)

```python
summary = analyzer.get_conflict_summary()
if summary['conflict_percentage'] > 20:
    print("⚠️ High conflict rate detected")
    print("Consider reviewing annotation guidelines")
    
    # Get conflict samples for review
    conflicts = analyzer.get_conflict_samples()
    # Export for manual review
    analyzer.export_conflict_analysis_report("review.json")
```

**Possible Causes**:
- Ambiguous annotation guidelines
- Low inter-annotator agreement
- Complex scenarios in data

**Solutions**:
1. Review and clarify guidelines
2. Retrain annotators
3. Use simpler label scheme
4. Add examples to guidelines

---

### Scenario 2: Low Confidence Scores

```python
from src.models import InputSample
from src.conflict_detector import ConflictDetector

detector = ConflictDetector()

# For each result
for result in analyzer.results:
    if result.is_conflict:
        # Check confidence
        if result.confidence_score < 0.5:
            print(f"{result.id}: Low confidence - needs review")
```

**Interpretation**:
- High disagreement on suggested label
- Need human review before acceptance

**Action**:
1. Flag for manual review
2. Get additional annotators
3. Escalate to expert

---

### Scenario 3: Specific Intent Conflicts

```python
# Find all samples with "billing vs bug" conflicts
billing_bug_conflicts = []

for result in analyzer.results:
    if result.is_conflict and "Intent disagreement" in result.conflict_reason:
        billing_bug_conflicts.append(result)

print(f"Billing vs Bug conflicts: {len(billing_bug_conflicts)}")
```

---

## Custom Configuration

Edit `config/intent_categories.json` to match your categories:

```json
{
  "intent_categories": {
    "your_category": "Description",
    "another_category": "Description"
  },
  "urgency_levels": {
    "your_level": "Description"
  }
}
```

Then use custom resolver:

```python
from src.analyzer import AnnotationAnalyzer

analyzer = AnnotationAnalyzer(
    config_path="path/to/your/config.json"
)
results = analyzer.analyze_file("your_data.jsonl")
```

---

## Testing Your Setup

### Test 1: Run Unit Tests
```bash
pytest tests/test_analysis.py -v
# Expected: 17/17 PASSED
```

### Test 2: Test with Sample Data
```bash
python main.py tickets_label.jsonl
# Expected: output/ folder with 4 JSON files
```

### Test 3: Verify Output
```bash
# Check summary
type output/conflict_summary.json  # Windows
cat output/conflict_summary.json   # Linux/Mac

# Count conflicts
grep "is_conflict.*true" output/analyzed_annotations.jsonl | wc -l
```

---

## Troubleshooting

### Error: "No module named 'src'"
```bash
# Ensure you're in project root
cd v-lkan_25_12_9
python main.py tickets_label.jsonl
```

### Error: "File not found"
```python
# Use absolute path
analyzer.analyze_file(
    "/full/path/to/tickets_label.jsonl"
)
```

### Error: "Output directory not writable"
```bash
# Create output folder with permissions
mkdir -p output
chmod 755 output
```

### Slow performance
```python
# Check your data isn't too large
# For >10,000 samples, consider batching
total_samples = sum(1 for line in open("file.jsonl"))
if total_samples > 10000:
    print("Consider processing in batches")
```

---

## Integration Examples

### With Pandas
```python
import pandas as pd
from src.analyzer import AnnotationAnalyzer

# Analyze
analyzer = AnnotationAnalyzer()
results = analyzer.analyze_file("data.jsonl")

# Convert to DataFrame
df = pd.DataFrame([
    {
        "id": r.id,
        "is_conflict": r.is_conflict,
        "suggested_label": r.suggested_label
    }
    for r in results
])

# Analyze
print(df['is_conflict'].value_counts())
df.to_csv("results.csv")
```

### With Logging
```python
import logging
from src.analyzer import AnnotationAnalyzer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

analyzer = AnnotationAnalyzer()
results = analyzer.analyze_file("data.jsonl")

logger.info(f"Processed {len(results)} samples")
logger.info(f"Conflicts: {len([r for r in results if r.is_conflict])}")
```

### With Error Handling
```python
from src.analyzer import AnnotationAnalyzer
from pathlib import Path

try:
    if not Path("data.jsonl").exists():
        raise FileNotFoundError("Data file not found")
    
    analyzer = AnnotationAnalyzer()
    results = analyzer.analyze_file("data.jsonl")
    
    analyzer.export_conflict_analysis_report("report.json")
    print("✅ Analysis complete")
    
except Exception as e:
    print(f"❌ Error: {e}")
```

---

## Performance Tips

1. **Process large datasets in batches**
   ```python
   # Process 1000 samples at a time
   batch_size = 1000
   ```

2. **Use resolved labels for downstream tasks**
   ```python
   # For retraining: use output/resolved_labels.jsonl
   # It's smaller and easier to import
   ```

3. **Cache analysis results**
   ```python
   # Run once, reuse results
   results = analyzer.analyze_file("data.jsonl", "output.jsonl")
   summary = analyzer.get_conflict_summary()
   ```

---

## Next Steps

1. ✅ Run analysis on your data
2. ✅ Review conflict_report.json
3. ✅ Identify pattern in conflicts
4. ✅ Update annotation guidelines
5. ✅ Retrain annotators if needed
6. ✅ Re-analyze to verify improvements

---

For more details, see `README.md` and `TEST_REPORT.md`
