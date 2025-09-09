#!/usr/bin/env python3
"""
Import data from CSV files into the database.
"""
import os
import sys
import csv
from pathlib import Path
from typing import Dict, List, Any, Optional

# Add the project root to the Python path
project_root = str(Path(__file__).parent)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Import the analyzer
from backend.lotofacil_analyzer import LotofacilAnalyzer

# Database path
DATABASE_PATH = os.path.join(project_root, "backend", "data", "concursos.db")

def find_csv_files(directory: str) -> List[str]:
    """Find all CSV files in the given directory."""
    csv_files = []
    for root, _, files in os.walk(directory):
        for file in files:
            if file.lower().endswith('.csv'):
                csv_files.append(os.path.join(root, file))
    return csv_files

def preview_csv(file_path: str, num_rows: int = 5) -> None:
    """Preview the first few rows of a CSV file."""
    print(f"\nPreview of {file_path} (first {num_rows} rows):")
    print("-" * 50)
    
    try:
        with open(file_path, 'r', encoding='latin1') as f:
            reader = csv.reader(f, delimiter=';')
            
            # Print header
            headers = next(reader)
            print(" | ".join(headers))
            print("-" * 50)
            
            # Print sample rows
            for i, row in enumerate(reader):
                if i >= num_rows - 1:
                    break
                print(" | ".join(row))
                
    except Exception as e:
        print(f"Error reading CSV file: {e}")

def import_csv_file(file_path: str) -> int:
    """Import data from a CSV file into the database."""
    print(f"\nImporting data from {file_path}...")
    
    try:
        # Initialize the analyzer
        analyzer = LotofacilAnalyzer(DATABASE_PATH)
        
        # Import the data
        count = analyzer.import_concursos_from_csv(file_path)
        
        print(f"Successfully imported {count} concursos from {file_path}")
        return count
        
    except Exception as e:
        print(f"Error importing data: {e}")
        return 0

def main() -> int:
    """Main function to run the data import."""
    # Check if the data directory exists
    data_dir = os.path.join(project_root, "Arquivos", "games_csv")
    if not os.path.exists(data_dir):
        print(f"Error: Data directory not found at {data_dir}")
        return 1
    
    # Find all CSV files
    csv_files = find_csv_files(data_dir)
    
    if not csv_files:
        print("No CSV files found in the data directory.")
        return 1
    
    print(f"Found {len(csv_files)} CSV file(s):")
    for i, file_path in enumerate(csv_files, 1):
        print(f"  {i}. {file_path}")
    
    # Let the user select a file
    while True:
        try:
            selection = input("\nEnter the number of the file to import (or 'q' to quit): ").strip()
            if selection.lower() == 'q':
                return 0
                
            file_index = int(selection) - 1
            if 0 <= file_index < len(csv_files):
                break
                
            print(f"Please enter a number between 1 and {len(csv_files)}")
            
        except ValueError:
            print("Please enter a valid number.")
    
    selected_file = csv_files[file_index]
    
    # Preview the file
    preview_csv(selected_file)
    
    # Confirm import
    confirm = input("\nDo you want to import this file? (y/n): ").strip().lower()
    if confirm != 'y':
        print("Import cancelled.")
        return 0
    
    # Import the data
    import_csv_file(selected_file)
    return 0

if __name__ == "__main__":
    sys.exit(main())
