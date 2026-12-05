#!/usr/bin/env python3
"""
Suppliers Page
Supplier relationship management with table view
"""
import customtkinter as ctk
import tkinter.messagebox as messagebox
from modules.ui_components import StandardLabel, StandardEntry, StandardButton, DataTable
from modules.db_manager import db_manager
from typing import List, Any

class SuppliersPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None
        self.table_frame = None
        self.suppliers_table = None
        self.search_entry = None
        self.create_widgets()
        self.load_suppliers()
        
    def create_widgets(self):
        """Create suppliers widgets"""
        self.frame = ctk.CTkFrame(self.parent)
        
        # Create main layout
        main_frame = ctk.CTkFrame(self.frame)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Suppliers table section
        self.table_frame = ctk.CTkFrame(main_frame)
        self.table_frame.pack(fill="both", expand=True)
        
        # Table title
        table_title = StandardLabel(self.table_frame, text="Supplier Management", font_size=16)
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
        
        search_btn = StandardButton(button_frame, text="Search", command=self.search_suppliers, width=80)
        search_btn.pack(side="left", padx=2)
        
        clear_btn = StandardButton(button_frame, text="Clear", command=self.clear_search, width=80)
        clear_btn.pack(side="left", padx=2)
        
        refresh_btn = StandardButton(button_frame, text="Refresh", command=self.load_suppliers, width=80)
        refresh_btn.pack(side="left", padx=2)
        
        # Create suppliers table with requested columns
        columns: List[str] = ["Name", "Contact Person", "Phone", "Address", "City/State"]
        self.suppliers_table = DataTable(self.table_frame, columns, rows_per_page=1000)
        self.suppliers_table.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Bind double-click event
        self.suppliers_table.bind("<Double-1>", self.on_double_click)
        
        # Add button
        add_button = StandardButton(self.table_frame, text="Add New Supplier", command=self.show_add_form)
        add_button.pack(pady=10)
        
    def load_suppliers(self):
        """Load suppliers from database"""
        try:
            suppliers = db_manager.fetch_all("SELECT id, name, contact_person, phone, address, city, state FROM suppliers")
            # Convert tuples to lists to match expected data type
            data = []
            for s in suppliers:
                # Combine city and state into City/State column
                city_state = ""
                if s["city"] and s["state"]:
                    city_state = f"{s['city']}/{s['state']}"
                elif s["city"]:
                    city_state = s["city"]
                elif s["state"]:
                    city_state = s["state"]
                    
                row = [
                    s["name"] or "",
                    s["contact_person"] or "",
                    s["phone"] or "",
                    s["address"] or "",
                    city_state
                ]
                data.append(row)
                
            if self.suppliers_table:
                self.suppliers_table.set_data(data)
        except Exception as e:
            print(f"Error loading suppliers: {e}")
            import traceback
            traceback.print_exc()
            
    def search_suppliers(self):
        """Search suppliers based on search term"""
        if not self.search_entry:
            return
            
        search_term = self.search_entry.get().strip()
        if not search_term:
            self.load_suppliers()
            return
            
        try:
            suppliers = db_manager.fetch_all("""
                SELECT id, name, contact_person, phone, address, city, state FROM suppliers 
                WHERE name LIKE ? OR contact_person LIKE ? OR phone LIKE ? OR city LIKE ? OR state LIKE ?
            """, (f"%{search_term}%", f"%{search_term}%", f"%{search_term}%", f"%{search_term}%", f"%{search_term}%"))
            
            # Convert tuples to lists to match expected data type
            data = []
            for s in suppliers:
                # Combine city and state into City/State column
                city_state = ""
                if s["city"] and s["state"]:
                    city_state = f"{s['city']}/{s['state']}"
                elif s["city"]:
                    city_state = s["city"]
                elif s["state"]:
                    city_state = s["state"]
                    
                row = [
                    s["name"] or "",
                    s["contact_person"] or "",
                    s["phone"] or "",
                    s["address"] or "",
                    city_state
                ]
                data.append(row)
                
            if self.suppliers_table:
                self.suppliers_table.set_data(data)
        except Exception as e:
            print(f"Error searching suppliers: {e}")
            import traceback
            traceback.print_exc()
            
    def on_search_change(self, event):
        """Handle search entry changes"""
        # Optional: Implement real-time search as user types
        # self.search_suppliers()
        pass
        
    def clear_search(self):
        """Clear search entry and reload all suppliers"""
        if self.search_entry:
            self.search_entry.delete(0, "end")
        self.load_suppliers()
        
    def on_double_click(self, event):
        """Handle double-click on table row"""
        if not self.suppliers_table:
            return
            
        selection = self.suppliers_table.selection()
        if selection:
            item = self.suppliers_table.item(selection[0])
            values = item["values"]
            if values and len(values) >= 1:
                # Get the full supplier data from database using name (first column)
                supplier = db_manager.fetch_one(
                    "SELECT * FROM suppliers WHERE name = ?", 
                    (str(values[0]),)  # Ensure it's a string
                )
                if supplier:
                    self.show_edit_form(supplier)
            
    def show_edit_form(self, supplier_data):
        """Navigate to edit supplier form"""
        if hasattr(self.app, 'show_page'):
            # If we have a navigation system, use it
            self.app.show_page("edit_supplier", data=supplier_data)
        
    def show_add_form(self):
        """Navigate to add supplier form"""
        if hasattr(self.app, 'show_page'):
            # If we have a navigation system, use it
            self.app.show_page("add_supplier")
        
    def show(self):
        """Show the suppliers page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
            # Refresh data when showing the page
            self.load_suppliers()
        
    def hide(self):
        """Hide the suppliers page"""
        if self.frame:
            self.frame.pack_forget()