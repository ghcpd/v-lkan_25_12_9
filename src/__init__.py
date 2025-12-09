"""Package initializer for the conflict detection project."""

from .conflict_detector import ConflictDetector, parse_jsonl
from .reporting import generate_summary, save_report_json

__all__ = [
    'ConflictDetector', 'parse_jsonl', 'generate_summary', 'save_report_json'
]
