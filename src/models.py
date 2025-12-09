"""Data models for annotation analysis."""

from typing import List, Optional
from pydantic import BaseModel, Field


class Annotation(BaseModel):
    """Individual annotator's labels."""
    annotator: str
    intent: str
    urgency: str


class InputSample(BaseModel):
    """Input sample structure from JSONL."""
    id: str
    text: str
    annotations: List[Annotation]


class LabelEntry(BaseModel):
    """Single annotator's label in output."""
    annotator: str
    label: str  # Combined intent and urgency


class OutputSample(BaseModel):
    """Output sample with conflict analysis."""
    id: str
    text: str
    labels: List[LabelEntry]
    is_conflict: bool
    conflict_reason: Optional[str] = None
    suggested_label: str


class ConflictAnalysis(BaseModel):
    """Analysis result for a single sample."""
    sample_id: str
    has_conflict: bool
    conflict_types: List[str]  # e.g., ["intent_mismatch", "urgency_mismatch"]
    intent_disagreement: bool
    urgency_disagreement: bool
    annotator_labels: dict  # {annotator: combined_label}
    majority_intent: Optional[str] = None
    majority_urgency: Optional[str] = None
    confidence_score: float  # 0.0 to 1.0
    reasoning: str
