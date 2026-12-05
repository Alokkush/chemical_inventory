#!/usr/bin/env python3
"""
Authentication Module
Handles user authentication and authorization
"""
import hashlib
import secrets
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

class AuthManager:
    def __init__(self):
        """Initialize authentication manager"""
        self.current_user = None
        self.session_start = None
        self.session_timeout = 3600  # 1 hour default
        self.users = {}  # In a real app, this would be stored in a database
        self.load_users()
        
    def load_users(self):
        """Load users from storage (in a real app, this would be from a database)"""
        # For demo purposes, create a default admin user
        if not self.users:
            self.users["admin"] = {
                "password_hash": self.hash_password("admin123"),
                "salt": "default_salt",
                "role": "Admin",
                "last_login": None,
                "failed_attempts": 0,
                "locked": False
            }
            
    def hash_password(self, password: str, salt: Optional[str] = None) -> tuple:
        """Hash a password with salt"""
        if salt is None:
            salt = secrets.token_hex(16)
            
        password_hash = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt.encode('utf-8'),
            100000  # iterations
        )
        return salt, password_hash.hex()
        
    def verify_password(self, username: str, password: str) -> bool:
        """Verify a password against stored hash"""
        if username not in self.users:
            return False
            
        user = self.users[username]
        if user["locked"]:
            return False
            
        salt = user["salt"]
        _, password_hash = self.hash_password(password, salt)
        
        if password_hash == user["password_hash"]:
            # Reset failed attempts on successful login
            user["failed_attempts"] = 0
            user["last_login"] = datetime.now()
            return True
        else:
            # Increment failed attempts
            user["failed_attempts"] += 1
            if user["failed_attempts"] >= 5:
                user["locked"] = True
            return False
            
    def login(self, username: str, password: str) -> bool:
        """Authenticate user login"""
        if self.verify_password(username, password):
            self.current_user = username
            self.session_start = datetime.now()
            logging.info(f"User {username} logged in successfully")
            return True
        else:
            logging.warning(f"Failed login attempt for user {username}")
            return False
            
    def logout(self):
        """Logout current user"""
        if self.current_user:
            logging.info(f"User {self.current_user} logged out")
            self.current_user = None
            self.session_start = None
            
    def is_authenticated(self) -> bool:
        """Check if user is authenticated"""
        if not self.current_user or not self.session_start:
            return False
            
        # Check session timeout
        elapsed = datetime.now() - self.session_start
        if elapsed.total_seconds() > self.session_timeout:
            self.logout()
            return False
            
        return True
        
    def get_current_user(self) -> Optional[str]:
        """Get current authenticated user"""
        return self.current_user if self.is_authenticated() else None
        
    def get_user_role(self, username: Optional[str] = None) -> Optional[str]:
        """Get user role"""
        if username is None:
            username = self.current_user
            
        if username and username in self.users:
            return self.users[username]["role"]
        return None
        
    def has_permission(self, required_role: str) -> bool:
        """Check if current user has required permission"""
        user_role = self.get_user_role()
        if not user_role:
            return False
            
        # Role hierarchy (higher roles include lower role permissions)
        role_hierarchy = {
            "Viewer": 1,
            "Operator": 2,
            "Manager": 3,
            "Admin": 4
        }
        
        user_level = role_hierarchy.get(user_role, 0)
        required_level = role_hierarchy.get(required_role, 0)
        
        return user_level >= required_level
        
    def change_password(self, username: str, old_password: str, new_password: str) -> bool:
        """Change user password"""
        if not self.verify_password(username, old_password):
            return False
            
        # Hash new password
        salt, password_hash = self.hash_password(new_password)
        
        # Update user record
        self.users[username]["salt"] = salt
        self.users[username]["password_hash"] = password_hash
        
        return True
        
    def create_user(self, username: str, password: str, role: str = "Viewer") -> bool:
        """Create a new user (Admin only)"""
        if self.current_user and not self.has_permission("Admin"):
            return False
            
        if username in self.users:
            return False  # User already exists
            
        # Hash password
        salt, password_hash = self.hash_password(password)
        
        # Create user record
        self.users[username] = {
            "password_hash": password_hash,
            "salt": salt,
            "role": role,
            "last_login": None,
            "failed_attempts": 0,
            "locked": False
        }
        
        return True
        
    def reset_failed_attempts(self, username: str):
        """Reset failed login attempts"""
        if username in self.users:
            self.users[username]["failed_attempts"] = 0
            self.users[username]["locked"] = False

# Global instance
auth_manager = AuthManager()