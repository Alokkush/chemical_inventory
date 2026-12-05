#!/usr/bin/env python3
"""
Add Line Page
Handles adding new production lines to the system
"""
import customtkinter as ctk
import tkinter.messagebox as messagebox
from modules.ui_components import StandardLabel, StandardEntry, StandardButton
from modules.db_manager import db_manager


class AddLinePage:
    def __init__(self, parent, app, **kwargs):

        self.parent = parent
        self.app = app
        self.frame = None
        self.create_widgets()
        
    def create_widgets(self):
        """Create add line widgets"""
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
        title_label = StandardLabel(header_frame, text="Add New Line", font_size=22)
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
        
        # Line Name
        name_frame = ctk.CTkFrame(form_frame)
        name_frame.pack(fill="x", pady=5, padx=20)
        StandardLabel(name_frame, text="Line Name:").pack(side="left", padx=5)
        self.name_entry = StandardEntry(name_frame)
        self.name_entry.pack(side="left", padx=5, fill="x", expand=True)
        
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
            width=140,
            height=40
        )
        cancel_btn.pack(side="left", padx=5)
        
        save_btn = StandardButton(
            button_frame, 
            text="Save", 
            command=self.save_line,
            width=140,
            height=40,
            fg_color="green"
        )
        save_btn.pack(side="left", padx=5)
        
        # Set focus to line name field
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
        
    def save_line(self):
        """Save new line"""
        # Get values (only name)
        name = self.name_entry.get() if hasattr(self, 'name_entry') else ""
        
        # Simple check for required values
        if not name:
            messagebox.showerror("Error", "Line Name is required")
            return
        
        # Insert new line (only name)
        try:
            db_manager.execute_query("""
                INSERT INTO lines 
                (name)
                VALUES (?)
            """, (name,))
            
            # Show success message and go back
            messagebox.showinfo("Success", "Production line added successfully!")
            self.go_back()
        except Exception as e:
            messagebox.showerror("Error", f"Error saving line: {str(e)}")
            
    def go_back(self):
        """Go back to line management page"""
        if self.app and hasattr(self.app, 'show_page'):
            self.app.show_page("lines")
        
    def show(self):
        """Show the add line page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
            # Clear form fields each time the page is shown
            self.clear_form()
            # Set focus to line name field
            if hasattr(self, 'name_entry') and self.name_entry:
                self.name_entry.focus_set()
        
    def hide(self):
        """Hide the add line page"""
        if self.frame:
            self.frame.pack_forget()
            
    def clear_form(self):
        """Clear form fields"""
        if hasattr(self, 'name_entry') and self.name_entry:
            self.name_entry.delete(0, "end")