import requests
import sys
import json
from datetime import datetime

class FluxBackendTester:
    def __init__(self, base_url="https://devops-flux.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
        
        result = {
            "test": name,
            "success": success,
            "details": details,
            "timestamp": datetime.utcnow().isoformat()
        }
        self.test_results.append(result)
        
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {name}")
        if details:
            print(f"    Details: {details}")

    def test_health_endpoint(self):
        """Test /api/cost/health endpoint"""
        try:
            response = requests.get(f"{self.base_url}/api/cost/health", timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                details = f"Status: {data.get('status')}, Service: {data.get('service')}"
            else:
                details = f"Status code: {response.status_code}"
                
            self.log_test("Health Check", success, details)
            return success
            
        except Exception as e:
            self.log_test("Health Check", False, f"Error: {str(e)}")
            return False

    def test_analyze_endpoint_with_mock_data(self):
        """Test /api/cost/analyze endpoint with mock data"""
        mock_payload = {
            "resources": [
                {
                    "id": "compute-001",
                    "kind": "compute",
                    "state": "running",
                    "age_days": 45,
                    "monthly_cost": 150.0,
                    "cpu_util": 3.5,
                    "name": "dev-server-01"
                },
                {
                    "id": "storage-001",
                    "kind": "storage",
                    "state": "unattached",
                    "age_days": 60,
                    "monthly_cost": 50.0,
                    "size_gb": 500,
                    "name": "backup-volume"
                },
                {
                    "id": "container-001",
                    "kind": "container",
                    "state": "running",
                    "age_days": 90,
                    "monthly_cost": 75.0,
                    "name": "old-test-container"
                }
            ]
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/api/cost/analyze",
                json=mock_payload,
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            
            success = response.status_code == 200
            
            if success:
                data = response.json()
                # Validate response structure
                required_fields = ['summary', 'findings', 'total_findings', 'analyzed_at']
                missing_fields = [field for field in required_fields if field not in data]
                
                if missing_fields:
                    success = False
                    details = f"Missing fields: {missing_fields}"
                else:
                    summary = data['summary']
                    findings = data['findings']
                    details = f"Found {len(findings)} findings, ${summary['potential_monthly_savings']:.2f} potential savings"
            else:
                try:
                    error_data = response.json()
                    details = f"Status: {response.status_code}, Error: {error_data.get('detail', 'Unknown error')}"
                except:
                    details = f"Status: {response.status_code}, Response: {response.text[:200]}"
                    
            self.log_test("Analyze Endpoint", success, details)
            return success, response.json() if success else None
            
        except Exception as e:
            self.log_test("Analyze Endpoint", False, f"Error: {str(e)}")
            return False, None

    def test_rule_engine_functionality(self, analysis_data):
        """Test if rule engine is working correctly"""
        if not analysis_data:
            self.log_test("Rule Engine Test", False, "No analysis data available")
            return False
            
        findings = analysis_data.get('findings', [])
        
        # Check if we have findings
        if not findings:
            self.log_test("Rule Engine Test", False, "No findings generated")
            return False
        
        # Check for expected rule types
        rule_types = [finding.get('rule_triggered') for finding in findings]
        expected_rules = ['IdleComputeRule', 'UnattachedStorageRule', 'LongRunningContainersRule']
        
        triggered_rules = [rule for rule in expected_rules if rule in rule_types]
        
        success = len(triggered_rules) > 0
        details = f"Triggered rules: {triggered_rules}" if success else "No expected rules triggered"
        
        self.log_test("Rule Engine Functionality", success, details)
        return success

    def test_idle_compute_rule(self, analysis_data):
        """Test IdleComputeRule specifically"""
        if not analysis_data:
            self.log_test("IdleComputeRule Test", False, "No analysis data")
            return False
            
        findings = analysis_data.get('findings', [])
        idle_compute_findings = [f for f in findings if f.get('rule_triggered') == 'IdleComputeRule']
        
        # We expect this rule to trigger for compute-001 (3.5% CPU)
        success = len(idle_compute_findings) > 0
        details = f"Found {len(idle_compute_findings)} idle compute findings"
        
        self.log_test("IdleComputeRule", success, details)
        return success

    def test_unattached_storage_rule(self, analysis_data):
        """Test UnattachedStorageRule specifically"""
        if not analysis_data:
            self.log_test("UnattachedStorageRule Test", False, "No analysis data")
            return False
            
        findings = analysis_data.get('findings', [])
        storage_findings = [f for f in findings if f.get('rule_triggered') == 'UnattachedStorageRule']
        
        # We expect this rule to trigger for storage-001 (unattached)
        success = len(storage_findings) > 0
        details = f"Found {len(storage_findings)} unattached storage findings"
        
        self.log_test("UnattachedStorageRule", success, details)
        return success

    def test_analyze_empty_payload(self):
        """Test analyze endpoint with empty payload"""
        empty_payload = {"resources": []}
        
        try:
            response = requests.post(
                f"{self.base_url}/api/cost/analyze",
                json=empty_payload,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            # Should return 400 for empty resources
            success = response.status_code == 400
            details = f"Status: {response.status_code}"
            
            self.log_test("Empty Payload Test", success, details)
            return success
            
        except Exception as e:
            self.log_test("Empty Payload Test", False, f"Error: {str(e)}")
            return False

    def run_all_tests(self):
        """Run all backend tests"""
        print("🚀 Starting Flux Backend Tests")
        print(f"Testing against: {self.base_url}")
        print("=" * 50)
        
        # Test 1: Health check
        health_ok = self.test_health_endpoint()
        
        if not health_ok:
            print("\n❌ Health check failed - stopping tests")
            return self.generate_summary()
        
        # Test 2: Analyze endpoint with valid data
        analyze_ok, analysis_data = self.test_analyze_endpoint_with_mock_data()
        
        if analyze_ok and analysis_data:
            # Test 3: Rule engine functionality
            self.test_rule_engine_functionality(analysis_data)
            
            # Test 4: Specific rule tests
            self.test_idle_compute_rule(analysis_data)
            self.test_unattached_storage_rule(analysis_data)
        
        # Test 5: Error handling
        self.test_analyze_empty_payload()
        
        return self.generate_summary()

    def generate_summary(self):
        """Generate test summary"""
        print("\n" + "=" * 50)
        print("📊 TEST SUMMARY")
        print("=" * 50)
        print(f"Tests Run: {self.tests_run}")
        print(f"Tests Passed: {self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run*100):.1f}%")
        
        if self.tests_passed < self.tests_run:
            print("\n❌ FAILED TESTS:")
            for result in self.test_results:
                if not result['success']:
                    print(f"  - {result['test']}: {result['details']}")
        
        return {
            "total_tests": self.tests_run,
            "passed_tests": self.tests_passed,
            "success_rate": self.tests_passed/self.tests_run if self.tests_run > 0 else 0,
            "test_results": self.test_results
        }

def main():
    tester = FluxBackendTester()
    summary = tester.run_all_tests()
    
    # Return appropriate exit code
    return 0 if summary["success_rate"] >= 0.8 else 1

if __name__ == "__main__":
    sys.exit(main())