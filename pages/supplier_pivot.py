#!/usr/bin/env python3
"""
Supplier Pivot Table Report Page
Displays supplier-wise chemical supply data in a pivot table format
"""

import customtkinter as ctk
import tkinter.messagebox as messagebox
import sqlite3
import pandas as pd
import csv
from datetime import datetime
from modules.db_manager import db_manager
from modules.ui_components import StandardLabel, StandardEntry, StandardButton, DataTable


class SupplierPivotPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None
        self.table_frame = None
        self.pivot_table = None
        self.search_entry = None
        self.current_data = []  # Store current data for export
        self.create_widgets()
        self.load_supplier_data()
        
    def create_widgets(self):
        """Create supplier pivot widgets"""
        self.frame = ctk.CTkFrame(self.parent)
        
        # Create main layout
        main_frame = ctk.CTkFrame(self.frame)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Supplier pivot table section
        self.table_frame = ctk.CTkFrame(main_frame)
        self.table_frame.pack(fill="both", expand=True)
        
        # Table title
        table_title = StandardLabel(self.table_frame, text="Supplier-wise Chemical Supply Report", font_size=16)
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
        
        search_btn = StandardButton(button_frame, text="Search", command=self.search_pivot_data, width=80)
        search_btn.pack(side="left", padx=2)
        
        clear_btn = StandardButton(button_frame, text="Clear", command=self.clear_search, width=80)
        clear_btn.pack(side="left", padx=2)
        
        refresh_btn = StandardButton(button_frame, text="Refresh", command=self.load_supplier_data, width=80)
        refresh_btn.pack(side="left", padx=2)
        
        export_btn = StandardButton(button_frame, text="Export to Excel", command=self.export_to_excel, width=80)
        export_btn.pack(side="left", padx=2)
        
        # Create pivot table with supplier and chemical columns
        columns = ["Chemical Name", "Supplier", "Total Quantity"]
        self.pivot_table = DataTable(self.table_frame, columns, rows_per_page=1000)
        self.pivot_table.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Add button
        add_button = StandardButton(self.table_frame, text="Refresh Data", command=self.load_supplier_data)
        add_button.pack(pady=10)
        
    def load_supplier_data(self):
        """Load supplier data and create pivot table"""
        try:
            # Get pivot data from database - using 'vendor' instead of 'supplier'
            query = """
                SELECT name, vendor, SUM(can_quantity * no_of_cans) as total_quantity
                FROM checkins
                GROUP BY name, vendor
                ORDER BY name, vendor
            """
            
            results = db_manager.fetch_all(query)
            
            # Convert to list format for DataTable
            data = []
            for row in results:
                chemical = row["name"] or ""
                supplier = row["vendor"] or ""  # Changed from 'supplier' to 'vendor'
                quantity = row["total_quantity"] or 0
                data.append([chemical, supplier, f"{quantity:.2f}"])
                
            # Store current data for export
            self.current_data = data
            
            if self.pivot_table:
                self.pivot_table.set_data(data)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load supplier data: {str(e)}")
            print(f"Error loading supplier data: {e}")
            import traceback
            traceback.print_exc()
            
    def search_pivot_data(self):
        """Search pivot data based on search term"""
        if not self.search_entry:
            return
            
        search_term = self.search_entry.get().strip()
        if not search_term:
            self.load_supplier_data()
            return
            
        try:
            query = """
                SELECT name, vendor, SUM(can_quantity * no_of_cans) as total_quantity
                FROM checkins
                WHERE name LIKE ? OR vendor LIKE ?  -- Changed from 'supplier' to 'vendor'
                GROUP BY name, vendor
                ORDER BY name, vendor
            """
            
            results = db_manager.fetch_all(query, (f"%{search_term}%", f"%{search_term}%"))
            
            # Convert to list format for DataTable
            data = []
            for row in results:
                chemical = row["name"] or ""
                supplier = row["vendor"] or ""  # Changed from 'supplier' to 'vendor'
                quantity = row["total_quantity"] or 0
                data.append([chemical, supplier, f"{quantity:.2f}"])
                
            # Store current data for export
            self.current_data = data
            
            if self.pivot_table:
                self.pivot_table.set_data(data)
        except Exception as e:
            print(f"Error searching pivot data: {e}")
            import traceback
            traceback.print_exc()
            
    def on_search_change(self, event):
        """Handle search entry changes"""
        # Optional: Implement real-time search as user types
        # self.search_pivot_data()
        pass
        
    def clear_search(self):
        """Clear search entry and reload all data"""
        if self.search_entry:
            self.search_entry.delete(0, "end")
        self.load_supplier_data()
        
    def export_to_excel(self):
        """Export pivot table to Excel"""
        try:
            import pandas as pd
            
            if not self.current_data:
                messagebox.showwarning("No Data", "No data to export.")
                return
                
            # Create DataFrame and export
            df = pd.DataFrame(self.current_data, columns=["Chemical Name", "Supplier", "Total Quantity"])
            filename = f"supplier_pivot_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            df.to_excel(filename, index=False)
            
            messagebox.showinfo("Success", f"Report exported to {filename}")
        except ImportError:
            messagebox.showerror("Error", "pandas library not installed. Cannot export to Excel.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export Excel: {str(e)}")
        
    def show(self):
        """Show the supplier pivot page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
            self.load_supplier_data()
        
    def hide(self):
        """Hide the supplier pivot page"""
        if self.frame:
            self.frame.pack_forget()