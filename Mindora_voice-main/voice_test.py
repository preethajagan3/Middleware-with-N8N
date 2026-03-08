#!/usr/bin/env python3
"""
voice_test.py - Interactive Voice Command Tester
Test N8N Agent voice commands interactively
"""

import requests
import json
import sys
from colorama import Fore, Style, init

init(autoreset=True)

BASE_URL = "http://localhost:5000"
TOKEN = None
HEADERS = {}

SAMPLE_COMMANDS = [
    "create a workflow to send email",
    "run it",
    "add a delay of 5 seconds",
    "what's the status?",
    "help me",
    "clear the workflow",
    "create workflow that makes an HTTP request",
    "add a log node",
    "generate workflow to fetch weather data",
    "create workflow that sends email then waits 2 seconds",
]

SAMPLE_PROMPTS = [
    "Create a workflow that sends an email to test@example.com",
    "Generate workflow to fetch JSON from API and log the response",
    "Create workflow with HTTP GET request, delay, and email send",
    "Build workflow that processes data in batches",
    "Create workflow with conditional branching",
]

def print_header(text):
    """Print colored header"""
    print(f"\n{Fore.MAGENTA}{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}{Style.RESET_ALL}\n")

def print_success(message):
    """Print success message"""
    print(f"{Fore.GREEN}✅ {message}{Style.RESET_ALL}")

def print_error(message):
    """Print error message"""
    print(f"{Fore.RED}❌ {message}{Style.RESET_ALL}")

def print_info(message):
    """Print info message"""
    print(f"{Fore.CYAN}ℹ️  {message}{Style.RESET_ALL}")

def print_warning(message):
    """Print warning message"""
    print(f"{Fore.YELLOW}⚠️  {message}{Style.RESET_ALL}")

def login():
    """Login and get authentication token"""
    global TOKEN, HEADERS
    
    print_header("Step 1: Authentication")
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/auth/login",
            json={"username": "admin", "password": "admin"},
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            TOKEN = data.get('access_token')
            
            if TOKEN:
                HEADERS = {
                    'Authorization': f'Bearer {TOKEN}',
                    'Content-Type': 'application/json'
                }
                print_success("Authenticated successfully")
                print_info(f"Token: {TOKEN[:30]}...")
                return True
            else:
                print_error("No token in response")
                return False
        else:
            print_error(f"Login failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print_error("Cannot connect to server - is it running?")
        return False
    except Exception as e:
        print_error(f"Login error: {str(e)}")
        return False

def test_voice_command(command):
    """Test a single voice command"""
    print(f"\n{Fore.CYAN}🎙️  Testing: {command}{Style.RESET_ALL}")
    print("-" * 50)
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/voice-command",
            json={"command": command},
            headers=HEADERS,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            
            print_success(f"Status: {data.get('status')}")
            print_info(f"Action: {data.get('action', 'N/A')}")
            print_info(f"Message: {data.get('message', 'N/A')}")
            
            if 'intent' in data:
                print(f"\n{Fore.CYAN}Intent Details:{Style.RESET_ALL}")
                print(json.dumps(data['intent'], indent=2))
            
            return True
        else:
            print_error(f"Failed: {response.status_code}")
            try:
                print(json.dumps(response.json(), indent=2))
            except:
                print(response.text)
            return False
    except requests.exceptions.Timeout:
        print_error("Request timeout")
        return False
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def test_workflow_generation(prompt):
    """Test workflow generation from text prompt"""
    print(f"\n{Fore.CYAN}🤖 Generating workflow for: {prompt}{Style.RESET_ALL}")
    print("-" * 50)
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/ai/generate-workflow",
            json={"prompt": prompt},
            headers=HEADERS,
            timeout=15
        )
        
        if response.status_code == 200:
            data = response.json()
            
            nodes = data.get('nodes', [])
            edges = data.get('edges', [])
            
            print_success(f"Generated {len(nodes)} nodes and {len(edges)} edges")
            
            print(f"\n{Fore.CYAN}Nodes:{Style.RESET_ALL}")
            for i, node in enumerate(nodes, 1):
                print(f"  {i}. {node.get('label', 'Unknown')} ({node.get('type')})")
            
            print(f"\n{Fore.CYAN}Connections:{Style.RESET_ALL}")
            for edge in edges:
                from_node = edge.get('from')
                to_node = edge.get('to')
                print(f"  {from_node} → {to_node}")
            
            return True
        else:
            print_error(f"Failed: {response.status_code}")
            try:
                error_data = response.json()
                print(f"Error: {error_data.get('error', 'Unknown error')}")
            except:
                print(response.text)
            return False
    except requests.exceptions.Timeout:
        print_error("Request timeout - generation may be taking longer")
        return False
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def show_menu():
    """Show main menu"""
    print(f"\n{Fore.CYAN}{'='*60}")
    print("  N8N AGENT - VOICE COMMAND TESTER")
    print(f"{'='*60}{Style.RESET_ALL}")
    print("\n1. Test voice commands (preset examples)")
    print("2. Test workflow generation (AI)")
    print("3. Enter custom voice command")
    print("4. Enter custom workflow prompt")
    print("5. List available commands")
    print("6. Health check")
    print("7. Exit")
    
    choice = input(f"\n{Fore.YELLOW}Enter choice (1-7): {Style.RESET_ALL}")
    return choice

