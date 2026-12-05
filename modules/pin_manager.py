#!/usr/bin/env python3
"""
PIN Manager Module
Handles PIN authentication for the application
"""
import customtkinter as ctk
from typing import Optional, Callable
from modules.config import config_manager
import logging

logger = logging.getLogger(__name__)

class PINManager:
    def __init__(self):
        """Initialize PIN manager"""
        self.config = config_manager
        self.pin_attempts = 0
        self.max_attempts = 3
        
    def is_pin_enabled(self) -> bool:
        """Check if PIN authentication is enabled"""
        return self.config.get("security.pin_enabled", True)
        
    def get_pin(self) -> str:
        """Get the current PIN code"""
        return self.config.get("security.pin_code", "1234")
        
    def set_pin(self, pin: str):
        """Set a new PIN code"""
        if isinstance(pin, str) and pin.isdigit() and len(pin) == 4:
            self.config.set("security.pin_code", pin)
            logger.info("PIN code updated successfully")
            return True
        else:
            logger.error("Invalid PIN format. PIN must be a 4-digit number.")
            return False
            
    def verify_pin(self, entered_pin: str) -> bool:
        """Verify entered PIN against stored PIN"""
        if not self.is_pin_enabled():
            return True
            
        if not isinstance(entered_pin, str) or not entered_pin.isdigit() or len(entered_pin) != 4:
            self.pin_attempts += 1
            logger.warning(f"Invalid PIN format attempt {self.pin_attempts}/{self.max_attempts}")
            return False
            
        if entered_pin == self.get_pin():
            self.pin_attempts = 0  # Reset attempts on successful entry
            logger.info("PIN verification successful")
            return True
        else:
            self.pin_attempts += 1
            logger.warning(f"Incorrect PIN attempt {self.pin_attempts}/{self.max_attempts}")
            return False
            
    def is_locked(self) -> bool:
        """Check if PIN authentication is locked due to too many failed attempts"""
        return self.pin_attempts >= self.max_attempts
        
    def reset_attempts(self):
        """Reset failed PIN attempts"""
        self.pin_attempts = 0
        
    def enable_pin(self):
        """Enable PIN authentication"""
        self.config.set("security.pin_enabled", True)
        logger.info("PIN authentication enabled")
        
    def disable_pin(self):
        """Disable PIN authentication"""
        self.config.set("security.pin_enabled", False)
        logger.info("PIN authentication disabled")


# Global instance
pin_manager = PINManager()