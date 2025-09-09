import requests

def test_connection(base_url="http://127.0.0.1:5000"):
    try:
        print(f"Testing connection to {base_url}...")
        response = requests.get(f"{base_url}/")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        return True
    except requests.exceptions.RequestException as e:
        print(f"Error connecting to {base_url}: {e}")
        return False

if __name__ == "__main__":
    test_connection()
