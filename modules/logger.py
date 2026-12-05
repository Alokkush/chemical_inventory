"""
Logger Module
Handles application logging with different levels and categories
"""
import logging
import os
import sys
from datetime import datetime

def setup_logger(log_level: int = logging.INFO) -> logging.Logger:
    """Setup and return the application logger"""
    # Create logs directory if it doesn't exist
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        app_dir = os.path.dirname(sys.executable)
    else:
        # Running as script
        app_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
    logs_dir = os.path.join(app_dir, "logs")
    os.makedirs(logs_dir, exist_ok=True)
    
    # Create logger
    logger = logging.getLogger("ChemicalInventory")
    logger.setLevel(log_level)
    
    # Prevent adding multiple handlers if logger already exists
    if logger.handlers:
        return logger
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create file handler
    log_file = os.path.join(logs_dir, f"app_{datetime.now().strftime('%Y%m%d')}.log")
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(log_level)
    file_handler.setFormatter(formatter)
    
    # Create console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    
    # Add handlers to logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

def log_user_action(user: str, action: str, module: str, details: str = ""):
    """Log user actions for audit trail"""
    logger = logging.getLogger("ChemicalInventory")
    logger.info(f"USER ACTION - User: {user}, Action: {action}, Module: {module}, Details: {details}")

def log_security_event(event: str, user: str = "", details: str = ""):
    """Log security-related events"""
    logger = logging.getLogger("ChemicalInventory")
    logger.warning(f"SECURITY EVENT - Event: {event}, User: {user}, Details: {details}")

def log_error(error: str, module: str = "", details: str = ""):
    """Log errors"""
    logger = logging.getLogger("ChemicalInventory")
    logger.error(f"ERROR - Module: {module}, Error: {error}, Details: {details}")

def log_database_operation(operation: str, table: str = "", details: str = ""):
    """Log database operations"""
    logger = logging.getLogger("ChemicalInventory")
    logger.info(f"DATABASE OPERATION - Operation: {operation}, Table: {table}, Details: {details}")