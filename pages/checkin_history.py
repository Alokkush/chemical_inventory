"""
Check-In History Page
Complete inward transaction history
"""
import customtkinter as ctk
from modules.ui_components import StandardLabel, StandardEntry, StandardButton, DataTable
from modules.db_manager import db_manager

class CheckinHistoryPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None
        self.history_table = None
        self.create_widgets()
        self.load_history()
        
    def create_widgets(self):
        """Create checkin history widgets"""
        self.frame = ctk.CTkFrame(self.parent)
        
        # Header
        header_frame = ctk.CTkFrame(self.frame)
        header_frame.pack(fill="x", padx=10, pady=10)
        
        title_label = StandardLabel(header_frame, text="Check-In History", font_size=20)
        title_label.pack(pady=10)
        
        # Search frame
        search_frame = ctk.CTkFrame(self.frame)
        search_frame.pack(fill="x", padx=10, pady=5)
        
        StandardLabel(search_frame, text="Search:").pack(side="left", padx=5)
        self.search_entry = StandardEntry(search_frame)
        self.search_entry.pack(side="left", padx=5, fill="x", expand=True)
        
        search_button = StandardButton(search_frame, text="Search", command=self.search_history)
        search_button.pack(side="left", padx=5)
        
        # Refresh button
        refresh_button = StandardButton(search_frame, text="Refresh", command=self.load_history)
        refresh_button.pack(side="left", padx=5)
        
        # History table
        table_frame = ctk.CTkFrame(self.frame)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        columns = ["Date", "Bill No", "Chemical Name", "Supplier", "Quantity", "Unit", "Remark"]
        self.history_table = DataTable(table_frame, columns, rows_per_page=1000)
        self.history_table.pack(fill="both", expand=True, padx=10, pady=10)
        
    def load_history(self):
        """Load checkin history from database"""
        try:
            checkins = db_manager.fetch_all("""
                SELECT created_at, sku, name, supplier, total_quantity, unit, bill_no, remark
                FROM checkins 
                ORDER BY created_at DESC
            """)
            
            data = [[c["created_at"], c["bill_no"] or "", c["name"], c["supplier"], c["total_quantity"], c["unit"], c["remark"] or ""] for c in checkins]
                
            if self.history_table:
                self.history_table.set_data(data)
        except Exception as e:
            print(f"Error loading checkin history: {e}")
            
    def search_history(self):
        """Search checkin history based on search term"""
        search_term = self.search_entry.get().strip()
        if not search_term:
            self.load_history()
            return
            
        try:
            checkins = db_manager.fetch_all("""
                SELECT created_at, sku, name, supplier, total_quantity, unit, bill_no, remark
                FROM checkins 
                WHERE sku LIKE ? OR name LIKE ? OR supplier LIKE ?
                ORDER BY created_at DESC
            """, (f"%{search_term}%", f"%{search_term}%", f"%{search_term}%"))
            
            data = [[c["created_at"], c["bill_no"] or "", c["name"], c["supplier"], c["total_quantity"], c["unit"], c["remark"] or ""] for c in checkins]
                
            if self.history_table:
                self.history_table.set_data(data)
        except Exception as e:
            print(f"Error searching checkin history: {e}")
        
    def show(self):
        """Show the checkin history page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
        
    def hide(self):
        """Hide the checkin history page"""
        if self.frame:
            self.frame.pack_forget()