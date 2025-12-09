# Conflict Analysis Report

Total samples: 50
Conflict samples: 7

## Breakdown by reason

- intent disagreement: 7
- urgency disagreement: 6
- mixed aspects detected in text: billing_issue,bug_report: 3
- mixed aspects detected in text: bug_report,subscription_issue: 1
- mixed aspects detected in text: account_issue,billing_issue: 1

## Conflicting IDs

- TICK-0026: suggested=billing_issue confidence=0.95 reason=intent disagreement; urgency disagreement
- TICK-0027: suggested=bug_report confidence=0.8 reason=intent disagreement; urgency disagreement; mixed aspects detected in text: billing_issue,bug_report
- TICK-0028: suggested=subscription_issue confidence=0.65 reason=intent disagreement; urgency disagreement
- TICK-0046: suggested=billing_issue confidence=0.95 reason=intent disagreement; urgency disagreement; mixed aspects detected in text: billing_issue,bug_report
- TICK-0047: suggested=bug_report confidence=0.8 reason=intent disagreement; urgency disagreement; mixed aspects detected in text: bug_report,subscription_issue
- TICK-0048: suggested=account_issue confidence=0.8 reason=intent disagreement; urgency disagreement; mixed aspects detected in text: account_issue,billing_issue
- TICK-0049: suggested=bug_report confidence=0.8 reason=intent disagreement; mixed aspects detected in text: billing_issue,bug_report
