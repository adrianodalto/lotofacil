import sqlite3
import pandas as pd
import os

def inspect_database():
    db_path = os.path.join('backend', 'data', 'concursos.db')
    
    if not os.path.exists(db_path):
        print(f"Database file not found at {db_path}")
        return
    
    print(f"Inspecting database at: {os.path.abspath(db_path)}")
    print(f"File size: {os.path.getsize(db_path)} bytes")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get table information
        print("\nTables in the database:")
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        if not tables:
            print("No tables found in the database.")
            return
            
        for table in tables:
            table_name = table[0]
            print(f"\nTable: {table_name}")
            
            # Get table schema
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = cursor.fetchall()
            print("\nColumns:")
            for col in columns:
                print(f"  {col[1]} ({col[2]}) {'PRIMARY KEY' if col[5] > 0 else ''}")
            
            # Get row count
            cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
            count = cursor.fetchone()[0]
            print(f"\nRow count: {count}")
            
            # Get sample data (first 3 rows)
            if count > 0:
                print("\nSample data (first 3 rows):")
                df = pd.read_sql_query(f"SELECT * FROM {table_name} LIMIT 3;", conn)
                print(df)
        
        conn.close()
        
    except Exception as e:
        print(f"Error inspecting database: {e}")

if __name__ == "__main__":
    inspect_database()
