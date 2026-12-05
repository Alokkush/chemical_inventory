#!/usr/bin/env python3
"""
Configuration Manager Module
Handles application settings and preferences
"""
import json
import os
import sys
import logging
from typing import Any, Dict, Optional

class ConfigManager:
    def __init__(self, config_path: Optional[str] = None):
        """Initialize configuration manager"""
        if config_path is None:
            # Use sys.frozen detection for packaged apps
            if getattr(sys, 'frozen', False):
                # Running as compiled executable
                app_dir = os.path.dirname(sys.executable)
            else:
                # Running as script
                app_dir = os.path.dirname(os.path.abspath(__file__))
            
            config_path = os.path.join(app_dir, "app_settings.json")
            
        self.config_path = config_path
        self.config = {}
        self.default_config = {
            "appearance": {
                "mode": "System",
                "theme": "blue",
                "font_size": 12,
                "table_font_size": 11
            },
            "behavior": {
                "confirm_delete": True,
                "show_tooltips": True,
                "auto_save": True,
                "save_interval": 300
            },
            "backup": {
                "auto_backup": True,
                "backup_interval": 7,
                "max_backups": 10,
                "compression": True
            },
            "notifications": {
                "low_stock_alert": True,
                "expiry_warning_days": 30,
                "email_notifications": False
            },
            "security": {
                "session_timeout": 3600,
                "password_expiry_days": 90,
                "min_password_length": 8,
                "pin_enabled": True,
                "pin_code": "1234"
            }
        }
        self.load_config()
        # Only validate config once during initialization
        # self.validate_config()
        
    def load_config(self):
        """Load configuration from file"""
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r') as f:
                    self.config = json.load(f)
                logging.info("Configuration loaded successfully")
            else:
                # Use default config if file doesn't exist
                self.config = self.default_config.copy()
                self.save_config()
                logging.info("Default configuration created")
        except Exception as e:
            logging.error(f"Error loading configuration: {str(e)}")
            # Fall back to default config
            self.config = self.default_config.copy()
            
    def save_config(self):
        """Save configuration to file"""
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
            
            with open(self.config_path, 'w') as f:
                json.dump(self.config, f, indent=4)
            logging.info("Configuration saved successfully")
        except Exception as e:
            logging.error(f"Error saving configuration: {str(e)}")
            
    def get(self, key_path: str, default: Any = None) -> Any:
        """Get configuration value using dot notation (e.g., 'appearance.theme')"""
        keys = key_path.split('.')
        value = self.config
        
        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return default if default is not None else self._get_default(key_path)
            
    def _get_default(self, key_path: str) -> Any:
        """Get default value for a configuration key"""
        keys = key_path.split('.')
        value = self.default_config
        
        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return None
            
    def set(self, key_path: str, value: Any):
        """Set configuration value using dot notation"""
        keys = key_path.split('.')
        config = self.config
        
        # Navigate to the parent of the target key
        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]
            
        # Set the value
        config[keys[-1]] = value
        self.save_config()
        
    def reset_to_defaults(self):
        """Reset configuration to default values"""
        self.config = self.default_config.copy()
        self.save_config()
        
    def validate_config(self):
        """Validate configuration values"""
        # Validate appearance settings
        if self.get("appearance.mode") not in ["System", "Light", "Dark"]:
            self.set("appearance.mode", "System")
            
        if self.get("appearance.theme") not in ["blue", "green", "dark-blue"]:
            self.set("appearance.theme", "blue")
            
        # Validate numeric values
        font_size = self.get("appearance.font_size")
        if not isinstance(font_size, (int, float)) or font_size < 8 or font_size > 24:
            self.set("appearance.font_size", 12)
            
        table_font_size = self.get("appearance.table_font_size")
        if not isinstance(table_font_size, (int, float)) or table_font_size < 8 or table_font_size > 24:
            self.set("appearance.table_font_size", 11)
            
        # Validate behavior settings
        save_interval = self.get("behavior.save_interval")
        if not isinstance(save_interval, int) or save_interval < 30:
            self.set("behavior.save_interval", 300)
            
        # Validate backup settings
        backup_interval = self.get("backup.backup_interval")
        if not isinstance(backup_interval, int) or backup_interval < 1:
            self.set("backup.backup_interval", 7)
            
        max_backups = self.get("backup.max_backups")
        if not isinstance(max_backups, int) or max_backups < 1:
            self.set("backup.max_backups", 10)
            
        # Validate notification settings
        expiry_warning_days = self.get("notifications.expiry_warning_days")
        if not isinstance(expiry_warning_days, int) or expiry_warning_days < 1:
            self.set("notifications.expiry_warning_days", 30)
            
        # Validate security settings
        session_timeout = self.get("security.session_timeout")
        if not isinstance(session_timeout, int) or session_timeout < 60:
            self.set("security.session_timeout", 3600)
            
        password_expiry_days = self.get("security.password_expiry_days")
        if not isinstance(password_expiry_days, int) or password_expiry_days < 1:
            self.set("security.password_expiry_days", 90)
            
        min_password_length = self.get("security.min_password_length")
        if not isinstance(min_password_length, int) or min_password_length < 4:
            self.set("security.min_password_length", 8)
            
        # Validate PIN settings
        pin_enabled = self.get("security.pin_enabled")
        if not isinstance(pin_enabled, bool):
            self.set("security.pin_enabled", True)
            
        pin_code = self.get("security.pin_code")
        if not isinstance(pin_code, str) or not pin_code.isdigit() or len(pin_code) != 4:
            self.set("security.pin_code", "1234")

# Global instance
config_manager = ConfigManager()