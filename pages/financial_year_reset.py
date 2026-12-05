#!/usr/bin/env python3
"""
Financial Year Reset Page
Handles resetting the database for a new financial year
- Backs up the database
- Clears check-in and issue records
- Updates chemical stock with opening balances from CSV
"""
import customtkinter as ctk
import tkinter.messagebox as messagebox
import csv
import os
from datetime import datetime
from modules.ui_components import StandardLabel, StandardButton
from modules.db_manager import db_manager


class FinancialYearResetPage:
    def __init__(self, parent, app, **kwargs):
        self.parent = parent
        self.app = app
        self.frame = None
        self.csv_path_var = None
        self.status_label = None
        self.preview_container = None
        self.create_widgets()
        
    def create_widgets(self):
        """Create financial year reset widgets"""
        self.frame = ctk.CTkFrame(self.parent)
        
        # Header with back button
        header_frame = ctk.CTkFrame(self.frame)
        header_frame.pack(fill="x", padx=15, pady=(10, 5))
        
        back_btn = StandardButton(
            header_frame, 
            text="← Back to Dashboard", 
            command=self.go_back,
            width=160
        )
        back_btn.pack(side="left", padx=5)
        
        # Title
        title_label = StandardLabel(header_frame, text="Financial Year Reset", font_size=22)
        title_label.pack(side="left", padx=30)
        
        # Main content area
        main_frame = ctk.CTkScrollableFrame(self.frame, width=700, height=500)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        self.main_content_frame = main_frame
        
        # Warning section
        warning_frame = ctk.CTkFrame(main_frame, fg_color=("red", "darkred"))
        warning_frame.pack(fill="x", pady=10, padx=10)
        
        warning_title = StandardLabel(warning_frame, text="⚠️ WARNING - IRREVERSIBLE OPERATION", 
                                      font_size=16, text_color="white")
        warning_title.pack(pady=10)
        
        warning_text = ctk.CTkLabel(
            warning_frame,
            text="This operation will:\n"
                 "• Create a database backup\n"
                 "• DELETE ALL check-in records\n"
                 "• DELETE ALL issue sheet records\n"
                 "• Update chemical stock with new opening balances\n"
                 "\nThis action CANNOT be undone!",
            text_color="white",
            justify="left"
        )
        warning_text.pack(pady=10, padx=20)
        
        # Instructions
        info_frame = ctk.CTkFrame(main_frame)
        info_frame.pack(fill="x", pady=10, padx=10)
        
        info_title = StandardLabel(info_frame, text="Instructions:", font_size=16)
        info_title.pack(pady=(10, 5))
        
        info_text = ctk.CTkLabel(
            info_frame,
            text="For NEW Financial Year:\n"
                 "1. Prepare a CSV file with columns: 'Chemical Name' and 'Closing Stock'\n"
                 "2. Chemical names must EXACTLY match database names\n"
                 "3. Select the CSV file below\n"
                 "4. Click 'Preview Data' to verify chemicals\n"
                 "5. Click 'Execute Reset' to:\n"
                 "   - Delete ALL check-in records\n"
                 "   - Delete ALL issue sheet records\n"
                 "   - Set opening stock from CSV values",
            justify="left"
        )
        info_text.pack(pady=5, padx=20)
        
        # CSV File selection
        csv_frame = ctk.CTkFrame(main_frame)
        csv_frame.pack(fill="x", pady=10, padx=10)
        
        StandardLabel(csv_frame, text="CSV File Path:").pack(side="left", padx=5)
        self.csv_path_var = ctk.StringVar()
        csv_entry = ctk.CTkEntry(csv_frame, textvariable=self.csv_path_var, width=400)
        csv_entry.pack(side="left", padx=5, fill="x", expand=True)
        
        browse_btn = StandardButton(csv_frame, text="Browse", command=self.browse_csv, width=80)
        browse_btn.pack(side="left", padx=5)
        
        # Preview button
        preview_btn = StandardButton(main_frame, text="Preview CSV Data", 
                                     command=self.preview_csv, width=150)
        preview_btn.pack(pady=10)
        
        # Preview frame
        self.preview_frame = ctk.CTkFrame(main_frame)
        # Don't pack yet, show only after preview
        
        # Status label
        self.status_label = StandardLabel(main_frame, text="", font_size=12)
        self.status_label.pack(pady=10)
        
        # Execute button
        execute_btn = StandardButton(
            main_frame, 
            text="🔴 EXECUTE FINANCIAL YEAR RESET", 
            command=self.execute_reset,
            width=250,
            height=50,
            fg_color="red",
            hover_color="darkred"
        )
        execute_btn.pack(pady=20)
        
        # Bind mouse wheel scrolling
        self._bind_mouse_wheel_scrolling(main_frame)
        
    def _bind_mouse_wheel_scrolling(self, scrollable_frame):
        """Bind mouse wheel scrolling to the scrollable frame"""
        def _on_mouse_wheel(event):
            if event.num == 4 or event.delta > 0:
                scrollable_frame._parent_canvas.yview_scroll(-1, "units")
            elif event.num == 5 or event.delta < 0:
                scrollable_frame._parent_canvas.yview_scroll(1, "units")
        
        scrollable_frame.bind("<MouseWheel>", _on_mouse_wheel)
        scrollable_frame.bind("<Button-4>", _on_mouse_wheel)
        scrollable_frame.bind("<Button-5>", _on_mouse_wheel)
        
        for child in scrollable_frame.winfo_children():
            child.bind("<MouseWheel>", _on_mouse_wheel)
            child.bind("<Button-4>", _on_mouse_wheel)
            child.bind("<Button-5>", _on_mouse_wheel)
        
    def browse_csv(self):
        """Open file dialog to select CSV file"""
        try:
            from tkinter import filedialog
            file_path = filedialog.askopenfilename(
                title="Select CSV File",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            if file_path:
                self.csv_path_var.set(file_path)
                self.update_status(f"Selected: {os.path.basename(file_path)}", "green")
        except Exception as e:
            messagebox.showerror("Error", f"Error browsing file: {str(e)}")
    
    def update_status(self, message, color="black"):
        """Update status label"""
        if self.status_label:
            self.status_label.configure(text=message, text_color=color)
    
    def preview_csv(self):
        """Preview CSV data"""
        csv_path = self.csv_path_var.get().strip()
        
        if not csv_path:
            messagebox.showerror("Error", "Please select a CSV file first")
            return
        
        if not os.path.exists(csv_path):
            messagebox.showerror("Error", "CSV file not found")
            return
        
        try:
            # Clear previous preview
            if hasattr(self, 'preview_frame') and self.preview_frame:
                self.preview_frame.pack_forget()
            
            # Read CSV
            chemicals_data = []
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    chem_name = row.get('Chemical Name', '').strip()
                    closing_stock = row.get('Closing Stock', '0').strip()
                    
                    if chem_name and closing_stock:
                        try:
                            qty = float(closing_stock)
                            chemicals_data.append({
                                'name': chem_name,
                                'quantity': qty
                            })
                        except ValueError:
                            continue
            
            if not chemicals_data:
                messagebox.showwarning("Warning", "No valid data found in CSV")
                return
            
            # Show preview - use the main_frame instead
            # First remove old preview if exists
            if hasattr(self, 'preview_container') and self.preview_container:
                self.preview_container.pack_forget()
            
            # Create preview container in main scrollable frame
            self.preview_container = ctk.CTkFrame(self.main_content_frame)
            self.preview_container.pack(fill="both", expand=False, padx=10, pady=5)
            
            preview_title = StandardLabel(self.preview_container, text=f"Preview: {len(chemicals_data)} chemicals found", 
                                         font_size=14)
            preview_title.pack(pady=5)
            
            # Create text widget for preview
            preview_text = ctk.CTkTextbox(self.preview_container, height=200, width=650)
            preview_text.pack(pady=5, padx=10, fill="x")
            
            # Add data to textbox
            preview_text.insert("1.0", f"{'Chemical Name':<50} {'Opening Stock':>15}\n")
            preview_text.insert("end", "=" * 70 + "\n")
            
            total_qty = 0
            for chem in chemicals_data[:20]:  # Show first 20
                preview_text.insert("end", f"{chem['name']:<50} {chem['quantity']:>15.2f}\n")
                total_qty += chem['quantity']
            
            if len(chemicals_data) > 20:
                preview_text.insert("end", f"\n... and {len(chemicals_data) - 20} more chemicals\n")
            
            preview_text.insert("end", "=" * 70 + "\n")
            preview_text.insert("end", f"Total chemicals: {len(chemicals_data)}\n")
            preview_text.configure(state="disabled")
            
            self.update_status(f"Preview loaded: {len(chemicals_data)} chemicals", "green")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error reading CSV: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def execute_reset(self):
        """Execute the financial year reset"""
        csv_path = self.csv_path_var.get().strip()
        
        if not csv_path:
            messagebox.showerror("Error", "Please select a CSV file first")
            return
        
        if not os.path.exists(csv_path):
            messagebox.showerror("Error", "CSV file not found")
            return
        
        # Final confirmation
        result = messagebox.askyesno(
            "FINAL CONFIRMATION",
            "⚠️ CRITICAL OPERATION ⚠️\n\n"
            "This will:\n"
            "1. Create database backup\n"
            "2. DELETE ALL check-in records\n"
            "3. DELETE ALL issue sheet records\n"
            "4. Update chemical stock quantities\n\n"
            "This CANNOT be undone!\n\n"
            "Are you absolutely sure you want to proceed?"
        )
        
        if not result:
            return
        
        try:
            self.update_status("Starting financial year reset...", "blue")
            
            # Step 1: Create backup
            self.update_status("Step 1/4: Creating database backup...", "blue")
            backup_path = db_manager.create_backup()
            self.update_status(f"✓ Backup created: {os.path.basename(backup_path)}", "green")
            
            # Step 2: Count records to be deleted
            checkins_count = db_manager.fetch_one("SELECT COUNT(*) as count FROM checkins")
            issues_count = db_manager.fetch_one("SELECT COUNT(*) as count FROM issue_sheet")
            
            checkins_total = checkins_count['count'] if checkins_count else 0
            issues_total = issues_count['count'] if issues_count else 0
            
            self.update_status(f"Found {checkins_total} check-ins and {issues_total} issues to delete", "orange")
            
            # Step 3: Delete records
            self.update_status("Step 2/4: Deleting check-in records...", "blue")
            db_manager.execute_query("DELETE FROM checkins")
            self.update_status(f"✓ Deleted {checkins_total} check-in records", "green")
            
            self.update_status("Step 3/4: Deleting issue sheet records...", "blue")
            db_manager.execute_query("DELETE FROM issue_sheet")
            self.update_status(f"✓ Deleted {issues_total} issue records", "green")
            
            # Step 4: Update chemical stock from CSV
            self.update_status("Step 4/4: Updating chemical stock from CSV...", "blue")
            
            # Reset all chemical quantities in chemicals table to 0.0
            db_manager.execute_query("UPDATE chemicals SET quantity = 0.0")
            
            chemicals_updated = 0
            chemicals_not_found = []
            
            checkin_date = "2026-04-01"
            checkin_timestamp = f"{checkin_date}T00:00:00"
            vendor = "shop floor"
            
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    chem_name = row.get('Chemical Name', '').strip()
                    closing_stock = row.get('Closing Stock', '0').strip()
                    
                    if not chem_name or not closing_stock:
                        continue
                    
                    try:
                        new_qty = float(closing_stock)
                    except ValueError:
                        continue
                    
                    # Find chemical by name
                    chemical = db_manager.fetch_one(
                        "SELECT id, sku, name, unit FROM chemicals WHERE name = ?",
                        (chem_name,)
                    )
                    
                    if chemical:
                        # Insert opening stock check-in record
                        db_manager.execute_query("""
                            INSERT INTO checkins 
                            (sku, name, bill_no, vendor, can_quantity, no_of_cans, total_quantity, 
                             unit, batch_no, expiry_date, remark, created_at)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            chemical['sku'],
                            chemical['name'],
                            '',
                            vendor,
                            new_qty,
                            1,
                            new_qty,
                            chemical['unit'] if chemical['unit'] and chemical['unit'] != 'None' else '',
                            f'BATCH-{checkin_date}',
                            '',
                            f'Opening stock from closing stock report - {checkin_date}',
                            checkin_timestamp
                        ))
                        chemicals_updated += 1
                    else:
                        chemicals_not_found.append(chem_name)
            
            self.update_status(f"✓ Updated {chemicals_updated} chemicals", "green")
            
            # Show summary
            summary = f"✅ FINANCIAL YEAR RESET COMPLETED!\n\n"
            summary += f"Backup: {os.path.basename(backup_path)}\n"
            summary += f"Deleted: {checkins_total} check-ins, {issues_total} issues\n"
            summary += f"Updated: {chemicals_updated} chemicals with new opening stock\n"
            
            if chemicals_not_found:
                summary += f"\n⚠️ {len(chemicals_not_found)} chemicals not found in database:\n"
                for name in chemicals_not_found[:10]:
                    summary += f"  - {name}\n"
                if len(chemicals_not_found) > 10:
                    summary += f"  ... and {len(chemicals_not_found) - 10} more\n"
            
            messagebox.showinfo("Success", summary)
            self.update_status("✅ Reset completed successfully!", "green")
            
        except Exception as e:
            error_msg = f"❌ Error during reset: {str(e)}"
            self.update_status(error_msg, "red")
            messagebox.showerror("Error", error_msg)
            import traceback
            traceback.print_exc()
    
    def go_back(self):
        """Go back to dashboard"""
        if self.app and hasattr(self.app, 'show_page'):
            self.app.show_page("dashboard")
        
    def show(self):
        """Show the financial year reset page"""
        if self.frame:
            self.frame.pack(fill="both", expand=True)
        
    def hide(self):
        """Hide the financial year reset page"""
        if self.frame:
            self.frame.pack_forget()

