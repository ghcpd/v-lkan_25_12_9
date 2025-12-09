import os
import sys
import json
# Ensure project root is on sys.path so tests can import the package
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from conflict_detector.detector import load_jsonl, detect_conflicts

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "tickets_label.jsonl")


def test_detect_conflicts_set():
    samples = load_jsonl(DATA_PATH)
    results = detect_conflicts(samples)
    # collect ids that are flagged as conflicts
    conflict_ids = {r["id"] for r in results if r["is_conflict"]}

    expected = {
        "TICK-0026",
        "TICK-0027",
        "TICK-0028",
        "TICK-0046",
        "TICK-0047",
        "TICK-0048",
        "TICK-0049",
    }
    assert expected.issubset(conflict_ids)


def find_result(results, tid):
    for r in results:
        if r["id"] == tid:
            return r
    return None


def test_suggested_labels_reasoning():
    samples = load_jsonl(DATA_PATH)
    results = detect_conflicts(samples)

    r = find_result(results, "TICK-0027")
    assert r is not None
    # text contains 'crash' -> should suggest bug_report
    assert r["suggested_label"] == "bug_report"

    r = find_result(results, "TICK-0026")
    assert r is not None
    # majority billing_issue and mentions refund/payment -> billing_issue preferred
    assert r["suggested_label"] == "billing_issue"

    r = find_result(results, "TICK-0046")
    assert r is not None
    assert r["suggested_label"] == "billing_issue"

    # Non-conflict sample should be false
    r = find_result(results, "TICK-0001")
    assert r is not None
    assert r["is_conflict"] is False