def test_preset_commands():
    """Test preset voice commands"""
    print_header("Voice Command Examples")
    
    passed = 0
    failed = 0
    
    for i, command in enumerate(SAMPLE_COMMANDS, 1):
        print(f"\n[{i}/{len(SAMPLE_COMMANDS)}]")
        if test_voice_command(command):
            passed += 1
        else:
            failed += 1
    
    print_header("Results")
    print_success(f"Passed: {passed}")
    print_error(f"Failed: {failed}")

def test_preset_prompts():
    """Test preset workflow generation prompts"""
    print_header("Workflow Generation Examples")
    
    passed = 0
    failed = 0
    
    for i, prompt in enumerate(SAMPLE_PROMPTS, 1):
        print(f"\n[{i}/{len(SAMPLE_PROMPTS)}]")
        if test_workflow_generation(prompt):
            passed += 1
        else:
            failed += 1
    
    print_header("Results")
    print_success(f"Passed: {passed}")
    print_error(f"Failed: {failed}")

def list_commands():
    """List all available commands"""
    print_header("Available Voice Commands")
    
    print(f"{Fore.CYAN}Create Workflows:{Style.RESET_ALL}")
    create_commands = [
        "create a workflow to send email",
        "create workflow that makes HTTP request",
        "generate workflow for data processing",
        "create workflow with conditional logic",
    ]
    for cmd in create_commands:
        print(f"  • {cmd}")
    
    print(f"\n{Fore.CYAN}Execute/Control:{Style.RESET_ALL}")
    control_commands = [
        "run it",
        "execute workflow",
        "run the workflow",
        "trigger execution",
    ]
    for cmd in control_commands:
        print(f"  • {cmd}")
    
    print(f"\n{Fore.CYAN}Manage:{Style.RESET_ALL}")
    manage_commands = [
        "clear the workflow",
        "delete everything",
        "reset workflow",
        "save the workflow",
    ]
    for cmd in manage_commands:
        print(f"  • {cmd}")
    
    print(f"\n{Fore.CYAN}Add Nodes:{Style.RESET_ALL}")
    node_commands = [
        "add a delay of 5 seconds",
        "add HTTP node",
        "add email node",
        "insert a log node",
    ]
    for cmd in node_commands:
        print(f"  • {cmd}")
    
    print(f"\n{Fore.CYAN}Status/Help:{Style.RESET_ALL}")
    help_commands = [
        "what's the status?",
        "help me",
        "tell me about my workflow",
        "what nodes do I have?",
    ]
    for cmd in help_commands:
        print(f"  • {cmd}")

def test_health_check():
    """Test server health"""
    print_header("Server Health Check")
    
    try:
        response = requests.get(f"{BASE_URL}/health/status", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print_success("Server is healthy")
            
            for component, status in data.items():
                if isinstance(status, dict):
                    health = status.get('status', 'unknown')
                    symbol = "✅" if health == "healthy" else "❌"
                    print(f"  {symbol} {component}: {health}")
                else:
                    symbol = "✅" if status == "healthy" else "❌"
                    print(f"  {symbol} {component}: {status}")
        else:
            print_warning(f"Health check returned: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print_error("Server not responding")
    except Exception as e:
        print_error(f"Error: {str(e)}")

def main():
    """Main application loop"""
    print(f"{Fore.MAGENTA}N8N Agent - Voice Command Tester{Style.RESET_ALL}")
    
    # Login first
    if not login():
        print_error("Cannot proceed without authentication")
        sys.exit(1)
    
    # Main loop
    while True:
        choice = show_menu()
        
        if choice == '1':
            test_preset_commands()
        elif choice == '2':
            test_preset_prompts()
        elif choice == '3':
            command = input(f"\n{Fore.YELLOW}Enter voice command: {Style.RESET_ALL}")
            if command:
                test_voice_command(command)
        elif choice == '4':
            prompt = input(f"\n{Fore.YELLOW}Enter workflow prompt: {Style.RESET_ALL}")
            if prompt:
                test_workflow_generation(prompt)
        elif choice == '5':
            list_commands()
        elif choice == '6':
            test_health_check()
        elif choice == '7':
            print_success("Goodbye!")
            break
        else:
            print_warning("Invalid choice")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}Interrupted{Style.RESET_ALL}")
        sys.exit(0)
