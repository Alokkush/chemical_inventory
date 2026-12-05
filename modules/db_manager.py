"""
Database Manager Module
Handles all database operations with proper error handling and connection management
"""
import sqlite3
import os
import sys
from typing import List, Dict, Any, Optional
import logging

# Configure module logger
logger = logging.getLogger(__name__)

class DatabaseManager:
    """Singleton database manager with connection pooling and error handling"""
    
    _instance = None
    _connection = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        # Only initialize once
        if not hasattr(self, 'initialized'):
            self.db_path = self._get_database_path()
            self.initialized = True
            logger.info(f"Database manager initialized with path: {self.db_path}")
    
    def _get_database_path(self) -> str:
        """Get the correct database path whether running as script or executable"""
        # When running as a PyInstaller executable, sys._MEIPASS is set
        if getattr(sys, 'frozen', False):
            # Running as compiled executable
            application_path = os.path.dirname(sys.executable)
            db_path = os.path.join(application_path, 'chemical_inventory.db')
        else:
            # Running as script
            db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'chemical_inventory.db')
        
        logger.info(f"Resolved database path: {db_path}")
        return db_path
    
    def get_connection(self) -> sqlite3.Connection:
        """Get database connection with proper path resolution"""
        if self._connection is None:
            try:
                # Ensure the database file exists
                if not os.path.exists(self.db_path):
                    # Create the database file if it doesn't exist
                    os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
                    # Initialize with schema
                    self._initialize_database()
                
                self._connection = sqlite3.connect(self.db_path)
                self._connection.row_factory = sqlite3.Row  # Enable column access by name
                logger.info("Database connection established")
                # Run migrations for existing databases
                self._run_migrations()
            except Exception as e:
                logger.error(f"Failed to connect to database: {e}")
                raise
        
        return self._connection
    
    def _run_migrations(self):
        """Run database migrations to add new columns to existing databases"""
        try:
            cursor = self._connection.cursor()
            # Add token_no column to issue_sheet if it doesn't exist
            try:
                cursor.execute("ALTER TABLE issue_sheet ADD COLUMN token_no TEXT")
                self._connection.commit()
                logger.info("Migration: Added token_no column to issue_sheet table")
            except sqlite3.OperationalError:
                pass  # Column already exists
                
            # Create audit_logs table if it doesn't exist
            try:
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS audit_logs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        action TEXT NOT NULL,
                        table_name TEXT NOT NULL,
                        record_id INTEGER,
                        details TEXT,
                        timestamp TEXT
                    )
                """)
                self._connection.commit()
                logger.info("Migration: Ensured audit_logs table exists")
            except Exception as e:
                logger.error(f"Migration: Failed to create audit_logs table: {e}")
        except Exception as e:
            logger.warning(f"Migration check failed: {e}")
            
    def log_activity(self, action: str, table_name: str, record_id: Optional[int], details: str):
        """Log an activity to the audit_logs table"""
        try:
            import datetime
            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.execute_query("""
                INSERT INTO audit_logs (action, table_name, record_id, details, timestamp)
                VALUES (?, ?, ?, ?, ?)
            """, (action, table_name, record_id, details, now))
            logger.info(f"Logged activity: {action} on {table_name} id {record_id}")
        except Exception as e:
            logger.error(f"Failed to log activity: {e}")
    
    def _initialize_database(self):
        """Initialize database with required tables"""
        logger.info("Initializing database schema")
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create chemicals table with complete schema
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS chemicals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sku TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    quantity REAL DEFAULT 0,
                    unit TEXT,
                    location TEXT,
                    batch_no TEXT,
                    supplier TEXT,
                    min_stock REAL DEFAULT 0,
                    max_stock REAL,
                    expiry_date DATE,
                    category TEXT,
                    cas_number TEXT,
                    hazard_class TEXT,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create suppliers table (renamed from vendors) with complete schema
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS suppliers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    contact_person TEXT,
                    phone TEXT,
                    email TEXT,
                    address TEXT,
                    city TEXT,
                    state TEXT,
                    postal_code TEXT,
                    country TEXT DEFAULT 'India',
                    tax_id TEXT,
                    payment_terms TEXT,
                    rating INTEGER,
                    is_active BOOLEAN DEFAULT 1,
                    notes TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create production_lines table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS production_lines (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    description TEXT,
                    created_at TEXT,
                    updated_at TEXT
                )
            """)
            
            # Create checkins table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS checkins (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sku TEXT NOT NULL,
                    name TEXT NOT NULL,
                    vendor TEXT,
                    bill_no TEXT,
                    po_number TEXT,
                    can_quantity REAL,
                    no_of_cans INTEGER,
                    total_quantity REAL,
                    unit TEXT,
                    batch_no TEXT,
                    expiry_date DATE,
                    received_by TEXT,
                    quality_checked BOOLEAN DEFAULT 0,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Add remark column to checkins table if it doesn't exist
            try:
                cursor.execute("ALTER TABLE checkins ADD COLUMN remark TEXT")
                logger.info("Added remark column to checkins table")
            except sqlite3.OperationalError:
                # Column already exists
                pass
            
            # Create issue_sheet table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS issue_sheet (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    issue_number TEXT UNIQUE,
                    checkout_date TEXT,
                    sku TEXT NOT NULL,
                    name TEXT NOT NULL,
                    quantity REAL,
                    unit TEXT,
                    no_of_cans INTEGER,
                    line_name TEXT,
                    issuer_name TEXT,
                    batch_no TEXT,
                    token_no TEXT,
                    created_at TEXT,
                    updated_at TEXT
                )
            """)
            
            # Create audit_logs table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    action TEXT NOT NULL,
                    table_name TEXT NOT NULL,
                    record_id INTEGER,
                    details TEXT,
                    timestamp TEXT
                )
            """)
            
            conn.commit()
            conn.close()
            logger.info("Database schema initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise
    
    def execute_query(self, query: str, params: tuple = ()) -> bool:
        """Execute a query that doesn't return results (INSERT, UPDATE, DELETE)"""
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            logger.debug(f"Query executed: {query}")
            return True
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            if conn:
                conn.rollback()
            raise
    
    def fetch_all(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """Fetch all rows matching the query"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            # Convert to list of dictionaries
            result = [dict(row) for row in rows]
            logger.debug(f"Fetched {len(result)} rows")
            return result
        except Exception as e:
            logger.error(f"Fetch all failed: {e}")
            raise
    
    def fetch_one(self, query: str, params: tuple = ()) -> Optional[Dict[str, Any]]:
        """Fetch a single row matching the query"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)
            row = cursor.fetchone()
            if row:
                result = dict(row)
                logger.debug("Fetched one row")
                return result
            logger.debug("No row found")
            return None
        except Exception as e:
            logger.error(f"Fetch one failed: {e}")
            raise
    
    def close_connection(self):
        """Close database connection"""
        if self._connection:
            self._connection.close()
            self._connection = None
            logger.info("Database connection closed")
    
    def create_backup(self) -> str:
        """Create a backup of the database file"""
        try:
            import shutil
            from datetime import datetime
            
            # Create backups directory if it doesn't exist
            backup_dir = os.path.join(os.path.dirname(self.db_path), "backups")
            os.makedirs(backup_dir, exist_ok=True)
            
            # Create backup filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_filename = f"chemical_inventory_backup_{timestamp}.db"
            backup_path = os.path.join(backup_dir, backup_filename)
            
            # Copy database file to backup location
            shutil.copy2(self.db_path, backup_path)
            
            logger.info(f"Database backup created: {backup_path}")
            return backup_path
        except Exception as e:
            logger.error(f"Failed to create database backup: {e}")
            raise

# Create global instance
db_manager = DatabaseManager()