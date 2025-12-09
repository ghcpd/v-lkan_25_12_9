import os
from src.processor import load_jsonl, extract_conflicts
from src.reasoner import Reasoner


def test_load_and_conflict_count():
    here = os.path.dirname(__file__)
    data = os.path.join(here, '..', 'tickets_label.jsonl')
    samples = load_jsonl(data)
    # verify file loaded and sample count
    assert len(samples) >= 50

    conflicts = extract_conflicts(samples, Reasoner())
    # from inspection of dataset there are several disagreements; ensure we detect at least 10
    assert len(conflicts) >= 10

    # ensure each conflict entry has expected fields
    for c in conflicts[:5]:
        assert 'id' in c
        assert 'text' in c
        assert c['is_conflict'] is True
        assert 'conflict_reason' in c
        assert 'suggested_label' in c


def test_conflict_detection_specific():
    # Construct synthetic sample with conflict
    sample = {
        'id': 'X1',
        'text': 'The app crashes during payment and I need a refund',
        'annotations': [
            {'annotator': 'a1', 'intent': 'bug_report', 'urgency': 'critical'},
            {'annotator': 'a2', 'intent': 'billing_issue', 'urgency': 'high'},
            {'annotator': 'a3', 'intent': 'billing_issue', 'urgency': 'high'},
        ]
    }
    conflicts = extract_conflicts([sample], Reasoner())
    assert len(conflicts) == 1
    c = conflicts[0]
    assert c['id'] == 'X1'
    assert c['is_conflict'] is True
    assert 'billing_issue' in c['suggested_label'] or 'bug_report' in c['suggested_label']
