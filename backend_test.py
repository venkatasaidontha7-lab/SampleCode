import requests
import sys
import json
from datetime import datetime

class LocalStoreFinderAPITester:
    def __init__(self, base_url="https://eager-ladybug-8.e1-us-east.gis.emergentmethods.ai"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        if headers is None:
            headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    print(f"Response: {json.dumps(response_data, indent=2)[:200]}...")
                except:
                    print(f"Response: {response.text[:200]}...")
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"Response: {response.text[:200]}...")

            return success, response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text

        except requests.exceptions.Timeout:
            print(f"❌ Failed - Request timed out")
            return False, {}
        except requests.exceptions.ConnectionError:
            print(f"❌ Failed - Connection error")
            return False, {}
        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_health_endpoint(self):
        """Test the health check endpoint"""
        success, response = self.run_test(
            "Health Check",
            "GET",
            "api/health",
            200
        )
        return success

    def test_categories_endpoint(self):
        """Test the categories endpoint"""
        success, response = self.run_test(
            "Get Categories",
            "GET", 
            "api/stores/categories",
            200
        )
        
        if success and isinstance(response, dict):
            categories = response.get('categories', [])
            print(f"Found {len(categories)} categories")
            for cat in categories:
                print(f"  - {cat.get('name', 'Unknown')} ({cat.get('id', 'no-id')})")
        
        return success, response

    def test_store_search_all_categories(self):
        """Test store search with 'all' category"""
        search_data = {
            "location": {
                "latitude": 40.7128,
                "longitude": -74.0060
            },
            "category": "all",
            "radius": 10.0
        }
        
        success, response = self.run_test(
            "Search Stores - All Categories",
            "POST",
            "api/stores/search",
            200,
            data=search_data
        )
        
        if success and isinstance(response, list):
            print(f"Found {len(response)} stores")
            for store in response[:3]:  # Show first 3 stores
                print(f"  - {store.get('name', 'Unknown')} ({store.get('category', 'no-category')}) - {store.get('distance', 'N/A')} km")
        
        return success, response

    def test_store_search_specific_category(self):
        """Test store search with specific category"""
        search_data = {
            "location": {
                "latitude": 40.7128,
                "longitude": -74.0060
            },
            "category": "groceries",
            "radius": 5.0
        }
        
        success, response = self.run_test(
            "Search Stores - Groceries Only",
            "POST",
            "api/stores/search",
            200,
            data=search_data
        )
        
        if success and isinstance(response, list):
            print(f"Found {len(response)} grocery stores")
            # Verify all returned stores are groceries
            non_grocery_stores = [s for s in response if s.get('category') != 'groceries']
            if non_grocery_stores:
                print(f"⚠️  Warning: Found {len(non_grocery_stores)} non-grocery stores in groceries search")
            else:
                print("✅ All returned stores are groceries")
        
        return success, response

    def test_store_search_small_radius(self):
        """Test store search with very small radius"""
        search_data = {
            "location": {
                "latitude": 40.7128,
                "longitude": -74.0060
            },
            "category": "all",
            "radius": 0.1  # Very small radius
        }
        
        success, response = self.run_test(
            "Search Stores - Small Radius (0.1km)",
            "POST",
            "api/stores/search",
            200,
            data=search_data
        )
        
        if success and isinstance(response, list):
            print(f"Found {len(response)} stores within 0.1km")
        
        return success, response

    def test_store_search_invalid_data(self):
        """Test store search with invalid data"""
        search_data = {
            "location": {
                "latitude": "invalid",
                "longitude": -74.0060
            },
            "category": "all",
            "radius": 5.0
        }
        
        success, response = self.run_test(
            "Search Stores - Invalid Latitude",
            "POST",
            "api/stores/search",
            422,  # Expecting validation error
            data=search_data
        )
        
        return success

    def test_distance_calculation(self):
        """Test if distance calculation is working correctly"""
        # Test with two different locations to verify distance calculation
        location1_data = {
            "location": {"latitude": 40.7128, "longitude": -74.0060},
            "category": "all", "radius": 20.0
        }
        
        location2_data = {
            "location": {"latitude": 40.7589, "longitude": -73.9851},
            "category": "all", "radius": 20.0
        }
        
        success1, response1 = self.run_test(
            "Distance Test - Location 1",
            "POST", "api/stores/search", 200, data=location1_data
        )
        
        success2, response2 = self.run_test(
            "Distance Test - Location 2", 
            "POST", "api/stores/search", 200, data=location2_data
        )
        
        if success1 and success2 and isinstance(response1, list) and isinstance(response2, list):
            # Find same store in both responses and compare distances
            if response1 and response2:
                store1 = response1[0]
                store2 = next((s for s in response2 if s['id'] == store1['id']), None)
                if store2:
                    print(f"Same store distances: {store1['distance']}km vs {store2['distance']}km")
                    if store1['distance'] != store2['distance']:
                        print("✅ Distance calculation varies with location (good)")
                    else:
                        print("⚠️  Distance calculation might be static")
        
        return success1 and success2

def main():
    print("🚀 Starting Local Store Finder API Tests")
    print("=" * 50)
    
    tester = LocalStoreFinderAPITester()
    
    # Test 1: Health Check
    health_success = tester.test_health_endpoint()
    
    # Test 2: Categories
    categories_success, categories_data = tester.test_categories_endpoint()
    
    # Test 3: Store Search - All Categories
    search_all_success, search_all_data = tester.test_store_search_all_categories()
    
    # Test 4: Store Search - Specific Category
    search_specific_success, search_specific_data = tester.test_store_search_specific_category()
    
    # Test 5: Store Search - Small Radius
    search_small_success, search_small_data = tester.test_store_search_small_radius()
    
    # Test 6: Invalid Data Handling
    invalid_data_success = tester.test_store_search_invalid_data()
    
    # Test 7: Distance Calculation
    distance_success = tester.test_distance_calculation()
    
    # Print final results
    print("\n" + "=" * 50)
    print(f"📊 FINAL RESULTS")
    print(f"Tests passed: {tester.tests_passed}/{tester.tests_run}")
    print(f"Success rate: {(tester.tests_passed/tester.tests_run)*100:.1f}%")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests passed! Backend API is working correctly.")
        return 0
    else:
        print("⚠️  Some tests failed. Check the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())