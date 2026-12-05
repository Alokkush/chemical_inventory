"""
Reports Page
Comprehensive reporting and insights
"""
import customtkinter as ctk
import tkinter.messagebox as messagebox
from modules.ui_components import StandardLabel, StandardEntry, StandardButton
from modules.db_manager import db_manager

class ReportsPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None
        self.create_widgets()
        
    def create_widgets(self):
        """Create reports widgets"""
        self.frame = ctk.CTkFrame(self.parent)
        
        # Header
        header_frame = ctk.CTkFrame(self.frame)
        header_frame.pack(fill="x", padx=10, pady=10)
        
        title_label = StandardLabel(header_frame, text="Reports & Analytics", font_size=20)
        title_label.pack(pady=10)
        
        # Report types
        reports_frame = ctk.CTkFrame(self.frame)
        reports_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Current stock report
        stock_report_frame = ctk.CTkFrame(reports_frame)
        stock_report_frame.pack(fill="x", padx=10, pady=5)
        
        stock_label = StandardLabel(stock_report_frame, text="Current Stock Summary", font_size=16)
        stock_label.pack(side="left", padx=5)
        
        stock_button = StandardButton(stock_report_frame, text="Generate", command=self.generate_stock_report)
        stock_button.pack(side="right", padx=5)
        
        # Transaction report
        transaction_report_frame = ctk.CTkFrame(reports_frame)
        transaction_report_frame.pack(fill="x", padx=10, pady=5)
        
        transaction_label = StandardLabel(transaction_report_frame, text="Transaction Log", font_size=16)
        transaction_label.pack(side="left", padx=5)
        
        transaction_button = StandardButton(transaction_report_frame, text="Generate", command=self.generate_transaction_report)
        transaction_button.pack(side="right", padx=5)
        
        # Supplier report
        supplier_report_frame = ctk.CTkFrame(reports_frame)
        supplier_report_frame.pack(fill="x", padx=10, pady=5)
        
        supplier_label = StandardLabel(supplier_report_frame, text="Supplier Performance", font_size=16)
        supplier_label.pack(side="left", padx=5)
        
        supplier_button = StandardButton(supplier_report_frame, text="Generate", command=self.generate_supplier_report)
        supplier_button.pack(side="right", padx=5)
        
        # Export options
        export_frame = ctk.CTkFrame(reports_frame)
        export_frame.pack(fill="x", padx=10, pady=20)
        
        export_label = StandardLabel(export_frame, text="Export Format:", font_size=14)
        export_label.pack(side="left", padx=5)
        
        self.export_format = ctk.CTkComboBox(export_frame, values=["Excel"])
        self.export_format.pack(side="left", padx=5)
        
        export_button = StandardButton(export_frame, text="Export All", command=self.export_reports)
        export_button.pack(side="right", padx=5)
        
    def generate_stock_report(self):
        """Generate current stock report"""
        print("Generating stock report...")
        # In a full implementation, this would generate a detailed report
        
    def generate_transaction_report(self):
        """Generate transaction report"""
        print("Generating transaction report...")
        # In a full implementation, this would generate a detailed report
        
    def generate_supplier_report(self):
        """Generate supplier report"""
        print("Generating supplier report...")
        # In a full implementation, this would generate a detailed report
        
    def export_reports(self):
        """Export reports in Excel format"""
        format = self.export_format.get()
        if format != "Excel":
            messagebox.showwarning("Invalid Format", "Only Excel format is supported.")
            return
            
        try:
            import pandas as pd
            # In a full implementation, this would export reports to Excel format
            messagebox.showinfo("Export", "Reports would be exported to Excel format in a full implementation.")
        except ImportError:
            messagebox.showerror("Error", "pandas library not installed. Cannot export to Excel.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export reports: {str(e)}")
        
    def show(self):
        """Show the reports page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
        
    def hide(self):
        """Hide the reports page"""
        if self.frame:
            self.frame.pack_forget()