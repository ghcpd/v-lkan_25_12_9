"""Comprehensive test suite for annotation analysis."""

import pytest
import json
import tempfile
from pathlib import Path
from src.models import InputSample, Annotation, OutputSample, ConflictAnalysis
from src.conflict_detector import ConflictDetector
from src.label_resolver import LabelResolver
from src.analyzer import AnnotationAnalyzer


class TestConflictDetection:
    """Tests for conflict detection logic."""

    def setup_method(self):
        """Set up test fixtures."""
        self.detector = ConflictDetector()

    def test_no_conflict_agreement(self):
        """Test sample with complete agreement."""
        sample = InputSample(
            id="test-001",
            text="The app crashes on login.",
            annotations=[
                Annotation(annotator="A1", intent="bug_report", urgency="high"),
                Annotation(annotator="A2", intent="bug_report", urgency="high"),
                Annotation(annotator="A3", intent="bug_report", urgency="high"),
            ]
        )
        
        analysis = self.detector.detect_conflicts(sample)
        
        assert not analysis.has_conflict
        assert not analysis.intent_disagreement
        assert not analysis.urgency_disagreement
        assert analysis.majority_intent == "bug_report"
        assert analysis.majority_urgency == "high"

    def test_intent_conflict_detection(self):
        """Test detection of intent disagreement."""
        sample = InputSample(
            id="test-002",
            text="I want a refund but the app crashed during payment.",
            annotations=[
                Annotation(annotator="A1", intent="billing_issue", urgency="high"),
                Annotation(annotator="A2", intent="bug_report", urgency="high"),
                Annotation(annotator="A3", intent="billing_issue", urgency="high"),
            ]
        )
        
        analysis = self.detector.detect_conflicts(sample)
        
        assert analysis.has_conflict
        assert analysis.intent_disagreement
        assert not analysis.urgency_disagreement
        assert "intent_mismatch" in analysis.conflict_types

    def test_urgency_conflict_detection(self):
        """Test detection of urgency disagreement."""
        sample = InputSample(
            id="test-003",
            text="Payment failed.",
            annotations=[
                Annotation(annotator="A1", intent="billing_issue", urgency="critical"),
                Annotation(annotator="A2", intent="billing_issue", urgency="high"),
                Annotation(annotator="A3", intent="billing_issue", urgency="critical"),
            ]
        )
        
        analysis = self.detector.detect_conflicts(sample)
        
        assert analysis.has_conflict
        assert not analysis.intent_disagreement
        assert analysis.urgency_disagreement
        assert "urgency_mismatch" in analysis.conflict_types

    def test_both_conflicts(self):
        """Test detection of both intent and urgency conflicts."""
        sample = InputSample(
            id="test-004",
            text="App crashes and subscription didn't activate.",
            annotations=[
                Annotation(annotator="A1", intent="bug_report", urgency="critical"),
                Annotation(annotator="A2", intent="subscription_issue", urgency="high"),
                Annotation(annotator="A3", intent="bug_report", urgency="critical"),
            ]
        )
        
        analysis = self.detector.detect_conflicts(sample)
        
        assert analysis.has_conflict
        assert analysis.intent_disagreement
        assert analysis.urgency_disagreement
        assert "intent_mismatch" in analysis.conflict_types
        assert "urgency_mismatch" in analysis.conflict_types

    def test_confidence_score_calculation(self):
        """Test confidence score calculation."""
        # High agreement
        sample_high_agreement = InputSample(
            id="test-005",
            text="Test",
            annotations=[
                Annotation(annotator="A1", intent="bug_report", urgency="high"),
                Annotation(annotator="A2", intent="bug_report", urgency="high"),
                Annotation(annotator="A3", intent="bug_report", urgency="high"),
            ]
        )
        
        analysis_high = self.detector.detect_conflicts(sample_high_agreement)
        assert analysis_high.confidence_score == 1.0
        
        # Low agreement
        sample_low_agreement = InputSample(
            id="test-006",
            text="Test",
            annotations=[
                Annotation(annotator="A1", intent="bug_report", urgency="high"),
                Annotation(annotator="A2", intent="account_issue", urgency="medium"),
                Annotation(annotator="A3", intent="billing_issue", urgency="low"),
            ]
        )
        
        analysis_low = self.detector.detect_conflicts(sample_low_agreement)
        assert analysis_low.confidence_score < 1.0


