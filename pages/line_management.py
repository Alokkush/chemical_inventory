#!/usr/bin/env python3
"""
Line Management Page
Production line configuration with table view
"""
import customtkinter as ctk
import tkinter.messagebox as messagebox
from modules.ui_components import StandardLabel, StandardEntry, StandardButton, DataTable
from modules.db_manager import db_manager
from typing import List, Any

class LineManagementPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None
        self.table_frame = None
        self.lines_table = None
        self.search_entry = None
        self.create_widgets()
        self.load_lines()
        
    def create_widgets(self):
        """Create line management widgets"""
        self.frame = ctk.CTkFrame(self.parent)
        
        # Create main layout
        main_frame = ctk.CTkFrame(self.frame)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Lines table section
        self.table_frame = ctk.CTkFrame(main_frame)
        self.table_frame.pack(fill="both", expand=True)
        
        # Table title
        table_title = StandardLabel(self.table_frame, text="Production Line Management", font_size=16)
        table_title.pack(pady=5)
        
        # Search bar
        search_frame = ctk.CTkFrame(self.table_frame)
        search_frame.pack(fill="x", padx=10, pady=5)
        
        StandardLabel(search_frame, text="Search:").pack(side="left", padx=5)
        self.search_entry = StandardEntry(search_frame)
        self.search_entry.pack(side="left", padx=5, fill="x", expand=True)
        self.search_entry.bind("<KeyRelease>", self.on_search_change)
        
        # Search buttons
        button_frame = ctk.CTkFrame(search_frame)
        button_frame.pack(side="right", padx=5)
        
        search_btn = StandardButton(button_frame, text="Search", command=self.search_lines, width=80)
        search_btn.pack(side="left", padx=2)
        
        clear_btn = StandardButton(button_frame, text="Clear", command=self.clear_search, width=80)
        clear_btn.pack(side="left", padx=2)
        
        refresh_btn = StandardButton(button_frame, text="Refresh", command=self.load_lines, width=80)
        refresh_btn.pack(side="left", padx=2)
        
        # Create lines table with only the name column
        columns: List[str] = ["Name"]
        self.lines_table = DataTable(self.table_frame, columns, rows_per_page=1000)
        self.lines_table.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Bind double-click event
        self.lines_table.bind("<Double-1>", self.on_double_click)
        
        # Add button
        add_button = StandardButton(self.table_frame, text="Add New Line", command=self.show_add_form)
        add_button.pack(pady=10)
        
    def load_lines(self):
        """Load lines from database"""
        try:
            lines = db_manager.fetch_all("SELECT id, name FROM lines")
            # Convert tuples to lists to match expected data type
            data = [[l["name"]] for l in lines]
            if self.lines_table:
                self.lines_table.set_data(data)
        except Exception as e:
            print(f"Error loading lines: {e}")
            import traceback
            traceback.print_exc()
            
    def search_lines(self):
        """Search lines based on search term"""
        if not self.search_entry:
            return
            
        search_term = self.search_entry.get().strip()
        if not search_term:
            self.load_lines()
            return
            
        try:
            lines = db_manager.fetch_all("""
                SELECT id, name FROM lines 
                WHERE name LIKE ?
            """, (f"%{search_term}%",))
            
            # Convert tuples to lists to match expected data type
            data = [[l["name"]] for l in lines]
            if self.lines_table:
                self.lines_table.set_data(data)
        except Exception as e:
            print(f"Error searching lines: {e}")
            import traceback
            traceback.print_exc()
            
    def on_search_change(self, event):
        """Handle search entry changes"""
        # Optional: Implement real-time search as user types
        # self.search_lines()
        pass
        
    def clear_search(self):
        """Clear search entry and reload all lines"""
        if self.search_entry:
            self.search_entry.delete(0, "end")
        self.load_lines()
        
    def on_double_click(self, event):
        """Handle double-click on table row"""
        if not self.lines_table:
            return
            
        selection = self.lines_table.selection()
        if selection:
            item = self.lines_table.item(selection[0])
            values = item["values"]
            if values and len(values) >= 1:
                # Get the full line data from database using name (first column)
                line = db_manager.fetch_one(
                    "SELECT * FROM lines WHERE name = ?", 
                    (str(values[0]),)  # Ensure it's a string
                )
                if line:
                    self.show_edit_form(line)
            
    def show_edit_form(self, line_data):
        """Navigate to edit line form"""
        if hasattr(self.app, 'show_page'):
            # If we have a navigation system, use it
            # Fix: Use "edit_line" instead of "line_management"
            self.app.show_page("edit_line", data=line_data)
        
    def show_add_form(self):
        """Navigate to add line form"""
        if hasattr(self.app, 'show_page'):
            # If we have a navigation system, use it
            # Fix: Use "add_line" instead of "line_management"
            self.app.show_page("add_line")
        
    def show(self):
        """Show the line management page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
            # Refresh data when showing the page
            self.load_lines()
        
    def hide(self):
        """Hide the line management page"""
        if self.frame:
            self.frame.pack_forget()