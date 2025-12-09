Test Report Template
====================

Overview
--------
- Date: <YYYY-MM-DD>
- Tested by: <name>
- Dataset: tickets_label.jsonl
- Total samples: <N>
- Conflict samples detected: <M>

Summary
-------
- Conflicts by type:
  - intent disagreement: <count>
  - urgency disagreement: <count>
  - mixed aspects detected: <count>

Sample Details
--------------
- ID: <id>
  - text: <text>
  - annotators and labels: <labels>
  - is_conflict: <true|false>
  - conflict_reason: <reason>
  - suggested_label: <label>
  - suggestion_confidence: <score>
  - suggestion_explanation: <text>

Action Items
------------
- Review guidelines for labels involving refunds and crashes.
- Update annotation schema to specify primary vs secondary issue in multi-aspect tickets.
- Retrain labelers and add examples to reduce ambiguity.
