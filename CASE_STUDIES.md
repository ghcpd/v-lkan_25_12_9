# Example Outputs and Case Studies

## Real Analysis Results

### Dataset: tickets_label.jsonl
- **Total Samples**: 50
- **Processing Time**: <100ms
- **Conflicts Detected**: 7 (14%)

---

## Case Study 1: Simple Intent Conflict

### Sample ID: TICK-0026
**Text**: "I want a refund but the app says payment failed."

**Raw Annotations**:
```json
{
  "annotator": "ann_01",
  "intent": "billing_issue",
  "urgency": "high"
}
```
```json
{
  "annotator": "ann_02",
  "intent": "bug_report",
  "urgency": "medium"
}
```
```json
{
  "annotator": "ann_03",
  "intent": "billing_issue",
  "urgency": "high"
}
```

**Analysis Result**:
```json
{
  "id": "TICK-0026",
  "text": "I want a refund but the app says payment failed.",
  "labels": [
    {"annotator": "ann_01", "label": "billing_issue|high"},
    {"annotator": "ann_02", "label": "bug_report|medium"},
    {"annotator": "ann_03", "label": "billing_issue|high"}
  ],
  "is_conflict": true,
  "conflict_reason": "Intent disagreement detected: billing_issue(2), bug_report(1). The text contains multiple aspects or is ambiguous about primary issue. Urgency disagreement detected: high(2), medium(1). Annotators may interpret severity differently. Possible cause: Text mentions mixed billing and technical issues. This may justify different interpretations.",
  "suggested_label": "billing_issue|high"
}
```

**Reasoning**:
- **Conflict Type**: Intent mismatch (billing vs bug) + Urgency mismatch (high vs medium)
- **Majority Vote**: 2/3 for billing_issue, 2/3 for high urgency
- **Keyword Analysis**: Text mentions "refund" (billing indicator)
- **Resolution**: Prioritize billing_issue due to explicit refund request
- **Confidence**: 0.67 (moderate - one dissenting annotator on intent)

**Lesson**: When text mentions both refund AND payment failure, the primary issue is billing

---

## Case Study 2: Complex Multi-Issue Conflict

### Sample ID: TICK-0027
**Text**: "The app crashes and payment didn't go through."

**Raw Annotations**:
```json
{"annotator": "ann_01", "intent": "bug_report", "urgency": "critical"}
```
```json
{"annotator": "ann_02", "intent": "billing_issue", "urgency": "high"}
```
```json
{"annotator": "ann_03", "intent": "bug_report", "urgency": "critical"}
```

**Analysis Result**:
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
  "conflict_reason": "Intent disagreement detected: bug_report(2), billing_issue(1). The text contains multiple aspects or is ambiguous about primary issue. Urgency disagreement detected: critical(2), high(1). Annotators may interpret severity differently. Possible cause: Text mentions mixed billing and technical issues. This may justify different interpretations.",
  "suggested_label": "bug_report|critical"
}
```

**Reasoning**:
- **Conflict Type**: Both intent and urgency disagreement
- **Scenario**: Crash + Payment failure (dual issues)
- **Keyword Analysis**: "crashes" (bug keyword) + "payment" (billing keyword)
- **Resolution Logic**:
  - Text has both crash AND payment issues
  - Crash keyword ("crashes") triggers bug_report priority
  - Urgency escalated to critical due to app crash
- **Confidence**: 0.67 (two annotators agree on bug_report)

**Lesson**: When app crash occurs during payment, prioritize the crash as it blocks all functionality

---

## Case Study 3: Account + Billing Issue

### Sample ID: TICK-0048
**Text**: "Account locked but payment went through."

**Raw Annotations**:
```json
{"annotator": "ann_01", "intent": "account_issue", "urgency": "high"}
```
```json
{"annotator": "ann_02", "intent": "billing_issue", "urgency": "medium"}
```
```json
{"annotator": "ann_03", "intent": "account_issue", "urgency": "high"}
```

**Analysis Result**:
```json
{
  "id": "TICK-0048",
  "text": "Account locked but payment went through.",
  "labels": [
    {"annotator": "ann_01", "label": "account_issue|high"},
    {"annotator": "ann_02", "label": "billing_issue|medium"},
    {"annotator": "ann_03", "label": "account_issue|high"}
  ],
  "is_conflict": true,
  "conflict_reason": "Intent disagreement detected: account_issue(2), billing_issue(1). The text contains multiple aspects or is ambiguous about primary issue. Possible cause: Text mentions mixed account and billing issues. This may justify different interpretations.",
  "suggested_label": "account_issue|high"
}
```

**Reasoning**:
- **Conflict**: Account vs Billing priority
- **Scenario**: Account locked + unexpected charge
- **Resolution**: 2/3 annotators chose account_issue
- **Urgency**: Escalate to high (locked account = urgent)
- **Confidence**: 1.0 on urgency, 0.67 on intent

**Lesson**: When account is locked, it's the blocking issue - address that first

---

## Case Study 4: Subscription + App Crash

### Sample ID: TICK-0047
**Text**: "App crashes and subscription did not start."

**Analysis Result**:
```json
{
  "id": "TICK-0047",
  "text": "App crashes and subscription did not start.",
  "labels": [
    {"annotator": "ann_01", "label": "bug_report|critical"},
    {"annotator": "ann_02", "label": "subscription_issue|high"},
    {"annotator": "ann_03", "label": "bug_report|critical"}
  ],
  "is_conflict": true,
  "conflict_reason": "Intent disagreement detected: bug_report(2), subscription_issue(1)...",
  "suggested_label": "bug_report|critical"
}
```

**Reasoning**:
- **Conflict**: Bug vs Subscription issue
- **Scenario**: Crash blocks subscription activation
- **Keywords**: "crashes" (critical), "subscription" (secondary)
- **Resolution**: Prioritize crash as root cause
- **Logic**: Fix the crash first, then subscription activation will work

---

## Case Study 5: No Conflict Example

### Sample ID: TICK-0002
**Text**: "The app crashes every time I try to log in."

**Analysis Result**:
```json
{
  "id": "TICK-0002",
  "text": "The app crashes every time I try to log in.",
  "labels": [
    {"annotator": "ann_01", "label": "bug_report|critical"},
    {"annotator": "ann_02", "label": "bug_report|critical"},
    {"annotator": "ann_03", "label": "bug_report|critical"}
  ],
  "is_conflict": false,
  "conflict_reason": null,
  "suggested_label": "bug_report|critical"
}
```

**Reasoning**:
- **Perfect Agreement**: All 3 annotators identical
- **Confidence**: 1.0 (100% agreement)
- **Clarity**: Text is unambiguous - clear crash on login
- **Action**: No review needed, can proceed directly to triage

---

## Pattern Analysis

### Conflict Pattern 1: Mixed Issue → Intent Conflict
```
Pattern: Text mentions multiple problem types
Examples:
  - Refund + Payment Failed → Billing vs Bug
  - Crash + Subscription → Bug vs Subscription  
  - Locked + Charge → Account vs Billing

