#!/usr/bin/env python3
"""
Chemical Inventory Management System
Professional inventory tracking for chemical storage and usage
"""
import os
import sys
import json
import logging
from datetime import datetime

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk

# Import core modules
from modules.db_manager import DatabaseManager
from modules.config import ConfigManager
from modules.logger import setup_logger
from modules.auth import AuthManager
from modules.pin_manager import PINManager

# Import pages
from pages.dashboard import DashboardPage
from pages.inventory import InventoryPage
from pages.add_chemical import AddChemicalPage
from pages.edit_chemical import EditChemicalPage
from pages.suppliers import SuppliersPage
from pages.add_supplier import AddSupplierPage
from pages.edit_supplier import EditSupplierPage
from pages.line_management import LineManagementPage
from pages.add_line import AddLinePage
from pages.edit_line import EditLinePage
from pages.checkin import CheckinPage
from pages.issue_sheet import IssueSheetPage
from pages.add_issue import AddIssuePage
from pages.edit_issue import EditIssuePage
from pages.current_inventory import CurrentInventoryPage
from pages.financial_year_reset import FinancialYearResetPage


def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(os.path.dirname(__file__))
    return os.path.join(base_path, relative_path)


class ChemicalInventoryApp:
    def __init__(self):
        # Initialize configuration and logging first
        self.config = ConfigManager()
        self.logger = setup_logger()
        self.auth_manager = AuthManager()
        self.pin_manager = PINManager()
        
        # Setup appearance
        ctk.set_appearance_mode(self.config.get("appearance.mode", "Light"))
        ctk.set_default_color_theme(self.config.get("appearance.theme", "blue"))
        
        # Create main window
        self.root = ctk.CTk()
        self.root.title("Chemical Inventory Management System")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 600)
        
        # Set window icon
        try:
            icon_path = resource_path("logo.ico")
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except Exception as e:
            print(f"Failed to set window icon: {e}")
        
        # Configure grid weight for responsiveness
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=1)
        
        # Initialize pages dictionary
        self.pages = {}
        self.current_page = None
        self.nav_buttons = {}  # Initialize nav_buttons dictionary
        
        # Sidebar state tracking
        self.sidebar_visible = True
        
        # PIN entry frame (initially None)
        self.pin_frame = None
        self.pin_entry = None
        self.pin_error_label = None
        
        # Check PIN before setting up UI
        if self.pin_manager.is_pin_enabled():
            self._show_pin_entry()
        else:
            self._setup_ui()
        
    def _show_pin_entry(self):
        """Show PIN entry interface within the main application window"""
        # Hide any existing UI
        if hasattr(self, 'sidebar_frame') and self.sidebar_frame:
            self.sidebar_frame.grid_forget()
        if hasattr(self, 'main_frame') and self.main_frame:
            self.main_frame.grid_forget()
            
        # Create PIN entry frame in the main window
        self.pin_frame = ctk.CTkFrame(self.root)
        self.pin_frame.grid(row=0, column=0, columnspan=2, sticky="nsew")
        self.pin_frame.grid_rowconfigure(0, weight=1)
        self.pin_frame.grid_columnconfigure(0, weight=1)
        
        # Center frame for PIN entry
        center_frame = ctk.CTkFrame(self.pin_frame)
        center_frame.pack(expand=True)
        
        # Title
        title_label = ctk.CTkLabel(center_frame, text="Enter PIN Code", font=ctk.CTkFont(size=20, weight="bold"))
        title_label.pack(pady=(20, 30))
        
        # PIN entry
        self.pin_entry = ctk.CTkEntry(center_frame, show="*", width=200, font=ctk.CTkFont(size=16), justify="center")
        self.pin_entry.pack(pady=10)
        self.pin_entry.focus()
        
        # Error label
        self.pin_error_label = ctk.CTkLabel(center_frame, text="", text_color="red")
        self.pin_error_label.pack(pady=5)
        
        # Buttons frame
        button_frame = ctk.CTkFrame(center_frame, fg_color="transparent")
        button_frame.pack(pady=20)
        
        # Verify button
        verify_btn = ctk.CTkButton(button_frame, text="Verify", command=self._verify_pin)
        verify_btn.pack(side="left", padx=5)
        
        # Cancel button
        cancel_btn = ctk.CTkButton(button_frame, text="Cancel", command=self._cancel_pin)
        cancel_btn.pack(side="left", padx=5)
        
        # Bind Enter key
        self.pin_entry.bind("<Return>", lambda e: self._verify_pin())
        
    def _verify_pin(self):
        """Verify the entered PIN"""
        if not self.pin_entry:
            return
            
        entered_pin = self.pin_entry.get()
        
        if self.pin_manager.is_locked():
            if self.pin_error_label:
                self.pin_error_label.configure(text="Too many failed attempts. Contact administrator.")
            return
            
        if self.pin_manager.verify_pin(entered_pin):
            # Hide PIN frame and show main UI
            if self.pin_frame:
                self.pin_frame.grid_forget()
            self._setup_ui()
        else:
            if self.pin_error_label:
                if self.pin_manager.is_locked():
                    self.pin_error_label.configure(text="Too many failed attempts. Contact administrator.")
                else:
                    remaining = self.pin_manager.max_attempts - self.pin_manager.pin_attempts
                    self.pin_error_label.configure(text=f"Incorrect PIN. {remaining} attempts remaining.")
            if self.pin_entry:
                self.pin_entry.delete(0, "end")
            
    def _cancel_pin(self):
        """Cancel PIN entry"""
        # For now, we'll just clear the entry
        if self.pin_entry:
            self.pin_entry.delete(0, "end")
        
    def _setup_ui(self):
        """Setup the UI after PIN verification"""
        # Setup UI
        self.setup_navigation()
        self.setup_main_content()
        
        # Create persistent toggle buttons
        self._create_persistent_toggle_buttons()
        
        # Load initial page
        self.show_page("dashboard")
        
    def setup_navigation(self):
        """Setup the navigation sidebar with structured and properly placed buttons"""
        # Main sidebar frame
        self.sidebar_frame = ctk.CTkFrame(self.root, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, rowspan=4, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(0, weight=1)  # Allow vertical expansion
        
        # Create a scrollable frame for the navigation content
        self.nav_scrollable_frame = ctk.CTkScrollableFrame(self.sidebar_frame, fg_color="transparent")
        self.nav_scrollable_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Logo/Title section with improved layout
        logo_frame = ctk.CTkFrame(self.nav_scrollable_frame, fg_color="transparent")
        logo_frame.pack(padx=10, pady=(10, 5), fill="x")
        
        # Application title with improved styling
        self.logo_label = ctk.CTkLabel(logo_frame, text="Chemical Inventory",
                                      font=ctk.CTkFont(size=18, weight="bold"))
        self.logo_label.pack(side="left", pady=5, padx=(5, 0))
        
        # Toggle button for sidebar with improved positioning and sizing
        self.toggle_button = ctk.CTkButton(
            logo_frame,
            text="←",
            command=self.toggle_sidebar,
            width=32,
            height=32,
            fg_color="transparent",
            border_width=1,
            text_color=("gray10", "gray90"),
            hover_color=("gray70", "gray30"),
            corner_radius=6
        )
        self.toggle_button.pack(side="right", padx=5, pady=5, fill="none")
        
        # Improved separator
        separator = ctk.CTkFrame(self.nav_scrollable_frame, height=2, fg_color=("gray80", "gray20"))
        separator.pack(fill="x", padx=10, pady=5)
        
        # Navigation section title with improved styling
        nav_title = ctk.CTkLabel(self.nav_scrollable_frame, text="NAVIGATION", 
                                font=ctk.CTkFont(size=12, weight="bold"),
                                anchor="w")
        nav_title.pack(padx=15, pady=(8, 3), anchor="w")
        
        # Main navigation items with optimized spacing
        nav_items = [
            ("dashboard", "📊 Dashboard"),
            ("inventory", "🧪 Chemical Inventory"),
            ("checkin", "📥 Check-In Records"),
            ("issue_sheet", "📤 Issue Sheet"),
            ("suppliers", "🏭 Suppliers"),
            ("lines", "🔧 Production Lines"),
            ("current_inventory", "📦 Current Inventory")
        ]
        
        # Add navigation buttons with improved styling
        for page_name, label in nav_items:
            btn = ctk.CTkButton(
                self.nav_scrollable_frame,
                text=label,
                command=lambda p=page_name: self.show_page(p),
                fg_color="transparent",
                border_width=1,
                text_color=("gray10", "gray90"),
                hover_color=("gray70", "gray30"),
                height=32,
                corner_radius=6,
                font=ctk.CTkFont(size=13)
            )
            btn.pack(padx=10, pady=2, fill="x")
            self.nav_buttons[page_name] = btn
        
        # Reports section title
        reports_title = ctk.CTkLabel(self.nav_scrollable_frame, text="REPORTS", 
                                    font=ctk.CTkFont(size=12, weight="bold"),
                                    anchor="w")
        reports_title.pack(padx=15, pady=(8, 3), anchor="w")
        
        # Reports navigation buttons
        reports_items = [
            ("reports", "📈 Reports"),
            ("monthly_report", "📅 Monthly Report"),
            ("line_wise_report", "📋 Line Wise Report"),
            ("supplier_pivot", "🔄 Supplier Pivot"),
            ("date_wise_report", "📅 Date Wise Report"),
            ("activity_logs", "📝 Activity Logs")
        ]
        
        # Add reports buttons
        for page_name, label in reports_items:
            btn = ctk.CTkButton(
                self.nav_scrollable_frame,
                text=label,
                command=lambda p=page_name: self.show_page(p),
                fg_color="transparent",
                border_width=1,
                text_color=("gray10", "gray90"),
                hover_color=("gray70", "gray30"),
                height=32,
                corner_radius=6,
                font=ctk.CTkFont(size=13)
            )
            btn.pack(padx=10, pady=2, fill="x")
            self.nav_buttons[page_name] = btn
        
        # Settings section title
        settings_title = ctk.CTkLabel(self.nav_scrollable_frame, text="SETTINGS", 
                                     font=ctk.CTkFont(size=12, weight="bold"),
                                     anchor="w")
        settings_title.pack(padx=15, pady=(8, 3), anchor="w")
        
        # Settings navigation buttons
        settings_items = [
            ("settings", "⚙️ Settings"),
            ("backup", "💾 Backup"),
            ("financial_year_reset", "🔄 Financial Year Reset"),
            ("help", "❓ Help"),
            ("about", "ℹ️ About")
        ]
        
        # Add settings buttons
        for page_name, label in settings_items:
            btn = ctk.CTkButton(
                self.nav_scrollable_frame,
                text=label,
                command=lambda p=page_name: self.show_page(p),
                fg_color="transparent",
                border_width=1,
                text_color=("gray10", "gray90"),
                hover_color=("gray70", "gray30"),
                height=32,
                corner_radius=6,
                font=ctk.CTkFont(size=13)
            )
            btn.pack(padx=10, pady=2, fill="x")
            self.nav_buttons[page_name] = btn
        
        # Appearance mode switch at the bottom with improved layout
        appearance_frame = ctk.CTkFrame(self.nav_scrollable_frame, fg_color="transparent")
        appearance_frame.pack(padx=10, pady=(10, 15), fill="x", side="bottom")
        
        self.appearance_mode_label = ctk.CTkLabel(appearance_frame, text="Appearance Mode:", 
                                                 font=ctk.CTkFont(size=12), anchor="w")
        self.appearance_mode_label.pack(pady=(0, 3))
        
        self.appearance_mode_optionemenu = ctk.CTkOptionMenu(appearance_frame, 
                                                            values=["Light", "Dark", "System"],
                                                            command=self.change_appearance_mode_event,
                                                            width=160,
                                                            height=28,
                                                            font=ctk.CTkFont(size=12),
                                                            dropdown_font=ctk.CTkFont(size=12))
        self.appearance_mode_optionemenu.pack()
        
    def setup_main_content(self):
        """Setup the main content area"""
        self.main_frame = ctk.CTkFrame(self.root, corner_radius=0)
        self.main_frame.grid(row=0, column=1, rowspan=4, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)
        
    def change_appearance_mode_event(self, new_appearance_mode: str):
        """Handle appearance mode change"""
        ctk.set_appearance_mode(new_appearance_mode)
        # Save preference
        self.config.set("appearance.mode", new_appearance_mode)
        self.config.save_config()
        
    def _create_persistent_toggle_buttons(self):
        """Create persistent toggle buttons that are always available"""
        # Create sidebar toggle button
        self.sidebar_toggle_button = ctk.CTkButton(
            self.root,
            text="←",
            command=self.toggle_sidebar,
            width=32,
            height=32,
            fg_color="transparent",
            border_width=1,
            text_color=("gray10", "gray90"),
            hover_color=("gray70", "gray30"),
            corner_radius=6
        )
        # Position it initially in the sidebar
        self.sidebar_toggle_button.place(x=160, y=15)
        
        # Initialize main toggle button as None
        self.main_toggle_button = None
        
    def toggle_sidebar(self):
        """Toggle the visibility of the navigation sidebar with proper space reclamation"""
        if self.sidebar_visible:
            # Hide the sidebar completely and reclaim space
            self.sidebar_frame.grid_remove()
            # Update main content to take full width
            self.main_frame.grid(column=0, columnspan=2, sticky="nsew")
            # Move toggle button to main content area
            self.sidebar_toggle_button.configure(text="→")
            self.sidebar_toggle_button.place(x=10, y=10)
            self.sidebar_toggle_button.lift()
            self.sidebar_visible = False
        else:
            # Show the sidebar and restore main content position
            self.sidebar_frame.grid(row=0, column=0, rowspan=4, sticky="nsew")
            # Update main content to original position
            self.main_frame.grid(column=1, columnspan=1, sticky="nsew")
            # Move toggle button back to sidebar
            self.sidebar_toggle_button.configure(text="←")
            self.sidebar_toggle_button.place(x=160, y=15)
            self.sidebar_toggle_button.lift()
            self.sidebar_visible = True
            
    def _ensure_button_visibility(self):
        """Ensure the main toggle button remains visible"""
        if hasattr(self, 'main_toggle_button') and self.main_toggle_button is not None:
            self.main_toggle_button.lift()
            self.main_toggle_button._draw()
            
    def _remove_main_toggle_button(self):
        """Remove the main toggle button from the main content area"""
        if hasattr(self, 'main_toggle_button') and self.main_toggle_button is not None:
            try:
                self.main_toggle_button.place_forget()
                self.main_toggle_button.destroy()
            except:
                pass
        self.main_toggle_button = None
        
    def show_page(self, page_name: str, **kwargs):
        """Show the specified page"""
        # Hide current page if exists
        if self.current_page and self.current_page in self.pages:
            self.pages[self.current_page].hide()
        
        # Special handling for edit pages - always recreate them to avoid data conflicts
        if page_name in ["edit_issue", "edit_chemical", "edit_supplier", "edit_line"]:
            # Remove the existing page instance if it exists
            if page_name in self.pages:
                # Hide the page first
                self.pages[page_name].hide()
                # Remove it from the pages dictionary so it gets recreated
                del self.pages[page_name]
        
        # Create page if it doesn't exist
        if page_name not in self.pages:
            self.create_page(page_name, **kwargs)
        
        # Show the page
        self.pages[page_name].show()
        self.current_page = page_name
        
        # Update button states
        for name, btn in self.nav_buttons.items():
            if name == page_name:
                btn.configure(fg_color=("gray75", "gray25"))
            else:
                btn.configure(fg_color="transparent")
                
        # Ensure toggle button visibility
        self.sidebar_toggle_button.lift()
        self.sidebar_toggle_button._draw()
            
    def create_page(self, page_name: str, **kwargs):
        """Create a page instance"""
        # Import the pages as needed to avoid circular imports
        from pages.dashboard import DashboardPage
        from pages.inventory import InventoryPage
        from pages.add_chemical import AddChemicalPage
        from pages.edit_chemical import EditChemicalPage
        from pages.suppliers import SuppliersPage
        from pages.add_supplier import AddSupplierPage
        from pages.edit_supplier import EditSupplierPage
        from pages.line_management import LineManagementPage
        from pages.add_line import AddLinePage
        from pages.edit_line import EditLinePage
        from pages.checkin import CheckinPage
        from pages.issue_sheet import IssueSheetPage
        from pages.add_issue import AddIssuePage
        from pages.edit_issue import EditIssuePage
        from pages.current_inventory import CurrentInventoryPage
        from pages.reports import ReportsPage
        from pages.monthly_report import MonthlyReportPage
        from pages.line_wise_report import LineWiseReportPage
        from pages.supplier_pivot import SupplierPivotPage
        from pages.date_wise_report import DateWiseReportPage
        from pages.activity_logs import ActivityLogsPage
        from pages.settings import SettingsPage
        from pages.backup import BackupPage
        from pages.financial_year_reset import FinancialYearResetPage
        from pages.help import HelpPage
        from pages.about import AboutPage
        
        page_map = {
            "dashboard": DashboardPage,
            "inventory": InventoryPage,
            "add_chemical": AddChemicalPage,
            "edit_chemical": EditChemicalPage,
            "suppliers": SuppliersPage,
            "add_supplier": AddSupplierPage,
            "edit_supplier": EditSupplierPage,
            "lines": LineManagementPage,
            "add_line": AddLinePage,
            "edit_line": EditLinePage,
            "checkin": CheckinPage,
            "issue_sheet": IssueSheetPage,
            "add_issue": AddIssuePage,
            "edit_issue": EditIssuePage,
            "current_inventory": CurrentInventoryPage,
            "reports": ReportsPage,
            "monthly_report": MonthlyReportPage,
            "line_wise_report": LineWiseReportPage,
            "supplier_pivot": SupplierPivotPage,
            "date_wise_report": DateWiseReportPage,
            "activity_logs": ActivityLogsPage,
            "settings": SettingsPage,
            "backup": BackupPage,
            "financial_year_reset": FinancialYearResetPage,
            "help": HelpPage,
            "about": AboutPage
        }
        
        if page_name in page_map:
            page_class = page_map[page_name]
            page_kwargs = {}
            if 'data' in kwargs:
                class_name = page_class.__name__
                if class_name.startswith('Edit'):
                    page_kwargs['data'] = kwargs['data']
            for k, v in kwargs.items():
                if k != 'data':
                    page_kwargs[k] = v
            # Use a creator helper and type ignore to completely bypass linter union-type keyword argument warnings
            creator = lambda cls, *a, **kw: cls(*a, **kw)
            self.pages[page_name] = creator(page_class, self.main_frame, self, **page_kwargs)  # type: ignore
        else:
            raise ValueError(f"Unknown page: {page_name}")
            
    def run(self):
        """Start the application"""
        self.root.mainloop()

def main():
    """Main entry point"""
    try:
        app = ChemicalInventoryApp()
        app.run()
    except Exception as e:
        logging.error(f"Application error: {e}")
        raise

if __name__ == "__main__":
    main()