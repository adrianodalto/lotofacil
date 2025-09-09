#!/usr/bin/env python3
"""
Test the Lotofácil Analysis API endpoints.
"""
import os
import sys
import json
import requests
from pathlib import Path
from typing import Dict, Any, List, Optional

# Add the project root to the Python path
project_root = str(Path(__file__).parent)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# API configuration
BASE_URL = "http://127.0.0.1:5000/api"
HEADERS = {"Content-Type": "application/json"}

def print_response(response: requests.Response) -> Dict[str, Any]:
    """Print a response in a formatted way."""
    print(f"Status: {response.status_code}")
    try:
        data = response.json()
        print("Response:")
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return data
    except ValueError:
        print("Response (non-JSON):")
        print(response.text)
        return {}

def test_health() -> bool:
    """Test the health check endpoint."""
    print("\n=== Testing health check ===")
    response = requests.get(f"{BASE_URL}/health")
    data = print_response(response)
    return response.status_code == 200 and data.get("status") == "ok"

def test_get_concursos(limit: int = 3) -> bool:
    """Test getting a list of concursos."""
    print(f"\n=== Testing get concursos (limit={limit}) ===")
    response = requests.get(f"{BASE_URL}/concursos", params={"limit": limit})
    data = print_response(response)
    return response.status_code == 200 and "data" in data

def test_get_concurso(concurso_id: int) -> bool:
    """Test getting a single concurso by ID."""
    print(f"\n=== Testing get concurso {concurso_id} ===")
    response = requests.get(f"{BASE_URL}/concursos/{concurso_id}")
    data = print_response(response)
    return response.status_code == 200 and "data" in data

def test_get_number_frequencies() -> bool:
    """Test getting number frequencies."""
    print("\n=== Testing number frequencies ===")
    response = requests.get(f"{BASE_URL}/estatisticas/frequencia_numeros")
    data = print_response(response)
    return response.status_code == 200 and "data" in data

def test_get_most_drawn_numbers(limit: int = 5) -> bool:
    """Test getting most drawn numbers."""
    print(f"\n=== Testing most drawn numbers (limit={limit}) ===")
    response = requests.get(
        f"{BASE_URL}/estatisticas/numeros_mais_sorteados",
        params={"limit": limit}
    )
    data = print_response(response)
    return response.status_code == 200 and "data" in data

def test_generate_games() -> bool:
    """Test generating games with filters."""
    print("\n=== Testing game generation ===")
    payload = {
        "quantidade": 2,
        "min_pares": 5,
        "max_pares": 10,
        "soma_minima": 150,
        "soma_maxima": 200,
        "excluir_numeros": [1, 2, 3],
        "incluir_numeros": [7, 15, 25]
    }
    response = requests.post(
        f"{BASE_URL}/gerar_jogos",
        json=payload,
        headers=HEADERS
    )
    data = print_response(response)
    return response.status_code == 200 and "data" in data

def run_all_tests() -> bool:
    """Run all API tests."""
    print("Starting API tests...")
    print("=" * 50)
    
    tests = [
        ("Health Check", test_health),
        ("Get Concursos", lambda: test_get_concursos(3)),
        ("Get Concurso 1", lambda: test_get_concurso(1)),
        ("Number Frequencies", test_get_number_frequencies),
        ("Most Drawn Numbers", lambda: test_get_most_drawn_numbers(5)),
        ("Generate Games", test_generate_games),
    ]
    
    results = []
    for name, test_func in tests:
        print(f"\n{' ' + name + ' ':-^50}")
        try:
            success = test_func()
            status = "PASS" if success else "FAIL"
            results.append((name, status))
            print(f"\n{name}: {status}")
        except Exception as e:
            print(f"Error in {name}: {e}")
            results.append((name, "ERROR"))
    
    # Print summary
    print("\n" + "=" * 50)
    print("Test Summary:")
    print("-" * 50)
    for name, status in results:
        print(f"{name:30} {status}")
    
    # Check if all tests passed
    all_passed = all(status == "PASS" for _, status in results)
    print("\n" + "=" * 50)
    print(f"All tests {'PASSED' if all_passed else 'FAILED'}")
    
    return all_passed

if __name__ == "__main__":
    run_all_tests()
