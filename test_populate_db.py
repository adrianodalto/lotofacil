import os
import sys
import pandas as pd
from backend.app import app
from backend.database import create_tables

def test_populate_db():
    # Initialize the database
    create_tables()
    
    # Get the path to the CSV file
    csv_path = os.path.join('Arquivos', 'games_csv', 'games.csv')
    
    # Check if the file exists
    if not os.path.exists(csv_path):
        print(f"Error: CSV file not found at {csv_path}")
        return False
    
    # Read the CSV file
    try:
        df = pd.read_csv(csv_path, encoding='latin1')
        print(f"Successfully read CSV file with {len(df)} rows")
        print("First few rows:")
        print(df.head())
        
        # Test the API endpoint
        client = app.test_client()
        
        # Send a POST request to the populate_db endpoint
        with open(csv_path, 'rb') as f:
            response = client.post(
                '/api/populate_db',
                data={'file': (f, 'games.csv')},
                content_type='multipart/form-data'
            )
        
        print(f"\nResponse status code: {response.status_code}")
        print(f"Response data: {response.get_json()}")
        
        # Test getting the concursos
        response = client.get('/api/concursos?limit=5')
        print("\nSample concursos:")
        print(response.get_json())
        
        return True
    except Exception as e:
        print(f"Error: {str(e)}")
        return False

if __name__ == "__main__":
    # Add the project root to the Python path
    sys.path.insert(0, os.path.abspath('.'))
    
    # Run the test
    if test_populate_db():
        print("\nTest completed successfully!")
    else:
        print("\nTest failed!")
