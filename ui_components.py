"""
UI Components - Reusable Custom Widgets
Daily Cash Report System
"""

import customtkinter as ctk
from config import COLORS
import tkinter as tk
from tkinter import ttk
from tkcalendar import Calendar
import datetime


class GradientFrame(ctk.CTkFrame):
    """A frame with a gradient-like appearance using layered frames."""

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.configure(
            fg_color=COLORS["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"]
        )


class StatCard(ctk.CTkFrame):
    """A dashboard statistics card widget."""

    def __init__(self, master, title, value, icon_text="", color=None, **kwargs):
        super().__init__(master, **kwargs)

        if color is None:
            color = COLORS["primary"]

        self.configure(
            fg_color=COLORS["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"]
        )

        # Inner padding frame
        inner = ctk.CTkFrame(self, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=16, pady=14)

        # Top row: icon + title
        top_frame = ctk.CTkFrame(inner, fg_color="transparent")
        top_frame.pack(fill="x", anchor="nw")

        # Icon circle
        if icon_text:
            icon_frame = ctk.CTkFrame(
                top_frame,
                width=36, height=36,
                corner_radius=8,
                fg_color=color
            )
            icon_frame.pack(side="left", padx=(0, 10))
            icon_frame.pack_propagate(False)

            icon_label = ctk.CTkLabel(
                icon_frame,
                text=icon_text,
                font=("Segoe UI Emoji", 16),
                text_color="white"
            )
            icon_label.place(relx=0.5, rely=0.5, anchor="center")

        # Title
        title_label = ctk.CTkLabel(
            top_frame,
            text=title,
            font=("Inter", 12),
            text_color=COLORS["text_secondary"]
        )
        title_label.pack(side="left", fill="x")

        # Value
        value_label = ctk.CTkLabel(
            inner,
            text=str(value),
            font=("Inter", 22, "bold"),
            text_color=COLORS["text_primary"],
            anchor="w"
        )
        value_label.pack(fill="x", pady=(8, 0), anchor="sw")

        self.value_label = value_label

    def update_value(self, new_value):
        """Update the displayed value."""
        self.value_label.configure(text=str(new_value))


class SidebarButton(ctk.CTkButton):
    """A styled sidebar navigation button."""

    def __init__(self, master, text, icon="", command=None, is_active=False, **kwargs):
        self._is_active = is_active

        fg = COLORS["primary"] if is_active else "transparent"
        hover = COLORS["primary_hover"] if is_active else COLORS["sidebar_hover"]
        text_color = "white" if is_active else COLORS["text_secondary"]

        display_text = f"  {icon}  {text}" if icon else f"  {text}"

        super().__init__(
            master,
            text=display_text,
            command=command,
            fg_color=fg,
            hover_color=hover,
            text_color=text_color,
            text_color_disabled=COLORS["text_muted"],
            font=("Inter", 13),
            anchor="w",
            height=42,
            corner_radius=8,
            **kwargs
        )

    def set_active(self, active):
        """Set the button's active state."""
        self._is_active = active
        if active:
            self.configure(
                fg_color=COLORS["primary"],
                hover_color=COLORS["primary_hover"],
                text_color="white"
            )
        else:
            self.configure(
                fg_color="transparent",
                hover_color=COLORS["sidebar_hover"],
                text_color=COLORS["text_secondary"]
            )


class StyledEntry(ctk.CTkEntry):
    """A styled text entry with consistent appearance."""

    def __init__(self, master, placeholder="", width=200, **kwargs):
        super().__init__(
            master,
            width=width,
            height=38,
            corner_radius=8,
            border_width=1,
            border_color=COLORS["border"],
            fg_color=COLORS["input_bg"],
            text_color=COLORS["text_primary"],
            placeholder_text_color=COLORS["text_muted"],
            placeholder_text=placeholder,
            font=("Inter", 12),
            **kwargs
        )


