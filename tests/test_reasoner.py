from src.reasoner import Reasoner


def test_keyword_priority():
    r = Reasoner()
    sample = {
        'id': 'S1',
        'text': 'I was charged twice and want a refund',
    }
    labels = [
        {'annotator': 'ann1', 'label': 'billing_issue'},
        {'annotator': 'ann2', 'label': 'billing_issue'},
        {'annotator': 'ann3', 'label': 'billing_issue'},
    ]
    reason, suggestion = r.analyze(sample, labels)
    assert 'refund' in suggestion or 'billing_issue' in suggestion


def test_mixed_aspect_detection():
    r = Reasoner()
    sample = {
        'id': 'S2',
        'text': 'My account was locked and the app crashed during payment',
    }
    labels = [
        {'annotator': 'a1', 'label': 'account_issue'},
        {'annotator': 'a2', 'label': 'bug_report'},
        {'annotator': 'a3', 'label': 'billing_issue'},
    ]
    reason, suggestion = r.analyze(sample, labels)
    assert 'multiple_aspects' in reason or 'ambiguous' in reason
    assert ('bug_report' in suggestion) or ('billing_issue' in suggestion) or ('account_issue' in suggestion)