Solution: Identify primary issue using keywords
```

### Conflict Pattern 2: Severity Disagreement → Urgency Conflict
```
Pattern: Same issue, different severity perception
Examples:
  - Payment failed (critical vs high)
  - Account issue (high vs medium)

Solution: Use escalation rules for ambiguous cases
```

### Conflict Pattern 3: Combined Issues
```
Pattern: Both intent AND urgency differ
Example: TICK-0027 (Crash + Payment)

Solution: Resolve intent first, then escalate urgency accordingly
```

---

## Resolution Strategy by Scenario

### Scenario A: Billing + Bug
**Example Text**: "I want a refund but the app crashed"

**Rule**: 
```
if "refund" in text → billing_issue
elif "charge/charged/payment" in text → billing_issue  
else → bug_report
```

**Confidence**: High (keyword-based)

---

### Scenario B: Subscription + Bug
**Example Text**: "App crashes and subscription didn't activate"

**Rule**:
```
if "crash/won't open" in text → bug_report
else → subscription_issue
```

**Confidence**: High (crash is blocking issue)

---

### Scenario C: Account + Other
**Example Text**: "Account locked but payment went through"

**Rule**:
```
if "locked" in text AND account_issue → account_issue|high
else → resolve based on keyword priority
```

**Confidence**: Medium (multiple urgent issues)

---

## Confidence Score Examples

```
Perfect Agreement (All same): 1.0
┌─────────────────────────┐
│ Annotator 1: bug|high   │
│ Annotator 2: bug|high   │ → Suggested: bug|high
│ Annotator 3: bug|high   │   Confidence: 1.0
└─────────────────────────┘

Partial Agreement (2 vs 1): 0.67
┌─────────────────────────┐
│ Annotator 1: billing|h  │
│ Annotator 2: bug|crit   │ → Suggested: billing|high
│ Annotator 3: billing|h  │   Confidence: 0.67
└─────────────────────────┘

All Different: 0.0
┌─────────────────────────┐
│ Annotator 1: bug|crit   │
│ Annotator 2: billing|h  │ → Suggested: (context-based)
│ Annotator 3: account|m  │   Confidence: 0.0
└─────────────────────────┘
```

---

## Statistics from 50-Sample Dataset

### Conflict Breakdown
```
No Conflict:          43 samples (86%)
Intent Mismatch:      7 samples (14%)
Urgency Mismatch:     6 samples (12%)
Both Types:           4 samples (8%)

Confidence Distribution:
  1.0 (Perfect):      43 samples (86%)
  0.67 (Mixed):       6 samples (12%)
  0.0 (All diff):     1 sample (2%)
```

### Conflict Causes
```
Most Common:
  1. Refund + Payment (TICK-0026)
  2. Crash + Payment (TICK-0027, TICK-0049)
  3. Crash + Subscription (TICK-0047)
  4. Issue + System Error (TICK-0028)
  5. Account + Billing (TICK-0048)
```

---

## Key Insights

1. **14% of samples have conflicts** - Significant but manageable
2. **Most conflicts are resolvable** using keyword analysis
3. **Intent conflicts more common (7) than urgency conflicts (6)**
4. **Mixed-issue scenarios are primary cause** - Annotators interpret differently
5. **Text clarity is crucial** - Unambiguous text = 100% agreement

---

## Recommendations Based on Analysis

1. ✅ **Guideline Update**: Clarify primary issue selection for mixed scenarios
2. ✅ **Escalation Rules**: Codify which issue takes priority (crash > payment > account)
3. ✅ **Urgency Criteria**: Define clear boundaries between high/critical
4. ✅ **Annotator Training**: Focus on mixed-issue disambiguation
5. ✅ **Feedback Loop**: Show annotators these examples during calibration

---

For more details, see `USAGE_GUIDE.md` and `README.md`
