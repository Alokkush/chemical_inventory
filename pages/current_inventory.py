#!/usr/bin/env python3
"""
Current Inventory Page
Displays real-time inventory status with stock level indicators and full CRUD functionality
"""
import customtkinter as ctk
from typing import List, Any, Optional
from modules.ui_components import StandardLabel, StandardEntry, StandardButton, DataTable, DatePicker
from modules.db_manager import db_manager
from tkinter import messagebox
import tkinter as tk


def format_num(val):
    if val is None:
        return "0"
    try:
        f_val = float(val)
        if f_val.is_integer():
            return str(int(f_val))
        return f"{f_val:.3f}".rstrip('0').rstrip('.')
    except (ValueError, TypeError):
        return str(val)


class CurrentInventoryPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None
        self.inventory_table = None
        self.search_entry = None
        self.edit_form_frame = None  # Changed from edit_window to edit_form_frame
        self.create_widgets()
        
    def create_widgets(self):
        """Create current inventory widgets"""
        self.frame = ctk.CTkFrame(self.parent)
        
        # Header
        header_frame = ctk.CTkFrame(self.frame)
        header_frame.pack(fill="x", padx=10, pady=10)
        
        title_label = StandardLabel(header_frame, text="Current Inventory", font_size=20)
        title_label.pack(pady=10)
        
        # Action buttons
        button_frame = ctk.CTkFrame(self.frame)
        button_frame.pack(fill="x", padx=10, pady=5)
        
        add_button = StandardButton(button_frame, text="Add New Item", command=self.add_new_item)
        add_button.pack(side="left", padx=5)
        
        edit_button = StandardButton(button_frame, text="Edit Selected Item", command=self.edit_selected_item)
        edit_button.pack(side="left", padx=5)
        
        delete_button = StandardButton(button_frame, text="Delete Selected Item", command=self.delete_selected_item)
        delete_button.pack(side="left", padx=5)
        
        refresh_button = StandardButton(button_frame, text="Refresh Inventory", command=self.load_inventory)
        refresh_button.pack(side="left", padx=5)
        
        # Date range filters
        date_frame = ctk.CTkFrame(self.frame)
        date_frame.pack(fill="x", padx=10, pady=5)
        
        from_label = StandardLabel(date_frame, text="From Date:")
        from_label.pack(side="left", padx=5)
        
        self.from_date_picker = DatePicker(date_frame)
        self.from_date_picker.pack(side="left", padx=5)
        
        to_label = StandardLabel(date_frame, text="To Date:")
        to_label.pack(side="left", padx=(20, 5))
        
        self.to_date_picker = DatePicker(date_frame)
        self.to_date_picker.pack(side="left", padx=5)
        
        # Date filter buttons
        date_button_frame = ctk.CTkFrame(date_frame)
        date_button_frame.pack(side="right", padx=5)
        
        filter_btn = StandardButton(date_button_frame, text="Filter", command=self.filter_by_date_range, width=80)
        filter_btn.pack(side="left", padx=2)
        
        export_btn = StandardButton(date_button_frame, text="Export to Excel", command=self.export_to_excel, width=80)
        export_btn.pack(side="left", padx=2)
        
        # Search controls
        search_frame = ctk.CTkFrame(self.frame)
        search_frame.pack(fill="x", padx=10, pady=5)
        
        StandardLabel(search_frame, text="Search:").pack(side="left", padx=5)
        self.search_entry = StandardEntry(search_frame)
        self.search_entry.pack(side="left", padx=5, fill="x", expand=True)
        self.search_entry.bind("<KeyRelease>", self.on_search_change)
        
        search_button = StandardButton(search_frame, text="Search", command=self.search_inventory)
        search_button.pack(side="left", padx=5)
        
        clear_button = StandardButton(search_frame, text="Clear", command=self.clear_search)
        clear_button.pack(side="left", padx=5)
        
        # Inventory table
        table_frame = ctk.CTkFrame(self.frame)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Updated columns to include Opening Stock for clear calculations
        columns = ["SKU", "Chemical Name", "Opening Stock", "Inward", "Issue", "Closing Stock", "Unit of Measure", "Minimum", "Maximum"]
        # Set rows_per_page to a large number to show all records without pagination
        self.inventory_table = DataTable(table_frame, columns, rows_per_page=1000)
        self.inventory_table.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Bind double-click to edit
        self.inventory_table.bind("<Double-1>", self.on_row_double_click)
        
    def load_inventory(self):
        """Load current inventory from database with inward and issue calculations"""
        try:
            # Get all chemicals with their inward and issue quantities
            # After financial year reset, use c.quantity as opening stock
            # Calculate current stock as opening_stock + inward - issue
            chemicals = db_manager.fetch_all("""
                SELECT 
                    c.sku,
                    c.name,
                    c.unit,
                    c.min_stock,
                    c.max_stock,
                    COALESCE((SELECT SUM(can_quantity * no_of_cans) FROM checkins WHERE sku = c.sku AND LOWER(vendor) = 'shop floor' AND DATE(created_at) <= '2026-04-07'), 0) as opening_stock,
                    COALESCE((SELECT SUM(can_quantity * no_of_cans) FROM checkins WHERE sku = c.sku AND NOT (LOWER(vendor) = 'shop floor' AND DATE(created_at) <= '2026-04-07')), 0) as total_inward,
                    COALESCE((SELECT SUM(quantity * no_of_cans) FROM issue_sheet WHERE sku = c.sku), 0) as total_issue,
                    (COALESCE((SELECT SUM(can_quantity * no_of_cans) FROM checkins WHERE sku = c.sku), 0) - COALESCE((SELECT SUM(quantity * no_of_cans) FROM issue_sheet WHERE sku = c.sku), 0)) as calculated_stock
                FROM chemicals c
                ORDER BY c.name
            """)
            
            # Process data for display
            data = []
            tags = []
            for c in chemicals:
                sku = c["sku"]
                name = c["name"]
                opening_stock = c["opening_stock"] or 0
                total_inward = c["total_inward"] or 0
                total_issue = c["total_issue"] or 0
                calculated_stock = c["calculated_stock"] or 0
                unit = c["unit"] or ""
                closing_stock = calculated_stock  # Current stock is opening + inward - issue
                min_stock = c["min_stock"] or 0
                max_stock = c["max_stock"] or 0
                
                # Keep as tuple for compatibility with existing code
                data.append((
                    sku,
                    name,
                    format_num(opening_stock),
                    format_num(total_inward),
                    format_num(total_issue),
                    format_num(closing_stock),
                    unit,
                    format_num(min_stock),
                    format_num(max_stock)
                ))
                
                # Determine stock level tag for row coloring
                tag = self.get_stock_level_tag(closing_stock, min_stock)
                tags.append(tag)
                
            if self.inventory_table:
                # Use the new method with tags for row coloring
                self.inventory_table.set_data_with_tags(data, tags)
        except Exception as e:
            print(f"Error loading inventory: {e}")
            import traceback
            traceback.print_exc()
            
    def search_inventory(self):
        """Search inventory based on search term"""
        if not self.search_entry:
            return
            
        search_term = self.search_entry.get().strip()
        if not search_term:
            self.load_inventory()
            return
            
        try:
            # Get chemicals with their inward and issue quantities based on search
            # After financial year reset, use c.quantity as opening stock
            # Calculate current stock as opening_stock + inward - issue
            chemicals = db_manager.fetch_all("""
                SELECT 
                    c.sku,
                    c.name,
                    c.unit,
                    c.min_stock,
                    c.max_stock,
                    COALESCE((SELECT SUM(can_quantity * no_of_cans) FROM checkins WHERE sku = c.sku AND LOWER(vendor) = 'shop floor' AND DATE(created_at) <= '2026-04-07'), 0) as opening_stock,
                    COALESCE((SELECT SUM(can_quantity * no_of_cans) FROM checkins WHERE sku = c.sku AND NOT (LOWER(vendor) = 'shop floor' AND DATE(created_at) <= '2026-04-07')), 0) as total_inward,
                    COALESCE((SELECT SUM(quantity * no_of_cans) FROM issue_sheet WHERE sku = c.sku), 0) as total_issue,
                    (COALESCE((SELECT SUM(can_quantity * no_of_cans) FROM checkins WHERE sku = c.sku), 0) - COALESCE((SELECT SUM(quantity * no_of_cans) FROM issue_sheet WHERE sku = c.sku), 0)) as calculated_stock
                FROM chemicals c
                WHERE c.sku LIKE ? OR c.name LIKE ?
                ORDER BY c.name
            """, (f"%{search_term}%", f"%{search_term}%"))
            
            # Process data for display
            data = []
            tags = []
            for c in chemicals:
                sku = c["sku"]
                name = c["name"]
                opening_stock = c["opening_stock"] or 0
                total_inward = c["total_inward"] or 0
                total_issue = c["total_issue"] or 0
                calculated_stock = c["calculated_stock"] or 0
                unit = c["unit"] or ""
                closing_stock = calculated_stock  # Current stock is opening + inward - issue
                min_stock = c["min_stock"] or 0
                max_stock = c["max_stock"] or 0
                
                # Keep as tuple for compatibility with existing code
                data.append((
                    sku,
                    name,
                    format_num(opening_stock),
                    format_num(total_inward),
                    format_num(total_issue),
                    format_num(closing_stock),
                    unit,
                    format_num(min_stock),
                    format_num(max_stock)
                ))
                
                # Determine stock level tag for row coloring
                tag = self.get_stock_level_tag(closing_stock, min_stock)
                tags.append(tag)
                
            if self.inventory_table:
                # Use the new method with tags for row coloring
                self.inventory_table.set_data_with_tags(data, tags)
        except Exception as e:
            print(f"Error searching inventory: {e}")
            import traceback
            traceback.print_exc()
            
    def get_stock_level_tag(self, closing_stock, min_stock):
        """Determine the stock level tag for row coloring"""
        # Convert to numbers for comparison
        try:
            stock = float(closing_stock)
            min_val = float(min_stock)
        except (ValueError, TypeError):
            # If conversion fails, default to adequate
            return "adequate"
            
        # Critical stock: below minimum threshold
        if stock < min_val:
            return "critical"
        # Low stock: at or below minimum but above critical (using 10% buffer)
        elif stock <= min_val * 1.1:  # 10% buffer above minimum
            return "low"
        # Adequate stock: above minimum
        else:
            return "adequate"
        
    def add_new_item(self):
        """Add a new chemical item to the inventory"""
        # Hide the main inventory content and show the edit form
        if self.frame:
            self.frame.pack_forget()
        self.show_edit_form(None)  # None indicates we're adding a new item
        
    def edit_selected_item(self):
        """Edit the currently selected item"""
        if not self.inventory_table:
            messagebox.showwarning("No Table", "Inventory table is not available.")
            return
            
        selected = self.inventory_table.get_selected()
        if not selected:
            messagebox.showwarning("No Selection", "Please select an item to edit.")
            return
            
        # Get the full chemical data from database using SKU (first column)
        sku = selected[0]  # SKU is the first column
        chemical = db_manager.fetch_one("SELECT * FROM chemicals WHERE sku = ?", (sku,))
        if chemical:
            # Hide the main inventory content and show the edit form
            if self.frame:
                self.frame.pack_forget()
            self.show_edit_form(chemical)
        else:
            messagebox.showerror("Error", "Could not find the selected item.")
            
    def delete_selected_item(self):
        """Delete the currently selected item"""
        if not self.inventory_table:
            messagebox.showwarning("No Table", "Inventory table is not available.")
            return
            
        selected = self.inventory_table.get_selected()
        if not selected:
            messagebox.showwarning("No Selection", "Please select an item to delete.")
            return
            
        # Confirm deletion
        sku = selected[0]  # SKU is the first column
        name = selected[1]  # Name is the second column
        result = messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{name}' (SKU: {sku})?\n\nThis action cannot be undone.")
        if result:
            try:
                # Delete the chemical from the database
                db_manager.execute_query("DELETE FROM chemicals WHERE sku = ?", (sku,))
                # Refresh the inventory display
                self.load_inventory()
                messagebox.showinfo("Success", f"Item '{name}' has been deleted.")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete item: {str(e)}")
                
    def show_edit_form(self, chemical_data):
        """Show the edit form for a chemical item within the main application window"""
        # Hide the main inventory content
        if self.frame:
            self.frame.pack_forget()
            
        # Create edit form frame within the main application window
        self.edit_form_frame = ctk.CTkFrame(self.parent)
        self.edit_form_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Create a header frame with title
        header_frame = ctk.CTkFrame(self.edit_form_frame)
        header_frame.pack(fill="x", padx=10, pady=10)
        
        title_text = "Edit Chemical Item" if chemical_data else "Add New Chemical Item"
        StandardLabel(header_frame, text=title_text, font_size=20).pack(side="left", padx=10)
        
        # Note: Close button (×) has been removed as requested
        
        # Variables to store form data
        self.sku_var = ctk.StringVar()
        self.name_var = ctk.StringVar()
        self.unit_var = ctk.StringVar()
        self.min_stock_var = ctk.StringVar(value="0")
        self.max_stock_var = ctk.StringVar(value="")
        
        # If editing existing item, populate the form
        if chemical_data:
            self.sku_var.set(chemical_data["sku"])
            self.name_var.set(chemical_data["name"])
            self.unit_var.set(chemical_data["unit"] or "")
            self.min_stock_var.set(str(chemical_data["min_stock"] or "0"))
            self.max_stock_var.set(str(chemical_data["max_stock"] or ""))
            
            # SKU should be disabled when editing
            sku_state = "disabled"
            self.form_mode = "edit"
        else:
            # For new items, SKU is editable
            sku_state = "normal"
            self.form_mode = "add"
            
        # Form content frame
        form_content_frame = ctk.CTkFrame(self.edit_form_frame)
        form_content_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # SKU
        sku_frame = ctk.CTkFrame(form_content_frame)
        sku_frame.pack(fill="x", pady=5)
        StandardLabel(sku_frame, text="SKU Code:").pack(anchor="w")
        self.sku_entry = StandardEntry(sku_frame, textvariable=self.sku_var, state=sku_state)
        self.sku_entry.pack(fill="x", pady=5)
        
        # Name
        name_frame = ctk.CTkFrame(form_content_frame)
        name_frame.pack(fill="x", pady=5)
        StandardLabel(name_frame, text="Chemical Name:").pack(anchor="w")
        self.name_entry = StandardEntry(name_frame, textvariable=self.name_var)
        self.name_entry.pack(fill="x", pady=5)
        
        # Unit
        unit_frame = ctk.CTkFrame(form_content_frame)
        unit_frame.pack(fill="x", pady=5)
        StandardLabel(unit_frame, text="Unit of Measure:").pack(anchor="w")
        self.unit_entry = StandardEntry(unit_frame, textvariable=self.unit_var)
        self.unit_entry.pack(fill="x", pady=5)
        
        # Min Stock
        min_frame = ctk.CTkFrame(form_content_frame)
        min_frame.pack(fill="x", pady=5)
        StandardLabel(min_frame, text="Minimum Stock Level:").pack(anchor="w")
        self.min_entry = StandardEntry(min_frame, textvariable=self.min_stock_var)
        self.min_entry.pack(fill="x", pady=5)
        
        # Max Stock
        max_frame = ctk.CTkFrame(form_content_frame)
        max_frame.pack(fill="x", pady=5)
        StandardLabel(max_frame, text="Maximum Stock Level (optional):").pack(anchor="w")
        self.max_entry = StandardEntry(max_frame, textvariable=self.max_stock_var)
        self.max_entry.pack(fill="x", pady=5)
        
        # Buttons frame
        button_frame = ctk.CTkFrame(form_content_frame)
        button_frame.pack(fill="x", pady=20)
        
        # Update button for editing, Save button for adding
        if chemical_data:
            action_button = StandardButton(button_frame, text="Update Item", command=self.save_item)
        else:
            action_button = StandardButton(button_frame, text="Add Item", command=self.save_item)
        action_button.pack(side="left", padx=5)
        
        # Cancel button
        cancel_button = StandardButton(button_frame, text="Cancel", command=self.cancel_edit_form)
        cancel_button.pack(side="left", padx=5)
        
        # Delete button (only shown when editing existing items)
        if chemical_data:
            delete_button = StandardButton(button_frame, text="Delete Item", 
                                         command=lambda: self.delete_item(chemical_data["sku"], chemical_data["name"]),
                                         fg_color="#e74c3c", hover_color="#c0392b")
            delete_button.pack(side="left", padx=5)
        
        # Set focus to the first editable field
        if chemical_data:
            self.name_entry.focus_set()
        else:
            self.sku_entry.focus_set()
            
    def cancel_edit_form(self):
        """Cancel the edit form and return to inventory list"""
        # Destroy the edit form frame
        if hasattr(self, 'edit_form_frame') and self.edit_form_frame:
            self.edit_form_frame.pack_forget()
            self.edit_form_frame.destroy()
            delattr(self, 'edit_form_frame')
            
        # Show the main inventory content
        if self.frame:
            self.frame.pack(fill="both", expand=True)
            
    def delete_item(self, sku, name):
        """Delete the current item from the inventory"""
        # Confirm deletion
        result = messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{name}' (SKU: {sku})?\n\nThis action cannot be undone.")
        if result:
            try:
                # Delete the chemical from the database
                db_manager.execute_query("DELETE FROM chemicals WHERE sku = ?", (sku,))
                # Return to inventory list
                self.cancel_edit_form()
                # Refresh the inventory display
                self.load_inventory()
                messagebox.showinfo("Success", f"Item '{name}' has been deleted.")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete item: {str(e)}")
                
    def save_item(self):
        """Save the item (either new or edited)"""
        # Get form data
        sku = self.sku_var.get().strip()
        name = self.name_var.get().strip()
        unit = self.unit_var.get().strip()
        min_stock = self.min_stock_var.get().strip()
        max_stock = self.max_stock_var.get().strip()
        
        # Validate required fields
        if not sku:
            messagebox.showerror("Validation Error", "SKU Code is required.")
            return
        if not name:
            messagebox.showerror("Validation Error", "Chemical Name is required.")
            return
            
        # Validate numeric fields
        try:
            min_val = float(min_stock) if min_stock else 0
        except ValueError:
            messagebox.showerror("Validation Error", "Minimum Stock Level must be a valid number.")
            return
            
        try:
            max_val = float(max_stock) if max_stock else None
        except ValueError:
            messagebox.showerror("Validation Error", "Maximum Stock Level must be a valid number or empty.")
            return
            
        try:
            # Check if we're editing an existing item
            existing = db_manager.fetch_one("SELECT * FROM chemicals WHERE sku = ?", (sku,))
            
            if existing:
                # Update existing item
                db_manager.execute_query("""
                    UPDATE chemicals 
                    SET name = ?, unit = ?, min_stock = ?, max_stock = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE sku = ?
                """, (name, unit, min_val, max_val, sku))
                messagebox.showinfo("Success", "Item updated successfully.")
            else:
                # Insert new item
                db_manager.execute_query("""
                    INSERT INTO chemicals (sku, name, unit, min_stock, max_stock)
                    VALUES (?, ?, ?, ?, ?)
                """, (sku, name, unit, min_val, max_val))
                messagebox.showinfo("Success", "Item added successfully.")
                
            # Return to inventory list
            self.cancel_edit_form()
            
            # Refresh the inventory display
            self.load_inventory()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save item: {str(e)}")
            
    def cancel_edit(self):
        """Cancel the edit operation and close the window"""
        # For backward compatibility, call the new cancel method
        self.cancel_edit_form()
        
    def on_row_double_click(self, event=None):
        """Handle double-click on a row to edit it"""
        self.edit_selected_item()
        
    def on_search_change(self, event=None):
        """Handle search entry changes"""
        # Optional: Implement real-time search as user types
        # self.search_inventory()
        pass
        
    def clear_search(self):
        """Clear search entry and reload all chemicals"""
        if self.search_entry:
            self.search_entry.delete(0, "end")
        self.load_inventory()
        
    def filter_by_date_range(self):
        """Filter inventory by date range based on checkin/issue dates"""
        try:
            from_date = self.from_date_picker.get_date().strftime("%Y-%m-%d")
            to_date = self.to_date_picker.get_date().strftime("%Y-%m-%d")
            
            # Get chemicals with their inward and issue quantities within date range
            # Calculate opening stock at start of period: c.quantity + (inward before from_date) - (issue before from_date)
            # Calculate closing stock at end of period: c.quantity + (inward up to to_date) - (issue up to to_date)
            chemicals = db_manager.fetch_all("""
                SELECT 
                    c.sku,
                    c.name,
                    c.unit,
                    c.min_stock,
                    c.max_stock,
                    (COALESCE((SELECT SUM(can_quantity * no_of_cans) FROM checkins WHERE sku = c.sku AND (DATE(created_at) < ? OR (LOWER(vendor) = 'shop floor' AND DATE(created_at) <= '2026-04-07'))), 0) - 
                     COALESCE((SELECT SUM(quantity * no_of_cans) FROM issue_sheet WHERE sku = c.sku AND DATE(checkout_date) < ?), 0)
                    ) as opening_stock,
                    COALESCE((SELECT SUM(can_quantity * no_of_cans) FROM checkins WHERE sku = c.sku AND DATE(created_at) BETWEEN ? AND ? AND NOT (LOWER(vendor) = 'shop floor' AND DATE(created_at) <= '2026-04-07')), 0) as total_inward,
                    COALESCE((SELECT SUM(quantity * no_of_cans) FROM issue_sheet WHERE sku = c.sku AND DATE(checkout_date) BETWEEN ? AND ?), 0) as total_issue,
                    (COALESCE((SELECT SUM(can_quantity * no_of_cans) FROM checkins WHERE sku = c.sku AND (DATE(created_at) <= ? OR (LOWER(vendor) = 'shop floor' AND DATE(created_at) <= '2026-04-07'))), 0) - 
                     COALESCE((SELECT SUM(quantity * no_of_cans) FROM issue_sheet WHERE sku = c.sku AND DATE(checkout_date) <= ?), 0)
                    ) as calculated_stock
                FROM chemicals c
                ORDER BY c.name
            """, (from_date, from_date, from_date, to_date, from_date, to_date, to_date, to_date))
            
            # Process data for display
            data = []
            tags = []
            for c in chemicals:
                sku = c["sku"]
                name = c["name"]
                opening_stock = c["opening_stock"] or 0
                total_inward = c["total_inward"] or 0
                total_issue = c["total_issue"] or 0
                calculated_stock = c["calculated_stock"] or 0
                unit = c["unit"] or ""
                closing_stock = calculated_stock  # Current stock is the closing stock
                min_stock = c["min_stock"] or 0
                max_stock = c["max_stock"] or 0
                
                # Keep as tuple for compatibility with existing code
                data.append((
                    sku,
                    name,
                    format_num(opening_stock),
                    format_num(total_inward),
                    format_num(total_issue),
                    format_num(closing_stock),
                    unit,
                    format_num(min_stock),
                    format_num(max_stock)
                ))
                
                # Determine stock level tag for row coloring
                tag = self.get_stock_level_tag(closing_stock, min_stock)
                tags.append(tag)
                
            if self.inventory_table:
                # Use the new method with tags for row coloring
                self.inventory_table.set_data_with_tags(data, tags)
        except Exception as e:
            print(f"Error filtering inventory by date range: {e}")
            import traceback
            traceback.print_exc()
            
    def export_to_excel(self):
        """Export inventory data to Excel"""
        try:
            import pandas as pd
            from tkinter import filedialog
            
            if not self.inventory_table:
                messagebox.showwarning("No Data", "No data to export.")
                return
                
            # Get data from table
            columns = ["SKU", "Chemical Name", "Opening Stock", "Inward", "Issue", "Closing Stock", "Unit of Measure", "Minimum", "Maximum"]
            data = []
            
            # Get all items from the table
            for child in self.inventory_table.get_children():
                values = self.inventory_table.item(child)['values']
                data.append(values)
                
            # Create DataFrame and export to Excel
            df = pd.DataFrame(data, columns=columns)
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                title="Save Inventory Report As"
            )
            
            if filename:
                df.to_excel(filename, index=False)
                messagebox.showinfo("Export Successful", f"Inventory exported successfully to:\n{filename}")
                
        except ImportError:
            messagebox.showerror("Error", "pandas library not installed. Cannot export to Excel.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export inventory: {str(e)}")
            
    def show(self):
        """Show the current inventory page"""
        # Check if we're in edit form mode
        if hasattr(self, 'edit_form_frame') and self.edit_form_frame:
            # Keep the edit form visible
            self.edit_form_frame.pack(fill="both", expand=True)
        elif self.frame:
            self.frame.pack(fill="both", expand=True)
            # Refresh data when showing the page
            self.load_inventory()
        
    def hide(self):
        """Hide the current inventory page"""
        # Hide edit form if visible
        if hasattr(self, 'edit_form_frame') and self.edit_form_frame:
            self.edit_form_frame.pack_forget()
            
        # Hide main frame
        if self.frame:
            self.frame.pack_forget()
