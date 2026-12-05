#!/usr/bin/env python3
"""
Issue Sheet Page for Chemical Inventory
Professional issue tracking with enhanced UI
"""

import customtkinter as ctk
import tkinter.messagebox as messagebox
from modules.ui_components import StandardLabel, StandardEntry, StandardButton, DataTable, DatePicker, ScrollableDropdownMenu
from modules.db_manager import db_manager


class IssueSheetPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None
        self.issues_table = None
        self.search_entry = None
        self.from_date_picker = None
        self.to_date_picker = None
        self.use_date_filter = False
        self._id_index_map = {}  # Map row index to database ID
        self.create_widgets()
        self.load_chemical_filter()
        self.load_line_filter()
        self.load_data()
        
    def create_widgets(self):
        """Setup the issue sheet page with date filters, search, and table"""
        self.frame = ctk.CTkFrame(self.parent)
        self.frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Configure grid weights for responsive design
        self.frame.grid_rowconfigure(2, weight=1)  # Table area gets expansion priority
        self.frame.grid_columnconfigure(0, weight=1)
        
        # Header section
        header_frame = ctk.CTkFrame(self.frame)
        header_frame.pack(fill="x", padx=10, pady=(10, 5))
        
        header_label = StandardLabel(header_frame, text="Issue Sheet", font_size=20)
        header_label.pack(side="left", padx=10, pady=10)
        
        # Date filter section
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
        
        # Chemical filter dropdown
        chem_label = StandardLabel(date_frame, text="Chemical:")
        chem_label.pack(side="left", padx=(20, 5))
        
        self.chemical_filter_dropdown = ScrollableDropdownMenu(date_frame, max_height=200)
        self.chemical_filter_dropdown.pack(side="left", padx=5)
        
        # Production Line filter dropdown
        line_label = StandardLabel(date_frame, text="Line:")
        line_label.pack(side="left", padx=(20, 5))
        
        self.line_filter_dropdown = ScrollableDropdownMenu(date_frame, max_height=200)
        self.line_filter_dropdown.pack(side="left", padx=5)
        
        # Date filter buttons
        date_button_frame = ctk.CTkFrame(date_frame)
        date_button_frame.pack(side="right", padx=5)
        
        filter_btn = StandardButton(date_button_frame, text="Filter", command=self.filter_by_date_range, width=80)
        filter_btn.pack(side="left", padx=2)
        
        export_btn = StandardButton(date_button_frame, text="Export to Excel", command=self.export_data, width=80)
        export_btn.pack(side="left", padx=2)
        
        # Search bar
        search_frame = ctk.CTkFrame(self.frame)
        search_frame.pack(fill="x", padx=10, pady=5)
        
        StandardLabel(search_frame, text="Search:").pack(side="left", padx=5)
        self.search_entry = StandardEntry(search_frame)
        self.search_entry.pack(side="left", padx=5, fill="x", expand=True)
        self.search_entry.bind("<KeyRelease>", self.on_search_change)
        
        # Search buttons
        button_frame = ctk.CTkFrame(search_frame)
        button_frame.pack(side="right", padx=5)
        
        search_btn = StandardButton(button_frame, text="Search", command=self.search_issues, width=80)
        search_btn.pack(side="left", padx=2)
        
        clear_btn = StandardButton(button_frame, text="Clear", command=self.clear_search, width=80)
        clear_btn.pack(side="left", padx=2)
        
        refresh_btn = StandardButton(button_frame, text="Refresh", command=self.load_data, width=80)
        refresh_btn.pack(side="left", padx=2)
        
        # Create issue sheet table with relevant columns (excluding SKU Code for visual compactness)
        columns = ["Date", "Token No", "Chemical Name", "Qty", "Unit", "Cans", "Total", "Line Name", "Issuer", "Batch No"]
        self.issues_table = DataTable(self.frame, columns, rows_per_page=1000)
        self.issues_table.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Bind double-click event
        self.issues_table.bind("<Double-1>", self.on_double_click)
        
        # Add button
        add_button = StandardButton(self.frame, text="Add New Issue", command=self.show_add_form)
        add_button.pack(pady=10)
        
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

    def load_line_filter(self):
        """Load production line names into the filter dropdown"""
        try:
            lines = db_manager.fetch_all("SELECT name FROM lines ORDER BY name")
            line_list = ["All Lines"] + [l["name"] for l in lines]
            self.line_filter_dropdown.set_values(line_list)
            
            # Keep current selection if valid, otherwise set to All Lines
            current = self.line_filter_dropdown.get()
            if current in line_list:
                self.line_filter_dropdown.set(current)
            else:
                self.line_filter_dropdown.set("All Lines")
        except Exception as e:
            print(f"Error loading line filter: {e}")
            if hasattr(self, 'line_filter_dropdown') and self.line_filter_dropdown:
                self.line_filter_dropdown.set_values(["All Lines"])
                self.line_filter_dropdown.set("All Lines")

    def load_data(self):
        """Load issue sheet data with unified filters"""
        try:
            # Gather filter values
            from_date_obj = self.from_date_picker.get_date() if hasattr(self, 'from_date_picker') and self.from_date_picker else None
            to_date_obj = self.to_date_picker.get_date() if hasattr(self, 'to_date_picker') and self.to_date_picker else None
            
            selected_chemical = "All Chemicals"
            if hasattr(self, 'chemical_filter_dropdown') and self.chemical_filter_dropdown:
                selected_chemical = self.chemical_filter_dropdown.get().strip()
            
            selected_line = "All Lines"
            if hasattr(self, 'line_filter_dropdown') and self.line_filter_dropdown:
                selected_line = self.line_filter_dropdown.get().strip()
                
            search_term = ""
            if hasattr(self, 'search_entry') and self.search_entry:
                search_term = self.search_entry.get().strip()
                
            # Build dynamic SQL query
            query = """
                SELECT id, checkout_date, sku, name, quantity, unit, no_of_cans, line_name, issuer_name, batch_no, token_no 
                FROM issue_sheet
            """
            conditions = []
            params = []
            
            # Apply date filters
            if self.use_date_filter and from_date_obj and to_date_obj:
                from_date = from_date_obj.strftime("%Y-%m-%d")
                to_date = to_date_obj.strftime("%Y-%m-%d")
                conditions.append("DATE(checkout_date) BETWEEN ? AND ?")
                params.extend([from_date, to_date])
                
            # Apply chemical filter
            if selected_chemical not in ("All Chemicals", "Select Option", ""):
                conditions.append("name = ?")
                params.append(selected_chemical)
                
            # Apply production line filter
            if selected_line not in ("All Lines", "Select Option", ""):
                conditions.append("line_name = ?")
                params.append(selected_line)
                
            # Apply search filter
            if search_term:
                conditions.append("(sku LIKE ? OR name LIKE ? OR line_name LIKE ? OR issuer_name LIKE ? OR batch_no LIKE ? OR token_no LIKE ?)")
                like_term = f"%{search_term}%"
                params.extend([like_term, like_term, like_term, like_term, like_term, like_term])
                
            # Append conditions to query
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
                
            query += " ORDER BY checkout_date DESC"
            
            # Execute query
            issues = db_manager.fetch_all(query, tuple(params))
            
            # Convert to display format (excluding ID and SKU Code) and store ID mapping
            self._id_index_map.clear()
            data = []
            for i, issue in enumerate(issues):
                self._id_index_map[i] = issue["id"]  # Store ID mapping
                
                # Compute total quantity safely
                try:
                    qty = float(issue["quantity"]) if issue["quantity"] is not None else 0.0
                    cans = float(issue["no_of_cans"]) if issue["no_of_cans"] is not None else 0.0
                    total = qty * cans
                    if total.is_integer():
                        total_str = str(int(total))
                    else:
                        total_str = f"{total:.3f}".rstrip('0').rstrip('.')
                except (ValueError, TypeError):
                    total_str = ""
                
                row = [
                    issue["checkout_date"] or "",
                    issue["token_no"] or "",
                    issue["name"] or "",
                    issue["quantity"] or "",
                    issue["unit"] or "",
                    issue["no_of_cans"] or "",
                    total_str,
                    issue["line_name"] or "",
                    issue["issuer_name"] or "",
                    issue["batch_no"] or "",
                    issue["id"]  # Store database ID as a hidden value at the end of the row
                ]
                data.append(row)
                
            if self.issues_table:
                self.issues_table.set_data(data)
                
        except Exception as e:
            print(f"Error loading issues: {e}")
            import traceback
            traceback.print_exc()
            
    def search_issues(self):
        """Search issues based on filters"""
        self.load_data()
            
    def on_search_change(self, event):
        """Handle search entry changes"""
        # Real-time search as user types
        self.search_issues()
        
    def clear_search(self):
        """Clear search entry and filters and reload all issues"""
        if self.search_entry:
            self.search_entry.delete(0, "end")
        if hasattr(self, 'chemical_filter_dropdown') and self.chemical_filter_dropdown:
            self.chemical_filter_dropdown.set("All Chemicals")
        if hasattr(self, 'line_filter_dropdown') and self.line_filter_dropdown:
            self.line_filter_dropdown.set("All Lines")
        self.use_date_filter = False
        self.load_data()
        
    def on_double_click(self, event):
        """Handle double-click on table row"""
        if not self.issues_table:
            return
            
        selection = self.issues_table.selection()
        if selection:
            # Get the selected item
            item = self.issues_table.item(selection[0])
            values = item["values"]
            
            # Retrieve database ID directly from the hidden last element of the row values
            # to prevent incorrect row mapping when the table is filtered or sorted.
            if values and len(values) > 10:
                db_id = values[10]
                # Get the full issue data from database using the ID
                issue = db_manager.fetch_one("SELECT * FROM issue_sheet WHERE id = ?", (db_id,))
                if issue:
                    self.show_edit_form(issue)
            
    def show_edit_form(self, issue_data):
        """Navigate to edit issue form"""
        if hasattr(self.app, 'show_page'):
            # If we have a navigation system, use it
            self.app.show_page("edit_issue", data=issue_data)
        
    def show_add_form(self):
        """Navigate to add issue form"""
        if hasattr(self.app, 'show_page'):
            # If we have a navigation system, use it
            self.app.show_page("add_issue")
        
    def filter_by_date_range(self):
        """Filter issues by date range"""
        try:
            # Check if date pickers are initialized
            if not self.from_date_picker or not self.to_date_picker:
                messagebox.showwarning("Warning", "Date pickers not initialized")
                return
                
            from_date_obj = self.from_date_picker.get_date()
            to_date_obj = self.to_date_picker.get_date()
            
            # Check if dates are selected
            if not from_date_obj or not to_date_obj:
                messagebox.showwarning("Warning", "Please select both from and to dates")
                return
                
            self.use_date_filter = True
            self.load_data()
        except Exception as e:
            print(f"Error filtering issues by date range: {e}")
            import traceback
            traceback.print_exc()
            
    def export_data(self):
        """Export issues data to Excel"""
        try:
            import pandas as pd
            from tkinter import filedialog
            
            if not self.issues_table:
                messagebox.showwarning("No Data", "No data to export.")
                return
                
            # Get data using row values to retrieve complete columns including SKU Code
            columns = ["Date", "Token No", "SKU Code", "Chemical Name", "Qty", "Unit", "Cans", "Total", "Line Name", "Issuer", "Batch No"]
            data = []
            
            # Get all items from the table values to export
            children = self.issues_table.get_children()
            for child in children:
                item = self.issues_table.item(child)
                values = item["values"]
                if values and len(values) > 10:
                    db_id = values[10]
                    issue = db_manager.fetch_one(
                        "SELECT checkout_date, token_no, sku, name, quantity, unit, no_of_cans, line_name, issuer_name, batch_no FROM issue_sheet WHERE id = ?",
                        (db_id,)
                    )
                    if issue:
                        # Compute total quantity safely
                        try:
                            qty = float(issue["quantity"]) if issue["quantity"] is not None else 0.0
                            cans = float(issue["no_of_cans"]) if issue["no_of_cans"] is not None else 0.0
                            total = qty * cans
                            if total.is_integer():
                                total_val = int(total)
                            else:
                                total_val = round(total, 3)
                        except (ValueError, TypeError):
                            total_val = ""
                            
                        data.append([
                            issue["checkout_date"] or "",
                            issue["token_no"] or "",
                            issue["sku"] or "",
                            issue["name"] or "",
                            issue["quantity"] or "",
                            issue["unit"] or "",
                            issue["no_of_cans"] or "",
                            total_val,
                            issue["line_name"] or "",
                            issue["issuer_name"] or "",
                            issue["batch_no"] or ""
                        ])
                
            if not data:
                messagebox.showwarning("No Data", "No data to export. Please load/filter data first.")
                return
                
            # Create DataFrame and export to Excel
            df = pd.DataFrame(data, columns=columns)
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                title="Save Issues Report As"
            )
            
            if filename:
                df.to_excel(filename, index=False)
                messagebox.showinfo("Export Successful", f"Issues exported successfully to:\n{filename}")
                
        except ImportError:
            messagebox.showerror("Error", "pandas library not installed. Cannot export to Excel.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export issues: {str(e)}")

    def export_to_excel(self):
        """Redirect to export_data"""
        self.export_data()
        
    def show(self):
        """Show the issue sheet page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
            # ALWAYS refresh dropdowns and issues data when showing the page to ensure latest data is displayed
            self.load_chemical_filter()
            self.load_line_filter()
            self.load_data()
        
    def hide(self):
        """Hide the issue sheet page"""
        if self.frame:
            self.frame.pack_forget()