"""
UI Components Module - Refactored
Professional-grade reusable UI elements with clean architecture
"""
import customtkinter as ctk
from tkinter import ttk
from datetime import datetime
from typing import Any, Callable, Optional, List, Dict, Union
from dataclasses import dataclass
from enum import Enum
import logging
import re

# Configure module logger
logger = logging.getLogger(__name__)


# ============================================================================
# CONSTANTS AND ENUMS
# ============================================================================

class MessageType(Enum):
    """Types of messages for notifications and dialogs"""
    INFO = ("ℹ️", "#2196F3")
    SUCCESS = ("✅", "#4CAF50")
    WARNING = ("⚠️", "#FF9800")
    ERROR = ("❌", "#F44336")
    QUESTION = ("❓", "#9C27B0")
    
    def __init__(self, icon: str, color: str):
        self.icon = icon
        self.color = color


class InputType(Enum):
    """Types of input validation"""
    TEXT = "text"
    EMAIL = "email"
    PHONE = "phone"
    NUMBER = "number"
    URL = "url"
    PASSWORD = "password"


# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class ValidationResult:
    """Result of a validation operation"""
    is_valid: bool
    message: str = ""
    error_code: Optional[str] = None


@dataclass
class ThemeConfig:
    """Configuration for component theming"""
    font_family: str = "Arial"
    font_size: int = 12
    primary_color: str = "#2196F3"
    success_color: str = "#4CAF50"
    error_color: str = "#F44336"
    warning_color: str = "#FF9800"


# ============================================================================
# VALIDATORS
# ============================================================================

class Validator:
    """Collection of validation methods"""
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def validate_phone(phone: str) -> bool:
        """Validate phone number format"""
        cleaned = re.sub(r'[\s\-\(\)]', '', phone)
        pattern = r'^\+?1?\d{9,15}$'
        return bool(re.match(pattern, cleaned))
    
    @staticmethod
    def validate_number(value: str) -> bool:
        """Validate numeric input"""
        try:
            float(value)
            return True
        except ValueError:
            return False
    
    @staticmethod
    def validate_url(url: str) -> bool:
        """Validate URL format"""
        pattern = r'^https?://[^\s/$.?#].[^\s]*$'
        return bool(re.match(pattern, url))
    
    @staticmethod
    def validate_required(value: str) -> bool:
        """Validate required field"""
        return bool(value and value.strip())


# ============================================================================
# CONFIGURATION MANAGER
# ============================================================================

class ConfigurationManager:
    """Manages component configuration and theming"""
    
    _instance = None
    _theme_config = ThemeConfig()
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    @classmethod
    def set_theme(cls, theme_config: ThemeConfig):
        """Set global theme configuration"""
        cls._theme_config = theme_config
    
    @classmethod
    def get_theme(cls) -> ThemeConfig:
        """Get current theme configuration"""
        return cls._theme_config
    
    @classmethod
    def get_font_size(cls, custom_size: Optional[int] = None) -> int:
        """Get font size from config or use custom"""
        if custom_size is not None:
            return custom_size
        
        try:
            from modules.config import config_manager
            return config_manager.get("appearance.font_size", cls._theme_config.font_size)
        except ImportError:
            logger.warning("Config manager not available, using default theme")
            return cls._theme_config.font_size


# ============================================================================
# BASE COMPONENTS
# ============================================================================

class BaseComponent:
    """Base class for all UI components with common functionality"""
    
    def __init__(self):
        self._callbacks: Dict[str, List[Callable]] = {}
        self._is_enabled = True
    
    def register_callback(self, event: str, callback: Callable):
        """Register event callback"""
        if event not in self._callbacks:
            self._callbacks[event] = []
        self._callbacks[event].append(callback)
    
    def trigger_callback(self, event: str, *args, **kwargs):
        """Trigger all callbacks for an event"""
        if event in self._callbacks:
            for callback in self._callbacks[event]:
                try:
                    callback(*args, **kwargs)
                except Exception as e:
                    logger.error(f"Error in callback for {event}: {e}")
    
    def set_enabled(self, enabled: bool):
        """Enable or disable component"""
        self._is_enabled = enabled


# ============================================================================
# LABEL COMPONENTS
# ============================================================================

class StandardLabel(ctk.CTkLabel, BaseComponent):
    """Enhanced themed label with animations and formatting"""
    
    def __init__(self, parent, text: str = "", font_size: Optional[int] = None, 
                 bold: bool = False, **kwargs):
        BaseComponent.__init__(self)
        
        font_size = ConfigurationManager.get_font_size(font_size)
        font_weight = "bold" if bold else "normal"
        font = (ConfigurationManager.get_theme().font_family, font_size, font_weight)
        
        ctk.CTkLabel.__init__(self, parent, text=text, font=font, **kwargs)
        self._original_color = self.cget("text_color")
    
    def set_text(self, text: str):
        """Update label text"""
        self.configure(text=text)
    
    def flash(self, color: Optional[str] = None, duration: int = 500):
        """Flash label to draw attention"""
        flash_color = color or ConfigurationManager.get_theme().error_color
        original = self._original_color
        self.configure(text_color=flash_color)
        self.after(duration, lambda: self.configure(text_color=original))
    
    def set_style(self, message_type: MessageType):
        """Set label style based on message type"""
        self.configure(text_color=message_type.color)


# ============================================================================
# BUTTON COMPONENTS
# ============================================================================

class StandardButton(ctk.CTkButton, BaseComponent):
    """Enhanced button with loading states and confirmation"""
    
    def __init__(self, parent, text: str = "", command: Optional[Callable] = None,
                 require_confirm: bool = False, 
                 confirm_message: Optional[str] = None, **kwargs):
        BaseComponent.__init__(self)
        
        self._original_command = command
        self._original_text = text
        self._is_loading = False
        self.require_confirm = require_confirm
        self.confirm_message = confirm_message or f"Are you sure you want to {text.lower()}?"
        
        ctk.CTkButton.__init__(self, parent, text=text, 
                              command=self._handle_click, **kwargs)
    
    def _handle_click(self):
        """Handle button click with optional confirmation"""
        if self._is_loading or not self._is_enabled:
            return
        
        if self.require_confirm:
            if not self._show_confirmation():
                return
        
        if self._original_command:
            try:
                self._original_command()
                self.trigger_callback("click")
            except Exception as e:
                logger.error(f"Error in button command: {e}")
                self.trigger_callback("error", e)
    
    def _show_confirmation(self) -> bool:
        """Show confirmation dialog"""
        dialog = ConfirmDialog(
            self.master,
            message=self.confirm_message,
            message_type=MessageType.QUESTION
        )
        self.wait_window(dialog)
        return dialog.result
    
    def set_loading(self, loading: bool):
        """Set loading state"""
        self._is_loading = loading
        if loading:
            self.configure(text="Loading...", state="disabled")
        else:
            self.configure(text=self._original_text, state="normal")
    
    def set_enabled(self, enabled: bool):
        """Enable or disable button"""
        super().set_enabled(enabled)
        state = "normal" if enabled else "disabled"
        self.configure(state=state)