class StyledButton(ctk.CTkButton):
    """A styled button with consistent appearance."""

    def __init__(self, master, text, command=None, variant="primary", width=120, icon="", **kwargs):
        color_map = {
            "primary": (COLORS["primary"], COLORS["primary_hover"]),
            "secondary": (COLORS["secondary"], COLORS["secondary_hover"]),
            "danger": (COLORS["danger"], COLORS["danger_hover"]),
            "outline": ("transparent", COLORS["bg_light"]),
        }

        fg, hover = color_map.get(variant, color_map["primary"])
        text_color = "white"
        border_width = 1 if variant == "outline" else 0
        border_color = COLORS["border"] if variant == "outline" else None

        if variant == "outline":
            text_color = COLORS["text_primary"]

        display_text = f"{icon} {text}" if icon else text

        super().__init__(
            master,
            text=display_text,
            command=command,
            fg_color=fg,
            hover_color=hover,
            text_color=text_color,
            font=("Inter", 12, "bold"),
            height=38,
            width=width,
            corner_radius=8,
            border_width=border_width,
            border_color=border_color,
            **kwargs
        )


class StyledLabel(ctk.CTkLabel):
    """A styled label with consistent appearance."""

    def __init__(self, master, text, style="normal", **kwargs):
        font_map = {
            "title": ("Inter", 20, "bold"),
            "subtitle": ("Inter", 14),
            "heading": ("Inter", 16, "bold"),
            "normal": ("Inter", 12),
            "small": ("Inter", 10),
            "value": ("Inter", 14, "bold"),
        }

        color_map = {
            "title": COLORS["text_primary"],
            "subtitle": COLORS["text_secondary"],
            "heading": COLORS["text_primary"],
            "normal": COLORS["text_secondary"],
            "small": COLORS["text_muted"],
            "value": COLORS["text_primary"],
        }

        font = font_map.get(style, font_map["normal"])
        color = color_map.get(style, color_map["normal"])

        super().__init__(
            master,
            text=text,
            font=font,
            text_color=color,
            **kwargs
        )


class ScrollableReportFrame(ctk.CTkScrollableFrame):
    """A scrollable frame for displaying reports."""

    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=COLORS["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"],
            scrollbar_button_color=COLORS["bg_light"],
            scrollbar_button_hover_color=COLORS["primary"],
            **kwargs
        )


class DataTable(ctk.CTkFrame):
    """A custom data table widget using Tkinter Treeview."""

    def __init__(self, master, columns, column_widths=None, **kwargs):
        super().__init__(master, **kwargs)
        self.configure(fg_color=COLORS["bg_card"], corner_radius=12)

        self.columns = columns
        self._rows = []

        # Create Treeview with custom style
        style = ttk.Style()
        style.theme_use("default")

        style.configure("Custom.Treeview",
                         background=COLORS["bg_medium"],
                         foreground=COLORS["text_primary"],
                         fieldbackground=COLORS["bg_medium"],
                         borderwidth=0,
                         font=("Inter", 10),
                         rowheight=32)

        style.configure("Custom.Treeview.Heading",
                         background=COLORS["bg_dark"],
                         foreground=COLORS["text_primary"],
                         borderwidth=0,
                         font=("Inter", 10, "bold"),
                         relief="flat")

        style.map("Custom.Treeview",
                   background=[("selected", COLORS["table_selected"])],
                   foreground=[("selected", "white")])

        style.map("Custom.Treeview.Heading",
                   background=[("active", COLORS["bg_light"])])

        # Treeview
        tree_frame = ctk.CTkFrame(self, fg_color="transparent")
        tree_frame.pack(fill="both", expand=True, padx=2, pady=2)

        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            style="Custom.Treeview",
            selectmode="browse"
        )

        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)

        # Configure columns
        for i, col in enumerate(columns):
            width = 100
            if column_widths and i < len(column_widths):
                width = column_widths[i]
            self.tree.heading(col, text=col, anchor="w")
            self.tree.column(col, width=width, anchor="w")

    def insert_row(self, values, tags=None):
        """Insert a row into the table."""
        tag_list = tags if tags else ()
        item = self.tree.insert("", "end", values=values, tags=tag_list)
        self._rows.append(item)

        # Alternate row colors
        if len(self._rows) % 2 == 0:
            self.tree.tag_configure("even", background=COLORS["table_row_alt"])
            if not tags:
                self.tree.item(item, tags=("even",))

        return item

    def clear(self):
        """Clear all rows."""
        for item in self.tree.get_children():
            self.tree.delete(item)
        self._rows = []

    def get_selected(self):
        """Get the selected item."""
        selection = self.tree.selection()
        if selection:
            return self.tree.item(selection[0])
        return None

    def bind_select(self, callback):
        """Bind selection event."""
        self.tree.bind("<<TreeviewSelect>>", callback)


