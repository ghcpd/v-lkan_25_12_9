import pytest
from src.conflict_detector import ConflictDetector


def test_no_conflict_simple():
    det = ConflictDetector()
    sample = {
        'id': '1',
        'text': 'I would like to cancel my subscription.',
        'annotations': [
            {'annotator': 'A1', 'intent': 'cancel', 'urgency': 'high'},
            {'annotator': 'A2', 'intent': 'cancel', 'urgency': 'high'},
            {'annotator': 'A3', 'intent': 'cancel', 'urgency': 'high'}
        ]
    }

    out = det.analyze_sample(sample)
    assert out['is_conflict'] is False
    assert out['suggested_label'].startswith('intent=cancel')


def test_conflict_detected_and_reason():
    det = ConflictDetector()
    sample = {
        'id': '2',
        'text': 'I was charged twice. Please help.',
        'annotations': [
            {'annotator': 'A1', 'intent': 'refund', 'urgency': 'high'},
            {'annotator': 'A2', 'intent': 'bug_report', 'urgency': 'medium'},
            {'annotator': 'A3', 'intent': 'refund', 'urgency': 'high'}
        ]
    }

    out = det.analyze_sample(sample)
    assert out['is_conflict'] is True
    assert out['conflict_reason'] is not None
    # suggested label should prefer refund because votes 2/3 and keyword 'refund' present in intent map
    assert 'intent=refund' in out['suggested_label']


def test_suggest_label_keyword_boost_overrides_votes():
    # create a case where majority votes for X but keywords point strongly to Y
    det = ConflictDetector(keyword_boost=3.0)
    sample = {
        'id': '3',
        'text': 'This app crashes and shows an error when opening, please fix this bug asap.',
        'annotations': [
            {'annotator': 'A1', 'intent': 'question', 'urgency': 'low'},
            {'annotator': 'A2', 'intent': 'question', 'urgency': 'low'},
            {'annotator': 'A3', 'intent': 'bug_report', 'urgency': 'high'}
        ]
    }

    out = det.analyze_sample(sample)
    assert out['is_conflict'] is True
    # because keywords 'crash' 'error' 'bug' and 'asap' are present, the algorithm should suggest bug_report|high
    assert 'bug_report' in out['suggested_label'] and 'urgency=high' in out['suggested_label']
