#!/usr/bin/env python3
"""
Edit Supplier Page
Handles editing existing suppliers in the system
"""
import customtkinter as ctk
import tkinter.messagebox as messagebox
from modules.ui_components import StandardLabel, StandardEntry, StandardButton
from modules.db_manager import db_manager


class EditSupplierPage:
    def __init__(self, parent, app, data=None, **kwargs):
        self.parent = parent
        self.app = app
        self.data = data
        self.frame = None
        self.create_widgets()
        if self.data:
            self.populate_form()
        
    def create_widgets(self):
        """Create edit supplier widgets"""
        self.frame = ctk.CTkFrame(self.parent)
        
        # Header with back button
        header_frame = ctk.CTkFrame(self.frame)
        header_frame.pack(fill="x", padx=15, pady=(10, 5))
        
        back_btn = StandardButton(
            header_frame, 
            text="← Back to Suppliers", 
            command=self.go_back,
            width=160
        )
        back_btn.pack(side="left", padx=5)
        
        # Title
        title_label = StandardLabel(header_frame, text="Edit Supplier", font_size=22)
        title_label.pack(side="left", padx=30)
        
        # Main form area with scrolling capability
        main_frame = ctk.CTkScrollableFrame(self.frame, width=600, height=400)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Form title
        form_title = StandardLabel(main_frame, text="Supplier Details", font_size=18)
        form_title.pack(pady=(0, 20))
        
        # Form frame
        form_frame = ctk.CTkFrame(main_frame)
        form_frame.pack(fill="both", expand=True)
        
        # Supplier Name (disabled for editing)
        name_frame = ctk.CTkFrame(form_frame)
        name_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(name_frame, text="Supplier Name:").pack(side="left", padx=5)
        self.name_entry = StandardEntry(name_frame)
        self.name_entry.pack(side="left", padx=5, fill="x", expand=True)
        self.name_entry.configure(state="disabled")
        
        # Contact Person
        contact_frame = ctk.CTkFrame(form_frame)
        contact_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(contact_frame, text="Contact Person:").pack(side="left", padx=5)
        self.contact_entry = StandardEntry(contact_frame)
        self.contact_entry.pack(side="left", padx=5, fill="x", expand=True)
        
        # Phone
        phone_frame = ctk.CTkFrame(form_frame)
        phone_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(phone_frame, text="Phone:").pack(side="left", padx=5)
        self.phone_entry = StandardEntry(phone_frame)
        self.phone_entry.pack(side="left", padx=5, fill="x", expand=True)
        
        # Address
        address_frame = ctk.CTkFrame(form_frame)
        address_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(address_frame, text="Address:").pack(side="left", padx=5)
        self.address_entry = StandardEntry(address_frame)
        self.address_entry.pack(side="left", padx=5, fill="x", expand=True)
        
        # City/State
        city_state_frame = ctk.CTkFrame(form_frame)
        city_state_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(city_state_frame, text="City/State:").pack(side="left", padx=5)
        self.city_state_entry = StandardEntry(city_state_frame)
        self.city_state_entry.pack(side="left", padx=5, fill="x", expand=True)
        
        # Buttons
        button_frame = ctk.CTkFrame(main_frame)
        button_frame.pack(fill="x", pady=20, padx=20)
        
        cancel_btn = StandardButton(
            button_frame, 
            text="Cancel", 
            command=self.go_back,
            width=120,
            height=40
        )
        cancel_btn.pack(side="left", padx=5)
        
        update_btn = StandardButton(
            button_frame, 
            text="Update", 
            command=self.update_supplier,
            width=120,
            height=40,
            fg_color="green"
        )
        update_btn.pack(side="left", padx=5)
        
        delete_btn = StandardButton(
            button_frame, 
            text="Delete", 
            command=self.delete_supplier,
            width=120,
            height=40,
            fg_color="red"
        )
        delete_btn.pack(side="left", padx=5)
        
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
        
    def populate_form(self):
        """Populate form with existing data"""
        if not self.data:
            return
            
        # Fill fields with existing data
        if hasattr(self, 'name_entry') and self.name_entry:
            self.name_entry.configure(state="normal")
            self.name_entry.delete(0, "end")
            self.name_entry.insert(0, self.data["name"])
            self.name_entry.configure(state="disabled")
            
        if hasattr(self, 'contact_entry') and self.contact_entry:
            self.contact_entry.delete(0, "end")
            self.contact_entry.insert(0, self.data["contact_person"] or "")
            
        if hasattr(self, 'phone_entry') and self.phone_entry:
            self.phone_entry.delete(0, "end")
            self.phone_entry.insert(0, self.data["phone"] or "")
            
        if hasattr(self, 'address_entry') and self.address_entry:
            self.address_entry.delete(0, "end")
            self.address_entry.insert(0, self.data["address"] or "")
            
        # Combine city and state for the city/state field
        if hasattr(self, 'city_state_entry') and self.city_state_entry:
            city_state = ""
            if self.data["city"] and self.data["state"]:
                city_state = f"{self.data['city']}/{self.data['state']}"
            elif self.data["city"]:
                city_state = self.data["city"]
            elif self.data["state"]:
                city_state = self.data["state"]
            self.city_state_entry.delete(0, "end")
            self.city_state_entry.insert(0, city_state)
        
    def update_supplier(self):
        """Update supplier"""
        try:
            # Get values
            contact_person = self.contact_entry.get() if hasattr(self, 'contact_entry') else ""
            phone = self.phone_entry.get() if hasattr(self, 'phone_entry') else ""
            address = self.address_entry.get() if hasattr(self, 'address_entry') else ""
            
            # Split city/state
            city = ""
            state = ""
            city_state = self.city_state_entry.get() if hasattr(self, 'city_state_entry') else ""
            if city_state:
                parts = city_state.split("/")
                if len(parts) >= 1:
                    city = parts[0].strip()
                if len(parts) >= 2:
                    state = parts[1].strip()
            
            # Update supplier
            db_manager.execute_query("""
                UPDATE suppliers SET 
                    contact_person = ?,
                    phone = ?,
                    address = ?,
                    city = ?,
                    state = ?
                WHERE id = ?
            """, (
                contact_person or None,
                phone or None,
                address or None,
                city or None,
                state or None,
                self.data["id"] if self.data else None
            ))
            
            # Log update activity
            changes = []
            fields = {
                'contact_person': 'Contact Person',
                'phone': 'Phone',
                'address': 'Address',
                'city': 'City',
                'state': 'State'
            }
            new_vals = {
                'contact_person': contact_person or None,
                'phone': phone or None,
                'address': address or None,
                'city': city or None,
                'state': state or None
            }
            for key, label in fields.items():
                old_val = self.data.get(key)
                new_val = new_vals.get(key)
                if str(old_val or '') != str(new_val or ''):
                    changes.append(f"{label}: '{old_val or ''}' -> '{new_val or ''}'")
            
            details = f"Updated Supplier - Name: {self.data.get('name')}. Changes: " + (", ".join(changes) if changes else "None")
            db_manager.log_activity("UPDATE", "suppliers", self.data["id"], details)
            
            # Show success message and go back
            messagebox.showinfo("Success", "Supplier updated successfully!")
            self.go_back()
        except Exception as e:
            messagebox.showerror("Error", f"Error updating supplier: {str(e)}")
            
    def delete_supplier(self):
        """Delete supplier"""
        # Simple confirmation
        result = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this supplier?")
        if result:
            try:
                # Log delete activity before actual database deletion
                details = f"Deleted Supplier - Name: {self.data.get('name')}, Contact Person: {self.data.get('contact_person')}"
                db_manager.log_activity("DELETE", "suppliers", self.data["id"], details)
                
                # Delete supplier
                db_manager.execute_query("DELETE FROM suppliers WHERE id = ?", (self.data["id"] if self.data else None,))
                
                # Show success message and go back
                messagebox.showinfo("Success", "Supplier deleted successfully!")
                self.go_back()
            except Exception as e:
                messagebox.showerror("Error", f"Error deleting supplier: {str(e)}")
            
    def go_back(self):
        """Go back to suppliers page"""
        if self.app and hasattr(self.app, 'show_page'):
            self.app.show_page("suppliers")
        
    def show(self):
        """Show the edit supplier page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
        
    def hide(self):
        """Hide the edit supplier page"""
        if self.frame:
            self.frame.pack_forget()