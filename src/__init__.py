"""Initialize src package."""

__version__ = "1.0.0"
__author__ = "Annotation Analysis Team"

from src.models import InputSample, Annotation, OutputSample, ConflictAnalysis
from src.conflict_detector import ConflictDetector
from src.label_resolver import LabelResolver
from src.analyzer import AnnotationAnalyzer

__all__ = [
    "InputSample",
    "Annotation",
    "OutputSample",
    "ConflictAnalysis",
    "ConflictDetector",
    "LabelResolver",
    "AnnotationAnalyzer",
]