class TestLabelResolution:
    """Tests for label resolution logic."""

    def setup_method(self):
        """Set up test fixtures."""
        self.resolver = LabelResolver()

    def test_resolve_no_conflict(self):
        """Test resolution when there's no conflict."""
        sample = InputSample(
            id="test-007",
            text="The app crashes.",
            annotations=[
                Annotation(annotator="A1", intent="bug_report", urgency="critical"),
                Annotation(annotator="A2", intent="bug_report", urgency="critical"),
            ]
        )
        
        detector = ConflictDetector()
        analysis = detector.detect_conflicts(sample)
        suggested = self.resolver.suggest_label(analysis, sample)
        
        assert suggested == "bug_report|critical"

    def test_resolve_billing_and_bug_conflict(self):
        """Test resolution of billing+bug conflict."""
        sample = InputSample(
            id="test-008",
            text="I want a refund but the app crashed during payment.",
            annotations=[
                Annotation(annotator="A1", intent="billing_issue", urgency="high"),
                Annotation(annotator="A2", intent="bug_report", urgency="critical"),
                Annotation(annotator="A3", intent="billing_issue", urgency="high"),
            ]
        )
        
        detector = ConflictDetector()
        analysis = detector.detect_conflicts(sample)
        suggested = self.resolver.suggest_label(analysis, sample)
        
        # Should prioritize billing_issue since refund is mentioned
        assert "billing_issue" in suggested

    def test_resolve_subscription_and_bug_conflict(self):
        """Test resolution of subscription+bug conflict."""
        sample = InputSample(
            id="test-009",
            text="App crashes and subscription did not start.",
            annotations=[
                Annotation(annotator="A1", intent="bug_report", urgency="critical"),
                Annotation(annotator="A2", intent="subscription_issue", urgency="high"),
                Annotation(annotator="A3", intent="bug_report", urgency="critical"),
            ]
        )
        
        detector = ConflictDetector()
        analysis = detector.detect_conflicts(sample)
        suggested = self.resolver.suggest_label(analysis, sample)
        
        # Should prioritize bug_report for crash
        assert "bug_report" in suggested
        assert "critical" in suggested

    def test_urgency_escalation_for_critical_keywords(self):
        """Test urgency escalation based on critical keywords."""
        sample = InputSample(
            id="test-010",
            text="The app won't open and payment went through.",
            annotations=[
                Annotation(annotator="A1", intent="billing_issue", urgency="medium"),
                Annotation(annotator="A2", intent="bug_report", urgency="high"),
                Annotation(annotator="A3", intent="billing_issue", urgency="medium"),
            ]
        )
        
        detector = ConflictDetector()
        analysis = detector.detect_conflicts(sample)
        suggested = self.resolver.suggest_label(analysis, sample)
        
        # "won't open" should escalate to critical
        assert "critical" in suggested or "high" in suggested


