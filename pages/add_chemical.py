#!/usr/bin/env python3
"""
Add Chemical Page
Handles adding new chemicals to the inventory
"""
import customtkinter as ctk
import tkinter.messagebox as messagebox
from modules.ui_components import StandardLabel, StandardEntry, StandardButton
from modules.db_manager import db_manager


class AddChemicalPage:
    def __init__(self, parent, app, **kwargs):
        self.parent = parent
        self.app = app
        self.frame = None
        self.create_widgets()
        
    def create_widgets(self):
        """Create add chemical widgets"""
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
        title_label = StandardLabel(header_frame, text="Add New Chemical", font_size=22)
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
        
        # SKU
        sku_frame = ctk.CTkFrame(form_frame)
        sku_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(sku_frame, text="SKU Code:").pack(side="left", padx=5)
        self.sku_entry = StandardEntry(sku_frame)
        self.sku_entry.pack(side="left", padx=5, fill="x", expand=True)
        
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
            width=140,
            height=40
        )
        cancel_btn.pack(side="left", padx=5)
        
        save_btn = StandardButton(
            button_frame, 
            text="Save", 
            command=self.save_chemical,
            width=140,
            height=40,
            fg_color="green"
        )
        save_btn.pack(side="left", padx=5)
        
        # Set focus to SKU field
        self.sku_entry.focus_set()
        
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
        
    def save_chemical(self):
        """Save new chemical"""
        # Get values
        sku = self.sku_entry.get() if hasattr(self, 'sku_entry') else ""
        name = self.name_entry.get() if hasattr(self, 'name_entry') else ""
        
        # Simple check for required values
        if not sku or not name:
            messagebox.showerror("Error", "SKU Code and Chemical Name are required")
            return
        
        # Insert new chemical
        try:
            db_manager.execute_query("""
                INSERT INTO chemicals 
                (sku, name)
                VALUES (?, ?)
            """, (sku, name))
            
            # Show success message and go back
            messagebox.showinfo("Success", "Chemical added successfully!")
            self.go_back()
        except Exception as e:
            if "UNIQUE constraint failed" in str(e):
                messagebox.showerror("Error", "SKU already exists! Please use a different SKU code.")
            else:
                messagebox.showerror("Error", f"Error saving chemical: {str(e)}")
            
    def go_back(self):
        """Go back to inventory page"""
        if self.app and hasattr(self.app, 'show_page'):
            self.app.show_page("inventory")
        
    def show(self):
        """Show the add chemical page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
            # Clear form fields each time the page is shown
            self.clear_form()
            # Set focus to SKU field
            if hasattr(self, 'sku_entry') and self.sku_entry:
                self.sku_entry.focus_set()
        
    def hide(self):
        """Hide the add chemical page"""
        if self.frame:
            self.frame.pack_forget()
            
    def clear_form(self):
        """Clear form fields"""
        if hasattr(self, 'sku_entry') and self.sku_entry:
            self.sku_entry.delete(0, "end")
        if hasattr(self, 'name_entry') and self.name_entry:
            self.name_entry.delete(0, "end")