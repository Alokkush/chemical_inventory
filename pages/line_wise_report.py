#!/usr/bin/env python3
"""
Line Wise Report Page
Displays line wise usage reports with fixed production line columns
"""
import customtkinter as ctk
import csv
from datetime import datetime, date, timedelta
from tkinter import filedialog, messagebox
import tkinter.ttk as ttk
import logging
from typing import List, Any, Optional
from modules.ui_components import StandardLabel, StandardEntry, StandardButton, DataTable, DatePicker
from modules.db_manager import db_manager
from modules.config import ConfigManager

# Configure module logger
logger = logging.getLogger(__name__)


class LineWiseReportDataTable(DataTable):
    """Custom DataTable for line wise report with enhanced header styling"""
    
    def __init__(self, parent, columns: List[str], 
                 rows_per_page: int = 50, **kwargs):
        # Call the parent DataTable constructor
        super().__init__(parent, columns, rows_per_page, **kwargs)
        
    def _bind_events(self):
        """Bind table events"""
        super()._bind_events()
        # Additional bindings specific to line wise report if needed
    
    def _configure_style(self):
        """Configure table styling with enhanced header height for line wise report"""
        style = ttk.Style()
        style.theme_use("clam")
        
        config = ConfigManager()
        
        # Configure spreadsheet-like styling with grid lines and cell borders
        style.configure("Treeview",
                       background="white",
                       foreground="black",  # Black text for better visibility as per requirements
                       rowheight=25,        # Reset to standard row height
                       fieldbackground="white",
                       borderwidth=1,
                       relief="solid",
                       font=(config.get("appearance.theme", "blue"), 18))  # 18px font as per requirements
        
        # Enhanced header styling specifically for line wise report with increased height for multi-line text
        style.configure("Treeview.Heading",
                       background="#e0e0e0",  # Light gray background like spreadsheet headers
                       foreground="black",    # Black text for better visibility
                       relief="raised",
                       borderwidth=1,
                       font=(config.get("appearance.theme", "blue"), 18, "bold"),
                       padding=(5, 20, 5, 20))  # Increased vertical padding (20px top/bottom) for multi-line headers
        
        # Add grid lines between cells for spreadsheet appearance
        style.map("Treeview",
                 background=[("selected", config.get("appearance.theme", "blue"))],
                 relief=[("active", "solid"), ("pressed", "solid")],
                 bordercolor=[("active", "#999999"), ("pressed", "#666666")])
        
        # Configure cell borders for spreadsheet appearance
        style.configure("CellBorder.Treeview",
                       relief="solid",
                       borderwidth=1)
        
        # Alternating row colors for better readability (like spreadsheet)
        self.tag_configure("oddrow", background="#f0f0f0")  # Light gray
        self.tag_configure("evenrow", background="white")    # White
        
        # Stock level colors (higher priority than alternating rows)
        self.tag_configure("critical", background="#ffcccc", foreground="black")  # Red
        self.tag_configure("low", background="#fff2cc", foreground="black")      # Yellow
        self.tag_configure("adequate", background="#d9ead3", foreground="black") # Green
    
    def _setup_columns(self):
        """Setup table columns with optimized widths and proper alignment"""
        # Define optimized widths for different column types according to requirements
        optimized_widths = {
            "sku": 250,      # SKU columns 250px as required
            "name": 300,     # Name columns 300px as required
            "unit": 150,     # Unit columns
            "numeric": 120,  # Numeric columns (production line data) - optimized width
            "default": 200   # Default width
        }
        
        for col_idx, col in enumerate(self.columns):
            self.heading(col, text=col, command=lambda c=col: self.sort_by(c))
            
            # Determine column type and set appropriate width
            col_lower = col.lower()
            if "sku" in col_lower or "stock keeping unit" in col_lower:
                width = optimized_widths["sku"]
                anchor = "w"  # Left align SKU columns
            elif any(keyword in col_lower for keyword in ["name", "chemical", "item"]):
                width = optimized_widths["name"]
                anchor = "w"  # Left align name columns
            elif any(keyword in col_lower for keyword in ["unit"]):
                width = optimized_widths["unit"]
                anchor = "center"  # Center align unit columns
            elif any(keyword in col_lower for keyword in ["inward", "issue", "total", "closing", "minimum", "maximum", "quantity"]):
                width = optimized_widths["numeric"]
                anchor = "center"  # Center align numeric columns
            else:
                width = optimized_widths["default"]
                # For production line columns (not matching any keywords above), center align
                anchor = "center"
            
            # Check if user has manually adjusted this column
            if col in self._user_adjusted_widths:
                width = self._user_adjusted_widths[col]
            
            # Set column properties with appropriate width and alignment, allow stretching for resizing
            self.column(col, width=width, minwidth=100, anchor=anchor, stretch=True)
    
    def set_data(self, data: List[List[Any]]):
        """Set table data and adjust column widths based on content"""
        self._all_data = data
        self._filtered_data = data.copy()
        self.current_page = 0
        self.refresh()
        
        # Adjust column widths based on content after setting data
        self._adjust_column_widths()
        
        self._trigger_callback("data_loaded", len(data))
    
    def set_data_with_tags(self, data: List[List[Any]], tags: Optional[List[str]] = None):
        """Set table data with custom row tags for coloring and adjust column widths"""
        self._all_data = data
        self._filtered_data = data.copy()
        self.current_page = 0
        self.refresh_with_tags(tags)
        
        # Adjust column widths based on content after setting data
        self._adjust_column_widths()
        
        self._trigger_callback("data_loaded", len(data))
    
    def _adjust_column_widths(self):
        """Adjust column widths based on content length while maintaining proper alignment"""
        if not self._all_data or not self.columns:
            return
            
        # Define optimized widths for different column types according to requirements
        optimized_widths = {
            "sku": 250,      # SKU columns 250px as required
            "name": 300,     # Name columns 300px as required
            "unit": 150,     # Unit columns
            "numeric": 120,  # Numeric columns (production line data) - optimized width
            "default": 200   # Default width
        }
        
        # Calculate optimal width for each column based on content
        for col_idx, col_name in enumerate(self.columns):
            # Determine column type and set appropriate minimum width and alignment
            col_lower = col_name.lower()
            if "sku" in col_lower or "stock keeping unit" in col_lower:
                min_width = optimized_widths.get("sku", 250)
                anchor = "w"  # Left align SKU columns
            elif any(keyword in col_lower for keyword in ["name", "chemical", "item"]):
                min_width = optimized_widths.get("name", 300)
                anchor = "w"  # Left align name columns
            elif any(keyword in col_lower for keyword in ["unit"]):
                min_width = optimized_widths.get("unit", 150)
                anchor = "center"  # Center align unit columns
            elif any(keyword in col_lower for keyword in ["inward", "issue", "total", "closing", "minimum", "maximum", "quantity"]):
                min_width = optimized_widths.get("numeric", 120)
                anchor = "center"  # Center align numeric columns
            else:
                min_width = optimized_widths.get("default", 200)
                # For production line columns (not matching any keywords above), center align
                anchor = "center"
            
            # Get current column width to preserve user adjustments
            current_width = self.column(col_name, "width")
            
            # Start with minimum width or current width, whichever is larger
            max_width = max(min_width, current_width if current_width > 0 else min_width)
            
            # Check header width (account for multi-line headers)
            header_lines = str(col_name).split('\n')
            max_header_line = max([len(line) for line in header_lines]) if header_lines else len(str(col_name))
            header_width = max_header_line * 10  # Approximate 10px per character
            max_width = max(max_width, header_width)
            
            # Check data width for all rows in this column
            for row in self._all_data:
                if col_idx < len(row):
                    content_width = len(str(row[col_idx])) * 10  # Approximate 10px per character
                    max_width = max(max_width, content_width)
            
            # Set the column width (with some padding) but don't override user adjustments
            final_width = max_width + 20  # Add padding
            # Only set width if it's larger than current width to avoid overriding user adjustments
            if final_width > current_width:
                self.column(col_name, width=final_width, minwidth=min_width, anchor=anchor, stretch=True)
    
    def refresh(self):
        """Refresh table display"""
        # Clear existing
        for item in self.get_children():
            self.delete(item)
        
        # Calculate pagination
        start = self.current_page * self.rows_per_page
        end = start + self.rows_per_page
        page_data = self._filtered_data[start:end]
        
        # Insert with alternating colors
        for idx, row in enumerate(page_data):
            tag = "evenrow" if idx % 2 == 0 else "oddrow"
            self.insert("", "end", values=row, tags=(tag,))
            
        # Re-apply column configuration to preserve user adjustments
    
    def refresh_with_tags(self, tags: Optional[List[str]] = None):
        """Refresh table display with custom row tags"""
        # Clear existing
        for item in self.get_children():
            self.delete(item)
        
        # Calculate pagination
        start = self.current_page * self.rows_per_page
        end = start + self.rows_per_page
        page_data = self._filtered_data[start:end]
        
        # Insert with custom tags
        for idx, row in enumerate(page_data):
            tag_list = []
            
            # Add custom tag if provided (stock level tags take precedence)
            if tags and idx < len(tags):
                tag_list.append(tags[idx])
            else:
                # Add alternating row tag if no custom tag
                tag_list.append("evenrow" if idx % 2 == 0 else "oddrow")
            
            self.insert("", "end", values=row, tags=tag_list)
            
        # Re-apply column configuration to preserve user adjustments
    
    def _trigger_callback(self, event: str, *args, **kwargs):
        """Trigger callback if available (stub for base component compatibility)"""
        pass
    
    def _dynamic_adjust_visible_content(self):
        """
        Fine-tune column widths based on currently visible content while preserving alignment.
        This ensures columns expand/contract as user navigates pages.
        """
        if not self.get_children():
            return
            
        # Define optimized widths for different column types according to requirements
        optimized_widths = {
            "sku": 250,      # SKU columns 250px as required
            "name": 300,     # Name columns 300px as required
            "unit": 150,     # Unit columns
            "numeric": 120,  # Numeric columns (production line data) - optimized width
            "default": 200   # Default width
        }
         
        # Get current page data
        start = self.current_page * self.rows_per_page
        end = start + self.rows_per_page
        page_data = self._filtered_data[start:end]
         
        for col_idx, col_name in enumerate(self.columns):
            # Skip if user has manually adjusted this column
            if col_name in self._user_adjusted_widths:
                continue
                
            # Determine column type and set appropriate minimum width and alignment
            col_lower = col_name.lower()
            if "sku" in col_lower or "stock keeping unit" in col_lower:
                abs_min = optimized_widths.get("sku", 250)
                anchor = "w"  # Left align SKU columns
            elif any(keyword in col_lower for keyword in ["name", "chemical", "item"]):
                abs_min = optimized_widths.get("name", 300)
                anchor = "w"  # Left align name columns
            elif any(keyword in col_lower for keyword in ["unit"]):
                abs_min = optimized_widths.get("unit", 150)
                anchor = "center"  # Center align unit columns
            elif any(keyword in col_lower for keyword in ["inward", "issue", "total", "closing", "minimum", "maximum", "quantity"]):
                abs_min = optimized_widths.get("numeric", 120)
                anchor = "center"  # Center align numeric columns
            else:
                abs_min = optimized_widths.get("default", 200)
                # For production line columns (not matching any keywords above), center align
                anchor = "center"
             
            # Get current column width
            current_width = self.column(col_name, "width")
             
            # Calculate max content width in visible rows
            max_visible_width = 0
            for row in page_data:
                if col_idx < len(row) and row[col_idx] is not None:
                    cell_content = str(row[col_idx])
                    content_width = len(cell_content) * 10 + 40  # 10px per char + padding
                    max_visible_width = max(max_visible_width, content_width)
             
            # Only expand column if visible content is wider
            # This prevents columns from shrinking unexpectedly
            if max_visible_width > current_width:
                # Apply new width with constraints
                new_width = max(max_visible_width, abs_min)
                new_width = min(new_width, 1200)  # Cap at 1200px
                self.column(col_name, width=new_width, anchor=anchor)
    
    def reset_column_widths(self):
        """Reset all columns to default widths (clears user adjustments) while preserving alignment"""
        self._user_adjusted_widths.clear()
        self._setup_columns()
        self._adjust_column_widths()
        logger.info("Column widths reset to defaults")
    
    def auto_fit_columns(self):
        """Auto-fit all columns to content width while preserving alignment"""
        self._user_adjusted_widths.clear()
        self._adjust_column_widths()
        logger.info("Columns auto-fitted to content")


class LineWiseReportPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None
        self.report_table = None
        self.table_frame = None
        self.from_date_picker = None
        self.to_date_picker = None
        self.create_widgets()
        
    def create_widgets(self):
        """Create line wise report widgets with improved styling"""
        self.frame = ctk.CTkFrame(self.parent)
        
        # Header with improved styling
        header_frame = ctk.CTkFrame(self.frame, fg_color="#2c3e50")  # Dark blue header
        header_frame.pack(fill="x", padx=10, pady=(10, 5))
        
        title_label = StandardLabel(header_frame, text="Line Wise Chemical Usage Report", 
                                   font_size=22, text_color="white")
        title_label.pack(pady=15)
        
        # Date range filters with improved layout
        date_frame = ctk.CTkFrame(self.frame)
        date_frame.pack(fill="x", padx=10, pady=10)
        
        # From date
        from_date_label = StandardLabel(date_frame, text="From Date:", font_size=14)
        from_date_label.pack(side="left", padx=(10, 5))
        self.from_date_picker = DatePicker(date_frame)
        self.from_date_picker.pack(side="left", padx=5)
        
        # To date
        to_date_label = StandardLabel(date_frame, text="To Date:", font_size=14)
        to_date_label.pack(side="left", padx=(20, 5))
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
        
        # Action buttons with improved styling
        button_frame = ctk.CTkFrame(self.frame)
        button_frame.pack(fill="x", padx=10, pady=(5, 15))
        
        generate_btn = StandardButton(button_frame, text="Generate Report", 
                                     command=self.generate_report,
                                     fg_color="#27ae60",  # Green
                                     hover_color="#219653")
        generate_btn.pack(side="left", padx=5)
        
        export_csv_btn = StandardButton(button_frame, text="Export to Excel", 
                                       command=self.export_to_csv,
                                       fg_color="#3498db",  # Blue
                                       hover_color="#2980b9")
        export_csv_btn.pack(side="left", padx=5)
        
        refresh_btn = StandardButton(button_frame, text="Refresh", 
                                    command=self.generate_report,
                                    fg_color="#f39c12",  # Orange
                                    hover_color="#d35400")
        refresh_btn.pack(side="left", padx=5)
        
        # Report table container - don't create table yet to avoid empty table
        self.table_frame = ctk.CTkFrame(self.frame)
        self.table_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Set initial date to current month
        self.set_initial_dates()
        
        # Don't create the initial report table here to avoid empty table
        # The table will be created when the user clicks Generate Report or when show() is called
        
    def cleanup_table(self):
        """Properly clean up the existing table to prevent duplicates"""
        if self.report_table:
            try:
                # Remove the table from the display
                self.report_table.pack_forget()
                # Destroy the table widget to prevent memory leaks
                self.report_table.destroy()
            except Exception:
                # If there's an error destroying the widget, just set to None
                pass
            finally:
                # Set reference to None to allow garbage collection
                self.report_table = None
                
    def cleanup_table_frame(self):
        """Clean up any widgets in the table frame to prevent duplicates"""
        if self.table_frame:
            # Remove all children from the table frame
            for child in self.table_frame.winfo_children():
                try:
                    child.pack_forget()
                    child.destroy()
                except Exception:
                    pass
                
    def format_production_line_name(self, line_name):
        """Format production line name with line breaks for better readability"""
        # Split the line name into words
        words = line_name.split()
        
        # Take first 3 words for the first line
        first_line = " ".join(words[:3]) if len(words) >= 3 else " ".join(words)
        
        # Take next 2 words for the second line (if available)
        second_line = " ".join(words[3:5]) if len(words) > 3 else ""
        
        # If we have more than 5 words, add them to the second line
        if len(words) > 5:
            second_line += " " + " ".join(words[5:])
            
        # Combine with line break
        if second_line:
            return f"{first_line}\n{second_line}"
        else:
            return first_line
    
    def create_fixed_report_table(self):
        """Create the report table with fixed production line columns"""
        # Define the production lines as specified
        production_lines = [
            "Auto Barrel Line 1 (Coventya) – Amit",
            "Auto Barrel Line 2 (Artek) – Vijay",
            "Auto Vat Line 1 (Zinc Iron) (Coventya) – Amit",
            "Auto Vat Line 2 (Alk Zinc) (Coventya) – Lokhande",
            "Zinc Nickel Coventya – Lokhande",
            "Zinc Nickel A1 & A2 – Ganesh",
            "Zinc Nickel A3 – Lokhande",
            "Alk Zinc Tank 1 – Ganesh",
            "Alk Zinc Tank 2 – Ganesh Pandhure",
            "Alk Zinc Tank 3 – Lokhandel",
            "Acid Zinc Barrel – Khan",
            "Coventya New Tank (Zinc Nickel)"
        ]
        
        # Format production line names with line breaks
        formatted_lines = [self.format_production_line_name(line) for line in production_lines]
        
        # Create columns: SKU Code, Chemical Name, and all production lines
        columns = ["SKU Code", "Chemical Name"] + formatted_lines
        
        # Clean up any existing table
        self.cleanup_table()
        self.cleanup_table_frame()
            
        # Create new table with updated columns using custom DataTable for line wise report
        self.report_table = LineWiseReportDataTable(self.table_frame, columns, rows_per_page=1000)
        self.report_table.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Get all chemicals from the database
        chemicals = db_manager.fetch_all("SELECT sku, name FROM chemicals ORDER BY name")
        
        # Prepare data for the report (default all values to 0)
        report_data = []
        
        # For each chemical, create a row with default 0 values for all lines
        for chemical in chemicals:
            sku = chemical["sku"]
            name = chemical["name"]
            
            # Start with SKU and name
            row_data = [sku, name]
            
            # Add default 0 values for each production line
            for _ in production_lines:
                row_data.append("0")
            
            report_data.append(row_data)
        
        # Set the data in the table
        self.report_table.set_data(report_data)
        
    def set_initial_dates(self):
        """Set initial dates for the current month"""
        if not self.from_date_picker or not self.to_date_picker:
            return
            
        current_date = datetime.now()
        first_day = datetime(current_date.year, current_date.month, 1)
        # Last day of current month
        if current_date.month == 12:
            last_day = datetime(current_date.year, 12, 31)
        else:
            next_month = datetime(current_date.year, current_date.month + 1, 1)
            last_day = next_month - timedelta(days=1)
            
        self.from_date_picker.set_date(first_day)
        self.to_date_picker.set_date(last_day)
        
    def generate_report(self):
        """Generate the line wise report with actual data"""
        if not self.from_date_picker or not self.to_date_picker:
            return
            
        # Get date range
        from_date_obj = self.from_date_picker.get_date()
        to_date_obj = self.to_date_picker.get_date()
        from_date = from_date_obj.date()
        to_date = to_date_obj.date()
            
        # Generate the report with actual data
        self.create_actual_report(from_date, to_date)
        
    def create_actual_report(self, from_date, to_date):
        """Create the line wise report for the specified date range with actual data"""
        try:
            # Get production lines from the database instead of hardcoded list
            lines_result = db_manager.fetch_all("SELECT name FROM lines ORDER BY name")
            production_lines = [line["name"] for line in lines_result]
            
            # If no production lines exist, use the hardcoded list as fallback
            if not production_lines:
                production_lines = [
                    "Auto Barrel Line 1 (Coventya) – Amit",
                    "Auto Barrel Line 2 (Artek) – Vijay",
                    "Auto Vat Line 1 (Zinc Iron) (Coventya) – Amit",
                    "Auto Vat Line 2 (Alk Zinc) (Coventya) – Lokhande",
                    "Zinc Nickel Coventya – Lokhande",
                    "Zinc Nickel A1 & A2 – Ganesh",
                    "Zinc Nickel A3 – Lokhande",
                    "Alk Zinc Tank 1 – Ganesh",
                    "Alk Zinc Tank 2 – Ganesh Pandhure",
                    "Alk Zinc Tank 3 – Lokhandel",
                    "Acid Zinc Barrel – Khan",
                    "Coventya New Tank (Zinc Nickel)"
                ]
            
            # Format production line names with line breaks
            formatted_lines = [self.format_production_line_name(line) for line in production_lines]
            
            # Create columns: SKU Code, Chemical Name, and all production lines
            columns = ["SKU Code", "Chemical Name"] + formatted_lines
            
            # Clean up any existing table
            self.cleanup_table()
            self.cleanup_table_frame()
                
            # Create new table with updated columns using custom DataTable for line wise report
            self.report_table = LineWiseReportDataTable(self.table_frame, columns, rows_per_page=1000)
            self.report_table.pack(fill="both", expand=True, padx=10, pady=10)
            
            # Get all chemicals from the database
            chemicals = db_manager.fetch_all("SELECT sku, name FROM chemicals ORDER BY name")
            
            # Prepare data for the report
            report_data = []
            
            # For each chemical, get the usage data for each line
            for chemical in chemicals:
                sku = chemical["sku"]
                name = chemical["name"]
                
                # Start with SKU and name
                row_data = [sku, name]
                
                # Get usage for each production line
                for line_name in production_lines:
                    # Get total quantity issued to this line for this chemical in the date range
                    # Fixed: Calculate total as quantity * no_of_cans for accurate consumption data
                    result = db_manager.fetch_one("""
                        SELECT COALESCE(SUM(quantity * no_of_cans), 0) as total_quantity
                        FROM issue_sheet 
                        WHERE sku = ? AND line_name = ? AND checkout_date BETWEEN ? AND ?
                    """, (sku, line_name, from_date.isoformat(), to_date.isoformat()))
                    
                    total_quantity = result["total_quantity"] if result else 0
                    row_data.append(str(total_quantity))
                
                report_data.append(row_data)
            
            # Set the data in the table
            self.report_table.set_data(report_data)
            
        except Exception as e:
            print(f"Error generating report: {e}")
            import traceback
            traceback.print_exc()
            
    def search_report(self):
        """Search report data based on chemical name or SKU"""
        try:
            search_term = self.search_entry.get().strip()
            if not search_term:
                # If search is empty, regenerate full report
                self.generate_report()
                return
                
            # Check if date pickers are initialized
            if not self.from_date_picker or not self.to_date_picker:
                messagebox.showerror("Error", "Date pickers not initialized. Please try again.")
                return
                
            from_date_obj = self.from_date_picker.get_date()
            to_date_obj = self.to_date_picker.get_date()
            from_date = from_date_obj.date()
            to_date = to_date_obj.date()
            
            # Generate the report with search filter
            self.create_filtered_report(from_date, to_date, search_term)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to search report: {str(e)}")
            
    def create_filtered_report(self, from_date, to_date, search_term):
        """Create the line wise report for the specified date range with search filter"""
        try:
            # Get production lines from the database instead of hardcoded list
            lines_result = db_manager.fetch_all("SELECT name FROM lines ORDER BY name")
            production_lines = [line["name"] for line in lines_result]
            
            # If no production lines exist, use the hardcoded list as fallback
            if not production_lines:
                production_lines = [
                    "Auto Barrel Line 1 (Coventya) – Amit",
                    "Auto Barrel Line 2 (Artek) – Vijay",
                    "Auto Vat Line 1 (Zinc Iron) (Coventya) – Amit",
                    "Auto Vat Line 2 (Alk Zinc) (Coventya) – Lokhande",
                    "Zinc Nickel Coventya – Lokhande",
                    "Zinc Nickel A1 & A2 – Ganesh",
                    "Zinc Nickel A3 – Lokhande",
                    "Alk Zinc Tank 1 – Ganesh",
                    "Alk Zinc Tank 2 – Ganesh Pandhure",
                    "Alk Zinc Tank 3 – Lokhandel",
                    "Acid Zinc Barrel – Khan",
                    "Coventya New Tank (Zinc Nickel)"
                ]
            
            # Format production line names with line breaks
            formatted_lines = [self.format_production_line_name(line) for line in production_lines]
            
            # Create columns: SKU Code, Chemical Name, and all production lines
            columns = ["SKU Code", "Chemical Name"] + formatted_lines
            
            # Clean up any existing table
            self.cleanup_table()
            self.cleanup_table_frame()
                
            # Create new table with updated columns using custom DataTable for line wise report
            self.report_table = LineWiseReportDataTable(self.table_frame, columns, rows_per_page=1000)
            self.report_table.pack(fill="both", expand=True, padx=10, pady=10)
            
            # Get chemicals that match the search term from the database
            chemicals = db_manager.fetch_all("""
                SELECT sku, name FROM chemicals 
                WHERE name LIKE ? OR sku LIKE ?
                ORDER BY name
            """, (f"%{search_term}%", f"%{search_term}%"))
            
            # Prepare data for the report
            report_data = []
            
            # For each chemical, get the usage data for each line
            for chemical in chemicals:
                sku = chemical["sku"]
                name = chemical["name"]
                
                # Start with SKU and name
                row_data = [sku, name]
                
                # Get usage for each production line
                for line_name in production_lines:
                    # Get total quantity issued to this line for this chemical in the date range
                    # Fixed: Calculate total as quantity * no_of_cans for accurate consumption data
                    result = db_manager.fetch_one("""
                        SELECT COALESCE(SUM(quantity * no_of_cans), 0) as total_quantity
                        FROM issue_sheet 
                        WHERE sku = ? AND line_name = ? AND checkout_date BETWEEN ? AND ?
                    """, (sku, line_name, from_date.isoformat(), to_date.isoformat()))
                    
                    total_quantity = result["total_quantity"] if result else 0
                    row_data.append(str(total_quantity))
                
                report_data.append(row_data)
            
            # Set the data in the table
            self.report_table.set_data(report_data)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error generating filtered report: {str(e)}")
            import traceback
            traceback.print_exc()
            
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
        
    def export_to_csv(self):
        """Export report data to Excel file"""
        if not self.report_table:
            messagebox.showwarning("No Data", "No report data to export.")
            return
            
        try:
            # Ask user for file location
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                title="Export Report to Excel"
            )
            
            if not filename:
                return  # User cancelled
                
            # Get data from table
            data = self.report_table._all_data
            
            # Export to Excel using pandas
            try:
                import pandas as pd
                
                # Create DataFrame
                df = pd.DataFrame(data, columns=self.report_table.columns)
                df.to_excel(filename, index=False)
                
                messagebox.showinfo("Success", f"Report exported successfully to {filename}")
            except ImportError:
                messagebox.showerror("Error", "pandas library not installed. Cannot export to Excel.")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export report: {str(e)}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export report: {str(e)}")
        
    def show(self):
        """Show the line wise report page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
            # Generate report with current date range when showing the page
            if self.from_date_picker and self.to_date_picker:
                self.generate_report()
        
    def hide(self):
        """Hide the line wise report page"""
        if self.frame:
            self.frame.pack_forget()
            # Clean up the table when hiding to prevent memory leaks
            self.cleanup_table()
            self.cleanup_table_frame()