# ============================================================================
# INPUT COMPONENTS
# ============================================================================

class StandardEntry(ctk.CTkEntry, BaseComponent):
    """Enhanced entry field with comprehensive validation"""
    
    def __init__(self, parent, required: bool = False, 
                 validator: Optional[Callable] = None,
                 input_type: InputType = InputType.TEXT,
                 max_length: Optional[int] = None,
                 placeholder: str = "", **kwargs):
        BaseComponent.__init__(self)
        
        ctk.CTkEntry.__init__(self, parent, placeholder_text=placeholder, **kwargs)
        
        self.required = required
        self.custom_validator = validator
        self.input_type = input_type
        self.max_length = max_length
        self._original_border_color = "gray"
        self._validation_result = ValidationResult(True)
        
        # Bind validation events
        self.bind("<FocusOut>", self._on_focus_out)
        if max_length:
            self.bind("<KeyRelease>", self._enforce_max_length)
    
    def _on_focus_out(self, event=None):
        """Handle focus out event"""
        result = self.validate()
        self.trigger_callback("validate", result)
    
    def _enforce_max_length(self, event=None):
        """Enforce maximum character length"""
        if self.max_length and len(self.get()) > self.max_length:
            self.delete(self.max_length, "end")
    
    def validate(self) -> ValidationResult:
        """Perform comprehensive validation"""
        value = self.get().strip()
        
        # Check required
        if self.required and not value:
            return self._set_invalid("This field is required", "REQUIRED")
        
        # Skip type validation if empty and not required
        if not value:
            return self._set_valid()
        
        # Type-specific validation
        validation_map = {
            InputType.EMAIL: (Validator.validate_email, "Invalid email format"),
            InputType.PHONE: (Validator.validate_phone, "Invalid phone number"),
            InputType.NUMBER: (Validator.validate_number, "Must be a number"),
            InputType.URL: (Validator.validate_url, "Invalid URL format"),
        }
        
        if self.input_type in validation_map:
            validator_func, error_msg = validation_map[self.input_type]
            if not validator_func(value):
                return self._set_invalid(error_msg, self.input_type.value.upper())
        
        # Custom validation
        if self.custom_validator:
            try:
                if not self.custom_validator(value):
                    return self._set_invalid("Invalid input", "CUSTOM")
            except Exception as e:
                logger.error(f"Custom validation error: {e}")
                return self._set_invalid(str(e), "CUSTOM_ERROR")
        
        return self._set_valid()
    
    def _set_valid(self) -> ValidationResult:
        """Mark as valid"""
        self.configure(border_color=self._original_border_color, border_width=1)
        self._validation_result = ValidationResult(True)
        return self._validation_result
    
    def _set_invalid(self, message: str, code: str) -> ValidationResult:
        """Mark as invalid"""
        error_color = ConfigurationManager.get_theme().error_color
        self.configure(border_color=error_color, border_width=2)
        self._validation_result = ValidationResult(False, message, code)
        return self._validation_result
    
    def get_validation_result(self) -> ValidationResult:
        """Get last validation result"""
        return self._validation_result
    
    def clear(self):
        """Clear entry and reset validation"""
        self.delete(0, "end")
        self._set_valid()
    
    def set_enabled(self, enabled: bool):
        """Enable or disable entry"""
        super().set_enabled(enabled)
        state = "normal" if enabled else "disabled"
        self.configure(state=state)


# ============================================================================
# SEARCH BOX COMPONENTS
# ============================================================================

class SearchBox(ctk.CTkFrame, BaseComponent):
    """Search box component with real-time filtering capability"""
    
    def __init__(self, parent, placeholder: str = "Search...",
                 on_search: Optional[Callable] = None, **kwargs):
        BaseComponent.__init__(self)
        ctk.CTkFrame.__init__(self, parent, fg_color="transparent", **kwargs)
        
        self.on_search = on_search
        self.search_term = ""
        
        self._build_ui(placeholder)
    
    def _build_ui(self, placeholder: str):
        """Build search box UI"""
        # Search entry
        self.entry = StandardEntry(
            self, 
            placeholder=placeholder,
            width=200
        )
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        # Bind search events
        self.entry.bind("<KeyRelease>", self._on_key_release)
        
        # Search button
        self.search_btn = StandardButton(
            self, 
            text="\ud83d\udd0d", 
            width=40,
            command=self._perform_search
        )
        self.search_btn.pack(side="left")
        
        # Clear button
        self.clear_btn = StandardButton(
            self, 
            text="\u2715", 
            width=40,
            command=self.clear
        )
        self.clear_btn.pack(side="left", padx=(2, 0))
    
    def _on_key_release(self, event=None):
        """Handle key release for real-time search"""
        # For real-time search, we can debounce the calls
        self.search_term = self.entry.get().strip()
        
        # Perform search immediately for real-time feedback
        self._perform_search()
    
    def _perform_search(self):
        """Perform search operation"""
        if self.on_search:
            try:
                self.on_search(self.search_term)
            except Exception as e:
                logger.error(f"Search error: {e}")
        self.trigger_callback("search", self.search_term)
    
    def get_search_term(self) -> str:
        """Get current search term"""
        return self.search_term
    
    def set_search_term(self, term: str):
        """Set search term"""
        self.search_term = term
        self.entry.delete(0, "end")
        self.entry.insert(0, term)
    
    def clear(self):
        """Clear search box"""
        self.entry.delete(0, "end")
        self.search_term = ""
        self._perform_search()
    
    def focus(self):
        """Focus on search entry"""
        self.entry.focus_set()


