"""
About Page
Application information
"""
import customtkinter as ctk
from modules.ui_components import StandardLabel, StandardButton

class AboutPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None
        self.create_widgets()
        
    def create_widgets(self):
        """Create about widgets"""
        self.frame = ctk.CTkFrame(self.parent)
        self.frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        header_frame = ctk.CTkFrame(self.frame)
        header_frame.pack(fill="x", padx=15, pady=15)
        
        title_label = StandardLabel(header_frame, text="About Chemical Inventory System", font_size=22)
        title_label.pack(pady=15)
        
        # Application information
        info_frame = ctk.CTkFrame(self.frame)
        info_frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Application name
        name_label = StandardLabel(info_frame, text="Chemical Inventory Management System", font_size=20)
        name_label.pack(pady=15)
        
        # Version
        version_label = StandardLabel(info_frame, text="Version: 1.0.0")
        version_label.pack(pady=5)
        
        # Description
        desc_text = ctk.CTkTextbox(info_frame, height=120, corner_radius=10)
        desc_text.pack(fill="x", padx=25, pady=15)
        desc_text.insert("0.0", "A comprehensive desktop application designed for Krishna Industries to manage chemical inventory, supplier relationships, production operations, and analytics. Built with Python and CustomTkinter, it provides an intuitive, modern interface for tracking stock levels, managing operations, and generating insights.")
        desc_text.configure(state="disabled")
        
        # Developer information
        developer_frame = ctk.CTkFrame(info_frame)
        developer_frame.pack(fill="x", padx=25, pady=15)
        
        developer_title = StandardLabel(developer_frame, text="Developer Information", font_size=16, bold=True)
        developer_title.pack(pady=(10, 5))
        
        developer_label = StandardLabel(developer_frame, text="Developed by: Alok Kushwaha", font_size=14)
        developer_label.pack(pady=5)
        
        mobile_label = StandardLabel(developer_frame, text="Mobile Number: +91 86000 64212", font_size=14)
        mobile_label.pack(pady=5)
        
        # License information
        license_frame = ctk.CTkFrame(info_frame)
        license_frame.pack(fill="x", padx=25, pady=15)
        
        license_label = StandardLabel(license_frame, text="License: Proprietary Software", font_size=14)
        license_label.pack(pady=5)
        
        # Copyright
        copyright_label = StandardLabel(info_frame, text="Copyright (C) 2025 Krishna Industries. All rights reserved.", font_size=12)
        copyright_label.pack(pady=20)
        
    def show(self):
        """Show the about page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
        
    def hide(self):
        """Hide the about page"""
        if self.frame:
            self.frame.pack_forget()