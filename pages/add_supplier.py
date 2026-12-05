#!/usr/bin/env python3
"""
Add Supplier Page
Handles adding new suppliers to the system
"""
import customtkinter as ctk
import tkinter.messagebox as messagebox
from modules.ui_components import StandardLabel, StandardEntry, StandardButton
from modules.db_manager import db_manager


class AddSupplierPage:
    def __init__(self, parent, app, **kwargs):
        self.parent = parent
        self.app = app
        self.frame = None
        self.create_widgets()
        
    def create_widgets(self):
        """Create add supplier widgets"""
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
        title_label = StandardLabel(header_frame, text="Add New Supplier", font_size=22)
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
        
        # Supplier Name
        name_frame = ctk.CTkFrame(form_frame)
        name_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(name_frame, text="Supplier Name:").pack(side="left", padx=5)
        self.name_entry = StandardEntry(name_frame)
        self.name_entry.pack(side="left", padx=5, fill="x", expand=True)
        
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
            width=140,
            height=40
        )
        cancel_btn.pack(side="left", padx=5)
        
        save_btn = StandardButton(
            button_frame, 
            text="Save", 
            command=self.save_supplier,
            width=140,
            height=40,
            fg_color="green"
        )
        save_btn.pack(side="left", padx=5)
        
        # Set focus to supplier name field
        self.name_entry.focus_set()
        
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
        
    def save_supplier(self):
        """Save new supplier"""
        # Get values
        name = self.name_entry.get() if hasattr(self, 'name_entry') else ""
        contact_person = self.contact_entry.get() if hasattr(self, 'contact_entry') else ""
        phone = self.phone_entry.get() if hasattr(self, 'phone_entry') else ""
        address = self.address_entry.get() if hasattr(self, 'address_entry') else ""
        city_state = self.city_state_entry.get() if hasattr(self, 'city_state_entry') else ""
        
        # Simple check for required values
        if not name:
            messagebox.showerror("Error", "Supplier Name is required")
            return
        
        # Split city/state
        city = ""
        state = ""
        if city_state:
            parts = city_state.split("/")
            if len(parts) >= 1:
                city = parts[0].strip()
            if len(parts) >= 2:
                state = parts[1].strip()
        
        # Insert new supplier
        try:
            db_manager.execute_query("""
                INSERT INTO suppliers 
                (name, contact_person, phone, address, city, state)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                name,
                contact_person or None,
                phone or None,
                address or None,
                city or None,
                state or None
            ))
            
            # Show success message and go back
            messagebox.showinfo("Success", "Supplier added successfully!")
            self.go_back()
        except Exception as e:
            messagebox.showerror("Error", f"Error saving supplier: {str(e)}")
            
    def go_back(self):
        """Go back to suppliers page"""
        if self.app and hasattr(self.app, 'show_page'):
            self.app.show_page("suppliers")
        
    def show(self):
        """Show the add supplier page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
            # Clear form fields each time the page is shown
            self.clear_form()
            # Set focus to supplier name field
            if hasattr(self, 'name_entry') and self.name_entry:
                self.name_entry.focus_set()
        
    def hide(self):
        """Hide the add supplier page"""
        if self.frame:
            self.frame.pack_forget()
            
    def clear_form(self):
        """Clear form fields"""
        if hasattr(self, 'name_entry') and self.name_entry:
            self.name_entry.delete(0, "end")
        if hasattr(self, 'contact_entry') and self.contact_entry:
            self.contact_entry.delete(0, "end")
        if hasattr(self, 'phone_entry') and self.phone_entry:
            self.phone_entry.delete(0, "end")
        if hasattr(self, 'address_entry') and self.address_entry:
            self.address_entry.delete(0, "end")
        if hasattr(self, 'city_state_entry') and self.city_state_entry:
            self.city_state_entry.delete(0, "end")