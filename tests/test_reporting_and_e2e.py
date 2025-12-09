import json
from src.conflict_detector import parse_jsonl, ConflictDetector
from src.reporting import generate_summary


from pathlib import Path


def test_e2e_on_fixtures(tmp_path):
    fixtures_file = Path(__file__).resolve().parent / 'fixtures.jsonl'
    fixtures = parse_jsonl(str(fixtures_file))
    det = ConflictDetector()
    results = det.process(fixtures)
    # write to a tmp report
    out = tmp_path / 'report.json'
    import src.reporting as reporting
    reporting.save_report_json(str(out), results)

    data = json.loads(out.read_text(encoding='utf-8'))
    assert 'summary' in data
    assert data['summary']['total_samples'] == 2
    assert data['summary']['conflict_samples'] == 1


def test_generate_summary_counts():
    results = [
        {'id': 'a', 'is_conflict': True, 'conflict_reason': 'A'},
        {'id': 'b', 'is_conflict': False},
        {'id': 'c', 'is_conflict': True, 'conflict_reason': 'B'},
    ]
    s = generate_summary(results)
    assert s['total_samples'] == 3
    assert s['conflict_samples'] == 2
