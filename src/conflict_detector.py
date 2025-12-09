"""Conflict detection and analysis logic."""

from typing import List, Dict, Tuple
from collections import Counter
from src.models import InputSample, Annotation, ConflictAnalysis


class ConflictDetector:
    """Detects conflicts among annotators."""

    def __init__(self):
        """Initialize the conflict detector."""
        self.conflict_keywords = {
            "billing_and_bug": ["payment", "charged", "refund", "crash", "error"],
            "subscription_and_bug": ["subscription", "crash", "error"],
            "account_and_billing": ["account", "locked", "charged", "payment"],
        }

    def detect_conflicts(self, sample: InputSample) -> ConflictAnalysis:
        """
        Detect conflicts in a single sample.
        
        Args:
            sample: InputSample with annotations from multiple annotators
            
        Returns:
            ConflictAnalysis with detailed conflict information
        """
        # Extract intents and urgencies
        intents = [ann.intent for ann in sample.annotations]
        urgencies = [ann.urgency for ann in sample.annotations]
        
        # Check for disagreements
        intent_disagreement = len(set(intents)) > 1
        urgency_disagreement = len(set(urgencies)) > 1
        has_conflict = intent_disagreement or urgency_disagreement
        
        # Build annotator labels mapping
        annotator_labels = {
            ann.annotator: f"{ann.intent}|{ann.urgency}"
            for ann in sample.annotations
        }
        
        # Get majority labels
        majority_intent = Counter(intents).most_common(1)[0][0]
        majority_urgency = Counter(urgencies).most_common(1)[0][0]
        
        # Determine conflict types
        conflict_types = []
        if intent_disagreement:
            conflict_types.append("intent_mismatch")
        if urgency_disagreement:
            conflict_types.append("urgency_mismatch")
        
        # Generate reasoning
        reasoning = self._generate_reasoning(
            sample, intents, urgencies, has_conflict, conflict_types
        )
        
        # Calculate confidence score
        confidence = self._calculate_confidence(
            intents, urgencies, len(sample.annotations)
        )
        
        return ConflictAnalysis(
            sample_id=sample.id,
            has_conflict=has_conflict,
            conflict_types=conflict_types,
            intent_disagreement=intent_disagreement,
            urgency_disagreement=urgency_disagreement,
            annotator_labels=annotator_labels,
            majority_intent=majority_intent,
            majority_urgency=majority_urgency,
            confidence_score=confidence,
            reasoning=reasoning,
        )

    def _generate_reasoning(
        self,
        sample: InputSample,
        intents: List[str],
        urgencies: List[str],
        has_conflict: bool,
        conflict_types: List[str],
    ) -> str:
        """Generate reasoning for the conflict or agreement."""
        if not has_conflict:
            return "All annotators agreed on both intent and urgency labels."
        
        reasoning_parts = []
        
        if "intent_mismatch" in conflict_types:
            intent_counter = Counter(intents)
            disagreement_desc = ", ".join(
                f"{intent}({count})" for intent, count in intent_counter.items()
            )
            reasoning_parts.append(
                f"Intent disagreement detected: {disagreement_desc}. "
                f"The text contains multiple aspects or is ambiguous about primary issue."
            )
        
        if "urgency_mismatch" in conflict_types:
            urgency_counter = Counter(urgencies)
            urgency_desc = ", ".join(
                f"{urg}({count})" for urg, count in urgency_counter.items()
            )
            reasoning_parts.append(
                f"Urgency disagreement detected: {urgency_desc}. "
                f"Annotators may interpret severity differently."
            )
        
        # Analyze text for mixed aspects
        text_lower = sample.text.lower()
        mixed_aspects = []
        
        if any(word in text_lower for word in ["payment", "refund", "charged", "crash", "error"]):
            mixed_aspects.append("mixed billing and technical issues")
        if any(word in text_lower for word in ["subscription", "crash", "error"]):
            mixed_aspects.append("mixed subscription and technical issues")
        if any(word in text_lower for word in ["account", "locked", "payment", "charged"]):
            mixed_aspects.append("mixed account and billing issues")
        
        if mixed_aspects:
            reasoning_parts.append(
                f"Possible cause: Text mentions {' and '.join(mixed_aspects)}. "
                "This may justify different interpretations."
            )
        
        return " ".join(reasoning_parts)

    def _calculate_confidence(
        self, intents: List[str], urgencies: List[str], num_annotators: int
    ) -> float:
        """
        Calculate confidence score based on agreement level.
        
        Args:
            intents: List of intent labels from all annotators
            urgencies: List of urgency labels from all annotators
            num_annotators: Total number of annotators
            
        Returns:
            Confidence score between 0.0 and 1.0
        """
        # Count unique values: fewer unique = more agreement = higher confidence
        unique_intents = len(set(intents))
        unique_urgencies = len(set(urgencies))
        
        # Confidence = (1 - unique_count / total_annotators) for each
        # Then average them
        intent_confidence = 1.0 - (unique_intents - 1) / (num_annotators - 1 if num_annotators > 1 else 1)
        urgency_confidence = 1.0 - (unique_urgencies - 1) / (num_annotators - 1 if num_annotators > 1 else 1)
        
        # Average of both
        overall_confidence = (intent_confidence + urgency_confidence) / 2
        
        return round(overall_confidence, 2)
