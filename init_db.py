#!/usr/bin/env python3
"""
Initialize the database and run migrations.
"""
import os
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = str(Path(__file__).parent)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.database import Database, DATABASE_PATH

def main():
    """Initialize the database and run migrations."""
    print(f"Initializing database at: {DATABASE_PATH}")
    
    # This will automatically run migrations
    db = Database()
    
    try:
        # Test the connection
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Check if migrations table exists
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='migrations'
        """)
        
        if cursor.fetchone():
            print("Database already initialized with migrations.")
        else:
            print("Database initialized successfully with migrations.")
        
        # Show applied migrations
        cursor.execute("SELECT name FROM migrations ORDER BY applied_at")
        migrations = cursor.fetchall()
        
        if migrations:
            print("\nApplied migrations:")
            for i, mig in enumerate(migrations, 1):
                print(f"  {i}. {mig['name']}")
        else:
            print("\nNo migrations have been applied yet.")
        
        # Show tables
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' 
            ORDER BY name
        """)
        
        tables = cursor.fetchall()
        print("\nDatabase tables:")
        for table in tables:
            print(f"  - {table['name']}")
        
        # Show some stats
        cursor.execute("SELECT COUNT(*) as count FROM concursos")
        concursos_count = cursor.fetchone()['count']
        print(f"\nNumber of concursos in database: {concursos_count}")
        
    except Exception as e:
        print(f"Error initializing database: {e}", file=sys.stderr)
        return 1
    finally:
        db.close()
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
