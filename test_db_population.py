import os
import sys
import pandas as pd
from backend.database import create_tables, DATABASE_FILE
from backend.lotofacil import LotofacilAnalyzer

def test_db_population():
    print("Testing database population...")
    
    # Ensure the database file exists
    if not os.path.exists(DATABASE_FILE):
        print(f"Database file not found at {DATABASE_FILE}. Creating tables...")
        create_tables()
    
    # Initialize the analyzer
    analyzer = LotofacilAnalyzer()
    
    # Test loading concursos
    try:
        print("\nTesting loading concursos...")
        df = analyzer.carregar_concursos(limit=5)
        if df is not None and not df.empty:
            print(f"Successfully loaded {len(df)} concursos")
            print("Sample data:")
            print(df.head())
        else:
            print("No concursos found in the database.")
            print("Please run the populate_db_from_csv function first.")
    except Exception as e:
        print(f"Error loading concursos: {e}")
    
    # Test getting number frequencies
    try:
        print("\nTesting number frequencies...")
        df = analyzer.carregar_concursos()
        if df is not None and not df.empty:
            frequencies = analyzer.get_frequencia_numeros(df)
            print("Number frequencies:")
            for num, freq in sorted(frequencies.items()):
                print(f"Number {num}: {freq} times")
        else:
            print("No data available to calculate frequencies.")
    except Exception as e:
        print(f"Error calculating frequencies: {e}")

if __name__ == "__main__":
    # Add the project root to the Python path
    sys.path.insert(0, os.path.abspath('.'))
    
    test_db_population()
