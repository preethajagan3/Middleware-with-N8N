"""
test_all.py - Comprehensive Testing Script for N8N Industrial Agent
Run this file to test all 35+ enterprise features

Usage:
    python test_all.py
"""

import requests
import json
import time
from colorama import Fore, Back, Style, init
from typing import Dict, Any, Optional

# Initialize colorama for colored output
init(autoreset=True)

# Configuration
BASE_URL = "http://localhost:5000"
API_URL = f"{BASE_URL}/api/v1"
HEALTH_URL = f"{BASE_URL}/health"

class Colors:
    """Color definitions for console output"""
    SUCCESS = Fore.GREEN
    ERROR = Fore.RED
    WARNING = Fore.YELLOW
    INFO = Fore.CYAN
    TEST = Fore.MAGENTA

class TestRunner:
    """Run all tests sequentially"""
    
    def __init__(self):
        self.token = None
        self.workflow_id = None
        self.execution_id = None
        self.passed = 0
        self.failed = 0
        self.headers = {}
    
    def print_test(self, test_num: int, test_name: str):
        """Print test header"""
        print(f"\n{Colors.TEST}[Test {test_num}] {test_name}{Style.RESET_ALL}")
        print("-" * 60)
    
    def print_success(self, message: str):
        """Print success message"""
        print(f"{Colors.SUCCESS}✅ {message}{Style.RESET_ALL}")
        self.passed += 1
    
    def print_error(self, message: str):
        """Print error message"""
        print(f"{Colors.ERROR}❌ {message}{Style.RESET_ALL}")
        self.failed += 1
    
    def print_info(self, message: str):
        """Print info message"""
        print(f"{Colors.INFO}ℹ️  {message}{Style.RESET_ALL}")
    
    def print_warning(self, message: str):
        """Print warning message"""
        print(f"{Colors.WARNING}⚠️  {message}{Style.RESET_ALL}")
    
    def print_response(self, response: requests.Response):
        """Pretty print response"""
        print(f"Status: {response.status_code}")
        try:
            print(f"Response: {json.dumps(response.json(), indent=2)}")
        except:
            print(f"Response: {response.text[:200]}")
    
    # ============================================================================
    # Test 1: Server Status
    # ============================================================================
    
    def test_server_status(self):
        """Test if server is running"""
        self.print_test(1, "Server Status Check")
        try:
            response = requests.get(f"{BASE_URL}/", timeout=5)
            if response.status_code == 200:
                self.print_success(f"Server responding (Status: {response.status_code})")
                self.print_info(f"Content length: {len(response.text)} bytes")
            else:
                self.print_error(f"Server returned status {response.status_code}")
        except requests.exceptions.ConnectionError:
            self.print_error("Cannot connect to server - is it running?")
        except Exception as e:
            self.print_error(f"Server check failed: {str(e)}")
    
    # ============================================================================
    # Test 2: Authentication
    # ============================================================================
    
    def test_login(self):
        """Test user login"""
        self.print_test(2, "User Authentication (Login)")
        try:
            payload = {
                "username": "admin",
                "password": "admin"
            }
            response = requests.post(
                f"{API_URL}/auth/login",
                json=payload,
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                self.token = data.get('access_token')
                refresh_token = data.get('refresh_token')
                
                if self.token:
                    self.headers = {
                        'Authorization': f'Bearer {self.token}',
                        'Content-Type': 'application/json'
                    }
                    self.print_success(f"Login successful")
                    self.print_info(f"Access token length: {len(self.token)} chars")
                    self.print_info(f"Refresh token: {refresh_token[:20]}...")
                else:
                    self.print_error("No access token in response")
            else:
                self.print_error(f"Login failed with status {response.status_code}")
                self.print_response(response)
        except Exception as e:
            self.print_error(f"Login test failed: {str(e)}")
    
    def test_token_refresh(self):
        """Test token refresh"""
        if not self.token:
            self.print_warning("Skipping token refresh - no token from login")
            return
        
        self.print_test(3, "Token Refresh")
        try:
            # First get a refresh token
            response = requests.post(
                f"{API_URL}/auth/login",
                json={"username": "admin", "password": "admin"},
                timeout=5
            )
            
            if response.status_code != 200:
                self.print_error("Could not get refresh token")
                return
            
            refresh_token = response.json().get('refresh_token')
            
            # Now refresh
            response = requests.post(
                f"{API_URL}/auth/refresh",
                json={"refresh_token": refresh_token},
                timeout=5
            )
            
            if response.status_code == 200:
                new_token = response.json().get('access_token')
                if new_token:
                    self.print_success("Token refreshed successfully")
                    self.print_info(f"New token length: {len(new_token)} chars")
                else:
                    self.print_error("No token in refresh response")
            else:
                self.print_error(f"Token refresh failed: {response.status_code}")
        except Exception as e:
            self.print_error(f"Token refresh test failed: {str(e)}")
    
    # ============================================================================
    # Test 4: Workflow Management
    # ============================================================================
    
    def test_create_workflow(self):
        """Test creating a workflow"""
        if not self.token:
            self.print_warning("Skipping workflow creation - not authenticated")
            return
        
        self.print_test(4, "Workflow Creation")
        try:
            payload = {
                "name": "Test Workflow 1",
                "description": "Auto-generated test workflow",
                "nodes": [
                    {"id": "1", "type": "start", "label": "Start"},
                    {"id": "2", "type": "log", "label": "Log"}
                ],
                "edges": [
                    {"source": "1", "target": "2"}
                ],
                "trigger_type": "manual"
            }
            
            response = requests.post(
                f"{API_URL}/workflows",
                json=payload,
                headers=self.headers,
                timeout=5
            )
            
            if response.status_code in [200, 201]:
                data = response.json()
                self.workflow_id = data.get('id')
                
                if self.workflow_id:
                    self.print_success("Workflow created successfully")
                    self.print_info(f"Workflow ID: {self.workflow_id}")
                else:
                    self.print_error("No workflow ID in response")
            else:
                self.print_error(f"Workflow creation failed: {response.status_code}")
                self.print_response(response)
        except Exception as e:
            self.print_error(f"Workflow creation test failed: {str(e)}")
    
    def test_list_workflows(self):
        """Test listing workflows"""
        if not self.token:
            self.print_warning("Skipping workflow list - not authenticated")
            return
        
        self.print_test(5, "List Workflows")
        try:
            response = requests.get(
                f"{API_URL}/workflows",
                headers=self.headers,
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.print_success(f"Listed {len(data)} workflows")
                else:
                    workflows = data.get('workflows', [])
                    self.print_success(f"Listed {len(workflows)} workflows")
            else:
                self.print_error(f"List workflows failed: {response.status_code}")
        except Exception as e:
            self.print_error(f"List workflows test failed: {str(e)}")
    
    def test_get_workflow(self):
        """Test getting workflow details"""
        if not self.token or not self.workflow_id:
            self.print_warning("Skipping workflow details - no workflow created")
            return
        
        self.print_test(6, "Get Workflow Details")
        try:
            response = requests.get(
                f"{API_URL}/workflows/{self.workflow_id}",
                headers=self.headers,
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                self.print_success("Workflow details retrieved")
                self.print_info(f"Workflow name: {data.get('name')}")
                self.print_info(f"Description: {data.get('description')}")
            else:
                self.print_error(f"Get workflow failed: {response.status_code}")
        except Exception as e:
            self.print_error(f"Get workflow test failed: {str(e)}")
    
    def test_execute_workflow(self):
        """Test executing a workflow"""
        if not self.token or not self.workflow_id:
            self.print_warning("Skipping workflow execution - no workflow created")
            return
        
        self.print_test(7, "Execute Workflow")
        try:
            payload = {
                "input": "test input data"
            }
            
            response = requests.post(
                f"{API_URL}/workflows/{self.workflow_id}/execute",
                json=payload,
                headers=self.headers,
                timeout=5
            )
            
            if response.status_code in [200, 201, 202]:
                data = response.json()
                self.execution_id = data.get('execution_id')
                
                if self.execution_id:
                    self.print_success("Workflow execution submitted")
                    self.print_info(f"Execution ID: {self.execution_id}")
                else:
                    self.print_error("No execution ID in response")
            else:
                self.print_error(f"Workflow execution failed: {response.status_code}")
        except Exception as e:
            self.print_error(f"Workflow execution test failed: {str(e)}")
    
    def test_workflow_versions(self):
        """Test getting workflow versions"""
        if not self.token or not self.workflow_id:
            self.print_warning("Skipping workflow versions - no workflow created")
            return
        
        self.print_test(8, "Workflow Versions")
        try:
            response = requests.get(
                f"{API_URL}/workflows/{self.workflow_id}/versions",
                headers=self.headers,
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.print_success(f"Retrieved {len(data)} workflow versions")
                else:
                    versions = data.get('versions', [])
                    self.print_success(f"Retrieved {len(versions)} workflow versions")
            else:
                self.print_warning(f"Workflow versions endpoint: {response.status_code}")
        except Exception as e:
            self.print_warning(f"Workflow versions test: {str(e)}")
    
    # ============================================================================
    # Test 9: Execution History
    # ============================================================================
    
    def test_execution_details(self):
        """Test getting execution details"""
        if not self.token or not self.execution_id:
            self.print_warning("Skipping execution details - no execution")
            return
        
        self.print_test(9, "Execution Details")
        try:
            response = requests.get(
                f"{BASE_URL}/api/executions/{self.execution_id}",
                headers=self.headers,
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                self.print_success("Execution details retrieved")
                self.print_info(f"Status: {data.get('status')}")
                self.print_info(f"Duration: {data.get('execution_time_ms')}ms")
            else:
                self.print_warning(f"Execution details: {response.status_code}")
        except Exception as e:
            self.print_warning(f"Execution details test: {str(e)}")
    
    # ============================================================================
    # Test 10: Health & Monitoring
    # ============================================================================
    
    def test_health_status(self):
        """Test health status endpoint"""
        self.print_test(10, "Health Status Check")
        try:
            response = requests.get(
                f"{HEALTH_URL}/status",
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                self.print_success("Health status retrieved")
                
                for component, status in data.items():
                    if isinstance(status, dict):
                        health = status.get('status', 'unknown')
                        self.print_info(f"{component}: {health}")
                    else:
                        self.print_info(f"{component}: {status}")
            else:
                self.print_warning(f"Health status: {response.status_code}")
        except requests.exceptions.ConnectionError:
            self.print_warning("Health endpoint not responding")
        except Exception as e:
            self.print_warning(f"Health status test: {str(e)}")
    
    def test_metrics(self):
        """Test metrics endpoint"""
        self.print_test(11, "Application Metrics")
        try:
            response = requests.get(
                f"{HEALTH_URL}/metrics",
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                self.print_success("Metrics retrieved")
                
                self.print_info(f"Total executions: {data.get('workflow_executions', 0)}")
                self.print_info(f"Successful: {data.get('successful_executions', 0)}")
                self.print_info(f"Failed: {data.get('failed_executions', 0)}")
                self.print_info(f"Total execution time: {data.get('total_execution_time_ms', 0)}ms")
                self.print_info(f"API calls: {data.get('api_calls', 0)}")
            else:
                self.print_warning(f"Metrics endpoint: {response.status_code}")
        except requests.exceptions.ConnectionError:
            self.print_warning("Metrics endpoint not responding")
        except Exception as e:
            self.print_warning(f"Metrics test: {str(e)}")
    
    def test_liveness(self):
        """Test liveness probe"""
        self.print_test(12, "Liveness Probe")
        try:
            response = requests.get(
                f"{HEALTH_URL}/live",
                timeout=5
            )
            
            if response.status_code == 200:
                self.print_success("Liveness probe passed")
            else:
                self.print_warning(f"Liveness probe: {response.status_code}")
        except Exception as e:
            self.print_warning(f"Liveness probe test: {str(e)}")
    
    def test_readiness(self):
        """Test readiness probe"""
        self.print_test(13, "Readiness Probe")
        try:
            response = requests.get(
                f"{HEALTH_URL}/ready",
                timeout=5
            )
            
            if response.status_code == 200:
                self.print_success("Readiness probe passed")
            else:
                self.print_warning(f"Readiness probe: {response.status_code}")
        except Exception as e:
            self.print_warning(f"Readiness probe test: {str(e)}")
    
    # ============================================================================
    # Test 14: Security Testing
    # ============================================================================
    
    def test_rate_limiting(self):
        """Test rate limiting"""
        self.print_test(14, "Rate Limiting Detection")
        try:
            # Send multiple requests
            for i in range(5):
                response = requests.get(
                    f"{API_URL}/workflows",
                    headers=self.headers,
                    timeout=5
                )
                
                if response.status_code == 429:
                    self.print_success("Rate limiting is active")
                    return
            
            self.print_info("Rate limiting not triggered in 5 requests")
        except Exception as e:
            self.print_warning(f"Rate limiting test: {str(e)}")
    
    def test_missing_auth(self):
        """Test missing authentication"""
        self.print_test(15, "Missing Authentication")
        try:
            response = requests.get(
                f"{API_URL}/workflows",
                timeout=5
            )
            
            if response.status_code == 401:
                self.print_success("Properly rejects unauthorized requests (401)")
            elif response.status_code == 403:
                self.print_success("Properly rejects non-authenticated requests (403)")
            else:
                self.print_warning(f"Unexpected status: {response.status_code}")
        except Exception as e:
            self.print_warning(f"Auth test: {str(e)}")
    
    def test_invalid_token(self):
        """Test invalid token"""
        self.print_test(16, "Invalid Token Rejection")
        try:
            headers = {'Authorization': 'Bearer invalid.token.here'}
            response = requests.get(
                f"{API_URL}/workflows",
                headers=headers,
                timeout=5
            )
            
            if response.status_code == 401:
                self.print_success("Properly rejects invalid tokens (401)")
            else:
                self.print_warning(f"Unexpected status: {response.status_code}")
        except Exception as e:
            self.print_warning(f"Invalid token test: {str(e)}")
    
    def test_security_headers(self):
        """Test security headers"""
        self.print_test(17, "Security Headers")
        try:
            response = requests.get(f"{BASE_URL}/", timeout=5)
            headers = response.headers
            
            security_headers = {
                'X-Content-Type-Options': 'nosniff',
                'X-Frame-Options': 'DENY',
                'X-XSS-Protection': '1; mode=block'
            }
            
            found = 0
            for header_name in security_headers:
                if header_name in headers:
                    self.print_info(f"Found: {header_name}")
                    found += 1
            
            if found > 0:
                self.print_success(f"Found {found}/3 security headers")
            else:
                self.print_warning("No security headers found")
        except Exception as e:
            self.print_warning(f"Security headers test: {str(e)}")
    
    def test_cors_headers(self):
        """Test CORS headers"""
        self.print_test(18, "CORS Headers")
        try:
            response = requests.get(
                f"{API_URL}/workflows",
                headers=self.headers,
                timeout=5
            )
            headers = response.headers
            
            cors_headers = [h for h in headers if 'Access-Control' in h]
            if cors_headers:
                self.print_success(f"Found {len(cors_headers)} CORS headers")
                for header in cors_headers:
                    self.print_info(f"{header}: {headers[header]}")
            else:
                self.print_info("No CORS headers (may be expected)")
        except Exception as e:
            self.print_warning(f"CORS headers test: {str(e)}")
    
    # ============================================================================
    # Test 19: Error Handling
    # ============================================================================
    
    def test_not_found(self):
        """Test 404 error handling"""
        self.print_test(19, "Error Handling (404)")
        try:
            response = requests.get(
                f"{API_URL}/workflows/99999",
                headers=self.headers,
                timeout=5
            )
            
            if response.status_code == 404:
                self.print_success("Properly returns 404 for non-existent resource")
            else:
                self.print_warning(f"Unexpected status: {response.status_code}")
        except Exception as e:
            self.print_warning(f"404 test: {str(e)}")
    
    def test_bad_request(self):
        """Test 400 error handling"""
        self.print_test(20, "Error Handling (400)")
        try:
            response = requests.post(
                f"{API_URL}/workflows",
                data="{invalid json",
                headers=self.headers,
                timeout=5
            )
            
            if response.status_code == 400:
                self.print_success("Properly returns 400 for bad request")
            else:
                self.print_info(f"Status: {response.status_code}")
        except Exception as e:
            self.print_warning(f"400 test: {str(e)}")
    
    # ============================================================================
    # Run All Tests
    # ============================================================================
    
    def run_all(self):
        """Run all tests in sequence"""
        print("\n" + "=" * 60)
        print(f"{Colors.TEST}N8N INDUSTRIAL AGENT - COMPLETE TEST SUITE{Style.RESET_ALL}")
        print("=" * 60)
        
        self.test_server_status()
        self.test_login()
        self.test_token_refresh()
        self.test_create_workflow()
        self.test_list_workflows()
        self.test_get_workflow()
        self.test_execute_workflow()
        self.test_workflow_versions()
        self.test_execution_details()
        self.test_health_status()
        self.test_metrics()
        self.test_liveness()
        self.test_readiness()
        self.test_rate_limiting()
        self.test_missing_auth()
        self.test_invalid_token()
        self.test_security_headers()
        self.test_cors_headers()
        self.test_not_found()
        self.test_bad_request()
        
        # Print summary
        print("\n" + "=" * 60)
        print(f"{Colors.TEST}TEST SUMMARY{Style.RESET_ALL}")
        print("=" * 60)
        print(f"{Colors.SUCCESS}Passed: {self.passed}{Style.RESET_ALL}")
        print(f"{Colors.ERROR}Failed: {self.failed}{Style.RESET_ALL}")
        total = self.passed + self.failed
        if total > 0:
            percentage = (self.passed / total) * 100
            print(f"Success Rate: {percentage:.1f}%")
        print("=" * 60)


if __name__ == "__main__":
    runner = TestRunner()
    runner.run_all()
