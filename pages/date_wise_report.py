#!/usr/bin/env python3
"""
Date Wise Report (DWR) Page for Chemical Inventory
Shows date-wise check-in, issue, and current stock data with filtering
"""

import customtkinter as ctk
import tkinter.messagebox as messagebox
import datetime
from modules.ui_components import StandardLabel, StandardEntry, StandardButton, DataTable, DatePicker, ScrollableDropdownMenu
from modules.db_manager import db_manager


class DateWiseReportPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None
        self.report_table = None
        self.from_date_picker = None
        self.to_date_picker = None
        self.chemical_dropdown = None

        # Color scheme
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
        """Create the DWR page widgets"""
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
            text="📅 Date Wise Report (DWR)",
            font=("Segoe UI", 22, "bold"),
            anchor="w"
        )
        title_label.pack(side="left")

        subtitle_label = ctk.CTkLabel(
            header_inner,
            text="Track check-in & issue activity by date",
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

        # Filter controls row
        controls_frame = ctk.CTkFrame(filter_frame, fg_color="transparent")
        controls_frame.pack(fill="x", padx=15, pady=(0, 15))

        # From Date
        from_container = ctk.CTkFrame(controls_frame, fg_color="transparent")
        from_container.pack(side="left", padx=(0, 10))

        from_label = ctk.CTkLabel(from_container, text="From Date:",
                                   font=("Segoe UI", 12, "bold"))
        from_label.pack(side="left", padx=(0, 5))

        self.from_date_picker = DatePicker(from_container)
        self.from_date_picker.pack(side="left")

        # To Date
        to_container = ctk.CTkFrame(controls_frame, fg_color="transparent")
        to_container.pack(side="left", padx=(0, 15))

        to_label = ctk.CTkLabel(to_container, text="To Date:",
                                 font=("Segoe UI", 12, "bold"))
        to_label.pack(side="left", padx=(0, 5))

        self.to_date_picker = DatePicker(to_container)
        self.to_date_picker.pack(side="left")

        # Chemical Dropdown
        chem_container = ctk.CTkFrame(controls_frame, fg_color="transparent")
        chem_container.pack(side="left", padx=(0, 15))

        chem_label = ctk.CTkLabel(chem_container, text="Chemical:",
                                   font=("Segoe UI", 12, "bold"))
        chem_label.pack(side="left", padx=(0, 5))

        self.chemical_dropdown = ScrollableDropdownMenu(chem_container, max_height=250)
        self.chemical_dropdown.pack(side="left", fill="x")

        # Buttons
        btn_container = ctk.CTkFrame(controls_frame, fg_color="transparent")
        btn_container.pack(side="right", padx=5)

        generate_btn = ctk.CTkButton(
            btn_container,
            text="📊 Generate Report",
            command=self.generate_report,
            width=150,
            height=36,
            corner_radius=8,
            font=("Segoe UI", 13, "bold"),
            fg_color=self.colors['primary'],
            hover_color=self.colors['primary_hover']
        )
        generate_btn.pack(side="left", padx=3)

        export_btn = ctk.CTkButton(
            btn_container,
            text="📥 Export to Excel",
            command=self.export_to_excel,
            width=140,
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
            width=90,
            height=36,
            corner_radius=8,
            font=("Segoe UI", 13),
            fg_color="gray",
            hover_color="#555555"
        )
        clear_btn.pack(side="left", padx=3)

        # ── Table Section ──
        table_frame = ctk.CTkFrame(self.frame, corner_radius=12, border_width=1,
                                    border_color=self.colors['border'])
        table_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        table_header = ctk.CTkFrame(table_frame, fg_color="transparent")
        table_header.pack(fill="x", padx=15, pady=(10, 5))

        table_title = ctk.CTkLabel(
            table_header,
            text="📋 Report Data",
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

        # Create report table
        columns = ["Date", "Chemical Name", "Check-In", "Issue", "Balance Stock", "Current Stock"]
        self.report_table = DataTable(table_frame, columns, rows_per_page=1000)
        self.report_table.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Load chemicals for dropdown
        self.load_chemicals()

    def load_chemicals(self):
        """Load chemical names into the dropdown"""
        try:
            chemicals = db_manager.fetch_all("SELECT name FROM chemicals ORDER BY name")
            chem_list = ["All Chemicals"] + [c["name"] for c in chemicals]
            self.chemical_dropdown.set_values(chem_list)
            self.chemical_dropdown.set("All Chemicals")
        except Exception as e:
            print(f"Error loading chemicals for DWR: {e}")
            self.chemical_dropdown.set_values(["All Chemicals"])
            self.chemical_dropdown.set("All Chemicals")

    def generate_report(self):
        """Generate the date-wise report based on filters"""
        try:
            # Get filter values
            from_date_obj = self.from_date_picker.get_date()
            to_date_obj = self.to_date_picker.get_date()

            if not from_date_obj or not to_date_obj:
                messagebox.showwarning("Warning", "Please select both From and To dates.")
                return

            from_date = from_date_obj.strftime("%Y-%m-%d")
            to_date = to_date_obj.strftime("%Y-%m-%d")

            selected_chemical = self.chemical_dropdown.get().strip()
            filter_chemical = selected_chemical not in ("All Chemicals", "Select Option", "")
            target_sku = ""

            # Build query to get all dates with activity
            if filter_chemical:
                # Get the SKU for the selected chemical
                chem_record = db_manager.fetch_one(
                    "SELECT sku FROM chemicals WHERE name = ?", (selected_chemical,)
                )
                if not chem_record:
                    messagebox.showwarning("Warning", f"Chemical '{selected_chemical}' not found.")
                    return
                target_sku = chem_record["sku"]

                # Get check-in data for the specific chemical
                checkins = db_manager.fetch_all("""
                    SELECT DATE(created_at) as activity_date, name,
                           SUM(can_quantity * no_of_cans) as total_checkin
                    FROM checkins
                    WHERE sku = ? AND DATE(created_at) BETWEEN ? AND ?
                    GROUP BY DATE(created_at), name
                    ORDER BY DATE(created_at)
                """, (target_sku, from_date, to_date))

                # Get issue data for the specific chemical
                issues = db_manager.fetch_all("""
                    SELECT DATE(checkout_date) as activity_date, name,
                           SUM(quantity * no_of_cans) as total_issue
                    FROM issue_sheet
                    WHERE sku = ? AND DATE(checkout_date) BETWEEN ? AND ?
                    GROUP BY DATE(checkout_date), name
                    ORDER BY DATE(checkout_date)
                """, (target_sku, from_date, to_date))

                # Get current stock for this chemical
                stock_info = db_manager.fetch_one("""
                    SELECT
                        COALESCE((SELECT SUM(can_quantity * no_of_cans) FROM checkins WHERE sku = ?), 0) as total_inward,
                        COALESCE((SELECT SUM(quantity * no_of_cans) FROM issue_sheet WHERE sku = ?), 0) as total_issue
                """, (target_sku, target_sku))

                current_stock = 0
                if stock_info:
                    current_stock = (stock_info["total_inward"] or 0) - \
                                    (stock_info["total_issue"] or 0)

            else:
                # Get check-in data for all chemicals
                checkins = db_manager.fetch_all("""
                    SELECT DATE(created_at) as activity_date, name, sku,
                           SUM(can_quantity * no_of_cans) as total_checkin
                    FROM checkins
                    WHERE DATE(created_at) BETWEEN ? AND ?
                    GROUP BY DATE(created_at), name
                    ORDER BY DATE(created_at), name
                """, (from_date, to_date))

                # Get issue data for all chemicals
                issues = db_manager.fetch_all("""
                    SELECT DATE(checkout_date) as activity_date, name, sku,
                           SUM(quantity * no_of_cans) as total_issue
                    FROM issue_sheet
                    WHERE DATE(checkout_date) BETWEEN ? AND ?
                    GROUP BY DATE(checkout_date), name
                    ORDER BY DATE(checkout_date), name
                """, (from_date, to_date))

            # Merge checkin and issue data by (date, chemical_name)
            report_data = {}  # key: (date, name) -> {checkin, issue}

            for row in checkins:
                key = (row["activity_date"], row["name"])
                if key not in report_data:
                    report_data[key] = {"checkin": 0, "issue": 0, "sku": row.get("sku", target_sku if filter_chemical else "")}
                report_data[key]["checkin"] += row["total_checkin"] or 0

            for row in issues:
                key = (row["activity_date"], row["name"])
                if key not in report_data:
                    report_data[key] = {"checkin": 0, "issue": 0, "sku": row.get("sku", target_sku if filter_chemical else "")}
                report_data[key]["issue"] += row["total_issue"] or 0

            # Sort by date
            sorted_keys = sorted(report_data.keys(), key=lambda x: x[0])

            # Build table data with current stock per chemical
            table_data = []
            for date_str, chem_name in sorted_keys:
                entry = report_data[(date_str, chem_name)]
                sku = entry["sku"]

                # Calculate current stock for this chemical (overall)
                current_stock = self._get_current_stock(sku)
                
                # Calculate balance stock as of this date
                # Balance = opening_stock + total_checkins_up_to_date - total_issues_up_to_date
                balance_stock = self._get_balance_stock_on_date(sku, date_str)

                table_data.append([
                    date_str,
                    chem_name,
                    str(entry["checkin"]),
                    str(entry["issue"]),
                    str(balance_stock),
                    str(current_stock)
                ])

            # Update table
            if self.report_table:
                self.report_table.set_data(table_data)

            # Update record count
            self.record_count_label.configure(text=f"{len(table_data)} records")

            if not table_data:
                messagebox.showinfo("No Data",
                                    f"No check-in or issue activity found between {from_date} and {to_date}"
                                    + (f" for '{selected_chemical}'" if filter_chemical else "") + ".")

        except Exception as e:
            print(f"Error generating DWR: {e}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Failed to generate report: {str(e)}")

    def _get_current_stock(self, sku):
        """Calculate current stock for a given SKU"""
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

    def _get_balance_stock_on_date(self, sku, date_str):
        """Calculate the balance stock for a given SKU as of a specific date.
        Balance = total_checkins_up_to_date - total_issues_up_to_date"""
        try:
            result = db_manager.fetch_one("""
                SELECT
                    COALESCE((SELECT SUM(can_quantity * no_of_cans) FROM checkins WHERE sku = ? AND DATE(created_at) <= ?), 0) as inward_to_date,
                    COALESCE((SELECT SUM(quantity * no_of_cans) FROM issue_sheet WHERE sku = ? AND DATE(checkout_date) <= ?), 0) as issue_to_date
            """, (sku, date_str, sku, date_str))

            if result:
                return (result["inward_to_date"] or 0) - (result["issue_to_date"] or 0)
            return 0
        except Exception:
            return 0

    def clear_filters(self):
        """Clear all filters and reset the table"""
        self.chemical_dropdown.set("All Chemicals")
        if self.report_table:
            self.report_table.set_data([])
        self.record_count_label.configure(text="0 records")

    def export_to_excel(self):
        """Export the report data to Excel"""
        try:
            import pandas as pd
            from tkinter import filedialog

            if not self.report_table:
                messagebox.showwarning("No Data", "No data to export.")
                return

            # Get data from table
            columns = ["Date", "Chemical Name", "Check-In", "Issue", "Balance Stock", "Current Stock"]
            data = []

            for child in self.report_table.get_children():
                values = self.report_table.item(child)['values']
                data.append(values)

            if not data:
                messagebox.showwarning("No Data", "No data to export. Please generate a report first.")
                return

            df = pd.DataFrame(data, columns=columns)
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                title="Save Date Wise Report As"
            )

            if filename:
                df.to_excel(filename, index=False)
                messagebox.showinfo("Export Successful",
                                    f"Date Wise Report exported successfully to:\n{filename}")

        except ImportError:
            messagebox.showerror("Error", "pandas library not installed. Cannot export to Excel.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export report: {str(e)}")

    def show(self):
        """Show the DWR page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
            # Refresh chemical dropdown
            self.load_chemicals()

    def hide(self):
        """Hide the DWR page"""
        if self.frame:
            self.frame.pack_forget()
