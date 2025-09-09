#!/usr/bin/env python3
"""
Check the database status and display statistics.
"""
import os
import sys
import sqlite3
from pathlib import Path
from datetime import datetime

def format_number(n: int) -> str:
    """Format a number with thousands separator."""
    return f"{n:,}".replace(",", ".")

def get_db_stats(db_path: str) -> Dict[str, Any]:
    """Get database statistics."""
    stats = {
        "database_path": db_path,
        "file_size": 0,
        "last_modified": None,
        "tables": {},
        "concursos_count": 0,
        "latest_concurso": None,
        "earliest_concurso": None,
        "migrations": []
    }
    
    try:
        # Get file info
        if os.path.exists(db_path):
            stats["file_size"] = os.path.getsize(db_path)
            stats["last_modified"] = datetime.fromtimestamp(
                os.path.getmtime(db_path)
            ).strftime("%Y-%m-%d %H:%M:%S")
        
        # Connect to the database
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Get table info
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' 
            ORDER BY name
        """)
        
        tables = cursor.fetchall()
        for table in tables:
            table_name = table['name']
            cursor.execute(f"SELECT COUNT(*) as count FROM {table_name}")
            count = cursor.fetchone()['count']
            stats["tables"][table_name] = count
        
        # Get concursos info if the table exists
        if 'concursos' in stats["tables"]:
            # Count concursos
            cursor.execute("SELECT COUNT(*) as count FROM concursos")
            stats["concursos_count"] = cursor.fetchone()['count']
            
            # Get latest and earliest concursos
            cursor.execute("""
                SELECT id, data_sorteio 
                FROM concursos 
                ORDER BY id DESC 
                LIMIT 1
            """)
            latest = cursor.fetchone()
            if latest:
                stats["latest_concurso"] = {
                    "id": latest['id'],
                    "data_sorteio": latest['data_sorteio']
                }
            
            cursor.execute("""
                SELECT id, data_sorteio 
                FROM concursos 
                ORDER BY id ASC 
                LIMIT 1
            """)
            earliest = cursor.fetchone()
            if earliest:
                stats["earliest_concurso"] = {
                    "id": earliest['id'],
                    "data_sorteio": earliest['data_sorteio']
                }
        
        # Get migrations if the table exists
        if 'migrations' in stats["tables"]:
            cursor.execute("""
                SELECT name, applied_at 
                FROM migrations 
                ORDER BY applied_at
            """)
            stats["migrations"] = [
                {"name": row['name'], "applied_at": row['applied_at']}
                for row in cursor.fetchall()
            ]
        
        return stats
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return stats
    finally:
        if 'conn' in locals():
            conn.close()

def print_stats(stats: Dict[str, Any]) -> None:
    """Print database statistics in a formatted way."""
    print("\n" + "=" * 60)
    print("DATABASE STATUS".center(60))
    print("=" * 60)
    
    print(f"\n{'Database:':<20} {stats['database_path']}")
    
    if stats['file_size'] > 0:
        size_mb = stats['file_size'] / (1024 * 1024)
        print(f"{'File size:':<20} {size_mb:.2f} MB")
        print(f"{'Last modified:':<20} {stats['last_modified']}")
    else:
        print("Database file does not exist or is empty")
        return
    
    print("\n" + "-" * 60)
    print("TABLES".center(60))
    print("-" * 60)
    
    if not stats['tables']:
        print("No tables found in the database")
    else:
        max_name_len = max(len(name) for name in stats['tables'].keys())
        for name, count in stats['tables'].items():
            print(f"{name:<{max_name_len + 2}} {format_number(count)} rows")
    
    if stats['concursos_count'] > 0:
        print("\n" + "-" * 60)
        print("CONCURSOS".center(60))
        print("-" * 60)
        
        print(f"{'Total concursos:':<20} {format_number(stats['concursos_count'])}")
        
        if stats['earliest_concurso']:
            e = stats['earliest_concurso']
            print(f"{'Earliest concurso:':<20} #{e['id']} on {e['data_sorteio']}")
            
        if stats['latest_concurso']:
            l = stats['latest_concurso']
            print(f"{'Latest concurso:':<20} #{l['id']} on {l['data_sorteio']}")
    
    if stats['migrations']:
        print("\n" + "-" * 60)
        print("MIGRATIONS".center(60))
        print("-" * 60)
        
        for i, mig in enumerate(stats['migrations'], 1):
            print(f"{i:2d}. {mig['name']} (applied: {mig['applied_at']})")
    
    print("\n" + "=" * 60)

def main() -> int:
    """Main function to check database status."""
    # Database path
    db_path = os.path.join(
        os.path.dirname(__file__), 
        "backend", 
        "data", 
        "concursos.db"
    )
    
    # Get and print stats
    stats = get_db_stats(db_path)
    print_stats(stats)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
