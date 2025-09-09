#!/usr/bin/env python3
"""
Run the Lotofácil Analysis API.
"""
import os
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = str(Path(__file__).parent)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Set environment variables
os.environ["FLASK_APP"] = "backend.app"
os.environ["FLASK_ENV"] = "development"

# Import the app after setting up the environment
from backend.app import app

def main():
    """Run the Flask application."""
    # Create necessary directories
    data_dir = os.path.join(os.path.dirname(__file__), "backend", "data")
    os.makedirs(data_dir, exist_ok=True)
    
    print("Starting Lotofácil Analysis API...")
    print(f" * Environment: {os.getenv('FLASK_ENV', 'production')}")
    print(f" * Database: {os.path.abspath(os.path.join(data_dir, 'concursos.db'))}")
    print(" * Debug mode: on")
    print(" * Running on http://127.0.0.1:5000/ (Press CTRL+C to quit)")
    
    # Run the app
    app.run(host='0.0.0.0', port=5000, debug=True)

if __name__ == "__main__":
    main()
