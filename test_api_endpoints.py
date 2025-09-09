import requests
import json
import sys
import os
import time
from pprint import pprint
from typing import Dict, Any, Optional

def test_endpoint(method: str, endpoint: str, params: Optional[Dict[str, Any]] = None, 
                 json_data: Optional[Dict[str, Any]] = None, expected_status: int = 200) -> bool:
    """Test a single API endpoint with the given method and parameters."""
    url = f"{BASE_URL}{endpoint}"
    print(f"\n{'='*80}")
    print(f"Testing {method.upper()} {url}")
    if params:
        print(f"Params: {params}")
    if json_data:
        print(f"Request Body: {json.dumps(json_data, indent=2)}")
    
    try:
        start_time = time.time()
        if method.lower() == 'get':
            response = requests.get(url, params=params)
        elif method.lower() == 'post':
            response = requests.post(url, json=json_data, params=params)
        else:
            print(f"Unsupported HTTP method: {method}")
            return False
        
        elapsed = (time.time() - start_time) * 1000  # Convert to milliseconds
        
        print(f"Status Code: {response.status_code} (Expected: {expected_status})")
        print(f"Response Time: {elapsed:.2f}ms")
        
        try:
            response_data = response.json()
            print("Response:")
            if isinstance(response_data, list):
                print(f"List with {len(response_data)} items")
                if response_data:
                    print("First item:")
                    pprint(response_data[0] if len(response_data) == 1 else response_data[:2])
                    if len(response_data) > 2:
                        print(f"... and {len(response_data) - 2} more items")
            else:
                pprint(response_data)
        except ValueError:
            print(f"Response (non-JSON): {response.text[:200]}...")
        
        if response.status_code != expected_status:
            print(f"❌ Test failed: Expected status {expected_status}, got {response.status_code}")
            return False
            
        print("✅ Test passed")
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

# Global variable to store the base URL for API requests
BASE_URL = "http://127.0.0.1:5000"

def test_endpoints(base_url: str = None) -> None:
    """Test the API endpoints for the Lotofacil application."""
    global BASE_URL
    if base_url is not None:
        BASE_URL = base_url
    
    print(f"\n{'='*80}")
    print(f"Starting API Tests for {base_url}")
    print(f"Current time: {time.ctime()}")
    print(f"{'='*80}")
    
    test_results = {}
    
    # Test 1: Get all concursos with limit
    test_name = "GET /api/concursos (with limit)"
    success = test_endpoint(
        'get', 
        '/api/concursos', 
        params={'limit': 5},
        expected_status=200
    )
    test_results[test_name] = success
    
    # Test 2: Get a specific concurso
    test_name = "GET /api/concursos/1"
    success = test_endpoint(
        'get', 
        '/api/concursos/1',
        expected_status=200
    )
    test_results[test_name] = success
    
    # Test 3: Get number frequencies
    test_name = "GET /api/estatisticas/frequencia_numeros"
    success = test_endpoint(
        'get',
        '/api/estatisticas/frequencia_numeros',
        expected_status=200
    )
    test_results[test_name] = success
    
    # Test 4: Get most drawn numbers
    test_name = "GET /api/estatisticas/numeros_mais_sorteados"
    success = test_endpoint(
        'get',
        '/api/estatisticas/numeros_mais_sorteados',
        params={'top': 5},
        expected_status=200
    )
    test_results[test_name] = success
    
    # Test 5: Get least drawn numbers
    test_name = "GET /api/estatisticas/numeros_menos_sorteados"
    success = test_endpoint(
        'get',
        '/api/estatisticas/numeros_menos_sorteados',
        params={'top': 5},
        expected_status=200
    )
    test_results[test_name] = success
    
    # Test 6: Get even/odd statistics
    test_name = "GET /api/estatisticas/pares_impares"
    success = test_endpoint(
        'get',
        '/api/estatisticas/pares_impares',
        expected_status=200
    )
    test_results[test_name] = success
    
    # Test 7: Get number sums
    test_name = "GET /api/estatisticas/soma_numeros"
    success = test_endpoint(
        'get',
        '/api/estatisticas/soma_numeros',
        expected_status=200
    )
    test_results[test_name] = success
    
    # Test 8: Get repetition patterns
    test_name = "GET /api/estatisticas/padroes_repeticao"
    success = test_endpoint(
        'get',
        '/api/estatisticas/padroes_repeticao',
        params={'concursos_anteriores': 2},
        expected_status=200
    )
    test_results[test_name] = success
    
    # Print summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    
    total_tests = len(test_results)
    passed_tests = sum(1 for result in test_results.values() if result)
    
    for test_name, success in test_results.items():
        status = "PASSED" if success else "FAILED"
        print(f"{test_name}: {status}")
    
    print("\n" + "="*80)
    print(f"TOTAL: {passed_tests}/{total_tests} tests passed ({passed_tests/total_tests*100:.1f}%)")
    print("="*80)

if __name__ == "__main__":
    # Check if a custom URL was provided as a command-line argument
    custom_url = None
    if len(sys.argv) > 1:
        custom_url = sys.argv[1]
        if not custom_url.startswith(('http://', 'https://')):
            custom_url = f'http://{custom_url}'
    
    test_endpoints(custom_url)
