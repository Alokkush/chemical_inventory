#!/usr/bin/env python3
"""
Activity Logs Page
Shows the audit history for updates and deletions in the system
"""
import customtkinter as ctk
import tkinter.messagebox as messagebox
import datetime
from datetime import timedelta
from modules.ui_components import StandardLabel, StandardEntry, StandardButton, DataTable, DatePicker
from modules.db_manager import db_manager


class ActivityLogsPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None
        self.log_table = None
        self.from_date_picker = None
        self.to_date_picker = None
        self.action_dropdown = None
        self.table_dropdown = None
        self.search_entry = None
        self.record_count_label = None

        # Color scheme matching date_wise_report.py
        self.colors = {
            'primary': '#2563eb',
            'primary_hover': '#1d4ed8',
            'success': '#16a34a',
            'success_hover': '#15803d',
            'danger': '#dc2626',
            'warning': '#f59e0b',
            'bg_section': '#f8fafc',
            'border': '#e2e8f0',
            'text_secondary': '#64748b',
            'header_bg': '#1e293b',
            'accent': '#8b5cf6'
        }

        self.create_widgets()

    def create_widgets(self):
        """Create the Activity Logs page widgets"""
        self.frame = ctk.CTkFrame(self.parent)

        # Configure grid for responsiveness
        self.frame.grid_rowconfigure(0, weight=0)  # Header
        self.frame.grid_rowconfigure(1, weight=0)  # Filters
        self.frame.grid_rowconfigure(2, weight=1)  # Table
        self.frame.grid_columnconfigure(0, weight=1)

        # ── Header Section ──
        header_frame = ctk.CTkFrame(self.frame, corner_radius=12, border_width=2,
                                     border_color=self.colors['primary'])
        header_frame.pack(fill="x", padx=15, pady=(15, 10))

        header_inner = ctk.CTkFrame(header_frame, fg_color="transparent")
        header_inner.pack(fill="x", padx=20, pady=15)

        title_label = ctk.CTkLabel(
            header_inner,
            text="📝 Activity Logs (Audit History)",
            font=("Segoe UI", 22, "bold"),
            anchor="w"
        )
        title_label.pack(side="left")

        subtitle_label = ctk.CTkLabel(
            header_inner,
            text="Track all updates and deletions in the system",
            font=("Segoe UI", 13),
            text_color=self.colors['text_secondary'],
            anchor="e"
        )
        subtitle_label.pack(side="right")

        # ── Filter Section ──
        filter_frame = ctk.CTkFrame(self.frame, corner_radius=12, border_width=1,
                                     border_color=self.colors['border'])
        filter_frame.pack(fill="x", padx=15, pady=(5, 10))

        filter_title = ctk.CTkLabel(
            filter_frame,
            text="🔍 Filter Options",
            font=("Segoe UI", 14, "bold"),
            anchor="w"
        )
        filter_title.pack(padx=15, pady=(10, 5), anchor="w")

        # Row 1 Frame (Dates & Dropdowns on the right side)
        row1_frame = ctk.CTkFrame(filter_frame, fg_color="transparent")
        row1_frame.pack(fill="x", padx=15, pady=(0, 5))

        # Date Pickers Frame
        dates_frame = ctk.CTkFrame(row1_frame, fg_color="transparent")
        dates_frame.pack(side="left")

        # From Date
        from_label = ctk.CTkLabel(dates_frame, text="From:",
                                   font=("Segoe UI", 12, "bold"))
        from_label.pack(side="left", padx=(0, 5))

        self.from_date_picker = DatePicker(dates_frame)
        self.from_date_picker.pack(side="left", padx=(0, 15))
        # Default From Date to 7 days ago
        seven_days_ago = datetime.datetime.now() - timedelta(days=7)
        self.from_date_picker.set_date(seven_days_ago)

        # To Date
        to_label = ctk.CTkLabel(dates_frame, text="To:",
                                 font=("Segoe UI", 12, "bold"))
        to_label.pack(side="left", padx=(0, 5))

        self.to_date_picker = DatePicker(dates_frame)
        self.to_date_picker.pack(side="left")

        # Action Dropdown (placed to the right of date pickers)
        action_container = ctk.CTkFrame(row1_frame, fg_color="transparent")
        action_container.pack(side="left", padx=(25, 0))

        action_label = ctk.CTkLabel(action_container, text="Action:",
                                     font=("Segoe UI", 12, "bold"))
        action_label.pack(side="left", padx=(0, 5))

        self.action_dropdown = ctk.CTkOptionMenu(
            action_container, 
            values=["All", "UPDATE", "DELETE"],
            width=90
        )
        self.action_dropdown.pack(side="left")
        self.action_dropdown.set("All")

        # Section Dropdown (placed to the right of action dropdown)
        table_container = ctk.CTkFrame(row1_frame, fg_color="transparent")
        table_container.pack(side="left", padx=(20, 0))

        table_label = ctk.CTkLabel(table_container, text="Section:",
                                    font=("Segoe UI", 12, "bold"))
        table_label.pack(side="left", padx=(0, 5))

        self.table_dropdown = ctk.CTkOptionMenu(
            table_container,
            values=["All", "checkins", "issue_sheet", "chemicals", "suppliers", "lines"],
            width=120
        )
        self.table_dropdown.pack(side="left")
        self.table_dropdown.set("All")

        # Row 2 Frame (Search & Buttons)
        row2_frame = ctk.CTkFrame(filter_frame, fg_color="transparent")
        row2_frame.pack(fill="x", padx=15, pady=(5, 12))

        # Buttons Container (Pack Right first, so it occupies the right-most area and never gets clipped)
        btn_container = ctk.CTkFrame(row2_frame, fg_color="transparent")
        btn_container.pack(side="right", padx=5)

        generate_btn = ctk.CTkButton(
            btn_container,
            text="📊 View Logs",
            command=self.generate_report,
            width=110,
            height=36,
            corner_radius=8,
            font=("Segoe UI", 13, "bold"),
            fg_color=self.colors['primary'],
            hover_color=self.colors['primary_hover']
        )
        generate_btn.pack(side="left", padx=3)

        export_btn = ctk.CTkButton(
            btn_container,
            text="📥 Export",
            command=self.export_to_excel,
            width=90,
            height=36,
            corner_radius=8,
            font=("Segoe UI", 13),
            fg_color=self.colors['success'],
            hover_color=self.colors['success_hover']
        )
        export_btn.pack(side="left", padx=3)

        clear_btn = ctk.CTkButton(
            btn_container,
            text="🔄 Clear",
            command=self.clear_filters,
            width=80,
            height=36,
            corner_radius=8,
            font=("Segoe UI", 13),
            fg_color="gray",
            hover_color="#555555"
        )
        clear_btn.pack(side="left", padx=3)

        # Search Entry (Pack Left, fills remaining space in Row 2)
        search_container = ctk.CTkFrame(row2_frame, fg_color="transparent")
        search_container.pack(side="left", fill="x", expand=True)

        search_label = ctk.CTkLabel(search_container, text="Search Details:",
                                     font=("Segoe UI", 12, "bold"))
        search_label.pack(side="left", padx=(0, 5))

        self.search_entry = StandardEntry(search_container, placeholder="Search by chemical name, bill no, supplier, production line, user, etc...")
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 15))

        # ── Table Section ──
        table_frame = ctk.CTkFrame(self.frame, corner_radius=12, border_width=1,
                                    border_color=self.colors['border'])
        table_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        table_header = ctk.CTkFrame(table_frame, fg_color="transparent")
        table_header.pack(fill="x", padx=15, pady=(10, 5))

        table_title = ctk.CTkLabel(
            table_header,
            text="📋 Activity Logs Data",
            font=("Segoe UI", 14, "bold"),
            anchor="w"
        )
        table_title.pack(side="left")

        self.record_count_label = ctk.CTkLabel(
            table_header,
            text="0 records",
            font=("Segoe UI", 12),
            text_color=self.colors['text_secondary'],
            anchor="e"
        )
        self.record_count_label.pack(side="right")

        # Create report table (Record ID is hidden for a cleaner user experience)
        columns = ["Date/Time", "Action", "Section", "Details"]
        self.log_table = DataTable(table_frame, columns, rows_per_page=1000)
        
        # Set fixed wide width for Details column to prevent it from getting squashed or expanding infinitely
        self.log_table.column("Details", width=550)
        self.log_table._user_adjusted_widths["Details"] = 550
        
        self.log_table.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def generate_report(self):
        """Query and display activity logs based on filters"""
        try:
            # Dates
            from_date = self.from_date_picker.get_date()
            to_date = self.to_date_picker.get_date()

            # Format dates to string
            from_str = from_date.strftime("%Y-%m-%d 00:00:00")
            to_str = to_date.strftime("%Y-%m-%d 23:59:59")

            # Action and Table filters
            action_filter = self.action_dropdown.get()
            table_filter = self.table_dropdown.get()
            search_query = self.search_entry.get().strip()

            # Base query
            query = "SELECT timestamp, action, table_name, record_id, details FROM audit_logs WHERE timestamp BETWEEN ? AND ?"
            params = [from_str, to_str]

            if action_filter != "All":
                query += " AND action = ?"
                params.append(action_filter)

            if table_filter != "All":
                query += " AND table_name = ?"
                params.append(table_filter)

            if search_query:
                query += " AND details LIKE ?"
                params.append(f"%{search_query}%")

            query += " ORDER BY timestamp DESC"

            # Fetch data
            records = db_manager.fetch_all(query, tuple(params))

            # Format table data
            table_data = []
            import textwrap
            
            for r in records:
                # Mapping user friendly table names
                table_map = {
                    'checkins': 'Check-In Records',
                    'issue_sheet': 'Issue Sheet',
                    'chemicals': 'Chemical Inventory',
                    'suppliers': 'Suppliers',
                    'lines': 'Production Lines'
                }
                sect = table_map.get(r['table_name'], r['table_name'])
                
                # Wrap text to 70 characters so it fits comfortably within the 550px details column
                wrapped_lines = textwrap.wrap(r['details'], width=70)
                if not wrapped_lines:
                    wrapped_lines = [""]
                
                # Add main row with timestamp, action, section, and the first line of details
                table_data.append([
                    r['timestamp'],
                    r['action'],
                    sect,
                    wrapped_lines[0]
                ])
                
                # Add subsequent lines as child rows in the table
                for line in wrapped_lines[1:]:
                    table_data.append([
                        "",
                        "",
                        "",
                        "   " + line
                    ])

            # Set data in table
            if self.log_table:
                self.log_table.set_data(table_data)
                
            # Update record count label with the actual count of logged activities
            self.record_count_label.configure(text=f"{len(records)} records")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate logs: {str(e)}")

    def clear_filters(self):
        """Clear all filters and reset date pickers and table"""
        # Default From Date to 7 days ago, To Date to today
        seven_days_ago = datetime.datetime.now() - timedelta(days=7)
        self.from_date_picker.set_date(seven_days_ago)
        self.to_date_picker.set_date(datetime.datetime.now())
        
        self.action_dropdown.set("All")
        self.table_dropdown.set("All")
        self.search_entry.delete(0, "end")
        self.generate_report()

    def export_to_excel(self):
        """Export the log data to Excel"""
        try:
            import pandas as pd
            from tkinter import filedialog

            if not self.log_table:
                messagebox.showwarning("No Data", "No data to export.")
                return

            # Get data from table (merging wrapped sub-rows back into single rows for a clean sheet)
            columns = ["Date/Time", "Action", "Section", "Details"]
            data = []

            current_row = None
            for child in self.log_table.get_children():
                values = self.log_table.item(child)['values']
                # If any of the main metadata fields have values, this is a new log record
                if values[0] or values[1] or values[2]:
                    if current_row:
                        data.append(current_row)
                    current_row = list(values)
                else:
                    # It is a wrapped details line; append to the current active record
                    if current_row:
                        extra_details = str(values[3]).strip()
                        current_row[3] = f"{current_row[3]} {extra_details}"
            
            # Append the last row if it exists
            if current_row:
                data.append(current_row)

            if not data:
                messagebox.showwarning("No Data", "No data to export. Please generate a report first.")
                return

            df = pd.DataFrame(data, columns=columns)
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                title="Save Activity Logs As"
            )

            if filename:
                df.to_excel(filename, index=False)
                messagebox.showinfo("Export Successful",
                                    f"Activity Logs exported successfully to:\n{filename}")

        except ImportError:
            messagebox.showerror("Error", "pandas library not installed. Cannot export to Excel.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export logs: {str(e)}")

    def show(self):
        """Show the activity logs page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
            self.generate_report()

    def hide(self):
        """Hide the activity logs page"""
        if self.frame:
            self.frame.pack_forget()