class TestAnnotationAnalyzer:
    """Integration tests for the full analyzer."""

    def test_analyze_single_sample(self):
        """Test analyzing a single sample."""
        analyzer = AnnotationAnalyzer()
        sample = InputSample(
            id="test-011",
            text="Payment failed.",
            annotations=[
                Annotation(annotator="A1", intent="billing_issue", urgency="high"),
                Annotation(annotator="A2", intent="billing_issue", urgency="high"),
            ]
        )
        
        result = analyzer.analyze_sample(sample)
        
        assert result.id == "test-011"
        assert result.text == "Payment failed."
        assert len(result.labels) == 2
        assert not result.is_conflict
        assert result.suggested_label == "billing_issue|high"

    def test_analyze_with_conflict(self):
        """Test analyzing sample with conflict."""
        analyzer = AnnotationAnalyzer()
        sample = InputSample(
            id="test-012",
            text="I want a refund but the app crashed.",
            annotations=[
                Annotation(annotator="A1", intent="billing_issue", urgency="high"),
                Annotation(annotator="A2", intent="bug_report", urgency="critical"),
                Annotation(annotator="A3", intent="billing_issue", urgency="high"),
            ]
        )
        
        result = analyzer.analyze_sample(sample)
        
        assert result.is_conflict
        assert result.conflict_reason is not None
        assert len(result.suggested_label) > 0

    def test_conflict_summary(self):
        """Test conflict summary generation."""
        analyzer = AnnotationAnalyzer()
        
        # Add some samples
        samples = [
            InputSample(
                id="s1",
                text="App crashes.",
                annotations=[
                    Annotation(annotator="A1", intent="bug_report", urgency="critical"),
                    Annotation(annotator="A2", intent="bug_report", urgency="critical"),
                ]
            ),
            InputSample(
                id="s2",
                text="Payment failed.",
                annotations=[
                    Annotation(annotator="A1", intent="billing_issue", urgency="high"),
                    Annotation(annotator="A2", intent="bug_report", urgency="critical"),
                ]
            ),
        ]
        
        for sample in samples:
            analyzer.results.append(analyzer.analyze_sample(sample))
        
        summary = analyzer.get_conflict_summary()
        
        assert summary["total_samples"] == 2
        assert summary["conflict_samples"] == 1
        assert summary["conflict_percentage"] == 50.0

    def test_get_conflict_samples(self):
        """Test getting only conflict samples."""
        analyzer = AnnotationAnalyzer()
        
        samples = [
            InputSample(
                id="s1",
                text="App crashes.",
                annotations=[
                    Annotation(annotator="A1", intent="bug_report", urgency="critical"),
                    Annotation(annotator="A2", intent="bug_report", urgency="critical"),
                ]
            ),
            InputSample(
                id="s2",
                text="Payment failed or app crashed.",
                annotations=[
                    Annotation(annotator="A1", intent="billing_issue", urgency="high"),
                    Annotation(annotator="A2", intent="bug_report", urgency="critical"),
                ]
            ),
        ]
        
        for sample in samples:
            analyzer.results.append(analyzer.analyze_sample(sample))
        
        conflict_samples = analyzer.get_conflict_samples()
        
        assert len(conflict_samples) == 1
        assert conflict_samples[0].id == "s2"

    def test_analyze_file_integration(self):
        """Integration test with actual file processing."""
        # Create temporary test file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.jsonl', delete=False) as f:
            test_file = f.name
            # Write test data
            import json
            f.write(json.dumps({
                "id": "test-file-001",
                "text": "App crashes on startup.",
                "annotations": [
                    {"annotator": "A1", "intent": "bug_report", "urgency": "critical"},
                    {"annotator": "A2", "intent": "bug_report", "urgency": "critical"},
                ]
            }) + "\n")
            f.write(json.dumps({
                "id": "test-file-002",
                "text": "I want refund but app crashed.",
                "annotations": [
                    {"annotator": "A1", "intent": "billing_issue", "urgency": "high"},
                    {"annotator": "A2", "intent": "bug_report", "urgency": "critical"},
                ]
            }) + "\n")
        
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                output_file = Path(tmpdir) / "output.jsonl"
                
                analyzer = AnnotationAnalyzer()
                results = analyzer.analyze_file(test_file, str(output_file))
                
                assert len(results) == 2
                assert results[0].is_conflict == False
                assert results[1].is_conflict == True
                assert output_file.exists()
        finally:
            Path(test_file).unlink()


class TestConflictReasoningQuality:
    """Tests for quality of conflict reasoning."""

    def test_reasoning_includes_causes(self):
        """Test that reasoning explains causes of disagreement."""
        detector = ConflictDetector()
        sample = InputSample(
            id="test-013",
            text="I want a refund but the app crashed during payment.",
            annotations=[
                Annotation(annotator="A1", intent="billing_issue", urgency="high"),
                Annotation(annotator="A2", intent="bug_report", urgency="critical"),
            ]
        )
        
        analysis = detector.detect_conflicts(sample)
        
        assert "Intent disagreement" in analysis.reasoning
        assert "mixed" in analysis.reasoning.lower()

    def test_reasoning_for_urgency_mismatch(self):
        """Test reasoning for urgency mismatch."""
        detector = ConflictDetector()
        sample = InputSample(
            id="test-014",
            text="Payment failed.",
            annotations=[
                Annotation(annotator="A1", intent="billing_issue", urgency="critical"),
                Annotation(annotator="A2", intent="billing_issue", urgency="medium"),
            ]
        )
        
        analysis = detector.detect_conflicts(sample)
        
        assert "Urgency disagreement" in analysis.reasoning

    def test_reasoning_for_agreement(self):
        """Test reasoning when there's no conflict."""
        detector = ConflictDetector()
        sample = InputSample(
            id="test-015",
            text="Payment failed.",
            annotations=[
                Annotation(annotator="A1", intent="billing_issue", urgency="high"),
                Annotation(annotator="A2", intent="billing_issue", urgency="high"),
            ]
        )
        
        analysis = detector.detect_conflicts(sample)
        
        assert "agreed" in analysis.reasoning.lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--cov=src", "--cov-report=term-missing"])
