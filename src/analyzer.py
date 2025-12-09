"""Main analysis engine."""

import json
import jsonlines
from typing import List, Dict, Optional
from pathlib import Path
from src.models import InputSample, OutputSample, LabelEntry
from src.conflict_detector import ConflictDetector
from src.label_resolver import LabelResolver


class AnnotationAnalyzer:
    """Main engine for analyzing annotations and resolving conflicts."""

    def __init__(self, config_path: str = "config/intent_categories.json"):
        """
        Initialize the analyzer.
        
        Args:
            config_path: Path to configuration file
        """
        self.conflict_detector = ConflictDetector()
        self.label_resolver = LabelResolver(config_path)
        self.results = []

    def analyze_file(
        self, input_path: str, output_path: Optional[str] = None
    ) -> List[OutputSample]:
        """
        Analyze an entire JSONL file for conflicts.
        
        Args:
            input_path: Path to input JSONL file
            output_path: Optional path to save results
            
        Returns:
            List of OutputSample objects with analysis results
        """
        results = []
        
        with jsonlines.open(input_path) as reader:
            for obj in reader:
                sample = InputSample(**obj)
                output = self.analyze_sample(sample)
                results.append(output)
        
        self.results = results
        
        if output_path:
            self.save_results(output_path)
        
        return results

    def analyze_sample(self, sample: InputSample) -> OutputSample:
        """
        Analyze a single sample.
        
        Args:
            sample: InputSample to analyze
            
        Returns:
            OutputSample with conflict analysis
        """
        # Detect conflicts
        analysis = self.conflict_detector.detect_conflicts(sample)
        
        # Suggest label
        suggested_label = self.label_resolver.suggest_label(analysis, sample)
        
        # Build label entries
        labels = [
            LabelEntry(
                annotator=ann.annotator,
                label=f"{ann.intent}|{ann.urgency}"
            )
            for ann in sample.annotations
        ]
        
        # Prepare output
        output = OutputSample(
            id=sample.id,
            text=sample.text,
            labels=labels,
            is_conflict=analysis.has_conflict,
            conflict_reason=analysis.reasoning if analysis.has_conflict else None,
            suggested_label=suggested_label
        )
        
        return output

    def save_results(self, output_path: str) -> None:
        """
        Save results to JSONL file.
        
        Args:
            output_path: Path to save results
        """
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        with jsonlines.open(output_path, mode="w") as writer:
            for result in self.results:
                writer.write(result.model_dump())

    def get_conflict_summary(self) -> Dict:
        """
        Generate a summary of conflicts in the dataset.
        
        Returns:
            Dictionary with conflict statistics
        """
        if not self.results:
            return {"error": "No results available. Run analyze_file first."}
        
        total_samples = len(self.results)
        conflict_samples = [r for r in self.results if r.is_conflict]
        num_conflicts = len(conflict_samples)
        
        # Extract conflict types
        conflict_types = {}
        for sample in conflict_samples:
            if sample.conflict_reason:
                if "Intent disagreement" in sample.conflict_reason:
                    conflict_types["intent_mismatch"] = conflict_types.get("intent_mismatch", 0) + 1
                if "Urgency disagreement" in sample.conflict_reason:
                    conflict_types["urgency_mismatch"] = conflict_types.get("urgency_mismatch", 0) + 1
        
        summary = {
            "total_samples": total_samples,
            "conflict_samples": num_conflicts,
            "conflict_percentage": round(num_conflicts / total_samples * 100, 2),
            "conflict_types": conflict_types,
            "conflict_sample_ids": [s.id for s in conflict_samples]
        }
        
        return summary

    def get_conflict_samples(self) -> List[OutputSample]:
        """
        Get only samples with conflicts.
        
        Returns:
            List of OutputSample objects that have conflicts
        """
        return [r for r in self.results if r.is_conflict]

    def export_conflict_analysis_report(self, output_path: str) -> None:
        """
        Export detailed conflict analysis report.
        
        Args:
            output_path: Path to save the report
        """
        conflict_samples = self.get_conflict_samples()
        summary = self.get_conflict_summary()
        
        report = {
            "summary": summary,
            "conflicts": [s.model_dump() for s in conflict_samples]
        }
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, "w") as f:
            json.dump(report, f, indent=2)

    def export_resolved_labels(self, output_path: str) -> None:
        """
        Export only the resolved labels.
        
        Args:
            output_path: Path to save resolved labels
        """
        resolved = [
            {
                "id": r.id,
                "text": r.text,
                "suggested_label": r.suggested_label
            }
            for r in self.results
        ]
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        with jsonlines.open(output_path, mode="w") as writer:
            for item in resolved:
                writer.write(item)
