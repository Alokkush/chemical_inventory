"""
Backup Page
Data protection and recovery
"""
import customtkinter as ctk
from modules.ui_components import StandardLabel, StandardButton
from modules.db_manager import db_manager
import os

class BackupPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None
        self.create_widgets()
        
    def create_widgets(self):
        """Create backup widgets"""
        self.frame = ctk.CTkFrame(self.parent)
        
        # Header
        header_frame = ctk.CTkFrame(self.frame)
        header_frame.pack(fill="x", padx=10, pady=10)
        
        title_label = StandardLabel(header_frame, text="Backup Management", font_size=20)
        title_label.pack(pady=10)
        
        # Backup options
        backup_frame = ctk.CTkFrame(self.frame)
        backup_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Create backup
        create_backup_frame = ctk.CTkFrame(backup_frame)
        create_backup_frame.pack(fill="x", padx=10, pady=5)
        
        backup_label = StandardLabel(create_backup_frame, text="Create Backup", font_size=16)
        backup_label.pack(side="left", padx=5)
        
        backup_button = StandardButton(create_backup_frame, text="Backup Now", command=self.create_backup)
        backup_button.pack(side="right", padx=5)
        
        # Restore backup
        restore_backup_frame = ctk.CTkFrame(backup_frame)
        restore_backup_frame.pack(fill="x", padx=10, pady=5)
        
        restore_label = StandardLabel(restore_backup_frame, text="Restore Backup", font_size=16)
        restore_label.pack(side="left", padx=5)
        
        restore_button = StandardButton(restore_backup_frame, text="Restore", command=self.restore_backup)
        restore_button.pack(side="right", padx=5)
        
        # Backup location
        location_frame = ctk.CTkFrame(backup_frame)
        location_frame.pack(fill="x", padx=10, pady=20)
        
        location_label = StandardLabel(location_frame, text="Backup Location:", font_size=14)
        location_label.pack(side="left", padx=5)
        
        # Get backup directory
        backup_dir = os.path.join(os.path.dirname(db_manager.db_path), "backups")
        location_value = StandardLabel(location_frame, text=backup_dir)
        location_value.pack(side="left", padx=5)
        
    def create_backup(self):
        """Create a database backup"""
        try:
            backup_path = db_manager.create_backup()
            print(f"Backup created successfully: {backup_path}")
        except Exception as e:
            print(f"Error creating backup: {e}")
            
    def restore_backup(self):
        """Restore database from backup"""
        print("Restore backup functionality would be implemented here")
        # In a full implementation, this would show a file dialog to select a backup
        # and then restore the database from that backup
        
    def show(self):
        """Show the backup page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
        
    def hide(self):
        """Hide the backup page"""
        if self.frame:
            self.frame.pack_forget()