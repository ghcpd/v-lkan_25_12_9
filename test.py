import json
import subprocess
import sys
import os

def run_main(input_file):
    result = subprocess.run([sys.executable, 'main.py', input_file], capture_output=True, text=True, cwd=os.getcwd())
    if result.returncode != 0:
        raise Exception(f"Error running main.py: {result.stderr}")
    lines = result.stdout.strip().split('\n')
    return [json.loads(line) for line in lines if line.strip()]

def test_conflict_detection():
    # Create a test input with known conflicts
    test_data = [
        {"id": "TEST-001", "text": "No conflict", "annotations": [
            {"annotator": "A1", "intent": "billing_issue", "urgency": "high"},
            {"annotator": "A2", "intent": "billing_issue", "urgency": "high"}
        ]},
        {"id": "TEST-002", "text": "Intent conflict", "annotations": [
            {"annotator": "A1", "intent": "billing_issue", "urgency": "high"},
            {"annotator": "A2", "intent": "bug_report", "urgency": "high"}
        ]},
        {"id": "TEST-003", "text": "Urgency conflict", "annotations": [
            {"annotator": "A1", "intent": "billing_issue", "urgency": "high"},
            {"annotator": "A2", "intent": "billing_issue", "urgency": "low"}
        ]}
    ]
    
    with open('test_input.jsonl', 'w') as f:
        for item in test_data:
            f.write(json.dumps(item) + '\n')
    
    results = run_main('test_input.jsonl')
    
    assert len(results) == 3
    assert results[0]['is_conflict'] == False
    assert results[1]['is_conflict'] == True
    assert results[2]['is_conflict'] == True

def test_label_extraction():
    test_data = [
        {"id": "TEST-004", "text": "Test", "annotations": [
            {"annotator": "A1", "intent": "billing_issue", "urgency": "high"},
            {"annotator": "A2", "intent": "bug_report", "urgency": "critical"}
        ]}
    ]
    
    with open('test_input2.jsonl', 'w') as f:
        for item in test_data:
            f.write(json.dumps(item) + '\n')
    
    results = run_main('test_input2.jsonl')
    
    result = results[0]
    assert len(result['labels']) == 2
    assert result['labels'][0]['label'] == 'billing_issue:high'
    assert result['labels'][1]['label'] == 'bug_report:critical'

def test_suggestion():
    test_data = [
        {"id": "TEST-005", "text": "App crashes", "annotations": [
            {"annotator": "A1", "intent": "billing_issue", "urgency": "high"},
            {"annotator": "A2", "intent": "bug_report", "urgency": "critical"}
        ]}
    ]
    
    with open('test_input3.jsonl', 'w') as f:
        for item in test_data:
            f.write(json.dumps(item) + '\n')
    
    results = run_main('test_input3.jsonl')
    
    result = results[0]
    assert result['is_conflict'] == True
    assert 'bug_report' in result['suggested_label']  # Should prefer bug_report due to 'crashes'