class ConfirmDialog(ctk.CTkToplevel):
    """A styled confirmation dialog."""

    def __init__(self, master, title="Confirm", message="Are you sure?",
                 confirm_text="Yes", cancel_text="No"):
        super().__init__(master)

        self.result = False

        self.title(title)
        self.geometry("400x200")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg_medium"])

        # Center the dialog
        self.transient(master)
        self.grab_set()

        # Content
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=24, pady=24)

        # Icon
        icon_label = ctk.CTkLabel(
            content, text="⚠️",
            font=("Segoe UI Emoji", 32)
        )
        icon_label.pack(pady=(0, 12))

        # Message
        msg_label = ctk.CTkLabel(
            content, text=message,
            font=("Inter", 13),
            text_color=COLORS["text_primary"],
            wraplength=340
        )
        msg_label.pack(pady=(0, 20))

        # Buttons
        btn_frame = ctk.CTkFrame(content, fg_color="transparent")
        btn_frame.pack(fill="x")

        cancel_btn = StyledButton(
            btn_frame, text=cancel_text,
            variant="outline", width=140,
            command=self._cancel
        )
        cancel_btn.pack(side="left", expand=True, padx=4)

        confirm_btn = StyledButton(
            btn_frame, text=confirm_text,
            variant="danger", width=140,
            command=self._confirm
        )
        confirm_btn.pack(side="right", expand=True, padx=4)

        self.wait_window()

    def _confirm(self):
        self.result = True
        self.destroy()

    def _cancel(self):
        self.result = False
        self.destroy()


class ToastNotification(ctk.CTkFrame):
    """A styled toast notification that appears briefly and disappears."""

    def __init__(self, master, title="Message", message="", msg_type="info", duration=3000):
        self.root = master.winfo_toplevel()
        
        color_map = {
            "info": COLORS["primary"],
            "success": COLORS["secondary"],
            "warning": COLORS["accent"],
            "error": COLORS["danger"]
        }
        
        bg_color = color_map.get(msg_type, color_map["info"])
        
        super().__init__(
            self.root,
            fg_color=COLORS["bg_card"],
            corner_radius=8,
            border_width=2,
            border_color=bg_color
        )
        
        self.pack_propagate(False)
        
        icon_map = {
            "info": "ℹ️",
            "success": "✅",
            "warning": "⚠️",
            "error": "❌"
        }
        
        inner = ctk.CTkFrame(self, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=16, pady=12)
        
        icon_label = ctk.CTkLabel(
            inner, text=icon_map.get(msg_type, "ℹ️"),
            font=("Segoe UI Emoji", 20)
        )
        icon_label.pack(side="left", padx=(0, 12))
        
        text_frame = ctk.CTkFrame(inner, fg_color="transparent")
        text_frame.pack(side="left", fill="x", expand=True)

        if title and title != "Message":
            ctk.CTkLabel(
                text_frame, text=title,
                font=("Inter", 12, "bold"),
                text_color=COLORS["text_primary"],
                anchor="w"
            ).pack(fill="x")
            
        ctk.CTkLabel(
            text_frame, text=message,
            font=("Inter", 11),
            text_color=COLORS["text_secondary"],
            wraplength=250,
            justify="left",
            anchor="w"
        ).pack(fill="x")

        # Dynamically size the toast based on text length
        self.update_idletasks()
        req_width = text_frame.winfo_reqwidth() + 80
        req_height = text_frame.winfo_reqheight() + 30
        
        self.configure(width=max(280, req_width), height=max(60, req_height))
        
        # Place it at the top right of the application window
        self.place(relx=0.98, rely=0.03, anchor="ne")
        
        # Schedule auto-destroy
        self.after(duration, self._destroy_toast)
        
        # Click to dismiss
        self.bind("<Button-1>", lambda e: self._destroy_toast())
        inner.bind("<Button-1>", lambda e: self._destroy_toast())
        text_frame.bind("<Button-1>", lambda e: self._destroy_toast())

    def _destroy_toast(self):
        try:
            self.destroy()
        except BaseException:
            pass


