"""Label resolution and suggestion logic."""

import json
from typing import Optional, Dict, List
from src.models import ConflictAnalysis, InputSample


class LabelResolver:
    """Resolves conflicts and suggests final labels."""

    def __init__(self, config_path: str = "config/intent_categories.json"):
        """
        Initialize the resolver with configuration.
        
        Args:
            config_path: Path to configuration file with label definitions
        """
        try:
            with open(config_path, "r") as f:
                self.config = json.load(f)
        except FileNotFoundError:
            # Fallback config if file not found
            self.config = self._get_default_config()

    def suggest_label(
        self, analysis: ConflictAnalysis, sample: InputSample
    ) -> str:
        """
        Suggest a resolved label based on conflict analysis.
        
        Args:
            analysis: ConflictAnalysis from conflict detector
            sample: Original input sample
            
        Returns:
            Suggested label in format "intent|urgency"
        """
        if not analysis.has_conflict:
            # No conflict - use the agreed upon label
            return f"{analysis.majority_intent}|{analysis.majority_urgency}"
        
        # Conflict resolution strategy based on text content and conflict type
        suggested_intent = self._resolve_intent(analysis, sample)
        suggested_urgency = self._resolve_urgency(analysis, sample, suggested_intent)
        
        return f"{suggested_intent}|{suggested_urgency}"

    def _resolve_intent(self, analysis: ConflictAnalysis, sample: InputSample) -> str:
        """
        Resolve intent conflict.
        
        Strategy:
        1. Check for mixed issues in text (billing+bug, subscription+bug, etc.)
        2. Apply priority rules
        3. Fall back to majority vote
        """
        if not analysis.intent_disagreement:
            return analysis.majority_intent
        
        text_lower = sample.text.lower()
        
        # Check for combined scenarios
        billing_keywords = ["payment", "refund", "charged", "billing"]
        bug_keywords = ["crash", "error", "won't", "doesn't", "blank", "failed"]
        subscription_keywords = ["subscription", "auto-renewal", "activated"]
        account_keywords = ["account", "login", "password", "locked", "access"]
        
        has_billing = any(kw in text_lower for kw in billing_keywords)
        has_bug = any(kw in text_lower for kw in bug_keywords)
        has_subscription = any(kw in text_lower for kw in subscription_keywords)
        has_account = any(kw in text_lower for kw in account_keywords)
        
        # Combined scenario handling
        if has_billing and has_bug:
            # Billing+Bug: prioritize based on text - if payment involved, billing_issue
            if "refund" in text_lower or "charged" in text_lower:
                return "billing_issue"
            return "bug_report"
        
        if has_subscription and has_bug:
            # Subscription+Bug: prioritize bug if crash, else subscription
            if "crash" in text_lower or "won't" in text_lower:
                return "bug_report"
            return "subscription_issue"
        
        if has_account and has_billing:
            # Account+Billing: prioritize billing
            return "billing_issue"
        
        if has_account and has_bug:
            # Account+Bug: prioritize bug
            return "bug_report"
        
        # Fall back to majority vote
        return analysis.majority_intent

    def _resolve_urgency(
        self, analysis: ConflictAnalysis, sample: InputSample, resolved_intent: str
    ) -> str:
        """
        Resolve urgency conflict.
        
        Strategy:
        1. If resolved intent is bug_report with crash keywords → critical
        2. If payment-related → at least high
        3. If account locked → high
        4. Fall back to majority vote
        5. Escalate if multiple issues present
        """
        if not analysis.urgency_disagreement:
            return analysis.majority_urgency
        
        text_lower = sample.text.lower()
        urgency_levels = ["low", "medium", "high", "critical"]
        
        # Escalation rules
        if resolved_intent == "bug_report":
            if any(kw in text_lower for kw in ["crash", "blank", "won't open", "won't start"]):
                return "critical"
        
        if resolved_intent == "billing_issue":
            if "refund" in text_lower or "charged" in text_lower:
                return "high"
        
        if resolved_intent == "account_issue":
            if "locked" in text_lower:
                return "high"
        
        # Count critical words for urgency escalation
        critical_keywords = ["crash", "failed", "down", "locked"]
        high_keywords = ["urgent", "please", "immediately", "asap"]
        
        critical_count = sum(1 for kw in critical_keywords if kw in text_lower)
        high_count = sum(1 for kw in high_keywords if kw in text_lower)
        
        if critical_count > 0 or analysis.majority_urgency == "critical":
            return "critical"
        elif high_count > 0 or analysis.majority_urgency == "high":
            return "high"
        
        return analysis.majority_urgency

    def _get_default_config(self) -> Dict:
        """Get default configuration if file not found."""
        return {
            "intent_categories": {
                "billing_issue": "Related to payments, refunds, charges",
                "bug_report": "Software issues, crashes, functionality problems",
                "account_issue": "Account access, recovery, settings",
                "subscription_issue": "Subscription management, activation, renewal",
                "general_inquiry": "General questions about services, policies"
            },
            "urgency_levels": {
                "critical": "Immediate action required",
                "high": "Important, affects user experience",
                "medium": "Important but not immediately urgent",
                "low": "General inquiry, no immediate impact"
            }
        }
