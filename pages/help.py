"""
Help Page
User guidance and support
"""
import customtkinter as ctk
from modules.ui_components import StandardLabel, StandardButton

class HelpPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None
        self.create_widgets()
        
    def create_widgets(self):
        """Create help widgets"""
        self.frame = ctk.CTkFrame(self.parent)
        
        # Header
        header_frame = ctk.CTkFrame(self.frame)
        header_frame.pack(fill="x", padx=10, pady=10)
        
        title_label = StandardLabel(header_frame, text="Help & Support", font_size=20)
        title_label.pack(pady=10)
        
        # Help content
        content_frame = ctk.CTkFrame(self.frame)
        content_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Quick start guide
        quick_start_frame = ctk.CTkFrame(content_frame)
        quick_start_frame.pack(fill="x", padx=10, pady=5)
        
        quick_start_label = StandardLabel(quick_start_frame, text="Quick Start Guide", font_size=16)
        quick_start_label.pack(pady=5)
        
        quick_start_text = ctk.CTkTextbox(quick_start_frame, height=100)
        quick_start_text.pack(fill="x", padx=5, pady=5)
        quick_start_text.insert("0.0", "1. Add chemicals to inventory\n2. Use Check-In to add stock\n3. Use Issue Sheet to remove stock\n4. Monitor current inventory levels\n5. Generate reports as needed")
        quick_start_text.configure(state="disabled")
        
        # Keyboard shortcuts
        shortcuts_frame = ctk.CTkFrame(content_frame)
        shortcuts_frame.pack(fill="x", padx=10, pady=5)
        
        shortcuts_label = StandardLabel(shortcuts_frame, text="Keyboard Shortcuts", font_size=16)
        shortcuts_label.pack(pady=5)
        
        shortcuts_text = ctk.CTkTextbox(shortcuts_frame, height=150)
        shortcuts_text.pack(fill="x", padx=5, pady=5)
        shortcuts_text.insert("0.0", "Ctrl + N: New entry\nCtrl + S: Save current form\nCtrl + F: Focus search box\nCtrl + P: Print current view\nCtrl + E: Export current view\nCtrl + R: Refresh data\nCtrl + Q: Quick search\nCtrl + H: Show help\nCtrl + ,: Open settings\nF1: Context help\nF5: Refresh page\nEsc: Cancel/Close dialog")
        shortcuts_text.configure(state="disabled")
        
        # FAQ section
        faq_frame = ctk.CTkFrame(content_frame)
        faq_frame.pack(fill="x", padx=10, pady=5)
        
        faq_label = StandardLabel(faq_frame, text="Frequently Asked Questions", font_size=16)
        faq_label.pack(pady=5)
        
        faq_text = ctk.CTkTextbox(faq_frame, height=100)
        faq_text.pack(fill="x", padx=5, pady=5)
        faq_text.insert("0.0", "Q: How do I add a new chemical?\nA: Go to Inventory page and fill in the form\n\nQ: How do I check-in chemicals?\nA: Use the Check-In page to add stock\n\nQ: How do I generate reports?\nA: Use the Reports page to generate various reports")
        faq_text.configure(state="disabled")
        
        # Contact support
        support_frame = ctk.CTkFrame(content_frame)
        support_frame.pack(fill="x", padx=10, pady=20)
        
        support_label = StandardLabel(support_frame, text="Contact Support", font_size=16)
        support_label.pack(pady=5)
        
        support_text = ctk.CTkLabel(support_frame, text="For support, please contact: support@chemicalinventory.com")
        support_text.pack(pady=5)
        
    def show(self):
        """Show the help page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
        
    def hide(self):
        """Hide the help page"""
        if self.frame:
            self.frame.pack_forget()