# ============================================================================
# TABLE COMPONENTS - Enhanced with Google Sheets-like Column Resizing
# ============================================================================

class DataTable(ttk.Treeview):
    """Professional data table with spreadsheet-like grid display and interactive column resizing"""
     
    def __init__(self, parent, columns: List[str], 
                 rows_per_page: int = 50, **kwargs):
        # Create a frame to contain the table and scrollbars with spreadsheet styling
        self.container_frame = ctk.CTkFrame(parent, 
                                          border_width=2,
                                          border_color="#999999",
                                          corner_radius=0)
        self.container_frame.grid_rowconfigure(0, weight=1)
        self.container_frame.grid_columnconfigure(0, weight=1)
         
        # Create vertical scrollbar
        self.v_scrollbar = ctk.CTkScrollbar(self.container_frame, orientation="vertical")
        self.v_scrollbar.grid(row=0, column=1, sticky="ns")
         
        # Create horizontal scrollbar
        self.h_scrollbar = ctk.CTkScrollbar(self.container_frame, orientation="horizontal")
        self.h_scrollbar.grid(row=1, column=0, sticky="ew")
         
        # Initialize the Treeview with scrollbars and column resizing enabled
        super().__init__(self.container_frame, columns=columns, 
                        show="headings", yscrollcommand=self.v_scrollbar.set,
                        xscrollcommand=self.h_scrollbar.set, **kwargs)
         
        # Configure scrollbars to control the treeview
        self.v_scrollbar.configure(command=self.yview)
        self.h_scrollbar.configure(command=self.xview)
         
        # Grid the treeview inside the container
        super().grid(row=0, column=0, sticky="nsew")
         
        # Configure column weights
        self.container_frame.grid_columnconfigure(0, weight=1)
        self.container_frame.grid_rowconfigure(0, weight=1)
         
        self.columns = columns
        self._all_data: List[List[Any]] = []
        self._filtered_data: List[List[Any]] = []
        self.sort_column = None
        self.sort_reverse = False
        self.rows_per_page = rows_per_page
        self.current_page = 0
         
        # Column resizing state
        self._resize_column = None
        self._resize_start_x = 0
        self._resize_start_width = 0
        self._user_adjusted_widths: Dict[str, int] = {}
        self._min_column_width = 50
        self._resize_cursor_set = False
         
        self._configure_style()
        self.setup_columns()  # Fixed method name
        self._bind_events()
        self._setup_column_resizing()
     
    def _configure_style(self):
        """Configure table styling with spreadsheet-like grid display"""
        style = ttk.Style()
        style.theme_use("clam")
         
        # Configure spreadsheet-like styling
        style.configure("Treeview",
                       background="white",
                       foreground="black",
                       rowheight=25,
                       fieldbackground="white",
                       borderwidth=1,
                       relief="solid",
                       font=("Arial", 18))
         
        # Enhanced header styling
        style.configure("Treeview.Heading",
                       background="#e0e0e0",
                       foreground="black",
                       relief="raised",
                       borderwidth=1,
                       font=("Arial", 18, "bold"),
                       padding=(5, 15, 5, 15))
         
        # Hover effect for headers
        style.map("Treeview.Heading",
                 background=[("active", "#d0d0d0")],
                 relief=[("pressed", "sunken")])
         
        # Row selection styling
        style.map("Treeview",
                 background=[("selected", "#2196F3")],
                 foreground=[("selected", "white")])
         
        # Alternating row colors
        self.tag_configure("oddrow", background="#f9f9f9")
        self.tag_configure("evenrow", background="white")
         
        # Stock level colors
        self.tag_configure("critical", background="#ff6666", foreground="white")
        self.tag_configure("low", background="#ffcc00", foreground="black")
        self.tag_configure("adequate", background="#66cc66", foreground="white")
    
    def setup_columns(self):
        """Setup table columns with intelligent default widths"""
        # Define minimum widths for different column types
        min_widths = {
            "sku": 400,
            "name": 450,
            "unit": 350,
            "numeric": 350,
            "default": 400
        }
        
        for col in self.columns:
            # Set up column header with sort command
            self.heading(col, text=col, command=lambda c=col: self.sort_by(c))
            
            # Determine column type and set appropriate width
            col_lower = col.lower()
            if "sku" in col_lower or "stock keeping unit" in col_lower:
                width = min_widths.get("sku", 400)
            elif any(keyword in col_lower for keyword in ["name", "chemical", "item"]):
                width = min_widths.get("name", 450)
            elif any(keyword in col_lower for keyword in ["unit"]):
                width = min_widths.get("unit", 350)
            elif any(keyword in col_lower for keyword in ["inward", "issue", "total", "closing", "minimum", "maximum", "quantity"]):
                width = min_widths.get("numeric", 350)
            else:
                width = min_widths.get("default", 400)
            
            # Check if user has manually adjusted this column
            if col in self._user_adjusted_widths:
                width = self._user_adjusted_widths[col]
            
            # Configure column with stretch disabled to prevent compression
            self.column(col, width=width, minwidth=self._min_column_width, 
                       anchor="w", stretch=False)
    
    def _setup_column_resizing(self):
        """Setup interactive column resizing like Google Sheets"""
        # Bind mouse events for column resizing
        self.bind("<Motion>", self._on_motion)
        self.bind("<Button-1>", self._on_click)
        self.bind("<B1-Motion>", self._on_drag)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Leave>", self._on_leave)
    
    def _get_column_at_position(self, x: int) -> Optional[tuple]:
        """
        Determine if cursor is at a column separator and return column info
        Returns: (column_name, is_right_edge) or None
        """
        # Get the region clicked (heading or cell)
        region = self.identify_region(x, 5)  # Use y=5 to check heading area
        
        if region != "heading":
            return None
        
        # Get column at this x position
        col = self.identify_column(x)
        if not col:
            return None
        
        # Convert column identifier to column name
        col_idx = int(col.replace("#", "")) - 1
        if col_idx < 0 or col_idx >= len(self.columns):
            return None
        
        col_name = self.columns[col_idx]
        
        # Get column boundaries
        col_x = self.bbox(self.get_children()[0] if self.get_children() else "", col)
        if not col_x:
            # If no data rows, calculate from heading
            x_offset = 0
            for i in range(col_idx):
                x_offset += self.column(self.columns[i], "width")
            col_x = (x_offset, 0, x_offset + self.column(col_name, "width"), 0)
        
        col_left = col_x[0]
        col_right = col_x[2]
        
        # Define resize zone (5 pixels on each side of column border)
        resize_zone = 5
        
        # Check if cursor is near right edge of this column
        if abs(x - col_right) <= resize_zone:
            return (col_name, True)
        
        # Check if cursor is near left edge (resize previous column)
        if abs(x - col_left) <= resize_zone and col_idx > 0:
            return (self.columns[col_idx - 1], True)
        
        return None
    
    def _on_motion(self, event):
        """Handle mouse motion for cursor changes"""
        col_info = self._get_column_at_position(event.x)
        
        if col_info:
            # Change cursor to resize cursor
            if not self._resize_cursor_set:
                self.config(cursor="sb_h_double_arrow")
                self._resize_cursor_set = True
        else:
            # Reset cursor to default
            if self._resize_cursor_set:
                self.config(cursor="")
                self._resize_cursor_set = False
    
    def _on_click(self, event):
        """Handle mouse click to start column resize"""
        col_info = self._get_column_at_position(event.x)
        
        if col_info:
            col_name, _ = col_info
            self._resize_column = col_name
            self._resize_start_x = event.x
            self._resize_start_width = self.column(col_name, "width")
            return "break"  # Prevent default sorting behavior
    
    def _on_drag(self, event):
        """Handle mouse drag for column resizing"""
        if self._resize_column:
            # Calculate new width
            delta = event.x - self._resize_start_x
            new_width = max(self._min_column_width, self._resize_start_width + delta)
            
            # Get current width before change
            old_width = self.column(self._resize_column, "width")
            
            # Apply new width
            self.column(self._resize_column, width=new_width)
            
            # Store user adjustment
            self._user_adjusted_widths[self._resize_column] = new_width
            
            # Update the container frame to accommodate the new width
            self.container_frame.update_idletasks()
            
            return "break"
    
    def _on_release(self, event):
        """Handle mouse release after column resize"""
        if self._resize_column:
            # Finalize resize
            final_width = self.column(self._resize_column, "width")
            self._user_adjusted_widths[self._resize_column] = final_width
            
            logger.info(f"Column '{self._resize_column}' resized to {final_width}px")
            
            # Reset resize state
            self._resize_column = None
            self._resize_start_x = 0
            self._resize_start_width = 0
    
    def _on_leave(self, event):
        """Handle mouse leaving the widget"""
        if self._resize_cursor_set:
            self.config(cursor="")
            self._resize_cursor_set = False
     
    def _bind_events(self):
        """Bind table events"""
        self.bind("<<TreeviewSelect>>", self._on_select)
     
    def _on_select(self, event=None):
        """Handle row selection"""
        selected = self.get_selected()
        if selected:
            self._trigger_callback("select", selected)
     
    def sort_by(self, column: str):
        """Sort table by column"""
        if self.sort_column == column:
            self.sort_reverse = not self.sort_reverse
        else:
            self.sort_reverse = False
        self.sort_column = column
         
        # Update headers with sort indicators
        for col in self.columns:
            arrow = f" {'↓' if self.sort_reverse else '↑'}" if col == column else ""
            self.heading(col, text=col + arrow)
         
        # Sort data
        try:
            col_index = self.columns.index(column)
            self._filtered_data.sort(
                key=lambda x: self._get_sort_key(x[col_index]),
                reverse=self.sort_reverse
            )
            self.refresh()
            self._trigger_callback("sort", column, self.sort_reverse)
        except Exception as e:
            logger.error(f"Sort error: {e}")
     
    def _get_sort_key(self, value: Any) -> Any:
        """Get sortable key from value to support mixed-type columns (e.g. numeric and alphabetic strings)"""
        if value is None:
            return (1, "")
        if isinstance(value, (int, float)):
            return (0, float(value))
        if isinstance(value, str):
            try:
                return (0, float(value))
            except ValueError:
                return (1, value.lower())
        return (1, str(value).lower())
     
    def refresh(self):
        """Refresh table display with alternating colors"""
        # Clear existing
        for item in self.get_children():
            self.delete(item)
        
        # Calculate pagination
        start = self.current_page * self.rows_per_page
        end = start + self.rows_per_page
        page_data = self._filtered_data[start:end]
         
        # Insert with alternating colors
        for idx, row in enumerate(page_data):
            tag = "evenrow" if idx % 2 == 0 else "oddrow"
            self.insert("", "end", values=row, tags=(tag,))
        
        # Re-adjust widths after inserting data (for dynamic content changes)
        self._dynamic_adjust_visible_content()
    
    def refresh_with_tags(self, tags: Optional[List[str]] = None):
        """Refresh table display with custom row tags"""
        # Clear existing
        for item in self.get_children():
            self.delete(item)
         
        # Calculate pagination
        start = self.current_page * self.rows_per_page
        end = start + self.rows_per_page
        page_data = self._filtered_data[start:end]
         
        # Insert with custom tags
        for idx, row in enumerate(page_data):
            tag_list = []
             
            if tags and idx < len(tags):
                tag_list.append(tags[idx])
            else:
                tag_list.append("evenrow" if idx % 2 == 0 else "oddrow")
             
            self.insert("", "end", values=row, tags=tag_list)
         
        # Re-adjust widths after inserting data
        self._dynamic_adjust_visible_content()
     
    def _dynamic_adjust_visible_content(self):
        """
        Fine-tune column widths based on currently visible content.
        This ensures columns expand/contract as user navigates pages.
        """
        if not self.get_children():
            return
         
        # Get current page data
        start = self.current_page * self.rows_per_page
        end = start + self.rows_per_page
        page_data = self._filtered_data[start:end]
         
        for col_idx, col_name in enumerate(self.columns):
            # Skip if user has manually adjusted this column
            if col_name in self._user_adjusted_widths:
                continue
             
            # Get current column width
            current_width = self.column(col_name, "width")
             
            # Calculate max content width in visible rows
            max_visible_width = 0
            for row in page_data:
                if col_idx < len(row) and row[col_idx] is not None:
                    cell_content = str(row[col_idx])
                    content_width = len(cell_content) * 10 + 40  # 10px per char + padding
                    max_visible_width = max(max_visible_width, content_width)
             
            # Only expand column if visible content is wider
            # This prevents columns from shrinking unexpectedly
            if max_visible_width > current_width:
                # Get absolute minimum for this column type
                col_lower = col_name.lower()
                if "sku" in col_lower or "stock keeping unit" in col_lower:
                    abs_min = 100
                elif any(keyword in col_lower for keyword in ["name", "chemical", "item"]):
                    abs_min = 120
                elif any(keyword in col_lower for keyword in ["unit"]):
                    abs_min = 80
                elif any(keyword in col_lower for keyword in ["inward", "issue", "total", "closing", "minimum", "maximum", "quantity"]):
                    abs_min = 80
                else:
                    abs_min = 100
                 
                # Apply new width with constraints
                new_width = max(max_visible_width, abs_min)
                new_width = min(new_width, 1200)  # Cap at 1200px
                self.column(col_name, width=new_width)
     
    def set_data(self, data: List[List[Any]]):
        """Set table data and automatically adjust column widths based on content"""
        self._all_data = data
        self._filtered_data = data.copy()
        self.current_page = 0
        self._adjust_column_widths()  # Auto-adjust BEFORE refresh for better performance
        self.refresh()
        self._trigger_callback("data_loaded", len(data))
     
    def set_data_with_tags(self, data: List[List[Any]], tags: Optional[List[str]] = None):
        """Set table data with custom row tags and auto-adjust column widths"""
        self._all_data = data
        self._filtered_data = data.copy()
        self.current_page = 0
        self._adjust_column_widths()  # Auto-adjust BEFORE refresh
        self.refresh_with_tags(tags)
        self._trigger_callback("data_loaded", len(data))
     
    def _adjust_column_widths(self):
        """Adjust column widths dynamically based on actual content (respects user adjustments)"""
        if not self._all_data or not self.columns:
            return
         
        # Absolute minimum widths to prevent columns from being too narrow
        absolute_min_widths = {
            "sku": 100,
            "name": 120,
            "unit": 80,
            "numeric": 80,
            "default": 100
        }
         
        for col_idx, col_name in enumerate(self.columns):
            # Skip if user has manually adjusted this column
            if col_name in self._user_adjusted_widths:
                continue
             
            # Determine column type for absolute minimum
            col_lower = col_name.lower()
            if "sku" in col_lower or "stock keeping unit" in col_lower:
                abs_min_width = absolute_min_widths["sku"]
            elif any(keyword in col_lower for keyword in ["name", "chemical", "item"]):
                abs_min_width = absolute_min_widths["name"]
            elif any(keyword in col_lower for keyword in ["unit"]):
                abs_min_width = absolute_min_widths["unit"]
            elif any(keyword in col_lower for keyword in ["inward", "issue", "total", "closing", "minimum", "maximum", "quantity"]):
                abs_min_width = absolute_min_widths["numeric"]
            else:
                abs_min_width = absolute_min_widths["default"]
             
            # Start with header width calculation
            header_text = str(col_name)
            # Account for multi-line headers (split by spaces/newlines)
            header_lines = header_text.replace('\n', ' ').split(' ')
            max_header_line = max([len(line) for line in header_lines]) if header_lines else len(header_text)
            header_width = max_header_line * 10  # 10px per character for header
             
            # Calculate maximum content width from actual data
            max_content_width = header_width
             
            # Check ALL rows (not just sample) for accurate width calculation
            for row in self._all_data:
                if col_idx < len(row) and row[col_idx] is not None:
                    cell_content = str(row[col_idx])
                    # Calculate width based on character count (10px per char for 18pt font)
                    content_width = len(cell_content) * 10
                    max_content_width = max(max_content_width, content_width)
             
            # Add padding for better readability (20px on each side)
            final_width = max_content_width + 40
             
            # Apply absolute minimum width constraint
            final_width = max(final_width, abs_min_width)
             
            # Set reasonable maximum to prevent extremely wide columns (but allow large content)
            final_width = min(final_width, 1200)
             
            # Apply the calculated width with stretch disabled
            self.column(col_name, width=final_width, minwidth=abs_min_width, stretch=False)
    
    def reset_column_widths(self):
        """Reset all columns to default widths (clears user adjustments)"""
        self._user_adjusted_widths.clear()
        self.setup_columns()
        self._adjust_column_widths()
        logger.info("Column widths reset to defaults")
    
    def auto_fit_columns(self):
        """Auto-fit all columns to content width"""
        self._user_adjusted_widths.clear()
        self._adjust_column_widths()
        logger.info("Columns auto-fitted to content")
     
    def filter_data(self, filter_func: Callable[[List[Any]], bool]):
        """Filter table data"""
        self._filtered_data = [row for row in self._all_data if filter_func(row)]
        self.current_page = 0
        self.refresh()
        self._trigger_callback("filter", len(self._filtered_data))
     
    def clear_filter(self):
        """Clear all filters"""
        self._filtered_data = self._all_data.copy()
        self.current_page = 0
        self.refresh()
     
    def get_selected(self) -> Optional[List[Any]]:
        """Get selected row data"""
        selection = self.selection()
        if selection:
            values = self.item(selection[0])['values']
            if isinstance(values, list):
                return values
            elif values:
                return list(values)
        return []
     
    def next_page(self) -> bool:
        """Navigate to next page"""
        max_page = (len(self._filtered_data) - 1) // self.rows_per_page
        if self.current_page < max_page:
            self.current_page += 1
            self.refresh()
            return True
        return False
    
    def prev_page(self) -> bool:
        """Navigate to previous page"""
        if self.current_page > 0:
            self.current_page -= 1
            self.refresh()
            return True
        return False
    
    def get_page_info(self) -> Dict[str, int]:
        """Get pagination information"""
        total_pages = max(1, (len(self._filtered_data) - 1) // self.rows_per_page + 1)
        return {
            "current_page": self.current_page + 1,
            "total_pages": total_pages,
            "total_rows": len(self._filtered_data),
            "showing_start": self.current_page * self.rows_per_page + 1,
            "showing_end": min((self.current_page + 1) * self.rows_per_page, 
                             len(self._filtered_data))
        }
     
    def _trigger_callback(self, event: str, *args, **kwargs):
        """Trigger callback if available (stub for base component compatibility)"""
        pass
     
    # Geometry management overrides
    def pack(self, *args, **kwargs):
        """Override pack to pack the container frame instead"""
        self.container_frame.pack(*args, **kwargs)
     
    def grid(self, *args, **kwargs):
        """Override grid to grid the container frame instead"""
        self.container_frame.grid(*args, **kwargs)
     
    def place(self, *args, **kwargs):
        """Override place to place the container frame instead"""
        self.container_frame.place(*args, **kwargs)


# ============================================================================
# DROPDOWN COMPONENTS
# ============================================================================

class ScrollableDropdownMenu(ctk.CTkFrame):
    """Enhanced dropdown with search capability and scrolling for large lists"""
    
    def __init__(self, parent, values: Optional[List[str]] = None,
                 on_select: Optional[Callable] = None, 
                 max_height: int = 200,
                 **kwargs):
        super().__init__(parent, fg_color="transparent")
        
        self.values = values or []
        self.filtered_values = self.values.copy()
        self.on_select = on_select
        self.max_height = max_height
        self.is_open = False
        self._click_bind_id = None
        
        # Create the main button that acts as the dropdown trigger
        self.dropdown_button = ctk.CTkButton(
            self, 
            text="Select Option", 
            command=self.toggle_dropdown,
            **kwargs
        )
        self.dropdown_button.pack(fill="x", expand=True)
        
        # Create the dropdown frame as a borderless CTkToplevel overlay
        toplevel = parent.winfo_toplevel()
        self.dropdown_frame = ctk.CTkToplevel(toplevel)
        self.dropdown_frame.withdraw() # Hide by default
        self.dropdown_frame.overrideredirect(True) # Make it borderless
        self.dropdown_frame.transient(toplevel) # Prevent showing in OS taskbar
        
        # Search entry
        self.search_entry = ctk.CTkEntry(self.dropdown_frame, placeholder_text="Search...")
        self.search_entry.pack(fill="x", padx=5, pady=5)
        self.search_entry.bind("<KeyRelease>", self.on_search)
        # Bind escape key to close dropdown
        self.search_entry.bind("<Escape>", lambda e: self.close_dropdown())
        
        # Create scrollable frame for options
        self.options_frame = ctk.CTkScrollableFrame(self.dropdown_frame, height=self.max_height)
        self.options_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Create option buttons
        self.option_buttons = []
        self.create_option_buttons()
        
    def toggle_dropdown(self):
        """Toggle dropdown visibility"""
        if self.is_open:
            self.close_dropdown()
        else:
            self.open_dropdown()
            
    def open_dropdown(self):
        """Open the dropdown"""
        if self.is_open:
            return
            
        toplevel = self.winfo_toplevel()
        
        # Calculate coordinates relative to screen
        try:
            self.update_idletasks() # Force geometry updates
            root_x = self.dropdown_button.winfo_rootx()
            root_y = self.dropdown_button.winfo_rooty()
            btn_width = self.dropdown_button.winfo_width()
            btn_height = self.dropdown_button.winfo_height()
        except Exception:
            # Fallback if window is not mapped yet
            root_x = toplevel.winfo_x() + 100
            root_y = toplevel.winfo_y() + 100
            btn_width = 250
            btn_height = 30
            
        # Ensure minimum width
        width = max(btn_width, 250)
        dropdown_height = self.max_height + 50
        
        # Determine screen boundary and upwards/downwards opening
        screen_height = toplevel.winfo_screenheight()
        if root_y + btn_height + dropdown_height > screen_height and root_y - dropdown_height > 0:
            place_y = root_y - dropdown_height
        else:
            place_y = root_y + btn_height
            
        # Position the borderless CTkToplevel overlay
        self.dropdown_frame.geometry(f"{width}x{dropdown_height}+{root_x}+{place_y}")
        self.dropdown_frame.deiconify()
        self.dropdown_frame.lift()
        
        # Bind window click to close dropdown when clicking outside
        self._click_bind_id = toplevel.bind("<Button-1>", self.on_window_click, add="+")
        
        self.is_open = True
        self.search_entry.focus_set()
        
    def close_dropdown(self):
        """Close the dropdown"""
        if not self.is_open:
            return
            
        self.dropdown_frame.withdraw()
        self.is_open = False
        
        # Unbind window click event
        if self._click_bind_id:
            try:
                self.winfo_toplevel().unbind("<Button-1>", self._click_bind_id)
            except Exception:
                pass
            self._click_bind_id = None
            
    def on_window_click(self, event):
        """Close dropdown if user clicks outside of it"""
        if not self.is_open:
            return
            
        # Check if the clicked widget is a descendant of self.dropdown_frame or self
        widget = event.widget
        current = widget
        while current:
            if current == self.dropdown_frame or current == self:
                return # Click was inside dropdown or button
            current = current.master
            
        self.close_dropdown()
        
    def create_option_buttons(self):
        """Create buttons for each option"""
        # Clear existing buttons
        for widget in self.options_frame.winfo_children():
            widget.destroy()
        self.option_buttons.clear()
        
        # Create buttons for filtered values
        for value in self.filtered_values:
            button = ctk.CTkButton(
                self.options_frame,
                text=value,
                command=lambda v=value: self.select_option(v),
                fg_color="transparent",
                text_color=("black", "white"),
                hover_color=("#e0e0e0", "#333333"),
                anchor="w",
                width=300,  # Fixed width for consistency
                height=30
            )
            button.pack(fill="x", padx=2, pady=1)
            self.option_buttons.append(button)
            
    def on_search(self, event):
        """Filter options based on search term"""
        search_term = self.search_entry.get().lower()
        if not search_term:
            self.filtered_values = self.values.copy()
        else:
            self.filtered_values = [v for v in self.values if search_term in v.lower()]
        self.create_option_buttons()
        
    def select_option(self, value):
        """Handle option selection"""
        self.dropdown_button.configure(text=value)
        self.close_dropdown()
        if self.on_select:
            try:
                self.on_select(value)
            except Exception as e:
                logger.error(f"Dropdown select error: {e}")
                
    def set_values(self, values: List[str]):
        """Update dropdown values"""
        self.values = values
        self.filtered_values = values.copy()
        self.create_option_buttons()
        
    def get(self) -> str:
        """Get selected value"""
        text = self.dropdown_button.cget("text")
        return text if text != "Select Option" else ""
        
    def set(self, value: str):
        """Set selected value"""
        self.dropdown_button.configure(text=value)


class DropdownMenu(ctk.CTkComboBox, BaseComponent):
    """Enhanced dropdown with search capability"""
    
    def __init__(self, parent, values: Optional[List[str]] = None,
                 on_select: Optional[Callable] = None, **kwargs):
        BaseComponent.__init__(self)
        
        values = values or []
        ctk.CTkComboBox.__init__(self, parent, values=values, **kwargs)
        
        self._all_values = values
        self.on_select = on_select
        
        if on_select:
            self.bind("<<ComboboxSelected>>", self._handle_select)
    
    def _handle_select(self, event=None):
        """Handle selection"""
        if self.on_select:
            try:
                self.on_select(self.get())
            except Exception as e:
                logger.error(f"Dropdown select error: {e}")
        self.trigger_callback("select", self.get())
    
    def set_values(self, values: List[str]):
        """Update dropdown values"""
        self._all_values = values
        self.configure(values=values)
    
    def filter_values(self, search_term: str):
        """Filter values based on search"""
        if not search_term:
            self.configure(values=self._all_values)
        else:
            filtered = [v for v in self._all_values 
                       if search_term.lower() in v.lower()]
            self.configure(values=filtered)


# ============================================================================
# DATE PICKER COMPONENTS
# ============================================================================

class DatePicker(ctk.CTkFrame, BaseComponent):
    """Date picker with calendar support"""
    
    def __init__(self, parent, date_format: str = "%Y-%m-%d",
                 on_date_select: Optional[Callable] = None, **kwargs):
        BaseComponent.__init__(self)
        ctk.CTkFrame.__init__(self, parent, **kwargs)
        
        self.date_format = date_format
        self.selected_date = datetime.now()
        self.on_date_select = on_date_select
        
        self._build_ui()
    
    def _build_ui(self):
        """Build date picker UI"""
        # Date entry
        self.entry = ctk.CTkEntry(self, width=120)
        self.entry.pack(side="left", padx=(0, 5))
        self.entry.insert(0, self.selected_date.strftime(self.date_format))
        
        # Calendar button
        self.calendar_btn = ctk.CTkButton(
            self, text="📅", width=40, command=self._show_calendar
        )
        self.calendar_btn.pack(side="left", padx=2)
        
        # Today button
        self.today_btn = ctk.CTkButton(
            self, text="Today", width=60, command=self.set_today
        )
        self.today_btn.pack(side="left")
    
    def _show_calendar(self):
        """Show calendar dialog"""
        # Placeholder for calendar implementation
        logger.info("Calendar dialog would open here")
    
    def get_date(self) -> datetime:
        """Get selected date"""
        try:
            return datetime.strptime(self.entry.get(), self.date_format)
        except ValueError:
            return self.selected_date
    
    def set_date(self, date: Union[datetime, str]):
        """Set date value"""
        if isinstance(date, str):
            date = datetime.strptime(date, self.date_format)
        
        self.selected_date = date
        self.entry.delete(0, "end")
        self.entry.insert(0, date.strftime(self.date_format))
        
        if self.on_date_select:
            try:
                self.on_date_select(date)
            except Exception as e:
                logger.error(f"Date select error: {e}")
        
        self.trigger_callback("date_change", date)
    
    def set_today(self):
        """Set to today's date"""
        self.set_date(datetime.now())


# ============================================================================
# DIALOG COMPONENTS
# ============================================================================

class BaseDialog(ctk.CTkToplevel):
    """Base class for dialog windows"""
    
    def __init__(self, parent, title: str, width: int = 400, height: int = 150):
        super().__init__(parent)
        self.title(title)
        self.geometry(f"{width}x{height}")
        self.resizable(False, False)
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        # Center on parent
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - width) // 2
        y = parent.winfo_y() + (parent.winfo_height() - height) // 2
        self.geometry(f"+{x}+{y}")
        
        # For dialogs, we don't maximize them as they are designed to be small popup windows
        # Keeping the original behavior for dialogs since they serve a different purpose