class TooltipLabel(ctk.CTkLabel):
    """A label that shows a tooltip on hover."""

    def __init__(self, master, text, tooltip_text="", **kwargs):
        super().__init__(master, text=text, **kwargs)
        self.tooltip_text = tooltip_text
        self._tooltip = None

        if tooltip_text:
            self.bind("<Enter>", self._show_tooltip)
            self.bind("<Leave>", self._hide_tooltip)

    def _show_tooltip(self, event):
        if self._tooltip:
            return
        x = self.winfo_rootx() + 20
        y = self.winfo_rooty() + 20
        self._tooltip = tk.Toplevel(self)
        self._tooltip.wm_overrideredirect(True)
        self._tooltip.wm_geometry(f"+{x}+{y}")

        label = tk.Label(
            self._tooltip,
            text=self.tooltip_text,
            bg="#1E293B",
            fg="#F8FAFC",
            font=("Inter", 10),
            padx=8, pady=4,
            relief="solid",
            borderwidth=1
        )
        label.pack()

    def _hide_tooltip(self, event):
        if self._tooltip:
            self._tooltip.destroy()
            self._tooltip = None


class DatePickerDialog(ctk.CTkToplevel):
    """A dialog to select a date using tkcalendar."""
    
    def __init__(self, master, initial_date=None):
        super().__init__(master)
        self.result = None
        self.title("Select Date")
        self.geometry("300x320")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg_medium"])
        self.attributes('-topmost', True)
        
        self.transient(master)
        self.grab_set()

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=10, pady=10)

        # Initialize calendar
        now = datetime.datetime.now()
        year = now.year
        month = now.month
        day = now.day
        if initial_date:
            try:
                from config import DATE_FORMAT
                dt = datetime.datetime.strptime(initial_date, DATE_FORMAT)
                year = dt.year
                month = dt.month
                day = dt.day
            except ValueError:
                pass

        self.cal = Calendar(content, selectmode='day', year=year, month=month, day=day,
                            date_pattern='y-mm-dd',
                            background=COLORS["primary"], disabledbackground=COLORS["bg_light"],
                            bordercolor=COLORS["border"], headersbackground=COLORS["bg_dark"],
                            normalbackground=COLORS["bg_card"], foreground="white", normalforeground=COLORS["text_primary"],
                            headersforeground="white")
        self.cal.pack(fill="both", expand=True, pady=(0, 15))

        btn = StyledButton(content, text="Select", command=self._select)
        btn.pack()

        self.wait_window()

    def _select(self):
        self.result = self.cal.get_date()
        self.destroy()


class MonthYearPickerDialog(ctk.CTkToplevel):
    """A dialog to select month and year."""
    
    def __init__(self, master):
        super().__init__(master)
        self.result = None
        self.title("Select Month & Year")
        self.geometry("300x230")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg_medium"])
        self.attributes('-topmost', True)
        
        self.transient(master)
        self.grab_set()
        
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=20)
        
        StyledLabel(content, text="Select Month for Report", style="heading").pack(pady=(0, 15))
        
        import calendar
        months = [calendar.month_name[i] for i in range(1, 13)]
        
        self.month_var = ctk.StringVar(value=calendar.month_name[datetime.datetime.now().month])
        ctk.CTkOptionMenu(
            content, variable=self.month_var, values=months,
            fg_color=COLORS["input_bg"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"]
        ).pack(pady=(0, 10))
        
        current_year = datetime.datetime.now().year
        years = [str(y) for y in range(current_year - 5, current_year + 2)]
        self.year_var = ctk.StringVar(value=str(current_year))
        ctk.CTkOptionMenu(
            content, variable=self.year_var, values=years,
            fg_color=COLORS["input_bg"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"]
        ).pack(pady=(0, 20))
        
        btn = StyledButton(content, text="Generate PDF", command=self._select, icon="📄")
        btn.pack()
        
        self.wait_window()
        
    def _select(self):
        import calendar
        month_name = self.month_var.get()
        month = list(calendar.month_name).index(month_name)
        year = int(self.year_var.get())
        self.result = (month, year)
        self.destroy()

