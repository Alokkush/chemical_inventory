#!/usr/bin/env python3
"""
Edit Chemical Page
Handles editing existing chemicals in the inventory
"""
import customtkinter as ctk
import tkinter.messagebox as messagebox
from modules.ui_components import StandardLabel, StandardEntry, StandardButton
from modules.db_manager import db_manager


class EditChemicalPage:
    def __init__(self, parent, app, data=None, **kwargs):
        self.parent = parent
        self.app = app
        self.data = data
        self.frame = None
        self.create_widgets()
        if self.data:
            self.populate_form()
        
    def create_widgets(self):
        """Create edit chemical widgets"""
        self.frame = ctk.CTkFrame(self.parent)
        
        # Header with back button
        header_frame = ctk.CTkFrame(self.frame)
        header_frame.pack(fill="x", padx=15, pady=(10, 5))
        
        back_btn = StandardButton(
            header_frame, 
            text="← Back to Inventory", 
            command=self.go_back,
            width=160
        )
        back_btn.pack(side="left", padx=5)
        
        # Title
        title_label = StandardLabel(header_frame, text="Edit Chemical", font_size=22)
        title_label.pack(side="left", padx=30)
        
        # Main form area with scrolling capability
        main_frame = ctk.CTkScrollableFrame(self.frame, width=600, height=400)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Form title
        form_title = StandardLabel(main_frame, text="Chemical Details", font_size=18)
        form_title.pack(pady=(0, 20))
        
        # Form frame
        form_frame = ctk.CTkFrame(main_frame)
        form_frame.pack(fill="both", expand=True)
        
        # SKU (disabled for editing)
        sku_frame = ctk.CTkFrame(form_frame)
        sku_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(sku_frame, text="SKU Code:").pack(side="left", padx=5)
        self.sku_entry = StandardEntry(sku_frame)
        self.sku_entry.pack(side="left", padx=5, fill="x", expand=True)
        self.sku_entry.configure(state="disabled")
        
        # Chemical Name
        name_frame = ctk.CTkFrame(form_frame)
        name_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(name_frame, text="Chemical Name:").pack(side="left", padx=5)
        self.name_entry = StandardEntry(name_frame)
        self.name_entry.pack(side="left", padx=5, fill="x", expand=True)
        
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
            command=self.update_chemical,
            width=120,
            height=40,
            fg_color="green"
        )
        update_btn.pack(side="left", padx=5)
        
        delete_btn = StandardButton(
            button_frame, 
            text="Delete", 
            command=self.delete_chemical,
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
        if hasattr(self, 'sku_entry') and self.sku_entry:
            self.sku_entry.configure(state="normal")
            self.sku_entry.delete(0, "end")
            self.sku_entry.insert(0, self.data["sku"])
            self.sku_entry.configure(state="disabled")
            
        if hasattr(self, 'name_entry') and self.name_entry:
            self.name_entry.delete(0, "end")
            self.name_entry.insert(0, self.data["name"])
            
        # Set focus to name field
        if hasattr(self, 'name_entry') and self.name_entry:
            self.name_entry.focus_set()
        
    def update_chemical(self):
        """Update chemical - simplified implementation"""
        # Update chemical
        try:
            name_val = self.name_entry.get().strip() if hasattr(self, 'name_entry') else ""
            old_name = self.data.get("name", "")
            
            db_manager.execute_query("""
                UPDATE chemicals SET 
                    name = ?
                WHERE id = ?
            """, (name_val, self.data["id"] if self.data else None))
            
            # Log update activity
            changes = []
            if old_name != name_val:
                changes.append(f"Name: '{old_name}' -> '{name_val}'")
            
            details = f"Updated Chemical - SKU: {self.data.get('sku')}. Changes: " + (", ".join(changes) if changes else "None")
            db_manager.log_activity("UPDATE", "chemicals", self.data["id"], details)
            
            # Show success message and go back
            messagebox.showinfo("Success", "Chemical updated successfully!")
            self.go_back()
        except Exception as e:
            messagebox.showerror("Error", f"Error updating chemical: {str(e)}")
            
    def delete_chemical(self):
        """Delete chemical - simplified implementation"""
        # Simple confirmation
        result = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this chemical?")
        if result:
            try:
                # Log delete activity before actual database deletion
                details = f"Deleted Chemical - Name: {self.data.get('name')}, SKU: {self.data.get('sku')}"
                db_manager.log_activity("DELETE", "chemicals", self.data["id"], details)
                
                # Delete chemical
                db_manager.execute_query("DELETE FROM chemicals WHERE id = ?", (self.data["id"] if self.data else None,))
                
                # Show success message and go back
                messagebox.showinfo("Success", "Chemical deleted successfully!")
                self.go_back()
            except Exception as e:
                messagebox.showerror("Error", f"Error deleting chemical: {str(e)}")
            
    def go_back(self):
        """Go back to inventory page"""
        if self.app and hasattr(self.app, 'show_page'):
            self.app.show_page("inventory")
        
    def show(self):
        """Show the edit chemical page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
        
    def hide(self):
        """Hide the edit chemical page"""
        if self.frame:
            self.frame.pack_forget()
            
    def clear_form(self):
        """Clear form fields"""
        if hasattr(self, 'name_entry') and self.name_entry:
            self.name_entry.delete(0, "end")