class ConfirmDialog(BaseDialog):
    """Confirmation dialog with customizable buttons"""
    
    def __init__(self, parent, title: str = "Confirm", 
                 message: str = "Are you sure?",
                 message_type: MessageType = MessageType.QUESTION,
                 confirm_text: str = "Yes",
                 cancel_text: str = "No"):
        super().__init__(parent, title, 450, 180)
        
        self.result = False
        self._build_ui(message, message_type, confirm_text, cancel_text)
        
        # Keyboard shortcuts
        self.bind("<Return>", lambda e: self.confirm())
        self.bind("<Escape>", lambda e: self.cancel())
    
    def _build_ui(self, message: str, message_type: MessageType,
                  confirm_text: str, cancel_text: str):
        """Build dialog UI"""
        # Content frame
        content_frame = ctk.CTkFrame(self)
        content_frame.pack(pady=20, padx=20, fill="both", expand=True)
        
        # Icon
        icon_label = ctk.CTkLabel(content_frame, text=message_type.icon, 
                                  font=("Arial", 32))
        icon_label.pack(side="left", padx=10)
        
        # Message
        msg_label = ctk.CTkLabel(content_frame, text=message, 
                                wraplength=320, justify="left")
        msg_label.pack(side="left", padx=10, fill="both", expand=True)
        
        # Button frame
        btn_frame = ctk.CTkFrame(self)
        btn_frame.pack(pady=10, padx=20, fill="x")
        
        # Buttons
        theme = ConfigurationManager.get_theme()
        
        self.confirm_btn = ctk.CTkButton(
            btn_frame, text=confirm_text, command=self.confirm,
            fg_color=theme.success_color
        )
        self.confirm_btn.pack(side="right", padx=5)
        
        self.cancel_btn = ctk.CTkButton(
            btn_frame, text=cancel_text, command=self.cancel,
            fg_color=theme.error_color
        )
        self.cancel_btn.pack(side="right", padx=5)
    
    def confirm(self):
        """Confirm action"""
        self.result = True
        self.destroy()
    
    def cancel(self):
        """Cancel action"""
        self.result = False
        self.destroy()


