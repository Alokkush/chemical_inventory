"""
Edit Issue Page for Chemical Inventory
"""

import customtkinter as ctk
import datetime
import tkinter.messagebox as messagebox
from modules.db_manager import db_manager
from modules.ui_components import StandardLabel, StandardEntry, StandardButton, LargeInfoDialog


class EditIssuePage:
    def __init__(self, parent, app, data=None, **kwargs):
        self.parent = parent
        self.app = app
        self.data = data
        self.frame = None
        self.create_widgets()
        if self.data:
            self.populate_form()
        
    def create_widgets(self):
        """Setup the edit issue form"""
        self.frame = ctk.CTkFrame(self.parent)
        
        # Form title
        title = StandardLabel(self.frame, text="Edit Issue", font_size=16)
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
        
        # SKU Code (Dropdown)
        sku_frame = ctk.CTkFrame(main_frame)
        sku_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(sku_frame, text="SKU Code:").pack(side="left", padx=5)
        self.sku_var = ctk.StringVar()
        self.sku_dropdown = ctk.CTkComboBox(sku_frame, variable=self.sku_var, command=self.on_sku_selected)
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
        
        # Production Line (Dropdown)
        line_frame = ctk.CTkFrame(main_frame)
        line_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(line_frame, text="Production Line:").pack(side="left", padx=5)
        self.line_var = ctk.StringVar()
        self.line_dropdown = ctk.CTkComboBox(line_frame, variable=self.line_var)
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
        
        delete_button = ctk.CTkButton(button_frame, text="Delete", command=self.delete_issue, fg_color="red")
        delete_button.pack(side="left", padx=5)
        
        update_button = ctk.CTkButton(button_frame, text="Update", command=self.update_issue)
        update_button.pack(side="left", padx=5)
        
        # Load SKUs
        self.load_skus()
        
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
            self.sku_dropdown.configure(values=sku_list)
        except Exception as e:
            print(f"Error loading SKUs: {e}")
            self.sku_dropdown.configure(values=["Error loading SKUs"])
            
    def on_sku_selected(self, event):
        """Handle SKU selection"""
        sku = self.sku_var.get()
        if sku:
            chemical = db_manager.fetch_one("SELECT name FROM chemicals WHERE sku = ?", (sku,))
            if chemical:
                self.chemical_name_entry.configure(state="normal")
                self.chemical_name_entry.delete(0, 'end')
                self.chemical_name_entry.insert(0, chemical["name"])
                self.chemical_name_entry.configure(state="readonly")
                
    def populate_form(self):
        """Populate form with issue data"""
        if not self.data:
            return
            
        # Populate fields with proper null checks and string conversion
        self.checkout_date_entry.delete(0, 'end')
        checkout_date = self.data.get("checkout_date", "") if self.data.get("checkout_date") is not None else ""
        self.checkout_date_entry.insert(0, str(checkout_date))
        
        self.issuer_name_entry.delete(0, 'end')
        issuer_name = self.data.get("issuer_name", "") if self.data.get("issuer_name") is not None else ""
        self.issuer_name_entry.insert(0, str(issuer_name))
        
        self.batch_no_entry.delete(0, 'end')
        batch_no = self.data.get("batch_no", "") if self.data.get("batch_no") is not None else ""
        self.batch_no_entry.insert(0, str(batch_no))
        
        # SKU and chemical name
        sku = self.data.get("sku", "") if self.data.get("sku") is not None else ""
        self.sku_var.set(str(sku))
        if sku:
            chemical = db_manager.fetch_one("SELECT name FROM chemicals WHERE sku = ?", (str(sku),))
            if chemical:
                self.chemical_name_entry.configure(state="normal")
                self.chemical_name_entry.delete(0, 'end')
                self.chemical_name_entry.insert(0, str(chemical["name"]) if chemical["name"] is not None else "")
                self.chemical_name_entry.configure(state="readonly")
        
        self.quantity_entry.delete(0, 'end')
        quantity = self.data.get("quantity", "") if self.data.get("quantity") is not None else ""
        self.quantity_entry.insert(0, str(quantity))
        
        self.cans_entry.delete(0, 'end')
        no_of_cans = self.data.get("no_of_cans", "") if self.data.get("no_of_cans") is not None else ""
        self.cans_entry.insert(0, str(no_of_cans))
        
        unit = self.data.get("unit", "litre") if self.data.get("unit") is not None else "litre"
        self.unit_var.set(str(unit))
        
        line_name = self.data.get("line_name", "") if self.data.get("line_name") is not None else ""
        self.line_var.set(str(line_name))
        
        # Token No
        self.token_no_entry.delete(0, 'end')
        token_no = self.data.get("token_no", "") if self.data.get("token_no") is not None else ""
        self.token_no_entry.insert(0, str(token_no))
        
        # Load production lines
        self.load_production_lines()
        
    def load_production_lines(self):
        """Load production lines from database into dropdown"""
        try:
            lines = db_manager.fetch_all("SELECT name FROM lines ORDER BY name")
            line_list = [row["name"] for row in lines]
            self.line_dropdown.configure(values=line_list)
        except Exception as e:
            print(f"Error loading production lines: {e}")
            self.line_dropdown.configure(values=["Error loading lines"])
            
    def update_issue(self):
        """Update the issue"""
        try:
            # Get values
            checkout_date = self.checkout_date_entry.get().strip()
            issuer_name = self.issuer_name_entry.get().strip()
            batch_no = self.batch_no_entry.get().strip()
            sku = self.sku_var.get().strip()
            name = self.chemical_name_entry.get().strip()
            quantity = self.quantity_entry.get().strip()
            no_of_cans = self.cans_entry.get().strip()
            unit = self.unit_var.get().strip()
            line_name = self.line_var.get().strip()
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
            
            # Update issue
            if not self.data or "id" not in self.data:
                messagebox.showerror("Error", "No issue data found")
                return
                
            # Calculate the difference in quantity to update chemical stock
            old_quantity = self.data.get("quantity", 0) or 0
            old_cans = self.data.get("no_of_cans", 0) or 0
            old_total = old_quantity * old_cans
            
            new_total = quantity_val * cans_val
            quantity_difference = new_total - old_total  # Positive if new is larger, negative if smaller
            
            # ── Stock Validation (only if quantity increased) ──
            if quantity_difference > 0:
                current_stock = self._calculate_current_stock(sku)
                if current_stock < quantity_difference:
                    messagebox.showerror(
                        "❌ Insufficient Stock",
                        f"Cannot increase issue quantity!\n\n"
                        f"📦 Chemical: {name}\n"
                        f"📊 Current Stock: {current_stock} {unit}\n"
                        f"🔢 Additional Qty Needed: {quantity_difference} {unit}\n"
                        f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                        f"⚠️ Shortage: {quantity_difference - current_stock} {unit}\n\n"
                        f"Please check-in more stock before increasing issue."
                    )
                    return
            
            now = datetime.datetime.utcnow().isoformat()
            db_manager.execute_query("""
                UPDATE issue_sheet SET
                checkout_date = ?, sku = ?, name = ?, quantity = ?, unit = ?, 
                no_of_cans = ?, line_name = ?, issuer_name = ?, batch_no = ?, token_no = ?, updated_at = ?
                WHERE id = ?
            """, (checkout_date, sku, name, quantity_val, unit, cans_val, line_name, issuer_name, batch_no, token_no, now, self.data["id"]))
            
            # Log the update activity
            changes = []
            fields = {
                'checkout_date': 'Date', 'sku': 'SKU', 'name': 'Name',
                'quantity': 'Qty', 'unit': 'Unit', 'no_of_cans': 'Cans',
                'line_name': 'Production Line', 'issuer_name': 'Issuer',
                'batch_no': 'Batch No', 'token_no': 'Token No'
            }
            for key, label in fields.items():
                old_val = self.data.get(key)
                new_val = None
                if key == 'checkout_date': new_val = checkout_date
                elif key == 'sku': new_val = sku
                elif key == 'name': new_val = name
                elif key == 'quantity': new_val = quantity_val
                elif key == 'unit': new_val = unit
                elif key == 'no_of_cans': new_val = cans_val
                elif key == 'line_name': new_val = line_name
                elif key == 'issuer_name': new_val = issuer_name
                elif key == 'batch_no': new_val = batch_no
                elif key == 'token_no': new_val = token_no
                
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
            
            details = f"Updated Issue - Chemical: {name} (SKU: {sku}). Changes: " + (", ".join(changes) if changes else "None")
            db_manager.log_activity("UPDATE", "issue_sheet", self.data["id"], details)
            
            # Calculate remaining stock and show popup
            remaining_stock = self._calculate_current_stock(sku)
            
            stock_status = ""
            if remaining_stock <= 0:
                stock_status = "\n⚠️ WARNING: Stock is now EMPTY!"
            elif remaining_stock < 50:
                stock_status = "\n⚠️ Stock is running LOW!"
            
            old_stock = round(remaining_stock + new_total, 2)
            LargeInfoDialog(
                self.frame.winfo_toplevel(),
                "Issue Updated",
                f"Issue updated successfully!\n\n"
                f"📦 Chemical Name: {name}\n\n"
                f"📊 Old Stock: {old_stock} {unit}\n"
                f"🔄 Updated Qty Issued: {new_total} {unit}\n"
                f"📉 Remaining Stock: {remaining_stock} {unit}"
                f"{stock_status}",
                icon="✅"
            )
            
            # Go back to issue sheet
            self.cancel_form()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error updating issue: {str(e)}")
    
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
            
    def delete_issue(self):
        """Delete the issue"""
        if not self.data:
            return
            
        # Confirm deletion
        result = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this issue?")
        if result:
            try:
                # Get the current chemical quantity before deleting
                issue_record = db_manager.fetch_one("SELECT sku, name, quantity, unit, no_of_cans, line_name, issuer_name, batch_no, token_no FROM issue_sheet WHERE id = ?", (self.data["id"],))
                if issue_record:
                    sku = issue_record["sku"]
                    quantity_to_add_back = (issue_record["quantity"] or 0) * (issue_record["no_of_cans"] or 0)
                    
                    # Delete the issue record
                    # Stock is automatically corrected because _calculate_current_stock
                    # uses: opening_stock + total_inward - total_issue
                    # Removing the issue record reduces total_issue, restoring the stock.
                    db_manager.execute_query("DELETE FROM issue_sheet WHERE id = ?", (self.data["id"],))
                    
                    # Log the delete activity
                    chemical_name = issue_record["name"] or ""
                    qty = issue_record["quantity"] or 0
                    unit = issue_record["unit"] or ""
                    cans = issue_record["no_of_cans"] or 0
                    line = issue_record["line_name"] or ""
                    issuer = issue_record["issuer_name"] or ""
                    batch = issue_record["batch_no"] or ""
                    token = issue_record["token_no"] or ""
                    details = f"Deleted Issue - Chemical: {chemical_name} (SKU: {sku}), Qty: {qty} {unit}, Cans: {cans}, Line: {line}, Issuer: {issuer}, Batch: {batch}, Token: {token}"
                    db_manager.log_activity("DELETE", "issue_sheet", self.data["id"], details)
                
                    # Calculate updated stock and show popup
                    updated_stock = self._calculate_current_stock(sku)
                    if not chemical_name:
                        chem = db_manager.fetch_one("SELECT name FROM chemicals WHERE sku = ?", (sku,))
                        if chem:
                            chemical_name = chem["name"]
                    
                    LargeInfoDialog(
                        self.frame.winfo_toplevel(),
                        "Issue Deleted",
                        f"Issue record deleted successfully!\n\n"
                        f"📦 Chemical Name: {chemical_name}\n"
                        f"➕ Stock Returned: {quantity_to_add_back}\n"
                        f"📈 Updated Stock: {updated_stock}",
                        icon="🗑️"
                    )
                
                # Go back to issue sheet
                self.cancel_form()
                
            except Exception as e:
                messagebox.showerror("Error", f"Error deleting issue: {str(e)}")
            
    def cancel_form(self):
        """Cancel form and go back to issue sheet"""
        if hasattr(self.app, 'show_page'):
            # Clear the data to ensure a fresh instance is created next time
            if hasattr(self, 'data'):
                self.data = None
            self.app.show_page("issue_sheet")
        
    def show(self):
        """Show the edit issue page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
            # Load fresh SKUs each time
            self.load_skus()
        
    def hide(self):
        """Hide the edit issue page"""
        if self.frame:
            self.frame.pack_forget()