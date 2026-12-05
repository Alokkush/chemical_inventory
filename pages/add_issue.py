"""
Add Issue Page for Chemical Inventory
"""

import customtkinter as ctk
import datetime
import tkinter.messagebox as messagebox
from modules.db_manager import db_manager
from modules.ui_components import StandardLabel, StandardEntry, StandardButton, ScrollableDropdownMenu, LargeInfoDialog


class AddIssuePage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None
        self.create_widgets()
        
    def create_widgets(self):
        """Setup the add issue form"""
        self.frame = ctk.CTkFrame(self.parent)
        
        # Form title
        title = StandardLabel(self.frame, text="Add New Issue", font_size=16)
        title.pack(pady=10)
        
        # Main form area with scrolling capability
        main_frame = ctk.CTkScrollableFrame(self.frame, width=600, height=400)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Checkout Date
        date_frame = ctk.CTkFrame(main_frame)
        date_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(date_frame, text="Checkout Date:").pack(side="left", padx=5)
        self.checkout_date_entry = ctk.CTkEntry(date_frame)
        self.checkout_date_entry.pack(side="left", padx=5, fill="x", expand=True)
        # Set default to today's date
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        self.checkout_date_entry.insert(0, today)
        
        # Issuer Name
        issuer_frame = ctk.CTkFrame(main_frame)
        issuer_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(issuer_frame, text="Issuer Name:").pack(side="left", padx=5)
        self.issuer_name_entry = ctk.CTkEntry(issuer_frame)
        self.issuer_name_entry.pack(side="left", padx=5, fill="x", expand=True)
        
        # Batch Number
        batch_frame = ctk.CTkFrame(main_frame)
        batch_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(batch_frame, text="Batch Number:").pack(side="left", padx=5)
        self.batch_no_entry = ctk.CTkEntry(batch_frame)
        self.batch_no_entry.pack(side="left", padx=5, fill="x", expand=True)
        
        # SKU Code (Scrollable Dropdown)
        sku_frame = ctk.CTkFrame(main_frame)
        sku_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(sku_frame, text="SKU Code:").pack(side="left", padx=5)
        self.sku_var = ctk.StringVar()
        # Use the new ScrollableDropdownMenu for SKU selection
        self.sku_dropdown = ScrollableDropdownMenu(sku_frame, on_select=self.on_sku_selected, max_height=200)
        self.sku_dropdown.pack(side="left", padx=5, fill="x", expand=True)
        
        # Chemical Name (Auto-filled)
        name_frame = ctk.CTkFrame(main_frame)
        name_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(name_frame, text="Chemical Name:").pack(side="left", padx=5)
        self.chemical_name_entry = ctk.CTkEntry(name_frame, state="readonly")
        self.chemical_name_entry.pack(side="left", padx=5, fill="x", expand=True)
        
        # Quantity
        qty_frame = ctk.CTkFrame(main_frame)
        qty_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(qty_frame, text="Quantity:").pack(side="left", padx=5)
        self.quantity_entry = ctk.CTkEntry(qty_frame)
        self.quantity_entry.pack(side="left", padx=5, fill="x", expand=True)
        
        # No. of Cans
        cans_frame = ctk.CTkFrame(main_frame)
        cans_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(cans_frame, text="No. of Cans:").pack(side="left", padx=5)
        self.cans_entry = ctk.CTkEntry(cans_frame)
        self.cans_entry.pack(side="left", padx=5, fill="x", expand=True)
        
        # Unit of Measure (Radio Buttons)
        unit_frame = ctk.CTkFrame(main_frame)
        unit_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(unit_frame, text="Unit of Measure:").pack(side="left", padx=5)
        self.unit_var = ctk.StringVar(value="litre")
        unit_container = ctk.CTkFrame(unit_frame, fg_color="transparent")
        unit_container.pack(side="left", padx=5, fill="x", expand=True)
        
        units = [("Litre", "litre"), ("Kilogram", "kilogram"), ("Nos", "nos"), ("Gram", "gram")]
        for i, (label, value) in enumerate(units):
            radio = ctk.CTkRadioButton(unit_container, text=label, variable=self.unit_var, value=value)
            radio.pack(side="left", padx=5)
        
        # Production Line (Scrollable Dropdown)
        line_frame = ctk.CTkFrame(main_frame)
        line_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(line_frame, text="Production Line:").pack(side="left", padx=5)
        self.line_dropdown = ScrollableDropdownMenu(line_frame, max_height=200)
        self.line_dropdown.pack(side="left", padx=5, fill="x", expand=True)
        
        # Load production lines
        self.load_production_lines()
        
        # Token No
        token_frame = ctk.CTkFrame(main_frame)
        token_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(token_frame, text="Token No:").pack(side="left", padx=5)
        self.token_no_entry = ctk.CTkEntry(token_frame)
        self.token_no_entry.pack(side="left", padx=5, fill="x", expand=True)
        
        # Buttons
        button_frame = ctk.CTkFrame(main_frame)
        button_frame.pack(fill="x", pady=20, padx=20)
        
        cancel_button = ctk.CTkButton(button_frame, text="Cancel", command=self.cancel_form)
        cancel_button.pack(side="left", padx=5)
        
        save_button = ctk.CTkButton(button_frame, text="Save", command=self.save_issue)
        save_button.pack(side="left", padx=5)
        
        # Load SKUs
        self.load_skus()
        
        # Set focus to checkout date field
        self.checkout_date_entry.focus_set()
        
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
                    
    def load_skus(self):
        """Load SKUs from database into dropdown"""
        try:
            skus = db_manager.fetch_all("SELECT sku FROM chemicals ORDER BY sku")
            sku_list = [row["sku"] for row in skus]
            # Use set_values method for ScrollableDropdownMenu
            self.sku_dropdown.set_values(sku_list)
        except Exception as e:
            print(f"Error loading SKUs: {e}")
            # Use set_values method for ScrollableDropdownMenu
            self.sku_dropdown.set_values(["Error loading SKUs"])
            
    def on_sku_selected(self, selected_sku):
        """Handle SKU selection"""
        if selected_sku:
            chemical = db_manager.fetch_one("SELECT name FROM chemicals WHERE sku = ?", (selected_sku,))
            if chemical:
                self.chemical_name_entry.configure(state="normal")
                self.chemical_name_entry.delete(0, 'end')
                self.chemical_name_entry.insert(0, chemical["name"])
                self.chemical_name_entry.configure(state="readonly")
                
    def save_issue(self):
        """Save the new issue with stock validation"""
        try:
            # Get values
            checkout_date = self.checkout_date_entry.get().strip()
            issuer_name = self.issuer_name_entry.get().strip()
            batch_no = self.batch_no_entry.get().strip()
            # Get SKU from ScrollableDropdownMenu
            sku = self.sku_dropdown.get().strip()
            name = self.chemical_name_entry.get().strip()
            quantity = self.quantity_entry.get().strip()
            no_of_cans = self.cans_entry.get().strip()
            unit = self.unit_var.get().strip()
            # Get line name from ScrollableDropdownMenu
            line_name = self.line_dropdown.get().strip()
            token_no = self.token_no_entry.get().strip()
            
            # Validate required fields
            if not checkout_date:
                messagebox.showwarning("Warning", "Please enter checkout date")
                return
                
            if not issuer_name:
                messagebox.showwarning("Warning", "Please enter issuer name")
                return
                
            if not sku:
                messagebox.showwarning("Warning", "Please select a SKU")
                return
                
            if not name:
                messagebox.showwarning("Warning", "Please select a chemical")
                return
                
            if not quantity:
                messagebox.showwarning("Warning", "Please enter quantity")
                return
                
            if not no_of_cans:
                messagebox.showwarning("Warning", "Please enter number of cans")
                return
                
            if not line_name:
                messagebox.showwarning("Warning", "Please enter production line")
                return
            
            # Convert to appropriate types
            try:
                quantity_val = float(quantity)
                cans_val = int(no_of_cans)
            except ValueError:
                messagebox.showwarning("Warning", "Quantity must be a number and No. of Cans must be an integer")
                return
            
            # Validate date format
            try:
                datetime.datetime.strptime(checkout_date, "%Y-%m-%d")
            except ValueError:
                messagebox.showwarning("Warning", "Checkout date must be in YYYY-MM-DD format")
                return
            
            # ── Stock Validation ──
            # Calculate total requested quantity
            total_requested = quantity_val * cans_val
            
            # Calculate current stock for this chemical
            current_stock = self._calculate_current_stock(sku)
            
            if current_stock < total_requested:
                messagebox.showerror(
                    "❌ Insufficient Stock",
                    f"Cannot issue this chemical!\n\n"
                    f"📦 Chemical: {name}\n"
                    f"📊 Current Stock: {current_stock} {unit}\n"
                    f"🔢 Requested: {total_requested} {unit}\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"⚠️ Shortage: {total_requested - current_stock} {unit}\n\n"
                    f"Please check-in more stock before issuing."
                )
                return
            
            # Insert new issue
            now = datetime.datetime.utcnow().isoformat()
            issue_number = f"ISSUE-{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}"
            
            db_manager.execute_query("""
                INSERT INTO issue_sheet 
                (issue_number, checkout_date, sku, name, quantity, unit, no_of_cans, line_name, issuer_name, batch_no, token_no, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (issue_number, checkout_date, sku, name, quantity_val, unit, cans_val, line_name, issuer_name, batch_no, token_no, now, now))
            
            # Calculate remaining stock after issue
            remaining_stock = self._calculate_current_stock(sku)
            
            # Show success popup with stock info
            stock_status = ""
            if remaining_stock <= 0:
                stock_status = "\n⚠️ WARNING: Stock is now EMPTY!"
            elif remaining_stock < 50:  # arbitrary low threshold
                stock_status = "\n⚠️ Stock is running LOW!"
            
            old_stock = round(remaining_stock + total_requested, 2)
            LargeInfoDialog(
                self.frame.winfo_toplevel(),
                "Issue Successful",
                f"Issue saved successfully!\n\n"
                f"📦 Chemical Name: {name}\n\n"
                f"📊 Old Stock: {old_stock} {unit}\n"
                f"➖ Quantity Issued: {total_requested} {unit}\n"
                f"📉 Remaining Stock: {remaining_stock} {unit}"
                f"{stock_status}",
                icon="✅"
            )
            
            # Go back to issue sheet
            self.cancel_form()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error saving issue: {str(e)}")
    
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
            
    def cancel_form(self):
        """Cancel form and go back to issue sheet"""
        if hasattr(self.app, 'show_page'):
            self.app.show_page("issue_sheet")
        
    def show(self):
        """Show the add issue page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
            # Load fresh SKUs each time
            self.load_skus()
            # Clear form
            self.clear_form()
            # Set focus
            self.checkout_date_entry.focus_set()
        
    def hide(self):
        """Hide the add issue page"""
        if self.frame:
            self.frame.pack_forget()
            
    def load_production_lines(self):
        """Load production lines from database into dropdown"""
        try:
            lines = db_manager.fetch_all("SELECT name FROM lines ORDER BY name")
            line_list = [row["name"] for row in lines]
            # Use set_values method for ScrollableDropdownMenu
            self.line_dropdown.set_values(line_list)
        except Exception as e:
            print(f"Error loading production lines: {e}")
            # Use set_values method for ScrollableDropdownMenu
            self.line_dropdown.set_values(["Error loading lines"])
            
    def clear_form(self):
        """Clear all form fields"""
        # Clear all entry fields
        self.checkout_date_entry.delete(0, 'end')
        # Set default to today's date
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        self.checkout_date_entry.insert(0, today)
        
        self.issuer_name_entry.delete(0, 'end')
        self.batch_no_entry.delete(0, 'end')
        # Clear ScrollableDropdownMenu
        self.sku_dropdown.set("Select Option")
        self.chemical_name_entry.configure(state="normal")
        self.chemical_name_entry.delete(0, 'end')
        self.chemical_name_entry.configure(state="readonly")
        self.quantity_entry.delete(0, 'end')
        self.cans_entry.delete(0, 'end')
        self.unit_var.set("litre")
        # Clear production line dropdown
        self.line_dropdown.set("Select Option")
        
        # Clear token no
        self.token_no_entry.delete(0, 'end')
        
        # Reload production lines
        self.load_production_lines()