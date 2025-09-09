import sqlite3
import os
from typing import Optional, Dict, Any, List, Tuple, Union
from pathlib import Path
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Get the directory of the current file
BASE_DIR = Path(__file__).parent
DATABASE_PATH = os.path.join(BASE_DIR, 'data', 'concursos.db')
MIGRATIONS_DIR = os.path.join(BASE_DIR, 'migrations')

class Database:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Initialize the database connection and ensure tables exist."""
        # Create the data directory if it doesn't exist
        os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
        
        # Connect to the database
        self.conn = sqlite3.connect(
            DATABASE_PATH,
            detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES
        )
        self.conn.row_factory = sqlite3.Row  # Enable column access by name
        
        # Enable foreign key support
        self.conn.execute('PRAGMA foreign_keys = ON')
        
        # Run migrations
        self._run_migrations()
    
    def _run_migrations(self):
        """Run database migrations in order."""
        # Create migrations table if it doesn't exist
        self.conn.execute('''
        CREATE TABLE IF NOT EXISTS migrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # Get applied migrations
        applied = set(
            row['name'] for row in 
            self.conn.execute('SELECT name FROM migrations').fetchall()
        )
        
        # Find and run new migrations
        if os.path.exists(MIGRATIONS_DIR):
            migration_files = sorted([f for f in os.listdir(MIGRATIONS_DIR) 
                                   if f.endswith('.sql')])
            
            for filename in migration_files:
                if filename not in applied:
                    self._apply_migration(filename)
    
    def _apply_migration(self, filename: str):
        """Apply a single migration file."""
        logger.info(f"Applying migration: {filename}")
        
        try:
            with open(os.path.join(MIGRATIONS_DIR, filename), 'r') as f:
                sql = f.read()
            
            # Wrap in a transaction
            with self.conn:
                # Split on semicolon to execute statements one by one
                for statement in sql.split(';'):
                    statement = statement.strip()
                    if statement:
                        self.conn.execute(statement)
                
                # Record the migration
                self.conn.execute(
                    'INSERT INTO migrations (name) VALUES (?)',
                    (filename,)
                )
                
            logger.info(f"Successfully applied migration: {filename}")
            
        except Exception as e:
            logger.error(f"Error applying migration {filename}: {e}")
            raise
    
    def get_connection(self) -> sqlite3.Connection:
        """Get a database connection."""
        return self.conn
    
    def close(self):
        """Close the database connection."""
        if hasattr(self, 'conn'):
            self.conn.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

# Singleton instance
db = Database()

def get_db() -> Database:
    """Get the database instance."""
    return db

def init_db():
    """Initialize the database (for backward compatibility)."""
    # The database is now initialized in the Database class
    logger.info("Database initialization complete")

if __name__ == '__main__':
    # This will run migrations on import
    logger.info("Database module executed directly")
    init_db()