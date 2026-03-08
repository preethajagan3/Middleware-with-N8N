#!/usr/bin/env python3
"""
Quick test script for N8N Agent - Works with actual endpoints
"""
import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:5000"

def print_header(text):
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)

def test_server_health():
    """Test if server is running"""
    print_header("TEST 1: SERVER HEALTH")
    try:
        resp = requests.get(f"{BASE_URL}/", timeout=5)
        if resp.status_code == 200:
            print("[PASS] Server is running - Status 200")
            return True
        else:
            print(f"[FAIL] Server returned {resp.status_code}")
            return False
    except Exception as e:
        print(f"[FAIL] Cannot connect to server: {e}")
        return False

def test_create_workflow():
    """Test creating a workflow"""
    print_header("TEST 2: CREATE WORKFLOW")
    
    workflow = {
        "name": "Test Workflow 1",
        "nodes": [
            {"id": "1", "type": "start"},
            {"id": "2", "type": "log", "config": {"message": "Hello from N8N!"}}
        ],
        "edges": [
            {"from": "1", "to": "2"}
        ]
    }
    
    try:
        resp = requests.post(f"{BASE_URL}/api/workflow", json=workflow, timeout=5)
        if resp.status_code == 200:
            print("[PASS] Workflow created successfully")
            print(f"Response: {resp.json()}")
            return True
        else:
            print(f"[FAIL] Status {resp.status_code}")
            print(f"Response: {resp.text}")
            return False
    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return False

def test_list_workflows():
    """Test listing workflows"""
    print_header("TEST 3: LIST WORKFLOWS")
    
    try:
        resp = requests.get(f"{BASE_URL}/api/workflow", timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            print("[PASS] Workflows retrieved")
            print(f"Response: {json.dumps(data, indent=2)[:500]}...")
            return True
        else:
            print(f"[FAIL] Status {resp.status_code}")
            return False
    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return False

def test_run_workflow():
    """Test running a workflow"""
    print_header("TEST 4: RUN WORKFLOW")
    
    payload = {
        "input_data": {
            "value": 42,
            "name": "Test Run"
        }
    }
    
    try:
        resp = requests.post(f"{BASE_URL}/api/workflow/run", json=payload, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            run_id = data.get("run_id", "unknown")
            print("[PASS] Workflow executed")
            print(f"Run ID: {run_id}")
            return run_id
        else:
            print(f"[FAIL] Status {resp.status_code}")
            print(f"Response: {resp.text}")
            return None
    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return None

def test_get_run_status(run_id):
    """Test getting run status"""
    if not run_id:
        print("[SKIP] No run_id from previous test")
        return False
    
    print_header("TEST 5: GET RUN STATUS")
    
    try:
        resp = requests.get(f"{BASE_URL}/api/runs/{run_id}", timeout=5)
        if resp.status_code == 200:
            print("[PASS] Run status retrieved")
            print(f"Response: {resp.json()}")
            return True
        else:
            print(f"[FAIL] Status {resp.status_code}")
            return False
    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return False

def test_voice_command():
    """Test voice command endpoint"""
    print_header("TEST 6: VOICE COMMAND")
    
    payload = {
        "command": "create workflow with log message hello world"
    }
    
    try:
        resp = requests.post(f"{BASE_URL}/api/voice-command", json=payload, timeout=5)
        if resp.status_code == 200:
            print("[PASS] Voice command accepted")
            print(f"Response: {resp.json()}")
            return True
        else:
            print(f"[FAIL] Status {resp.status_code}")
            print(f"Response: {resp.text}")
            return False
    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return False

def test_if_else_workflow():
    """Test IF/ELSE conditional workflow"""
    print_header("TEST 7: IF/ELSE CONDITIONAL")
    
    workflow = {
        "name": "IF/ELSE Test",
        "nodes": [
            {"id": "1", "type": "start"},
            {
                "id": "2",
                "type": "if",
                "config": {
                    "condition": "input.value > 10",
                    "then_node": "3",
                    "else_node": "4"
                }
            },
            {"id": "3", "type": "log", "config": {"message": "Value is high"}},
            {"id": "4", "type": "log", "config": {"message": "Value is low"}}
        ],
        "edges": [
            {"from": "1", "to": "2"},
            {"from": "2", "to": "3"},
            {"from": "2", "to": "4"}
        ]
    }
    
    try:
        resp = requests.post(f"{BASE_URL}/api/workflow", json=workflow, timeout=5)
        if resp.status_code == 200:
            print("[PASS] IF/ELSE workflow created")
            return True
        else:
            print(f"[FAIL] Status {resp.status_code}")
            return False
    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return False

def test_foreach_workflow():
    """Test FOR-EACH loop workflow"""
    print_header("TEST 8: FOR-EACH LOOP")
    
    workflow = {
        "name": "FOR-EACH Test",
        "nodes": [
            {"id": "1", "type": "start"},
            {
                "id": "2",
                "type": "foreach",
                "config": {
                    "items_path": "input.items",
                    "loop_body": "3"
                }
            },
            {"id": "3", "type": "log", "config": {"message": "Processing item"}}
        ],
        "edges": [
            {"from": "1", "to": "2"}
        ]
    }
    
    try:
        resp = requests.post(f"{BASE_URL}/api/workflow", json=workflow, timeout=5)
        if resp.status_code == 200:
            print("[PASS] FOR-EACH workflow created")
            return True
        else:
            print(f"[FAIL] Status {resp.status_code}")
            return False
    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return False

def test_ai_generate():
    """Test AI workflow generation"""
    print_header("TEST 9: AI GENERATE WORKFLOW")
    
    payload = {
        "prompt": "create a workflow that logs a message when triggered"
    }
    
    try:
        resp = requests.post(f"{BASE_URL}/api/ai/generate-workflow", json=payload, timeout=10)
        if resp.status_code == 200:
            print("[PASS] AI generated workflow")
            print(f"Response: {resp.json()}")
            return True
        else:
            print(f"[FAIL] Status {resp.status_code}")
            print(f"Response: {resp.text}")
            return False
    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return False

def main():
    print("\n" + "="*60)
    print("  N8N INDUSTRIAL AGENT - QUICK TEST SUITE")
    print("="*60)
    print(f"Testing: {BASE_URL}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    results = {}
    
    # Run tests
    results["Server Health"] = test_server_health()
    
    if results["Server Health"]:
        results["Create Workflow"] = test_create_workflow()
        results["List Workflows"] = test_list_workflows()
        run_id = test_run_workflow()
        results["Get Run Status"] = test_get_run_status(run_id)
        results["Voice Command"] = test_voice_command()
        results["IF/ELSE"] = test_if_else_workflow()
        results["FOR-EACH"] = test_foreach_workflow()
        results["AI Generate"] = test_ai_generate()
    
    # Summary
    print_header("TEST SUMMARY")
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "[PASS]" if result else "[FAIL]"
        symbol = "PASS" if result else "FAIL"
        print(f"  {symbol:4} | {test_name}: {status}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n[SUCCESS] ALL TESTS PASSED - Your N8N Agent is working perfectly!")
    elif passed > total // 2:
        print(f"\n[STATUS] {passed}/{total} tests passed - Some features need attention")
    else:
        print(f"\n[WARNING] {passed}/{total} tests passed - Check server and dependencies")

if __name__ == "__main__":
    main()