class ProgressDialog(BaseDialog):
    """Progress indicator dialog"""
    
    def __init__(self, parent, title: str = "Processing...",
                 determinate: bool = False, cancelable: bool = False):
        super().__init__(parent, title, 400, 150)
        
        self.canceled = False
        self.determinate = determinate
        
        self._build_ui(title, cancelable)
    
    def _build_ui(self, title: str, cancelable: bool):
        """Build dialog UI"""
        # Title
        title_label = ctk.CTkLabel(self, text=title, font=("Arial", 14))
        title_label.pack(pady=20)
        
        # Progress bar
        mode = "determinate" if self.determinate else "indeterminate"
        self.progress_bar = ctk.CTkProgressBar(self, mode=mode)
        self.progress_bar.pack(pady=10, padx=30, fill="x")
        
        if self.determinate:
            self.progress_bar.set(0)
        else:
            self.progress_bar.start()
        
        # Status
        self.status_label = ctk.CTkLabel(self, text="", font=("Arial", 10))
        self.status_label.pack(pady=5)
        
        # Cancel button
        if cancelable:
            self.cancel_btn = ctk.CTkButton(self, text="Cancel", 
                                           command=self._cancel)
            self.cancel_btn.pack(pady=10)
    
    def update_progress(self, value: float, status: str = ""):
        """Update progress"""
        if self.determinate:
            self.progress_bar.set(value)
        if status:
            self.status_label.configure(text=status)
        self.update()
    
    def _cancel(self):
        """Handle cancellation"""
        self.canceled = True
        self.destroy()


