#!/usr/bin/env python3
"""
Edit Line Page
Handles editing existing production lines in the system
"""
import customtkinter as ctk
import tkinter.messagebox as messagebox
from modules.ui_components import StandardLabel, StandardEntry, StandardButton
from modules.db_manager import db_manager


class EditLinePage:
    def __init__(self, parent, app, data=None, **kwargs):
        self.parent = parent
        self.app = app
        self.data = data
        self.frame = None
        self.create_widgets()
        if self.data:
            self.populate_form()
        
    def create_widgets(self):
        """Create edit line widgets"""
        self.frame = ctk.CTkFrame(self.parent)
        
        # Header with back button
        header_frame = ctk.CTkFrame(self.frame)
        header_frame.pack(fill="x", padx=15, pady=(10, 5))
        
        back_btn = StandardButton(
            header_frame, 
            text="← Back to Lines", 
            command=self.go_back,
            width=160
        )
        back_btn.pack(side="left", padx=5)
        
        # Title
        title_label = StandardLabel(header_frame, text="Edit Line", font_size=22)
        title_label.pack(side="left", padx=30)
        
        # Main form area with scrolling capability
        main_frame = ctk.CTkScrollableFrame(self.frame, width=600, height=400)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Form title
        form_title = StandardLabel(main_frame, text="Line Details", font_size=18)
        form_title.pack(pady=(0, 20))
        
        # Form frame
        form_frame = ctk.CTkFrame(main_frame)
        form_frame.pack(fill="both", expand=True)
        
        # Line Name (disabled for editing)
        name_frame = ctk.CTkFrame(form_frame)
        name_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(name_frame, text="Line Name:").pack(side="left", padx=5)
        self.name_entry = StandardEntry(name_frame)
        self.name_entry.pack(side="left", padx=5, fill="x", expand=True)
        self.name_entry.configure(state="disabled")
        
        # Description
        desc_frame = ctk.CTkFrame(form_frame)
        desc_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(desc_frame, text="Description:").pack(side="left", padx=5)
        self.desc_entry = StandardEntry(desc_frame)
        self.desc_entry.pack(side="left", padx=5, fill="x", expand=True)
        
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
            command=self.update_line,
            width=120,
            height=40,
            fg_color="green"
        )
        update_btn.pack(side="left", padx=5)
        
        delete_btn = StandardButton(
            button_frame, 
            text="Delete", 
            command=self.delete_line,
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
        
        # Only populate description if it exists in the data
        if hasattr(self, 'desc_entry') and self.desc_entry:
            desc_value = self.data.get("description", "")
            self.desc_entry.delete(0, "end")
            self.desc_entry.insert(0, desc_value)
        
    def update_line(self):
        """Update line"""
        # For a line with only a name, there's nothing to update except the name itself,
        # which is not editable. So we just show a message and go back.
        messagebox.showinfo("Information", "Line name cannot be modified for data consistency. No changes were made.")
        self.go_back()
            
    def delete_line(self):
        """Delete line"""
        # Simple confirmation
        result = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this production line?")
        if result:
            try:
                # Log delete activity before database delete
                details = f"Deleted Production Line - Name: {self.data.get('name') if self.data else ''}"
                db_manager.log_activity("DELETE", "lines", self.data["id"] if self.data else None, details)
                
                # Delete line
                db_manager.execute_query("DELETE FROM lines WHERE id = ?", (self.data["id"] if self.data else None,))
                
                # Show success message and go back
                messagebox.showinfo("Success", "Production line deleted successfully!")
                self.go_back()
            except Exception as e:
                messagebox.showerror("Error", f"Error deleting line: {str(e)}")
            
    def go_back(self):
        """Go back to line management page"""
        if self.app and hasattr(self.app, 'show_page'):
            self.app.show_page("lines")
        
    def show(self):
        """Show the edit line page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
        
    def hide(self):
        """Hide the edit line page"""
        if self.frame:
            self.frame.pack_forget()