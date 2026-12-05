#!/usr/bin/env python3
"""
Inventory Page
Master data management for chemicals – enhanced UI
"""
import customtkinter as ctk
import tkinter.messagebox as messagebox
from modules.ui_components import StandardLabel, StandardEntry, StandardButton, DataTable
from modules.db_manager import db_manager
from typing import List, Any


class InventoryPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = None
        self.table_frame = None
        self.chemicals_table = None
        self.search_entry = None
        self.record_count_label = None

        # Color scheme
        self.colors = {
            'primary': '#2563eb',
            'primary_hover': '#1d4ed8',
            'success': '#16a34a',
            'success_hover': '#15803d',
            'danger': '#dc2626',
            'danger_hover': '#b91c1c',
            'warning': '#f59e0b',
            'text_secondary': '#64748b',
            'border': '#e2e8f0',
            'accent': '#7c3aed',
        }

        self.create_widgets()
        self.load_chemicals()

    def create_widgets(self):
        """Create inventory widgets with enhanced styling"""
        self.frame = ctk.CTkFrame(self.parent)

        # ━━━ Header ━━━
        header_frame = ctk.CTkFrame(self.frame, corner_radius=14,
                                     border_width=2, border_color=self.colors['primary'])
        header_frame.pack(fill="x", padx=15, pady=(15, 10))

        header_inner = ctk.CTkFrame(header_frame, fg_color="transparent")
        header_inner.pack(fill="x", padx=20, pady=15)

        title_label = ctk.CTkLabel(
            header_inner,
            text="🧪 Chemical Inventory",
            font=("Segoe UI", 22, "bold"),
            anchor="w"
        )
        title_label.pack(side="left")

        self.record_count_label = ctk.CTkLabel(
            header_inner,
            text="0 chemicals registered",
            font=("Segoe UI", 13),
            text_color=self.colors['text_secondary'],
            anchor="e"
        )
        self.record_count_label.pack(side="right")

        # ━━━ Search & Action Bar ━━━
        toolbar_frame = ctk.CTkFrame(self.frame, corner_radius=12,
                                      border_width=1, border_color=self.colors['border'])
        toolbar_frame.pack(fill="x", padx=15, pady=(0, 8))

        toolbar_inner = ctk.CTkFrame(toolbar_frame, fg_color="transparent")
        toolbar_inner.pack(fill="x", padx=15, pady=12)

        # Search section (left side)
        search_container = ctk.CTkFrame(toolbar_inner, fg_color="transparent")
        search_container.pack(side="left", fill="x", expand=True)

        search_icon = ctk.CTkLabel(search_container, text="🔍",
                                    font=("Segoe UI", 16))
        search_icon.pack(side="left", padx=(0, 5))

        self.search_entry = ctk.CTkEntry(
            search_container,
            placeholder_text="Search by SKU or chemical name…",
            font=("Segoe UI", 13),
            height=38,
            corner_radius=10,
            border_width=2,
            border_color=self.colors['border']
        )
        self.search_entry.pack(side="left", padx=(0, 8), fill="x", expand=True)
        self.search_entry.bind("<KeyRelease>", self.on_search_change)
        self.search_entry.bind("<Return>", lambda e: self.search_chemicals())

        search_btn = ctk.CTkButton(
            search_container, text="Search", command=self.search_chemicals,
            width=90, height=38, corner_radius=10,
            font=("Segoe UI", 12, "bold"),
            fg_color=self.colors['primary'],
            hover_color=self.colors['primary_hover']
        )
        search_btn.pack(side="left", padx=2)

        clear_btn = ctk.CTkButton(
            search_container, text="Clear", command=self.clear_search,
            width=80, height=38, corner_radius=10,
            font=("Segoe UI", 12),
            fg_color="gray", hover_color="#555555"
        )
        clear_btn.pack(side="left", padx=2)

        # Action buttons (right side)
        action_container = ctk.CTkFrame(toolbar_inner, fg_color="transparent")
        action_container.pack(side="right")

        refresh_btn = ctk.CTkButton(
            action_container, text="🔄 Refresh", command=self.load_chemicals,
            width=100, height=38, corner_radius=10,
            font=("Segoe UI", 12),
            fg_color=self.colors['accent'],
            hover_color="#6d28d9"
        )
        refresh_btn.pack(side="left", padx=2)

        add_btn = ctk.CTkButton(
            action_container, text="➕ Add Chemical", command=self.show_add_form,
            width=140, height=38, corner_radius=10,
            font=("Segoe UI", 12, "bold"),
            fg_color=self.colors['success'],
            hover_color=self.colors['success_hover']
        )
        add_btn.pack(side="left", padx=(2, 0))

        # ━━━ Table ━━━
        table_container = ctk.CTkFrame(self.frame, corner_radius=12,
                                        border_width=1, border_color=self.colors['border'])
        table_container.pack(fill="both", expand=True, padx=15, pady=(0, 10))

        # Hint label
        hint_frame = ctk.CTkFrame(table_container, fg_color="transparent")
        hint_frame.pack(fill="x", padx=15, pady=(10, 0))

        hint_label = ctk.CTkLabel(
            hint_frame,
            text="💡 Double-click a row to edit a chemical",
            font=("Segoe UI", 11, "italic"),
            text_color=self.colors['text_secondary'],
            anchor="w"
        )
        hint_label.pack(side="left")

        # Create chemicals table
        columns: List[str] = ["SKU", "Name"]
        self.chemicals_table = DataTable(table_container, columns, rows_per_page=1000)
        self.chemicals_table.pack(fill="both", expand=True, padx=10, pady=(5, 10))

        # Bind double-click event
        self.chemicals_table.bind("<Double-1>", self.on_double_click)

    def load_chemicals(self):
        """Load chemicals from database"""
        try:
            chemicals = db_manager.fetch_all("SELECT id, sku, name FROM chemicals ORDER BY sku")
            # Convert tuples to lists to match expected data type
            data = [[c["sku"], c["name"]] for c in chemicals]
            if self.chemicals_table:
                self.chemicals_table.set_data(data)

            # Update record count
            if self.record_count_label:
                count = len(data)
                self.record_count_label.configure(
                    text=f"{count} chemical{'s' if count != 1 else ''} registered"
                )
        except Exception as e:
            print(f"Error loading chemicals: {e}")
            import traceback
            traceback.print_exc()

    def search_chemicals(self):
        """Search chemicals based on search term"""
        if not self.search_entry:
            return

        search_term = self.search_entry.get().strip()
        if not search_term:
            self.load_chemicals()
            return

        try:
            chemicals = db_manager.fetch_all("""
                SELECT id, sku, name FROM chemicals 
                WHERE sku LIKE ? OR name LIKE ?
                ORDER BY sku
            """, (f"%{search_term}%", f"%{search_term}%"))

            # Convert tuples to lists to match expected data type
            data = [[c["sku"], c["name"]] for c in chemicals]
            if self.chemicals_table:
                self.chemicals_table.set_data(data)

            # Update count for search results
            if self.record_count_label:
                count = len(data)
                self.record_count_label.configure(
                    text=f"{count} result{'s' if count != 1 else ''} found"
                )
        except Exception as e:
            print(f"Error searching chemicals: {e}")
            import traceback
            traceback.print_exc()

    def on_search_change(self, event):
        """Handle search entry changes"""
        # Optional: Implement real-time search as user types
        # self.search_chemicals()
        pass

    def clear_search(self):
        """Clear search entry and reload all chemicals"""
        if self.search_entry:
            self.search_entry.delete(0, "end")
        self.load_chemicals()

    def update_pagination_info(self):
        """Update pagination information display - no-op since pagination is disabled"""
        pass
    
    def next_page(self):
        """Go to next page - no-op since pagination is disabled"""
        pass
    
    def prev_page(self):
        """Go to previous page - no-op since pagination is disabled"""
        pass
    
    def on_double_click(self, event):
        """Handle double-click on table row - simplified implementation"""
        if not self.chemicals_table:
            return
            
        selection = self.chemicals_table.selection()
        if selection:
            item = self.chemicals_table.item(selection[0])
            values = item["values"]
            if values and len(values) >= 2:
                # Get the full chemical data from database using SKU (first column)
                chemical = db_manager.fetch_one(
                    "SELECT * FROM chemicals WHERE sku = ?", 
                    (str(values[0]),)  # Ensure it's a string
                )
                if chemical:
                    self.show_edit_form(chemical)
            
    def show_add_form(self):
        """Navigate to add chemical form"""
        # In the new approach, this would navigate to a separate AddChemicalPage
        # For now, we'll keep the existing implementation but simplify it
        if hasattr(self.app, 'show_page'):
            # If we have a navigation system, use it
            self.app.show_page("add_chemical")
        else:
            # Fallback to embedded form approach
            self._show_embedded_add_form()
            
    def _show_embedded_add_form(self):
        """Show embedded add form (fallback approach)"""
        # Create a simple add form
        if not hasattr(self, 'add_form_window') or not self.add_form_window:
            self.add_form_window = ctk.CTkToplevel(self.parent)
            self.add_form_window.title("Add New Chemical")
            # Set window to maximized state
            self.add_form_window.wm_state('zoomed')
            
            # Form title
            title = StandardLabel(self.add_form_window, text="Add New Chemical", font_size=16)
            title.pack(pady=10)
            
            # SKU
            sku_frame = ctk.CTkFrame(self.add_form_window)
            sku_frame.pack(fill="x", pady=5, padx=20)
            StandardLabel(sku_frame, text="SKU Code:").pack(side="left", padx=5)
            self.add_sku_entry = ctk.CTkEntry(sku_frame)
            self.add_sku_entry.pack(side="left", padx=5, fill="x", expand=True)
            
            # Chemical Name
            name_frame = ctk.CTkFrame(self.add_form_window)
            name_frame.pack(fill="x", pady=5, padx=20)
            StandardLabel(name_frame, text="Chemical Name:").pack(side="left", padx=5)
            self.add_name_entry = ctk.CTkEntry(name_frame)
            self.add_name_entry.pack(side="left", padx=5, fill="x", expand=True)
            
            # Buttons
            button_frame = ctk.CTkFrame(self.add_form_window)
            button_frame.pack(fill="x", pady=20, padx=20)
            
            cancel_button = ctk.CTkButton(button_frame, text="Cancel", command=self._cancel_add_form)
            cancel_button.pack(side="left", padx=5)
            
            save_button = ctk.CTkButton(button_frame, text="Save", command=self._save_new_chemical)
            save_button.pack(side="left", padx=5)
            
            # Set focus to SKU field
            self.add_sku_entry.focus_set()
            
            # Handle window close
            self.add_form_window.protocol("WM_DELETE_WINDOW", self._cancel_add_form)
        
    def _cancel_add_form(self):
        """Cancel add form"""
        if hasattr(self, 'add_form_window') and self.add_form_window:
            self.add_form_window.destroy()
            self.add_form_window = None
            
    def _save_new_chemical(self):
        """Save new chemical - simplified implementation"""
        # Get values directly without complex validation
        sku = self.add_sku_entry.get() if hasattr(self, 'add_sku_entry') else ""
        name = self.add_name_entry.get() if hasattr(self, 'add_name_entry') else ""
        
        # Simple check for empty values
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
            
            # Close form and reload data
            self._cancel_add_form()
            self.load_chemicals()
        except Exception as e:
            messagebox.showerror("Error", f"Error saving chemical: {str(e)}")
        
    def show_edit_form(self, chemical_data):
        """Navigate to edit chemical form"""
        # In the new approach, this would navigate to a separate EditChemicalPage
        # For now, we'll keep the existing implementation but simplify it
        if hasattr(self.app, 'show_page') and hasattr(self.app, 'pages'):
            # If we have a navigation system, use it
            if 'edit_chemical' in self.app.pages:
                self.app.show_page("edit_chemical", data=chemical_data)
            else:
                # Fallback to embedded form approach
                self._show_embedded_edit_form(chemical_data)
        else:
            # Fallback to embedded form approach
            self._show_embedded_edit_form(chemical_data)
            
    def _show_embedded_edit_form(self, chemical_data):
        """Show embedded edit form (fallback approach)"""
        # Create a simple edit form
        if not hasattr(self, 'edit_form_window') or not self.edit_form_window:
            self.edit_form_window = ctk.CTkToplevel(self.parent)
            self.edit_form_window.title("Edit Chemical")
            # Set window to maximized state
            self.edit_form_window.wm_state('zoomed')
            
            # Form title
            title = StandardLabel(self.edit_form_window, text="Edit Chemical", font_size=16)
            title.pack(pady=10)
            
            # Store chemical ID
            self.edit_chemical_id = chemical_data["id"]
            
            # SKU (disabled for editing)
            sku_frame = ctk.CTkFrame(self.edit_form_window)
            sku_frame.pack(fill="x", pady=5, padx=20)
            StandardLabel(sku_frame, text="SKU Code:").pack(side="left", padx=5)
            self.sku_entry = StandardEntry(sku_frame)
            self.sku_entry.pack(side="left", padx=5, fill="x", expand=True)
            self.sku_entry.insert(0, chemical_data["sku"])
            self.sku_entry.configure(state="disabled")
            
            # Chemical Name
            name_frame = ctk.CTkFrame(self.edit_form_window)
            name_frame.pack(fill="x", pady=5, padx=20)
            StandardLabel(name_frame, text="Chemical Name:").pack(side="left", padx=5)
            self.name_entry = StandardEntry(name_frame)
            self.name_entry.pack(side="left", padx=5, fill="x", expand=True)
            self.name_entry.insert(0, chemical_data["name"])
            
            # Buttons
            button_frame = ctk.CTkFrame(self.edit_form_window)
            button_frame.pack(fill="x", pady=20, padx=20)
            
            cancel_button = ctk.CTkButton(button_frame, text="Cancel", command=self._cancel_edit_form)
            cancel_button.pack(side="left", padx=5)
            
            update_button = ctk.CTkButton(button_frame, text="Update", command=self._update_chemical)
            update_button.pack(side="left", padx=5)
            
            delete_button = ctk.CTkButton(button_frame, text="Delete", command=self._delete_chemical, fg_color="red")
            delete_button.pack(side="left", padx=5)
            
            # Set focus to name field
            self.name_entry.focus_set()
            
            # Handle window close
            self.edit_form_window.protocol("WM_DELETE_WINDOW", self._cancel_edit_form)
        
    def _cancel_edit_form(self):
        """Cancel edit form"""
        if hasattr(self, 'edit_form_window') and self.edit_form_window:
            self.edit_form_window.destroy()
            self.edit_form_window = None
            
    def _update_chemical(self):
        """Update chemical - simplified implementation"""
        # Update chemical
        try:
            db_manager.execute_query("""
                UPDATE chemicals SET 
                    name = ?
                WHERE id = ?
            """, (
                self.name_entry.get() if hasattr(self, 'name_entry') else "", 
                self.edit_chemical_id
            ))
            
            # Close form and reload data
            self._cancel_edit_form()
            self.load_chemicals()
        except Exception as e:
            messagebox.showerror("Error", f"Error updating chemical: {str(e)}")
            
    def _delete_chemical(self):
        """Delete chemical - simplified implementation"""
        # Simple confirmation
        result = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this chemical?")
        if result:
            try:
                # Delete chemical
                db_manager.execute_query("DELETE FROM chemicals WHERE id = ?", (self.edit_chemical_id,))
                
                # Close form and reload data
                self._cancel_edit_form()
                self.load_chemicals()
            except Exception as e:
                messagebox.showerror("Error", f"Error deleting chemical: {str(e)}")
        
    def show(self):
        """Show the inventory page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
            # Refresh data when showing the page
            self.load_chemicals()
        
    def hide(self):
        """Hide the inventory page"""
        if self.frame:
            self.frame.pack_forget()