# ============================================================================
# NOTIFICATION COMPONENTS
# ============================================================================

class NotificationToast(ctk.CTkFrame):
    """Modern toast notification"""
    
    def __init__(self, parent, message: str, 
                 message_type: MessageType = MessageType.INFO,
                 duration: int = 3000, position: str = "bottom"):
        super().__init__(parent, corner_radius=10)
        
        self.duration = duration
        self.position = position
        
        self._build_ui(message, message_type)
        
        # Auto-hide
        if duration > 0:
            self.after(duration, self.hide)
    
    def _build_ui(self, message: str, message_type: MessageType):
        """Build toast UI"""
        self.configure(fg_color=message_type.color)
        
        # Icon
        icon_label = ctk.CTkLabel(self, text=message_type.icon, 
                                  font=("Arial", 16))
        icon_label.pack(side="left", padx=(15, 5), pady=10)
        
        # Message
        msg_label = ctk.CTkLabel(self, text=message, 
                                text_color="white", 
                                wraplength=300)
        msg_label.pack(side="left", padx=(5, 15), pady=10)
        
        # Close button
        close_btn = ctk.CTkButton(self, text="✕", width=20, height=20,
                                 fg_color="transparent", 
                                 hover_color="gray",
                                 command=self.hide)
        close_btn.pack(side="right", padx=10)
    
    def show(self):
        """Show notification"""
        positions = {
            "bottom": (0.5, 0.95, "s"),
            "top": (0.5, 0.05, "n"),
            "center": (0.5, 0.5, "center")
        }
        x, y, anchor = positions.get(self.position, positions["bottom"])
        self.place(relx=x, rely=y, anchor=anchor)
        self.lift()
    
    def hide(self):
        """Hide notification"""
        self.place_forget()
        self.destroy()


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def show_toast(parent, message: str, 
               message_type: MessageType = MessageType.INFO,
               duration: int = 3000, position: str = "bottom") -> NotificationToast:
    """Show toast notification"""
    toast = NotificationToast(parent, message, message_type, duration, position)
    toast.show()
    return toast


