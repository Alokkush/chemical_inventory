"""
Settings Page
Application configuration
"""
import customtkinter as ctk
from modules.ui_components import StandardLabel, StandardEntry, StandardButton, DropdownMenu
from modules.config import config_manager

class SettingsPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None
        self.create_widgets()
        self.load_settings()
        
    def create_widgets(self):
        """Create settings widgets"""
        self.frame = ctk.CTkFrame(self.parent)
        
        # Header
        header_frame = ctk.CTkFrame(self.frame)
        header_frame.pack(fill="x", padx=10, pady=10)
        
        title_label = StandardLabel(header_frame, text="Application Settings", font_size=20)
        title_label.pack(pady=10)
        
        # Settings categories
        settings_frame = ctk.CTkFrame(self.frame)
        settings_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Appearance settings
        appearance_frame = ctk.CTkFrame(settings_frame)
        appearance_frame.pack(fill="x", padx=10, pady=5)
        
        appearance_label = StandardLabel(appearance_frame, text="Appearance", font_size=16)
        appearance_label.pack(pady=5)
        
        # Theme
        theme_frame = ctk.CTkFrame(appearance_frame)
        theme_frame.pack(fill="x", pady=2)
        StandardLabel(theme_frame, text="Theme:").pack(side="left", padx=5)
        self.theme_combo = DropdownMenu(theme_frame, values=["blue", "green", "dark-blue"])
        self.theme_combo.pack(side="left", padx=5)
        
        # Font size
        font_frame = ctk.CTkFrame(appearance_frame)
        font_frame.pack(fill="x", pady=2)
        StandardLabel(font_frame, text="Font Size:").pack(side="left", padx=5)
        self.font_entry = StandardEntry(font_frame)
        self.font_entry.pack(side="left", padx=5)
        
        # Behavior settings
        behavior_frame = ctk.CTkFrame(settings_frame)
        behavior_frame.pack(fill="x", padx=10, pady=5)
        
        behavior_label = StandardLabel(behavior_frame, text="Behavior", font_size=16)
        behavior_label.pack(pady=5)
        
        # Auto save
        auto_save_frame = ctk.CTkFrame(behavior_frame)
        auto_save_frame.pack(fill="x", pady=2)
        StandardLabel(auto_save_frame, text="Auto Save:").pack(side="left", padx=5)
        self.auto_save_var = ctk.BooleanVar()
        self.auto_save_check = ctk.CTkCheckBox(auto_save_frame, text="", variable=self.auto_save_var)
        self.auto_save_check.pack(side="left", padx=5)
        
        # Save interval
        interval_frame = ctk.CTkFrame(behavior_frame)
        interval_frame.pack(fill="x", pady=2)
        StandardLabel(interval_frame, text="Save Interval (seconds):").pack(side="left", padx=5)
        self.interval_entry = StandardEntry(interval_frame)
        self.interval_entry.pack(side="left", padx=5)
        
        # Backup settings
        backup_frame = ctk.CTkFrame(settings_frame)
        backup_frame.pack(fill="x", padx=10, pady=5)
        
        backup_label = StandardLabel(backup_frame, text="Backup", font_size=16)
        backup_label.pack(pady=5)
        
        # Auto backup
        auto_backup_frame = ctk.CTkFrame(backup_frame)
        auto_backup_frame.pack(fill="x", pady=2)
        StandardLabel(auto_backup_frame, text="Auto Backup:").pack(side="left", padx=5)
        self.auto_backup_var = ctk.BooleanVar()
        self.auto_backup_check = ctk.CTkCheckBox(auto_backup_frame, text="", variable=self.auto_backup_var)
        self.auto_backup_check.pack(side="left", padx=5)
        
        # PIN Security settings
        pin_frame = ctk.CTkFrame(settings_frame)
        pin_frame.pack(fill="x", padx=10, pady=5)
        
        pin_label = StandardLabel(pin_frame, text="PIN Security", font_size=16)
        pin_label.pack(pady=5)
        
        # PIN enabled
        pin_enabled_frame = ctk.CTkFrame(pin_frame)
        pin_enabled_frame.pack(fill="x", pady=2)
        StandardLabel(pin_enabled_frame, text="Enable PIN:").pack(side="left", padx=5)
        self.pin_enabled_var = ctk.BooleanVar()
        self.pin_enabled_check = ctk.CTkCheckBox(pin_enabled_frame, text="", variable=self.pin_enabled_var)
        self.pin_enabled_check.pack(side="left", padx=5)
        
        # PIN code
        pin_code_frame = ctk.CTkFrame(pin_frame)
        pin_code_frame.pack(fill="x", pady=2)
        StandardLabel(pin_code_frame, text="PIN Code:").pack(side="left", padx=5)
        self.pin_entry = StandardEntry(pin_code_frame, show="*")
        self.pin_entry.pack(side="left", padx=5)
        
        # Buttons
        button_frame = ctk.CTkFrame(settings_frame)
        button_frame.pack(fill="x", padx=10, pady=20)
        
        save_button = StandardButton(button_frame, text="Save Settings", command=self.save_settings)
        save_button.pack(side="left", padx=5)
        
        reset_button = StandardButton(button_frame, text="Reset to Defaults", command=self.reset_settings)
        reset_button.pack(side="left", padx=5)
        
    def load_settings(self):
        """Load settings from configuration"""
        # Appearance
        self.theme_combo.set(config_manager.get("appearance.theme", "blue"))
        self.font_entry.delete(0, "end")
        self.font_entry.insert(0, str(config_manager.get("appearance.font_size", 12)))
        
        # Behavior
        self.auto_save_var.set(config_manager.get("behavior.auto_save", True))
        self.interval_entry.delete(0, "end")
        self.interval_entry.insert(0, str(config_manager.get("behavior.save_interval", 300)))
        
        # Backup
        self.auto_backup_var.set(config_manager.get("backup.auto_backup", True))
        
        # PIN Security
        self.pin_enabled_var.set(config_manager.get("security.pin_enabled", True))
        self.pin_entry.delete(0, "end")
        self.pin_entry.insert(0, config_manager.get("security.pin_code", "1234"))
        
    def save_settings(self):
        """Save settings to configuration"""
        try:
            # Appearance
            config_manager.set("appearance.theme", self.theme_combo.get())
            config_manager.set("appearance.font_size", int(self.font_entry.get()))
            
            # Behavior
            config_manager.set("behavior.auto_save", self.auto_save_var.get())
            config_manager.set("behavior.save_interval", int(self.interval_entry.get()))
            
            # Backup
            config_manager.set("backup.auto_backup", self.auto_backup_var.get())
            
            # PIN Security
            config_manager.set("security.pin_enabled", self.pin_enabled_var.get())
            pin_code = self.pin_entry.get()
            if pin_code.isdigit() and len(pin_code) == 4:
                config_manager.set("security.pin_code", pin_code)
            
            print("Settings saved successfully")
        except Exception as e:
            print(f"Error saving settings: {e}")
            
    def reset_settings(self):
        """Reset settings to defaults"""
        config_manager.reset_to_defaults()
        self.load_settings()
        print("Settings reset to defaults")
        
    def show(self):
        """Show the settings page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
        
    def hide(self):
        """Hide the settings page"""
        if self.frame:
            self.frame.pack_forget()