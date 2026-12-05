"""
Monthly Report Page
Detailed monthly chemical inventory report with export functionality
"""
import customtkinter as ctk
import tkinter.messagebox as messagebox
from tkinter import filedialog
import pandas as pd
from datetime import datetime, timedelta
from modules.ui_components import StandardLabel, StandardEntry, StandardButton, DatePicker, DataTable
from modules.db_manager import db_manager

class MonthlyReportPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None
        self.report_table = None
        self.create_widgets()
        
    def create_widgets(self):
        """Create monthly report widgets"""
        self.frame = ctk.CTkFrame(self.parent)
        
        # Header
        header_frame = ctk.CTkFrame(self.frame)
        header_frame.pack(fill="x", padx=10, pady=10)
        
        title_label = StandardLabel(header_frame, text="Monthly Chemical Report", font_size=20)
        title_label.pack(pady=10)
        
        # Date range selection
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
        
        # Search bar
        search_frame = ctk.CTkFrame(self.frame)
        search_frame.pack(fill="x", padx=10, pady=5)
        
        StandardLabel(search_frame, text="Search Chemical:").pack(side="left", padx=5)
        self.search_entry = StandardEntry(search_frame)
        self.search_entry.pack(side="left", padx=5, fill="x", expand=True)
        self.search_entry.bind("<KeyRelease>", self.on_search_change)
        
        # Search buttons
        search_button_frame = ctk.CTkFrame(search_frame)
        search_button_frame.pack(side="right", padx=5)
        
        search_btn = StandardButton(search_button_frame, text="Search", command=self.search_report, width=80)
        search_btn.pack(side="left", padx=2)
        
        clear_btn = StandardButton(search_button_frame, text="Clear", command=self.clear_search, width=80)
        clear_btn.pack(side="left", padx=2)
        
        # Action buttons
        button_frame = ctk.CTkFrame(self.frame)
        button_frame.pack(fill="x", padx=10, pady=10)
        
        generate_btn = StandardButton(button_frame, text="Generate Report", command=self.generate_report)
        generate_btn.pack(side="left", padx=5)
        
        export_btn = StandardButton(button_frame, text="Export to Excel", command=self.export_to_excel)
        export_btn.pack(side="left", padx=5)
        
        refresh_btn = StandardButton(button_frame, text="Refresh", command=self.generate_report)
        refresh_btn.pack(side="left", padx=5)
        
        # Report table container
        self.table_frame = ctk.CTkFrame(self.frame)
        self.table_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Create table once and reuse it
        columns = ["Sr No.", "Chemical Name", "Opening Stock", "Inward (Checkin)", "Issued (Checkout)", "Closing Stock"]
        self.report_table = DataTable(self.table_frame, columns, rows_per_page=1000)
        self.report_table.pack(fill="both", expand=True, padx=10, pady=10)
        
    def generate_report(self):
        """Generate the monthly report"""
        try:
            from_date = self.from_date_picker.get_date().strftime("%Y-%m-%d")
            to_date = self.to_date_picker.get_date().strftime("%Y-%m-%d")
            
            # Debug information
            print(f"Generating report for {from_date} to {to_date}")
            
            # Get report data
            report_data = self.get_monthly_report_data(from_date, to_date)
            
            # Debug information
            print(f"Found {len(report_data)} chemicals with data")
            
            # Update existing table data instead of destroying and recreating
            if self.report_table:
                self.report_table.set_data(report_data)
                # Force UI update
                if self.frame:
                    self.frame.update_idletasks()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate report: {str(e)}")
            
    def get_monthly_report_data(self, from_date, to_date):
        """Get monthly report data from database"""
        try:
            # Get all chemicals
            chemicals = db_manager.fetch_all("SELECT sku, name FROM chemicals ORDER BY name")
            
            report_data = []
            for idx, chemical in enumerate(chemicals, 1):
                sku = chemical["sku"]
                name = chemical["name"]
                
                # Calculate opening stock as the stock at the beginning of the period
                # This is calculated by taking all transactions before the period and computing the balance
                
                # Get total inward quantity (checkins) before the period
                pre_inward_result = db_manager.fetch_one("""
                    SELECT COALESCE(SUM(can_quantity * no_of_cans), 0) as total_pre_inward 
                    FROM checkins 
                    WHERE sku = ? AND (DATE(created_at) < ? OR (LOWER(vendor) = 'shop floor' AND DATE(created_at) <= '2026-04-07'))
                """, (sku, from_date))
                pre_inward = pre_inward_result["total_pre_inward"] if pre_inward_result else 0
                
                # Get total issued quantity (issues) before the period
                pre_issued_result = db_manager.fetch_one("""
                    SELECT COALESCE(SUM(quantity * no_of_cans), 0) as total_pre_issued 
                    FROM issue_sheet 
                    WHERE sku = ? AND DATE(checkout_date) < ?
                """, (sku, from_date))
                pre_issued = pre_issued_result["total_pre_issued"] if pre_issued_result else 0
                
                # Opening stock = previous inward - previous issued
                opening_stock = pre_inward - pre_issued
                if opening_stock < 0:
                    opening_stock = 0
                
                # Get inward quantity (checkins) for the period, excluding shop floor check-ins <= '2026-04-07'
                inward_result = db_manager.fetch_one("""
                    SELECT COALESCE(SUM(can_quantity * no_of_cans), 0) as total_inward 
                    FROM checkins 
                    WHERE sku = ? AND DATE(created_at) BETWEEN ? AND ?
                      AND NOT (LOWER(vendor) = 'shop floor' AND DATE(created_at) <= '2026-04-07')
                """, (sku, from_date, to_date))
                inward = inward_result["total_inward"] if inward_result else 0
                
                # Get issued quantity (issues) for the period
                issued_result = db_manager.fetch_one("""
                    SELECT COALESCE(SUM(quantity * no_of_cans), 0) as total_issued 
                    FROM issue_sheet 
                    WHERE sku = ? AND DATE(checkout_date) BETWEEN ? AND ?
                """, (sku, from_date, to_date))
                issued = issued_result["total_issued"] if issued_result else 0
                
                # Calculate closing stock = opening stock + inward - issued
                closing_stock = opening_stock + inward - issued
                
                # Add row to report data (show all chemicals)
                report_data.append([idx, name, opening_stock, inward, issued, closing_stock])
                
            return report_data
        except Exception as e:
            raise Exception(f"Failed to fetch report data: {str(e)}")
            
    def search_report(self):
        """Search report data based on chemical name"""
        try:
            search_term = self.search_entry.get().strip()
            if not search_term:
                # If search is empty, regenerate full report
                self.generate_report()
                return
                
            from_date = self.from_date_picker.get_date().strftime("%Y-%m-%d")
            to_date = self.to_date_picker.get_date().strftime("%Y-%m-%d")
            
            # Get report data filtered by search term
            report_data = self.get_filtered_monthly_report_data(from_date, to_date, search_term)
            
            # Update existing table data
            if self.report_table:
                self.report_table.set_data(report_data)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to search report: {str(e)}")
            
    def get_filtered_monthly_report_data(self, from_date, to_date, search_term):
        """Get monthly report data filtered by search term"""
        try:
            # Get chemicals that match the search term
            chemicals = db_manager.fetch_all("""
                SELECT sku, name FROM chemicals 
                WHERE name LIKE ? OR sku LIKE ?
                ORDER BY name
            """, (f"%{search_term}%", f"%{search_term}%"))
            
            report_data = []
            for idx, chemical in enumerate(chemicals, 1):
                sku = chemical["sku"]
                name = chemical["name"]
                
                # Calculate opening stock as the stock at the beginning of the period
                # This is calculated by taking all transactions before the period and computing the balance
                
                # Get total inward quantity (checkins) before the period
                pre_inward_result = db_manager.fetch_one("""
                    SELECT COALESCE(SUM(can_quantity * no_of_cans), 0) as total_pre_inward 
                    FROM checkins 
                    WHERE sku = ? AND (DATE(created_at) < ? OR (LOWER(vendor) = 'shop floor' AND DATE(created_at) <= '2026-04-07'))
                """, (sku, from_date))
                pre_inward = pre_inward_result["total_pre_inward"] if pre_inward_result else 0
                
                # Get total issued quantity (issues) before the period
                pre_issued_result = db_manager.fetch_one("""
                    SELECT COALESCE(SUM(quantity * no_of_cans), 0) as total_pre_issued 
                    FROM issue_sheet 
                    WHERE sku = ? AND DATE(checkout_date) < ?
                """, (sku, from_date))
                pre_issued = pre_issued_result["total_pre_issued"] if pre_issued_result else 0
                
                # Opening stock = previous inward - previous issued
                opening_stock = pre_inward - pre_issued
                if opening_stock < 0:
                    opening_stock = 0
                
                # Get inward quantity (checkins) for the period, excluding shop floor check-ins <= '2026-04-07'
                inward_result = db_manager.fetch_one("""
                    SELECT COALESCE(SUM(can_quantity * no_of_cans), 0) as total_inward 
                    FROM checkins 
                    WHERE sku = ? AND DATE(created_at) BETWEEN ? AND ?
                      AND NOT (LOWER(vendor) = 'shop floor' AND DATE(created_at) <= '2026-04-07')
                """, (sku, from_date, to_date))
                inward = inward_result["total_inward"] if inward_result else 0
                
                # Get issued quantity (issues) for the period
                issued_result = db_manager.fetch_one("""
                    SELECT COALESCE(SUM(quantity * no_of_cans), 0) as total_issued 
                    FROM issue_sheet 
                    WHERE sku = ? AND DATE(checkout_date) BETWEEN ? AND ?
                """, (sku, from_date, to_date))
                issued = issued_result["total_issued"] if issued_result else 0
                
                # Calculate closing stock = opening stock + inward - issued
                closing_stock = opening_stock + inward - issued
                
                # Add row to report data
                report_data.append([idx, name, opening_stock, inward, issued, closing_stock])
                
            return report_data
        except Exception as e:
            raise Exception(f"Failed to fetch filtered report data: {str(e)}")
            
    def on_search_change(self, event):
        """Handle search entry changes - optional real-time search"""
        # Optional: Implement real-time search as user types (with debounce)
        # For now, we'll let the user click the search button
        pass
        
    def clear_search(self):
        """Clear search entry and regenerate full report"""
        if self.search_entry:
            self.search_entry.delete(0, "end")
        self.generate_report()
        
    def export_to_excel(self):
        """Export report to Excel format"""
        if not self.report_table:
            messagebox.showwarning("No Data", "Please generate a report first.")
            return
            
        try:
            # Ask user for file location
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                title="Save Monthly Report As"
            )
            
            if not filename:
                return  # User cancelled
                
            # Get data from table
            columns = ["Sr No.", "Chemical Name", "Opening Stock", "Inward (Checkin)", "Issued (Checkout)", "Closing Stock"]
            data = []
            
            # Get all items from the table
            for child in self.report_table.get_children():
                values = self.report_table.item(child)['values']
                data.append(values)
                
            # Create DataFrame and export to Excel
            df = pd.DataFrame(data, columns=columns)
            df.to_excel(filename, index=False)
            
            messagebox.showinfo("Export Successful", f"Report exported successfully to:\n{filename}")
            
        except ImportError:
            messagebox.showerror("Error", "pandas library not installed. Cannot export to Excel.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export report: {str(e)}")
        
    def show(self):
        """Show the monthly report page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
            # Set default date range to current month if not already set
            if not self.from_date_picker.get_date() or not self.to_date_picker.get_date():
                # Set from date to first day of current month
                today = datetime.now()
                first_day = today.replace(day=1)
                self.from_date_picker.set_date(first_day)
                # Set to date to last day of current month
                if today.month == 12:
                    last_day = today.replace(day=31)
                else:
                    # Get last day of current month
                    next_month = today.replace(day=28) + timedelta(days=4)
                    last_day = next_month - timedelta(days=next_month.day)
                self.to_date_picker.set_date(last_day)
            # Generate report automatically when showing the page
            self.generate_report()
        
    def hide(self):
        """Hide the monthly report page"""
        if self.frame:
            self.frame.pack_forget()