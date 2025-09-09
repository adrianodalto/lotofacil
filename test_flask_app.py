import requests
import json
import sys
import os
from datetime import datetime

def print_response(response):
    """Print response details in a formatted way."""
    print(f"Status Code: {response.status_code}")
    try:
        print("Response:")
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))
    except ValueError:
        print("Response (non-JSON):")
        print(response.text)

def test_endpoint(method, url, params=None, json_data=None):
    """Test a single API endpoint and print the results."""
    print(f"\n{'='*80}")
    print(f"Testing {method.upper()} {url}")
    if params:
        print(f"Params: {params}")
    if json_data:
        print(f"JSON Data: {json.dumps(json_data, indent=2, ensure_ascii=False)}")
    
    try:
        if method.lower() == 'get':
            response = requests.get(url, params=params)
        elif method.lower() == 'post':
            response = requests.post(url, json=json_data, params=params)
        else:
            print(f"Unsupported method: {method}")
            return False
        
        print_response(response)
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_flask_app(base_url="http://127.0.0.1:5000"):
    """Test all Flask API endpoints."""
    print(f"Testing Flask application at {base_url}")
    print(f"Test started at: {datetime.now()}")
    print("="*80)
    
    # Test 1: Root endpoint
    test_endpoint('GET', f"{base_url}/")
    
    # Test 2: Get all concursos (limited)
    test_endpoint('GET', f"{base_url}/api/concursos", params={"limit": 3})
    
    # Test 3: Get a specific concurso
    test_endpoint('GET', f"{base_url}/api/concursos/1")
    
    # Test 4: Get number frequencies
    test_endpoint('GET', f"{base_url}/api/estatisticas/frequencia_numeros")
    
    # Test 5: Get most drawn numbers
    test_endpoint('GET', f"{base_url}/api/estatisticas/numeros_mais_sorteados", params={"top": 5})
    
    # Test 6: Get least drawn numbers
    test_endpoint('GET', f"{base_url}/api/estatisticas/numeros_menos_sorteados", params={"top": 5})
    
    # Test 7: Get even/odd statistics
    test_endpoint('GET', f"{base_url}/api/estatisticas/pares_impares")
    
    # Test 8: Get number sums
    test_endpoint('GET', f"{base_url}/api/estatisticas/soma_numeros")
    
    # Test 9: Get repetition patterns
    test_endpoint('GET', f"{base_url}/api/estatisticas/padroes_repeticao", params={"concursos_anteriores": 2})
    
    # Test 10: Test database population (if we have a sample file)
    # This would require a sample CSV file to be available
    # test_populate_db(base_url)
    
    print("\n" + "="*80)
    print(f"Test completed at: {datetime.now()}")

if __name__ == "__main__":
    # Use command line argument as base URL if provided, otherwise use default
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5000"
    test_flask_app(base_url)
