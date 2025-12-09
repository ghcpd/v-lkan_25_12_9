"""Utilities to generate simple test report templates from detector outputs.

The module focuses on lightweight, reproducible JSON reports that can be extended.
"""
import json
from typing import List, Dict


def generate_summary(results: List[Dict]) -> Dict:
    total = len(results)
    conflicts = [r for r in results if r.get('is_conflict')]
    num_conflicts = len(conflicts)
    by_reason = {}
    for c in conflicts:
        r = c.get('conflict_reason') or 'unspecified'
        by_reason[r] = by_reason.get(r, 0) + 1

    return {
        'total_samples': total,
        'conflict_samples': num_conflicts,
        'conflict_rate': round(num_conflicts / total if total else 0.0, 4),
        'reasons_breakdown': by_reason
    }


def save_report_json(path: str, results: List[Dict]):
    summary = generate_summary(results)
    out = {'summary': summary, 'samples': results}
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)