def show_confirm(parent, message: str, title: str = "Confirm",
                message_type: MessageType = MessageType.QUESTION) -> bool:
    """Show confirmation dialog and return result"""
    dialog = ConfirmDialog(parent, title, message, message_type)
    parent.wait_window(dialog)
    return dialog.result


def show_progress(parent, title: str = "Processing...",
                 determinate: bool = False, 
                 cancelable: bool = False) -> ProgressDialog:
    """Show progress dialog"""
    return ProgressDialog(parent, title, determinate, cancelable)


class LargeInfoDialog(BaseDialog):
    """Custom premium success/information dialog with large fonts and custom sizes"""
    
    def __init__(self, parent, title: str, message: str, icon: str = "✅"):
        # Increased height to 380 to guarantee ample breathing room and prevent any clipping
        super().__init__(parent, title, width=520, height=380)
        
        # Single outer container to prevent clipping and manage layout perfectly
        container = ctk.CTkFrame(self)
        container.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Header / Icon Label
        icon_label = ctk.CTkLabel(container, text=icon, font=("Segoe UI Emoji", 48))
        icon_label.pack(pady=(15, 5))
        
        # Message Label with large font size and nice formatting
        msg_label = ctk.CTkLabel(
            container, 
            text=message, 
            font=("Arial", 15),
            justify="left",
            wraplength=460
        )
        msg_label.pack(pady=10, padx=25, fill="both", expand=True)
        
        # OK Button
        ok_btn = ctk.CTkButton(
            container, 
            text="OK", 
            command=self.destroy,
            font=("Arial", 14, "bold"),
            width=140,
            height=38
        )
        ok_btn.pack(pady=(10, 15))
        
        # Center and grab focus
        self.focus_force()
        self.bind("<Return>", lambda e: self.destroy())
        self.bind("<Escape>", lambda e: self.destroy())


# ============================================================================
# EXPORTS
# ============================================================================

__all__ = [
    # Enums
    'MessageType',
    'InputType',
    
    # Data Classes
    'ValidationResult',
    'ThemeConfig',
    
    # Utilities
    'show_toast',
    'show_confirm',
    'show_progress',
    
    # UI Components
    'StandardLabel',
    'StandardEntry',
    'StandardButton',
    'SearchBox',
    'DataTable',
    'DropdownMenu',
    'DatePicker',
    'ConfirmDialog',
    'ProgressDialog',
    'NotificationToast',
    'LargeInfoDialog',
    
    # Base Components
    'BaseComponent',
    'BaseDialog',
    
    # Managers
    'ConfigurationManager',
    'Validator'
]