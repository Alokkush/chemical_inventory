#!/usr/bin/env python3
"""
Enhanced Check-In Page for Chemical Inventory
Modern, responsive UI with improved user experience
"""

import customtkinter as ctk
import tkinter.messagebox as messagebox
import datetime
import re
import sqlite3
from modules.ui_components import StandardLabel, StandardEntry, StandardButton, DataTable, ScrollableDropdownMenu, DatePicker, LargeInfoDialog
from modules.db_manager import db_manager


class CheckinPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None
        self.checkins_table = None
        self.search_entry = None
        self.use_date_filter = False
        self._id_index_map = {}
        
        # Color scheme
        self.colors = {
            'primary': '#2563eb',
            'primary_hover': '#1d4ed8',
            'success': '#16a34a',
            'success_hover': '#15803d',
            'danger': '#dc2626',
            'bg_section': '#f8fafc',
            'border': '#e2e8f0',
            'text_secondary': '#64748b'
        }
        
        self.create_widgets()
        self.load_chemical_filter()
        self.load_checkins()
        
    def create_widgets(self):
        """Setup the enhanced check-in form UI"""
        self.frame = ctk.CTkFrame(self.parent)
        
        # Configure grid weight for responsiveness
        self.frame.grid_rowconfigure(0, weight=1)
        self.frame.grid_columnconfigure(0, weight=1)
        
        # Main container for table view
        self.main_container = ctk.CTkFrame(self.frame)
        self.main_container.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.main_container.grid_columnconfigure(0, weight=1)
        self.main_container.grid_rowconfigure(1, weight=1)  # For the table area
        
        # Header Section
        self.create_header(self.main_container)
        
        # Checkins table section
        self.create_checkins_table(self.main_container)
        
        # Add button
        add_button = StandardButton(self.main_container, text="Add New Check-In", command=self.show_checkin_form)
        add_button.grid(row=2, column=0, pady=10)
        
        # Form section (initially hidden)
        self.form_section = ctk.CTkFrame(self.frame)
        self.form_section.grid_columnconfigure(0, weight=1)
        self.form_section.grid_rowconfigure(0, weight=1)
        
        # Create the form widgets in the main window
        self.create_simple_form_widgets(self.form_section)
        
        # Initially hide the form section
        self.form_section.grid_remove()
        
    def create_header(self, parent):
        """Create header to match issue sheet page style"""
        # Table title (similar to issue sheet)
        table_title = StandardLabel(parent, text="Check-In Records", font_size=16)
        table_title.grid(row=0, column=0, pady=5, padx=10, sticky="w")
        
    def create_checkins_table(self, parent):
        """Create checkins table section"""
        table_frame = ctk.CTkFrame(parent)
        table_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(2, weight=1)
        
        # Date range filters
        date_frame = ctk.CTkFrame(table_frame)
        date_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=5)
        
        from_label = StandardLabel(date_frame, text="From Date:")
        from_label.pack(side="left", padx=5)
        
        self.from_date_picker = DatePicker(date_frame)
        self.from_date_picker.pack(side="left", padx=5)
        
        to_label = StandardLabel(date_frame, text="To Date:")
        to_label.pack(side="left", padx=(20, 5))
        
        self.to_date_picker = DatePicker(date_frame)
        self.to_date_picker.pack(side="left", padx=5)
        
        # Chemical filter dropdown
        chem_label = StandardLabel(date_frame, text="Chemical:")
        chem_label.pack(side="left", padx=(20, 5))
        
        self.chemical_filter_dropdown = ScrollableDropdownMenu(date_frame, max_height=200)
        self.chemical_filter_dropdown.pack(side="left", padx=5)
        
        # Date filter buttons
        date_button_frame = ctk.CTkFrame(date_frame)
        date_button_frame.pack(side="right", padx=5)
        
        filter_btn = StandardButton(date_button_frame, text="Filter", command=self.filter_by_date_range, width=80)
        filter_btn.pack(side="left", padx=2)
        
        export_btn = StandardButton(date_button_frame, text="Export to Excel", command=self.export_to_excel, width=80)
        export_btn.pack(side="left", padx=2)
        
        # Search bar
        search_frame = ctk.CTkFrame(table_frame)
        search_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=5)
        
        StandardLabel(search_frame, text="Search:").pack(side="left", padx=5)
        self.search_entry = StandardEntry(search_frame)
        self.search_entry.pack(side="left", padx=5, fill="x", expand=True)
        self.search_entry.bind("<KeyRelease>", self.on_search_change)
        
        # Search buttons
        button_frame = ctk.CTkFrame(search_frame)
        button_frame.pack(side="right", padx=5)
        
        search_btn = StandardButton(button_frame, text="Search", command=self.search_checkins, width=80)
        search_btn.pack(side="left", padx=2)
        
        clear_btn = StandardButton(button_frame, text="Clear", command=self.clear_search, width=80)
        clear_btn.pack(side="left", padx=2)
        
        refresh_btn = StandardButton(button_frame, text="Refresh", command=self.load_checkins, width=80)
        refresh_btn.pack(side="left", padx=2)
        
        # Create checkins table with original columns to avoid overcrowding
        columns = ["Date", "Bill No", "Chemical Name", "Supplier", "Quantity", "Remark"]
        self.checkins_table = DataTable(table_frame, columns, rows_per_page=1000)
        self.checkins_table.grid(row=2, column=0, sticky="nsew", padx=10, pady=10)
        
        # Configure grid weights for table frame
        table_frame.grid_rowconfigure(2, weight=1)
        
        # Bind double-click event for editing
        self.checkins_table.bind("<Double-1>", self.on_double_click)
        
    def load_chemical_filter(self):
        """Load chemical names into the search filter dropdown"""
        try:
            chemicals = db_manager.fetch_all("SELECT DISTINCT name FROM chemicals ORDER BY name")
            chem_list = ["All Chemicals"] + [c["name"] for c in chemicals]
            self.chemical_filter_dropdown.set_values(chem_list)
            
            # Keep current selection if valid, otherwise set to All Chemicals
            current = self.chemical_filter_dropdown.get()
            if current in chem_list:
                self.chemical_filter_dropdown.set(current)
            else:
                self.chemical_filter_dropdown.set("All Chemicals")
        except Exception as e:
            print(f"Error loading chemical filter: {e}")
            if hasattr(self, 'chemical_filter_dropdown') and self.chemical_filter_dropdown:
                self.chemical_filter_dropdown.set_values(["All Chemicals"])
                self.chemical_filter_dropdown.set("All Chemicals")

    def load_checkins(self):
        """Load checkins from database with unified filters"""
        try:
            # Gather filter values
            from_date_obj = self.from_date_picker.get_date() if hasattr(self, 'from_date_picker') and self.from_date_picker else None
            to_date_obj = self.to_date_picker.get_date() if hasattr(self, 'to_date_picker') and self.to_date_picker else None
            
            selected_chemical = "All Chemicals"
            if hasattr(self, 'chemical_filter_dropdown') and self.chemical_filter_dropdown:
                selected_chemical = self.chemical_filter_dropdown.get().strip()
                
            search_term = ""
            if hasattr(self, 'search_entry') and self.search_entry:
                search_term = self.search_entry.get().strip()
                
            # Build dynamic SQL query
            query = """
                SELECT id, created_at, sku, name, vendor as supplier, bill_no, 
                       can_quantity, no_of_cans, total_quantity, unit, batch_no, expiry_date, remark
                FROM checkins
            """
            conditions = []
            params = []
            
            # Apply date filters
            if self.use_date_filter and from_date_obj and to_date_obj:
                from_date = from_date_obj.strftime("%Y-%m-%d")
                to_date = to_date_obj.strftime("%Y-%m-%d")
                conditions.append("DATE(created_at) BETWEEN ? AND ?")
                params.extend([from_date, to_date])
                
            # Apply chemical filter
            if selected_chemical not in ("All Chemicals", "Select Option", ""):
                conditions.append("name = ?")
                params.append(selected_chemical)
                
            # Apply search filter
            if search_term:
                conditions.append("(sku LIKE ? OR name LIKE ? OR vendor LIKE ? OR bill_no LIKE ? OR batch_no LIKE ?)")
                like_term = f"%{search_term}%"
                params.extend([like_term, like_term, like_term, like_term, like_term])
                
            # Append conditions to query
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
                
            query += " ORDER BY created_at DESC"
            
            # Execute query
            checkins = db_manager.fetch_all(query, tuple(params))
            
            # Convert to display format (excluding ID) and store ID mapping
            self._id_index_map.clear()
            data = []
            for i, c in enumerate(checkins):
                self._id_index_map[i] = c["id"]
                row = [
                    c["created_at"][:10] if c["created_at"] else "",
                    c["bill_no"] or "",
                    c["name"] or "",
                    c["supplier"] or "",
                    f"{c['total_quantity']}" if c['total_quantity'] is not None else "0",
                    c["remark"] or ""
                ]
                data.append(row)
                
            if self.checkins_table:
                self.checkins_table.set_data(data)
                
        except Exception as e:
            print(f"Error loading checkins: {e}")
            import traceback
            traceback.print_exc()
            
    def search_checkins(self):
        """Search checkins based on filters"""
        self.load_checkins()
            
    def on_double_click(self, event):
        """Handle double-click on table row to edit record"""
        if not self.checkins_table:
            return
            
        selection = self.checkins_table.selection()
        if selection:
            item_id = selection[0]
            children = self.checkins_table.get_children()
            row_index = children.index(item_id) if item_id in children else -1
            
            if row_index >= 0 and row_index in self._id_index_map:
                db_id = self._id_index_map[row_index]
                checkin = db_manager.fetch_one("""
                    SELECT *, vendor as supplier FROM checkins WHERE id = ?
                """, (db_id,))
                if checkin:
                    self.show_edit_form(checkin)
                    
    def show_edit_form(self, checkin_data):
        """Show the edit form for a checkin record"""
        # Hide the table section
        self.main_container.grid_remove()
        
        # Show the form section
        self.form_section.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        
        # Populate form with existing data
        self.populate_edit_form(checkin_data)
        
    def populate_edit_form(self, checkin_data):
        """Populate the edit form with checkin data"""
        # Set form variables
        # Use ScrollableDropdownMenu set method instead of StringVar
        self.sku_dropdown.set(checkin_data["sku"])
        self.name_entry.configure(state="normal")
        self.name_entry.delete(0, 'end')
        self.name_entry.insert(0, checkin_data["name"])
        self.name_entry.configure(state="readonly")
        self.bill_entry.delete(0, 'end')
        self.bill_entry.insert(0, checkin_data["bill_no"] or "")
        
        # Set supplier using ScrollableDropdownMenu
        self.supplier_dropdown.set(checkin_data["supplier"])
        
        # Set can quantity using radio button variable
        can_qty = str(checkin_data["can_quantity"])
        # Only set if it's one of the valid options
        valid_quantities = ["5", "15", "20", "25", "30", "50", "210"]
        if can_qty in valid_quantities:
            self.can_var.set(can_qty)
        else:
            self.can_var.set("5")  # Default to 5 if not a valid option
        
        # Set number of cans
        self.cans_entry.delete(0, 'end')
        self.cans_entry.insert(0, str(checkin_data["no_of_cans"]))
        
        # Set unit
        self.unit_var.set(checkin_data["unit"])
        
        # Set batch number
        self.batch_entry.delete(0, 'end')
        self.batch_entry.insert(0, checkin_data["batch_no"] or "")
        
        # Set expiry date
        self.expiry_entry.delete(0, 'end')
        self.expiry_entry.insert(0, checkin_data["expiry_date"] or "")
        
        # Set remark
        self.remark_entry.delete(0, 'end')
        self.remark_entry.insert(0, checkin_data["remark"] or "")
        
        # Store the checkin ID for saving
        self.edit_checkin_id = checkin_data["id"]
        
        # Update form header to indicate edit mode
        # Find the title label and update it
        for child in self.form_section.winfo_children():
            if isinstance(child, ctk.CTkFrame):
                for subchild in child.winfo_children():
                    if isinstance(subchild, ctk.CTkLabel) and "Add New Check-In" in subchild.cget("text"):
                        subchild.configure(text="Edit Check-In")
                        break
        
        # Update buttons for edit mode
        self.update_edit_buttons()
        
    def create_action_buttons(self, parent):
        """Create action buttons with modern styling"""
        button_frame = ctk.CTkFrame(parent, fg_color="transparent")
        button_frame.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        button_frame.grid_columnconfigure(0, weight=1)
        
        button_container = ctk.CTkFrame(button_frame, fg_color="transparent")
        button_container.pack()
        
        # Save Button
        save_btn = ctk.CTkButton(
            button_container,
            text="✓ Save Check-In",
            command=self.save_checkin,
            width=180,
            height=50,
            corner_radius=10,
            font=("Segoe UI", 14, "bold"),
            fg_color=self.colors['success'],
            text_color="white",
            hover_color=self.colors['success_hover']
        )
        save_btn.pack(side="left", padx=(0, 15))
        
        # Clear Button
        clear_btn = ctk.CTkButton(
            button_container,
            text="✕ Clear",
            command=self.clear_form,
            width=140,
            height=50,
            corner_radius=10,
            font=("Segoe UI", 14),
            fg_color=self.colors['danger'],
            text_color="white",
            hover_color=self.colors['danger']
        )
        clear_btn.pack(side="left", padx=(0, 15))
        
        # Delete Button
        delete_btn = ctk.CTkButton(
            button_container,
            text="🗑️ Delete",
            command=self.delete_checkin,
            width=140,
            height=50,
            corner_radius=10,
            font=("Segoe UI", 14),
            fg_color="#ef4444",
            text_color="white",
            hover_color="#dc2626"
        )
        delete_btn.pack(side="left", padx=(0, 15))
        
        # Cancel Button
        cancel_btn = ctk.CTkButton(
            button_container,
            text="↩ Cancel",
            command=self.hide_checkin_form,
            width=140,
            height=50,
            corner_radius=10,
            font=("Segoe UI", 14),
            fg_color="gray",
            text_color="white",
            hover_color="#555555"
        )
        cancel_btn.pack(side="left")
        
        # Store references to buttons for later use
        self.main_save_button = save_btn
        
    def save_checkin(self):
        """Save the check-in record with comprehensive validation"""
        # Get values using ScrollableDropdownMenu get method
        checkin_date = self.checkin_date_entry.get().strip()
        sku = self.sku_dropdown.get().strip()
        name = self.name_entry.get().strip()
        bill_no = self.bill_entry.get().strip()
        # Get supplier using ScrollableDropdownMenu get method
        supplier = self.supplier_dropdown.get().strip()
        # Get can quantity from radio button variable
        can_quantity = self.can_var.get().strip()
        no_of_cans = self.cans_entry.get().strip()
        unit = self.unit_var.get().strip()
        batch_no = self.batch_entry.get().strip()
        expiry_date = self.expiry_entry.get().strip()
        remark = self.remark_entry.get().strip()
        
        # Input validation
        if not checkin_date:
            messagebox.showwarning("Warning", "Please enter checkin date")
            return
            
        if not sku or sku == "No SKUs available" or sku == "Select Option":
            messagebox.showwarning("Warning", "Please select a valid SKU")
            return
            
        # Validate SKU format
        if not re.match(r'^[A-Za-z0-9\-_]+$', sku):
            messagebox.showwarning("Warning", "Invalid SKU format. Only alphanumeric characters, hyphens, and underscores allowed.")
            return
            
        if not name:
            messagebox.showwarning("Warning", "Please select a chemical name")
            return
            
        # Validate name format
        if len(name) > 100:
            messagebox.showwarning("Warning", "Chemical name is too long (maximum 100 characters)")
            return
            
        # Validate bill number
        if len(bill_no) > 50:
            messagebox.showwarning("Warning", "Bill number is too long (maximum 50 characters)")
            return
            
        # Validate supplier
        if supplier == "No suppliers available" or supplier == "Select Option":
            messagebox.showwarning("Warning", "Please add suppliers in the Suppliers section first")
            return
            
        if len(supplier) > 50:
            messagebox.showwarning("Warning", "Supplier name is too long (maximum 50 characters)")
            return
            
        try:
            can_quantity = float(can_quantity) if can_quantity else 0.0
            if can_quantity < 0:
                messagebox.showwarning("Warning", "Can quantity cannot be negative")
                return
        except ValueError:
            messagebox.showwarning("Warning", "Can quantity must be a positive number")
            return
            
        try:
            no_of_cans = int(no_of_cans) if no_of_cans else 0
            if no_of_cans < 0:
                messagebox.showwarning("Warning", "Number of cans cannot be negative")
                self.cans_entry.focus()
                return
            if no_of_cans == 0:
                messagebox.showwarning("Warning", "Please enter the number of cans")
                self.cans_entry.focus()
                return
        except ValueError:
            messagebox.showwarning("Warning", "Number of cans must be a positive integer")
            self.cans_entry.focus()
            return
            
        # Calculate total quantity
        total_quantity = can_quantity * no_of_cans
            
        # Validate unit
        valid_units = ["litre", "kilogram", "nos", "gram"]
        if unit not in valid_units:
            messagebox.showwarning("Warning", f"Invalid unit. Must be one of: {', '.join(valid_units)}")
            return
            
        # Validate date format
        try:
            datetime.datetime.strptime(checkin_date, "%Y-%m-%d")
        except ValueError:
            messagebox.showwarning("Warning", "Checkin date must be in YYYY-MM-DD format")
            return
            
        # Validate expiry date if provided
        if expiry_date:
            # Check format first
            if not re.match(r'^\d{4}-\d{2}-\d{2}$', expiry_date):
                messagebox.showwarning("Warning", "Expiry date must be in YYYY-MM-DD format")
                self.expiry_entry.focus()
                return
                
            try:
                expiry_datetime = datetime.datetime.strptime(expiry_date, "%Y-%m-%d")
                # Check if date is not too far in the past or future
                current_date = datetime.datetime.now()
                if expiry_datetime < current_date - datetime.timedelta(days=365*10):
                    messagebox.showwarning("Warning", "Expiry date is too far in the past")
                    return
                if expiry_datetime > current_date + datetime.timedelta(days=365*10):
                    messagebox.showwarning("Warning", "Expiry date is too far in the future")
                    return
            except ValueError:
                messagebox.showwarning("Warning", "Expiry date must be in YYYY-MM-DD format")
                self.expiry_entry.focus()
                return
                
        # Save to database
        try:
            # Use the checkin date as the created_at timestamp
            checkin_timestamp = f"{checkin_date}T00:00:00"
            
            # Check if we're editing an existing record
            if hasattr(self, 'edit_checkin_id'):
                # Get the old record to calculate the difference
                old_record = db_manager.fetch_one("SELECT * FROM checkins WHERE id = ?", (self.edit_checkin_id,))
                
                # Update existing record
                db_manager.execute_query("""
                    UPDATE checkins SET
                    sku = ?, name = ?, bill_no = ?, vendor = ?, can_quantity = ?, 
                    no_of_cans = ?, total_quantity = ?, unit = ?, batch_no = ?, 
                    expiry_date = ?, remark = ?
                    WHERE id = ?
                """, (sku, name, bill_no, supplier, can_quantity, no_of_cans, total_quantity, unit, batch_no, expiry_date, remark, self.edit_checkin_id))
                
                # Log the update activity
                if old_record:
                    changes = []
                    fields = {
                        'sku': 'SKU', 'name': 'Name', 'bill_no': 'Bill No', 'vendor': 'Supplier',
                        'can_quantity': 'Can Qty', 'no_of_cans': 'No of Cans', 'total_quantity': 'Total Qty',
                        'unit': 'Unit', 'batch_no': 'Batch No', 'expiry_date': 'Expiry Date', 'remark': 'Remark'
                    }
                    for key, label in fields.items():
                        old_val = old_record.get(key)
                        new_val = None
                        if key == 'sku': new_val = sku
                        elif key == 'name': new_val = name
                        elif key == 'bill_no': new_val = bill_no
                        elif key == 'vendor': new_val = supplier
                        elif key == 'can_quantity': new_val = can_quantity
                        elif key == 'no_of_cans': new_val = no_of_cans
                        elif key == 'total_quantity': new_val = total_quantity
                        elif key == 'unit': new_val = unit
                        elif key == 'batch_no': new_val = batch_no
                        elif key == 'expiry_date': new_val = expiry_date
                        elif key == 'remark': new_val = remark
                        
                        # Compare
                        if isinstance(old_val, float) or isinstance(new_val, float) or isinstance(old_val, int) or isinstance(new_val, int):
                            try:
                                if float(old_val) != float(new_val):
                                    changes.append(f"{label}: {old_val} -> {new_val}")
                            except:
                                if str(old_val) != str(new_val):
                                    changes.append(f"{label}: {old_val} -> {new_val}")
                        else:
                            if str(old_val or '') != str(new_val or ''):
                                changes.append(f"{label}: '{old_val or ''}' -> '{new_val or ''}'")
                    
                    details = f"Updated Check-In - Chemical: {name} (SKU: {sku}). Changes: " + (", ".join(changes) if changes else "None")
                    db_manager.log_activity("UPDATE", "checkins", self.edit_checkin_id, details)
                
                # Calculate updated stock and show popup
                updated_stock = self._calculate_current_stock(sku)
                old_stock = round(updated_stock - total_quantity, 2)
                LargeInfoDialog(
                    self.frame.winfo_toplevel(),
                    "Check-In Updated",
                    f"Check-in record updated successfully!\n\n"
                    f"📦 Chemical Name: {name}\n\n"
                    f"📊 Old Stock: {old_stock} {unit}\n"
                    f"🔄 Updated Quantity: {total_quantity} {unit}\n"
                    f"📈 Updated Stock: {updated_stock} {unit}",
                    icon="✅"
                )
            else:
                # Insert new record with custom checkin date
                db_manager.execute_query("""
                    INSERT INTO checkins 
                    (sku, name, bill_no, vendor, can_quantity, no_of_cans, total_quantity, unit, batch_no, expiry_date, remark, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (sku, name, bill_no, supplier, can_quantity, no_of_cans, total_quantity, unit, batch_no, expiry_date, remark, checkin_timestamp))
                
                # Calculate updated stock and show popup
                updated_stock = self._calculate_current_stock(sku)
                old_stock = round(updated_stock - total_quantity, 2)
                LargeInfoDialog(
                    self.frame.winfo_toplevel(),
                    "Check-In Successful",
                    f"Check-in saved successfully!\n\n"
                    f"📦 Chemical Name: {name}\n\n"
                    f"📊 Old Stock: {old_stock} {unit}\n"
                    f"➕ New Check-In: {total_quantity} {unit}\n"
                    f"📈 Updated Stock: {updated_stock} {unit}",
                    icon="✅"
                )
            
            self.clear_form()
            self.load_checkins()  # Refresh the table
            self.hide_checkin_form()  # Hide form and show table
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save check-in: {str(e)}")
            
    def _calculate_current_stock(self, sku):
        """Calculate the current stock level for a given SKU"""
        try:
            result = db_manager.fetch_one("""
                SELECT
                    COALESCE((SELECT SUM(can_quantity * no_of_cans) FROM checkins WHERE sku = ?), 0) as total_inward,
                    COALESCE((SELECT SUM(quantity * no_of_cans) FROM issue_sheet WHERE sku = ?), 0) as total_issue
            """, (sku, sku))

            if result:
                return (result["total_inward"] or 0) - (result["total_issue"] or 0)
            return 0
        except Exception:
            return 0
            
    def clear_form(self):
        """Clear all form fields and reset to default empty state"""
        self.clear_simple_form()
        
        # Reload SKUs and suppliers to ensure they're up to date
        self.refresh_dropdowns()
        
        # Ensure the SKU dropdown has focus after a short delay to allow UI to update
        if hasattr(self, 'sku_dropdown') and self.frame:
            self.frame.after(100, lambda: self.sku_dropdown.focus_set())
        
        # Force a UI refresh to ensure all widgets are properly updated
        if self.frame:
            self.frame.update_idletasks()
            
    def refresh_dropdowns(self):
        """Refresh all dropdowns to ensure they show current data"""
        # Clear any residual data before refreshing
        self.sku_dropdown.set("Select Option")
        self.name_entry.configure(state="normal")
        self.name_entry.delete(0, 'end')
        self.name_entry.configure(state="readonly")
        self.supplier_dropdown.set("Select Option")
        
        # Refresh dropdown data
        self.load_skus()
        self.load_suppliers()
        
        # Force UI update
        if self.frame:
            self.frame.update_idletasks()
            
    def load_skus(self):
        """Load SKUs from database into dropdown"""
        try:
            skus = db_manager.fetch_all("SELECT sku FROM chemicals ORDER BY sku")
            sku_list = [row["sku"] for row in skus]
            
            # Use set_values method for ScrollableDropdownMenu
            self.sku_dropdown.set_values(sku_list)
            
            # Handle different cases
            if not sku_list:
                # No SKUs available
                self.sku_dropdown.set("No SKUs available")
            else:
                # SKUs are available, clear selection to show empty state
                self.sku_dropdown.set("Select Option")
                
                # Force UI update
                if self.frame:
                    self.frame.update_idletasks()
                self.sku_dropdown.update()
                
        except Exception as e:
            print(f"Error loading SKUs: {e}")
            self.sku_dropdown.set("Error loading SKUs")
            
    def load_suppliers(self):
        """Load suppliers from database into ScrollableDropdownMenu"""
        try:
            # Query database for suppliers
            rows = db_manager.fetch_all("SELECT name FROM suppliers ORDER BY name")
            supplier_names = [row["name"] for row in rows] if rows else []
            
            # Set values for supplier dropdown
            self.supplier_dropdown.set_values(supplier_names)
            
            # Set default supplier if available
            if not supplier_names:
                self.supplier_dropdown.set("No suppliers available")
            else:
                # Only set to first supplier if no supplier is currently selected
                current_selection = self.supplier_dropdown.get()
                if not current_selection or current_selection == "Select Option":
                    self.supplier_dropdown.set(supplier_names[0])
                
        except Exception as e:
            print(f"Error loading suppliers: {e}")
            self.supplier_dropdown.set("Error loading suppliers")
        
    def on_sku_selected(self, sku):
        """Handle SKU selection with validation"""
        if sku and sku != "No SKUs available":
            # Sanitize input to prevent injection
            if not re.match(r'^[A-Za-z0-9\-_]+$', sku):
                messagebox.showwarning("Warning", "Invalid SKU format")
                self.name_entry.configure(state="normal")
                self.name_entry.delete(0, 'end')
                self.name_entry.configure(state="readonly")
                return
                
            chemical = db_manager.fetch_one("SELECT name FROM chemicals WHERE sku = ?", (sku,))
            if chemical:
                self.name_entry.configure(state="normal")
                self.name_entry.delete(0, 'end')
                self.name_entry.insert(0, chemical["name"])
                self.name_entry.configure(state="readonly")
            else:
                self.name_entry.configure(state="normal")
                self.name_entry.delete(0, 'end')
                self.name_entry.configure(state="readonly")
                
    def on_search_change(self, event):
        """Handle search entry changes"""
        # Real-time search as user types
        self.search_checkins()
        
    def clear_search(self):
        """Clear search entry and reload all checkins"""
        if self.search_entry:
            self.search_entry.delete(0, "end")
        if hasattr(self, 'chemical_filter_dropdown') and self.chemical_filter_dropdown:
            self.chemical_filter_dropdown.set("All Chemicals")
        self.use_date_filter = False
        self.load_checkins()
        
    def show(self):
        """Show the checkin page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
            # Refresh data and chemical filter when showing the page
            self.load_chemical_filter()
            self.load_checkins()
            # Ensure table is visible (in case form was left open)
            self.form_section.grid_remove()
            self.main_container.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        
    def hide(self):
        """Hide the checkin page"""
        if self.frame:
            self.frame.pack_forget()
            
    def show_checkin_form(self):
        """Show the checkin form for adding a new record"""
        # Hide the table section
        self.main_container.grid_remove()
        
        # Show the form section
        self.form_section.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        
        # Clear the form for new entry
        self.clear_form()
        
        # Load data
        self.load_skus()
        self.load_suppliers()
        
        # Auto-focus first field
        if hasattr(self, 'sku_dropdown') and self.frame:
            self.frame.after(100, lambda: self.sku_dropdown.focus())
            
        # Ensure save button is enabled
        if hasattr(self, 'save_button') and self.save_button:
            self.save_button.configure(state="normal", text="Save")
            
    def hide_checkin_form(self):
        """Hide the checkin form and show the table"""
        # Hide the form section
        self.form_section.grid_remove()
        
        # Show the table section
        self.main_container.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        
        # Clear the form
        self.clear_form()
        
    def create_form_widgets(self, parent):
        """Create the checkin form widgets"""
        # Configure grid weight for responsiveness
        parent.grid_rowconfigure(0, weight=1)
        parent.grid_columnconfigure(0, weight=1)
        
        # Main scrollable frame
        main_container = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        main_container.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        main_container.grid_columnconfigure(0, weight=1)
        
        # Header Section
        self.create_form_header(main_container)
        
        # Form Container with shadow effect
        form_container = ctk.CTkFrame(main_container, corner_radius=15, border_width=2, border_color=self.colors['border'])
        form_container.grid(row=1, column=0, sticky="ew", pady=(0, 20))
        form_container.grid_columnconfigure(0, weight=1)
        
        # Product Information Section
        self.create_section(form_container, "📦 Product Information", 0)
        self.create_product_fields(form_container, 1)
        
        # Order Details Section
        self.create_section(form_container, "📋 Order Details", 2)
        self.create_order_fields(form_container, 3)
        
        # Quantity & Measurement Section
        self.create_section(form_container, "📊 Quantity & Measurement", 4)
        self.create_quantity_fields(form_container, 5)
        
        # Batch Information Section
        self.create_section(form_container, "🏷️ Batch Information", 6)
        self.create_batch_fields(form_container, 7)
        
        # Action Buttons
        self.create_action_buttons(main_container)
        
        # Bind mouse wheel scrolling
        self._bind_mouse_wheel_scrolling(main_container)
        
    def create_form_header(self, parent):
        """Create modern header with icon and title for form"""
        header_frame = ctk.CTkFrame(parent, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 30))
        header_frame.grid_columnconfigure(0, weight=1)
        
        # Title with icon
        title_container = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_container.pack()
        
        title_label = ctk.CTkLabel(
            title_container, 
            text="📥 Check-In New Stock",
            font=("Segoe UI", 32, "bold"),
            text_color=self.colors['primary']
        )
        title_label.pack()
        
        subtitle_label = ctk.CTkLabel(
            title_container,
            text="Add new inventory to your chemical stock",
            font=("Segoe UI", 14),
            text_color=self.colors['text_secondary']
        )
        subtitle_label.pack(pady=(5, 0))
        
    def create_section(self, parent, title, row):
        """Create section header"""
        section_frame = ctk.CTkFrame(parent, fg_color=self.colors['bg_section'], corner_radius=10)
        section_frame.grid(row=row, column=0, sticky="ew", padx=20, pady=(20, 10))
        
        section_label = ctk.CTkLabel(
            section_frame,
            text=title,
            font=("Segoe UI", 16, "bold"),
            anchor="w",
            text_color="black"  # Explicitly set text color for visibility
        )
        section_label.pack(fill="x", padx=15, pady=12)
        
    def create_product_fields(self, parent, row):
        """Create product information fields with scrolling dropdowns"""
        content_frame = ctk.CTkFrame(parent, fg_color="transparent")
        content_frame.grid(row=row, column=0, sticky="ew", padx=20, pady=(0, 10))
        content_frame.grid_columnconfigure(1, weight=1)
        
        # SKU Code
        sku_label = ctk.CTkLabel(
            content_frame, 
            text="SKU Code *",
            font=("Segoe UI", 13, "bold"),
            anchor="w",
            text_color="black"  # Explicitly set text color for visibility
        )
        sku_label.grid(row=0, column=0, sticky="w", pady=8, padx=(10, 20))
        
        # Use ScrollableDropdownMenu for SKU selection
        self.sku_dropdown = ScrollableDropdownMenu(
            content_frame,
            on_select=self.on_sku_selected,
            max_height=200
        )
        self.sku_dropdown.grid(row=0, column=1, sticky="ew", pady=8, padx=(0, 10))
        
        # Chemical Name (Auto-filled)
        name_label = ctk.CTkLabel(
            content_frame,
            text="Chemical Name",
            font=("Segoe UI", 13, "bold"),
            anchor="w",
            text_color="black"  # Explicitly set text color for visibility
        )
        name_label.grid(row=1, column=0, sticky="w", pady=8, padx=(10, 20))
        
        self.name_var = ctk.StringVar()
        self.name_entry = ctk.CTkEntry(
            content_frame,
            textvariable=self.name_var,
            state="readonly",
            font=("Segoe UI", 12),
            height=40,
            corner_radius=8,
            border_width=2,
            fg_color="#f1f5f9"
        )
        self.name_entry.grid(row=1, column=1, sticky="ew", pady=8, padx=(0, 10))
        
    def create_order_fields(self, parent, row):
        """Create order details fields with scrolling dropdown for supplier"""
        content_frame = ctk.CTkFrame(parent, fg_color="transparent")
        content_frame.grid(row=row, column=0, sticky="ew", padx=20, pady=(0, 10))
        content_frame.grid_columnconfigure(1, weight=1)
        
        # Bill No. / DC No.
        bill_label = ctk.CTkLabel(
            content_frame,
            text="Bill No. / DC No.",
            font=("Segoe UI", 13, "bold"),
            anchor="w",
            text_color="black"  # Explicitly set text color for visibility
        )
        bill_label.grid(row=0, column=0, sticky="w", pady=8, padx=(10, 20))
        
        self.bill_entry = ctk.CTkEntry(
            content_frame,
            placeholder_text="Enter bill or delivery challan number",
            font=("Segoe UI", 12),
            height=40,
            corner_radius=8,
            border_width=2
        )
        self.bill_entry.grid(row=0, column=1, sticky="ew", pady=8, padx=(0, 10))
        self.bill_entry.bind('<Return>', lambda e: self.cans_entry.focus())
        
        # Supplier Name
        supplier_label = ctk.CTkLabel(
            content_frame,
            text="Supplier Name *",
            font=("Segoe UI", 13, "bold"),
            anchor="w",
            text_color="black"  # Explicitly set text color for visibility
        )
        supplier_label.grid(row=1, column=0, sticky="w", pady=8, padx=(10, 20))
        
        # Use ScrollableDropdownMenu for supplier selection
        self.supplier_dropdown = ScrollableDropdownMenu(
            content_frame,
            max_height=200
        )
        self.supplier_dropdown.grid(row=1, column=1, sticky="ew", pady=8, padx=(0, 10))
        
    def create_quantity_fields(self, parent, row):
        """Create quantity and measurement fields"""
        content_frame = ctk.CTkFrame(parent, fg_color="transparent")
        content_frame.grid(row=row, column=0, sticky="ew", padx=20, pady=(0, 10))
        content_frame.grid_columnconfigure(1, weight=1)
        
        # Can Quantity
        can_label = ctk.CTkLabel(
            content_frame,
            text="Can Quantity (L/Kg) *",
            font=("Segoe UI", 13, "bold"),
            anchor="w",
            text_color="black"  # Explicitly set text color for visibility
        )
        can_label.grid(row=0, column=0, sticky="nw", pady=8, padx=(10, 20))
        
        can_container = ctk.CTkFrame(content_frame, fg_color="transparent")
        can_container.grid(row=0, column=1, sticky="ew", pady=8, padx=(0, 10))
        
        self.can_var = ctk.StringVar(value="5")
        can_quantities = ["5", "15", "20", "25", "30", "50", "210"]
        
        # Create responsive grid for can quantities
        for i, qty in enumerate(can_quantities):
            radio = ctk.CTkRadioButton(
                can_container,
                text=f"{qty}",
                variable=self.can_var,
                value=qty,
                font=("Segoe UI", 12),
                radiobutton_width=20,
                radiobutton_height=20
            )
            radio.grid(row=i//4, column=i%4, sticky="w", padx=(0, 15), pady=5)
        
        # No. of Cans
        cans_label = ctk.CTkLabel(
            content_frame,
            text="No. of Cans / Material *",
            font=("Segoe UI", 13, "bold"),
            anchor="w",
            text_color="black"  # Explicitly set text color for visibility
        )
        cans_label.grid(row=1, column=0, sticky="w", pady=8, padx=(10, 20))
        
        self.cans_entry = ctk.CTkEntry(
            content_frame,
            placeholder_text="Enter number of cans",
            font=("Segoe UI", 12),
            height=40,
            corner_radius=8,
            border_width=2
        )
        self.cans_entry.grid(row=1, column=1, sticky="ew", pady=8, padx=(0, 10))
        self.cans_entry.bind('<Return>', lambda e: self.batch_entry.focus())
        
        # Add real-time calculation display
        self.total_label = ctk.CTkLabel(
            content_frame,
            text="Total Quantity: 0",
            font=("Segoe UI", 12, "italic"),
            text_color=self.colors['success']
        )
        self.total_label.grid(row=2, column=1, sticky="w", pady=(0, 8), padx=(0, 10))
        
        # Bind calculation
        self.cans_entry.bind('<KeyRelease>', self.calculate_total)
        
        # Unit of Measure
        unit_label = ctk.CTkLabel(
            content_frame,
            text="Unit of Measure *",
            font=("Segoe UI", 13, "bold"),
            anchor="w",
            text_color="black"  # Explicitly set text color for visibility
        )
        unit_label.grid(row=3, column=0, sticky="nw", pady=8, padx=(10, 20))
        
        unit_container = ctk.CTkFrame(content_frame, fg_color="transparent")
        unit_container.grid(row=3, column=1, sticky="ew", pady=8, padx=(0, 10))
        
        self.unit_var = ctk.StringVar(value="litre")
        units = [
            ("📦 Litre", "litre"),
            ("⚖️ Kilogram", "kilogram"),
            ("🔢 Nos", "nos"),
            ("📏 Gram", "gram")
        ]
        
        for i, (label, value) in enumerate(units):
            radio = ctk.CTkRadioButton(
                unit_container,
                text=label,
                variable=self.unit_var,
                value=value,
                font=("Segoe UI", 12),
                radiobutton_width=20,
                radiobutton_height=20
            )
            radio.grid(row=i//2, column=i%2, sticky="w", padx=(0, 20), pady=5)
        
    def create_batch_fields(self, parent, row):
        """Create batch information fields"""
        content_frame = ctk.CTkFrame(parent, fg_color="transparent")
        content_frame.grid(row=row, column=0, sticky="ew", padx=20, pady=(0, 20))
        content_frame.grid_columnconfigure(1, weight=1)
        
        # Batch Number
        batch_label = ctk.CTkLabel(
            content_frame,
            text="Batch Number",
            font=("Segoe UI", 13, "bold"),
            anchor="w",
            text_color="black"  # Explicitly set text color for visibility
        )
        batch_label.grid(row=0, column=0, sticky="w", pady=8, padx=(10, 20))
        
        self.batch_entry = ctk.CTkEntry(
            content_frame,
            placeholder_text="Enter batch number",
            font=("Segoe UI", 12),
            height=40,
            corner_radius=8,
            border_width=2
        )
        self.batch_entry.grid(row=0, column=1, sticky="ew", pady=8, padx=(0, 10))
        self.batch_entry.bind('<Return>', lambda e: self.expiry_entry.focus())
        
        # Expiry Date
        expiry_label = ctk.CTkLabel(
            content_frame,
            text="Expiry Date",
            font=("Segoe UI", 13, "bold"),
            anchor="w",
            text_color="black"  # Explicitly set text color for visibility
        )
        expiry_label.grid(row=1, column=0, sticky="w", pady=8, padx=(10, 20))
        
        expiry_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        expiry_frame.grid(row=1, column=1, sticky="ew", pady=8, padx=(0, 10))
        expiry_frame.grid_columnconfigure(0, weight=1)
        
        self.expiry_entry = ctk.CTkEntry(
            expiry_frame,
            placeholder_text="YYYY-MM-DD",
            font=("Segoe UI", 12),
            height=40,
            corner_radius=8,
            border_width=2
        )
        self.expiry_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.expiry_entry.bind('<Return>', lambda e: self.save_checkin())
        
        # Today button
        today_btn = ctk.CTkButton(
            expiry_frame,
            text="Today",
            command=self.set_today,
            width=80,
            height=40,
            corner_radius=8,
            font=("Segoe UI", 11)
        )
        today_btn.grid(row=0, column=1)
        
        # Format hint
        hint_label = ctk.CTkLabel(
            content_frame,
            text="💡 Use YYYY-MM-DD format (e.g., 2025-12-31)",
            font=("Segoe UI", 10, "italic"),
            text_color=self.colors['text_secondary']
        )
        hint_label.grid(row=2, column=1, sticky="w", pady=(0, 8), padx=(0, 10))
        
    def calculate_total(self, event=None):
        """Calculate and display total quantity"""
        try:
            can_qty = float(self.can_var.get())
            no_cans = int(self.cans_entry.get() or 0)
            total = can_qty * no_cans
            unit = self.unit_var.get()
            self.total_label.configure(text=f"Total Quantity: {total} {unit}")
        except (ValueError, TypeError):
            self.total_label.configure(text="Total Quantity: 0")
            
    def set_today(self):
        """Set today's date in expiry field"""
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        self.expiry_entry.delete(0, 'end')
        self.expiry_entry.insert(0, today)

    def create_simple_form_widgets(self, parent):
        """Create a simplified checkin form widgets matching issue sheet style"""
        # Main form area with scrolling capability
        main_frame = ctk.CTkScrollableFrame(parent, width=600, height=400)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Form title
        title = StandardLabel(main_frame, text="Add New Check-In", font_size=16)
        title.pack(pady=10)
        
        # Checkin Date
        date_frame = ctk.CTkFrame(main_frame)
        date_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(date_frame, text="Checkin Date:").pack(side="left", padx=5)
        self.checkin_date_entry = ctk.CTkEntry(date_frame)
        self.checkin_date_entry.pack(side="left", padx=5, fill="x", expand=True)
        # Set default to today's date
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        self.checkin_date_entry.insert(0, today)
        
        # SKU Code (Scrollable Dropdown)
        sku_frame = ctk.CTkFrame(main_frame)
        sku_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(sku_frame, text="SKU Code:").pack(side="left", padx=5)
        self.sku_dropdown = ScrollableDropdownMenu(sku_frame, on_select=self.on_sku_selected, max_height=200)
        self.sku_dropdown.pack(side="left", padx=5, fill="x", expand=True)
        
        # Chemical Name (Auto-filled)
        name_frame = ctk.CTkFrame(main_frame)
        name_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(name_frame, text="Chemical Name:").pack(side="left", padx=5)
        self.name_entry = ctk.CTkEntry(name_frame, state="readonly")
        self.name_entry.pack(side="left", padx=5, fill="x", expand=True)
        
        # Order Details
        order_frame = ctk.CTkFrame(main_frame)
        order_frame.pack(fill="x", pady=5, padx=20)
        
        bill_label = StandardLabel(order_frame, text="Bill No:")
        bill_label.pack(side="left", padx=5)
        self.bill_entry = ctk.CTkEntry(order_frame)
        self.bill_entry.pack(side="left", padx=5, fill="x", expand=True)
        
        # Supplier (Scrollable Dropdown)
        supplier_frame = ctk.CTkFrame(main_frame)
        supplier_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(supplier_frame, text="Supplier:").pack(side="left", padx=5)
        self.supplier_dropdown = ScrollableDropdownMenu(supplier_frame, max_height=200)
        self.supplier_dropdown.pack(side="left", padx=5, fill="x", expand=True)
        
        # Quantity Section
        qty_frame = ctk.CTkFrame(main_frame)
        qty_frame.pack(fill="x", pady=10, padx=20)
        
        # Can Quantity (Radio Buttons)
        can_qty_label = StandardLabel(qty_frame, text="Can Quantity:")
        can_qty_label.grid(row=0, column=0, sticky="w", padx=5)
        
        # Radio button frame
        radio_frame = ctk.CTkFrame(qty_frame, fg_color="transparent")
        radio_frame.grid(row=1, column=0, columnspan=2, sticky="w", padx=5, pady=5)
        
        # Radio button values
        can_quantities = ["5", "15", "20", "25", "30", "50", "210"]
        self.can_var = ctk.StringVar(value="5")  # Default value
        
        for i, qty in enumerate(can_quantities):
            radio = ctk.CTkRadioButton(radio_frame, text=qty, variable=self.can_var, value=qty)
            radio.grid(row=0, column=i, padx=5)
            
        # Unit Selection
        unit_label = StandardLabel(qty_frame, text="Unit:")
        unit_label.grid(row=2, column=0, sticky="w", padx=5, pady=(10, 0))
        
        unit_frame = ctk.CTkFrame(qty_frame, fg_color="transparent")
        unit_frame.grid(row=3, column=0, columnspan=2, sticky="w", padx=5, pady=5)
        
        self.unit_var = ctk.StringVar(value="litre")
        units = [("Litre", "litre"), ("Kilogram", "kilogram"), ("Nos", "nos"), ("Gram", "gram")]
        
        # Create radio buttons for unit selection
        for i, (label, value) in enumerate(units):
            radio = ctk.CTkRadioButton(unit_frame, text=label, variable=self.unit_var, value=value)
            radio.pack(side="left", padx=5)
        
        # No. of Cans
        cans_label = StandardLabel(qty_frame, text="No. of Cans:")
        cans_label.grid(row=4, column=0, sticky="w", padx=5, pady=(10, 0))
        self.cans_entry = ctk.CTkEntry(qty_frame)
        self.cans_entry.grid(row=5, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        self.cans_entry.bind('<KeyRelease>', self.calculate_total)
        
        # Total Quantity Display
        self.total_label = StandardLabel(qty_frame, text="Total Quantity: 0")
        self.total_label.grid(row=6, column=0, columnspan=2, sticky="w", padx=5, pady=(10, 0))
        
        # Batch and Expiry
        batch_expiry_frame = ctk.CTkFrame(main_frame)
        batch_expiry_frame.pack(fill="x", pady=5, padx=20)
        
        # Batch Number
        batch_label = StandardLabel(batch_expiry_frame, text="Batch No:")
        batch_label.grid(row=0, column=0, sticky="w", padx=5)
        self.batch_entry = ctk.CTkEntry(batch_expiry_frame)
        self.batch_entry.grid(row=0, column=1, sticky="ew", padx=5)
        batch_expiry_frame.grid_columnconfigure(1, weight=1)
        
        # Expiry Date
        expiry_label = StandardLabel(batch_expiry_frame, text="Expiry Date:")
        expiry_label.grid(row=1, column=0, sticky="w", padx=5, pady=(10, 0))
        self.expiry_entry = ctk.CTkEntry(batch_expiry_frame, placeholder_text="YYYY-MM-DD")
        self.expiry_entry.grid(row=1, column=1, sticky="ew", padx=5, pady=(10, 0))
        
        # Remark
        remark_label = StandardLabel(batch_expiry_frame, text="Remark:")
        remark_label.grid(row=2, column=0, sticky="w", padx=5, pady=(10, 0))
        self.remark_entry = ctk.CTkEntry(batch_expiry_frame)
        self.remark_entry.grid(row=2, column=1, sticky="ew", padx=5, pady=(10, 0))
        
        # Buttons
        self.button_frame = ctk.CTkFrame(main_frame)
        self.button_frame.pack(fill="x", pady=20, padx=20)
        
        self.cancel_button = ctk.CTkButton(self.button_frame, text="Cancel", command=self.hide_checkin_form)
        self.cancel_button.pack(side="left", padx=5)
        
        self.save_button = ctk.CTkButton(self.button_frame, text="Save", command=self.save_checkin)
        self.save_button.pack(side="left", padx=5)
        
        # Ensure the save button is visible and properly configured
        if not hasattr(self, 'save_button') or self.save_button is None:
            self.save_button = ctk.CTkButton(self.button_frame, text="Save", command=self.save_checkin)
            self.save_button.pack(side="left", padx=5)
        
        # Load initial data
        self.load_skus()
        self.load_suppliers()
        
        # Bind mouse wheel scrolling
        self._bind_mouse_wheel_scrolling(main_frame)
        
    def _bind_mouse_wheel_scrolling(self, scrollable_frame):
        """Bind mouse wheel scrolling to the scrollable frame"""
        def _on_mouse_wheel(event):
            # Windows and Linux use different events
            if event.num == 4 or event.delta > 0:
                scrollable_frame._parent_canvas.yview_scroll(-1, "units")
            elif event.num == 5 or event.delta < 0:
                scrollable_frame._parent_canvas.yview_scroll(1, "units")
        
        # Bind to both the frame and its children
        scrollable_frame.bind("<MouseWheel>", _on_mouse_wheel)  # Windows
        scrollable_frame.bind("<Button-4>", _on_mouse_wheel)    # Linux
        scrollable_frame.bind("<Button-5>", _on_mouse_wheel)    # Linux
        
        # Also bind to all child widgets
        for child in scrollable_frame.winfo_children():
            child.bind("<MouseWheel>", _on_mouse_wheel)
            child.bind("<Button-4>", _on_mouse_wheel)
            child.bind("<Button-5>", _on_mouse_wheel)
            # Recursively bind to grandchildren
            if hasattr(child, 'winfo_children'):
                for grandchild in child.winfo_children():
                    grandchild.bind("<MouseWheel>", _on_mouse_wheel)
                    grandchild.bind("<Button-4>", _on_mouse_wheel)
                    grandchild.bind("<Button-5>", _on_mouse_wheel)
                    
    def clear_simple_form(self):
        """Clear all form fields in the simplified form"""
        # Clear checkin date
        self.checkin_date_entry.delete(0, 'end')
        # Set default to today's date
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        self.checkin_date_entry.insert(0, today)
        
        # Clear SKU selection using ScrollableDropdownMenu
        self.sku_dropdown.set("Select Option")
        self.name_entry.configure(state="normal")
        self.name_entry.delete(0, 'end')
        self.name_entry.configure(state="readonly")
        
        # Clear order details
        self.bill_entry.delete(0, 'end')
        
        # Clear and reset supplier selection using ScrollableDropdownMenu
        self.supplier_dropdown.set("Select Option")
        
        # Reset quantity fields
        self.can_var.set("5")  # Default value
        self.cans_entry.delete(0, 'end')
        
        # Reset unit
        self.unit_var.set("litre")
        
        # Clear batch and expiry
        self.batch_entry.delete(0, 'end')
        self.expiry_entry.delete(0, 'end')
        self.remark_entry.delete(0, 'end')
        
        # Update total display
        self.calculate_total()
        
        # Remove edit mode if present
        if hasattr(self, 'edit_checkin_id'):
            delattr(self, 'edit_checkin_id')
            
    def update_edit_buttons(self):
        """Update buttons for edit mode"""
        # Change save button to update
        if hasattr(self, 'save_button') and self.save_button:
            self.save_button.configure(text="Update")
        elif hasattr(self, 'main_save_button') and self.main_save_button:
            self.main_save_button.configure(text="Update")
        
        # Add delete button if it doesn't exist
        if not hasattr(self, 'delete_button'):
            self.delete_button = ctk.CTkButton(self.button_frame, text="Delete", command=self.delete_checkin, fg_color="red")
            self.delete_button.pack(side="left", padx=5)
            
    def delete_checkin(self):
        """Delete the current checkin record"""
        if not hasattr(self, 'edit_checkin_id'):
            messagebox.showerror("Error", "No checkin record selected for deletion")
            return
            
        # Confirm deletion
        result = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this checkin record?")
        if result:
            try:
                # Get the current chemical quantity before deleting
                checkin_record = db_manager.fetch_one("SELECT sku, name, total_quantity, unit, bill_no, batch_no FROM checkins WHERE id = ?", (self.edit_checkin_id,))
                if checkin_record:
                    sku = checkin_record["sku"]
                    quantity_to_reduce = checkin_record["total_quantity"] or 0
                    
                    # Delete the checkin record
                    # Stock is automatically corrected because _calculate_current_stock
                    # uses: opening_stock + total_inward - total_issue
                    # Removing the checkin record reduces total_inward, adjusting the stock.
                    db_manager.execute_query("DELETE FROM checkins WHERE id = ?", (self.edit_checkin_id,))
                    
                    # Log the delete activity
                    chemical_name = checkin_record["name"] or ""
                    bill_no = checkin_record["bill_no"] or ""
                    unit = checkin_record["unit"] or ""
                    batch_no = checkin_record["batch_no"] or ""
                    details = f"Deleted Check-In - Chemical: {chemical_name} (SKU: {sku}), Bill No: {bill_no}, Qty: {quantity_to_reduce} {unit}, Batch No: {batch_no}"
                    db_manager.log_activity("DELETE", "checkins", self.edit_checkin_id, details)
                
                    # Calculate updated stock and show popup
                    updated_stock = self._calculate_current_stock(sku)
                    if not chemical_name:
                        chem = db_manager.fetch_one("SELECT name FROM chemicals WHERE sku = ?", (sku,))
                        if chem:
                            chemical_name = chem["name"]
                    
                    LargeInfoDialog(
                        self.frame.winfo_toplevel(),
                        "Check-In Deleted",
                        f"Check-in record deleted successfully!\n\n"
                        f"📦 Chemical Name: {chemical_name}\n"
                        f"➖ Quantity Removed: {quantity_to_reduce}\n"
                        f"📈 Updated Stock: {updated_stock}",
                        icon="🗑️"
                    )
                
                # Hide form and show table
                self.hide_checkin_form()
                
                # Refresh the table
                self.load_checkins()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete checkin record: {str(e)}")

    def filter_by_date_range(self):
        """Filter checkins by date range"""
        try:
            from_date_obj = self.from_date_picker.get_date()
            to_date_obj = self.to_date_picker.get_date()
            
            if not from_date_obj or not to_date_obj:
                messagebox.showwarning("Warning", "Please select both From and To dates.")
                return
                
            self.use_date_filter = True
            self.load_checkins()
        except Exception as e:
            print(f"Error filtering checkins by date range: {e}")
            import traceback
            traceback.print_exc()
            
    def export_to_excel(self):
        """Export checkins data to Excel with all 12 columns"""
        try:
            import pandas as pd
            from tkinter import filedialog
            
            if not self.checkins_table:
                messagebox.showwarning("No Data", "No data to export.")
                return
                
            # Get the IDs of the currently visible records in the table
            children = self.checkins_table.get_children()
            ids = []
            for idx, child in enumerate(children):
                if idx in self._id_index_map:
                    ids.append(self._id_index_map[idx])
                    
            if not ids:
                messagebox.showwarning("No Data", "No data to export. Please load/filter data first.")
                return
                
            # Fetch the complete 12-column records from database for these exact IDs
            placeholders = ",".join("?" for _ in ids)
            checkins = db_manager.fetch_all(f"""
                SELECT id, sku, name, vendor as supplier, total_quantity, created_at, remark, 
                       bill_no, can_quantity, no_of_cans, unit, batch_no, expiry_date
                FROM checkins
                WHERE id IN ({placeholders})
            """, tuple(ids))
            
            # Create a lookup map to sort them exactly in the same order as displayed in the table
            checkin_map = {c["id"]: c for c in checkins}
            
            columns = ["Date", "Bill No", "Chemical Name", "Supplier", "Quantity", "Remark", "SKU", "Can Qty", "No of Cans", "Unit", "Batch No", "Expiry Date"]
            data = []
            
            for db_id in ids:
                if db_id in checkin_map:
                    c = checkin_map[db_id]
                    row = [
                        c["created_at"][:10] if c["created_at"] else "",
                        c["bill_no"] or "",
                        c["name"] or "",
                        c["supplier"] or "",
                        f"{c['total_quantity']}" if c['total_quantity'] is not None else "0",
                        c["remark"] or "",
                        c["sku"] or "",
                        f"{c['can_quantity']}" if c['can_quantity'] is not None else "0",
                        f"{c['no_of_cans']}" if c['no_of_cans'] is not None else "0",
                        c["unit"] or "",
                        c["batch_no"] or "",
                        c["expiry_date"] or ""
                    ]
                    data.append(row)
                    
            # Create DataFrame and export to Excel
            df = pd.DataFrame(data, columns=columns)
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                title="Save Checkins Report As"
            )
            
            if filename:
                df.to_excel(filename, index=False)
                messagebox.showinfo("Export Successful", f"Checkins exported successfully to:\n{filename}")
                
        except ImportError:
            messagebox.showerror("Error", "pandas library not installed. Cannot export to Excel.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export checkins: {str(e)}")
