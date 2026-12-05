# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import ttk

LIGHT_THEME = {
    "name": "light",
    "bg_main": "#f1f5f9",         # Slate 100
    "bg_card": "#ffffff",         # White
    "bg_surface": "#f8fafc",      # Slate 50
    "bg_input": "#ffffff",
    "border": "#cbd5e1",          # Slate 300
    "text_primary": "#0f172a",    # Slate 900
    "text_secondary": "#334155",  # Slate 700
    "text_muted": "#64748b",      # Slate 500
    "accent": "#2563eb",          # Blue 600
    "accent_hover": "#1d4ed8",
    "success": "#059669",         # Emerald 600
    "success_hover": "#047857",
    "neutral": "#e2e8f0",         # Slate 200
    "neutral_hover": "#cbd5e1",
    "neutral_fg": "#1e293b",
    "curve": "#0284c7",           # Sky 600
    "exact": "#d97706",           # Amber 600
    "quiver": "#94a3b8",          # Slate 400
    "row_even": "#ffffff",
    "row_odd": "#f8fafc",
    "badge_step_bg": "#dbeafe",
    "badge_step_fg": "#1e40af",
    "badge_math_bg": "#fef3c7",
    "badge_math_fg": "#92400e",
    "badge_ok_bg": "#d1fae5",
    "badge_ok_fg": "#065f46",
    "badge_warn_bg": "#fee2e2",
    "badge_warn_fg": "#991b1b",
}

DARK_THEME = {
    "name": "dark",
    "bg_main": "#0f172a",         # Slate 900
    "bg_card": "#1e293b",         # Slate 800
    "bg_surface": "#0b1120",      # Slate 950
    "bg_input": "#0b1120",
    "border": "#334155",          # Slate 700
    "text_primary": "#f8fafc",    # Slate 50
    "text_secondary": "#cbd5e1",  # Slate 300
    "text_muted": "#94a3b8",      # Slate 400
    "accent": "#3b82f6",          # Blue 500
    "accent_hover": "#2563eb",
    "success": "#10b981",         # Emerald 500
    "success_hover": "#059669",
    "neutral": "#334155",         # Slate 700
    "neutral_hover": "#475569",
    "neutral_fg": "#f8fafc",
    "curve": "#38bdf8",           # Sky 400
    "exact": "#f59e0b",           # Amber 500
    "quiver": "#475569",          # Slate 600
    "row_even": "#0b1120",
    "row_odd": "#131c31",
    "badge_step_bg": "#1e3a8a",
    "badge_step_fg": "#bfdbfe",
    "badge_math_bg": "#78350f",
    "badge_math_fg": "#fde68a",
    "badge_ok_bg": "#064e3b",
    "badge_ok_fg": "#a7f3d0",
    "badge_warn_bg": "#7f1d1d",
    "badge_warn_fg": "#fecaca",
}


class ThemeManager:
    def __init__(self, initial: str = "light"):
        self.colors = dict(LIGHT_THEME if initial == "light" else DARK_THEME)

    def toggle(self) -> str:
        new_mode = "dark" if self.colors["name"] == "light" else "light"
        self.colors = dict(LIGHT_THEME if new_mode == "light" else DARK_THEME)
        return new_mode

    def apply_ttk(self, root: tk.Tk) -> None:
        c = self.colors
        style = ttk.Style(root)
        style.theme_use("clam")

        style.configure(
            "App.TCombobox",
            fieldbackground=c["bg_input"],
            background=c["neutral"],
            foreground=c["text_primary"],
            arrowcolor=c["text_primary"],
            bordercolor=c["border"],
            lightcolor=c["border"],
            darkcolor=c["border"],
            padding=5,
        )
        style.map(
            "App.TCombobox",
            fieldbackground=[("readonly", c["bg_input"])],
            foreground=[("readonly", c["text_primary"])],
            selectbackground=[("readonly", c["bg_input"])],
            selectforeground=[("readonly", c["text_primary"])],
        )
        root.option_add("*TCombobox*Listbox.background", c["bg_card"])
        root.option_add("*TCombobox*Listbox.foreground", c["text_primary"])
        root.option_add("*TCombobox*Listbox.selectBackground", c["accent"])
        root.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")
        root.option_add("*TCombobox*Listbox.font", ("Segoe UI", 9))

        style.configure(
            "App.Vertical.TScrollbar",
            background=c["neutral"],
            troughcolor=c["bg_surface"],
            bordercolor=c["bg_surface"],
            arrowcolor=c["text_muted"],
            relief="flat",
        )
        style.map("App.Vertical.TScrollbar", background=[("active", c["neutral_hover"])])

        # Notebook (Pestañas)
        style.configure(
            "App.TNotebook",
            background=c["bg_card"],
            borderwidth=0,
            tabmargins=[0, 0, 0, 0],
        )
        style.configure(
            "App.TNotebook.Tab",
            background=c["neutral"],
            foreground=c["text_secondary"],
            padding=[14, 6],
            font=("Segoe UI", 9, "bold"),
            borderwidth=0,
        )
        style.map(
            "App.TNotebook.Tab",
            background=[("selected", c["accent"])],
            foreground=[("selected", "#ffffff")],
        )

        # Treeview (Tabla Numérica)
        style.configure(
            "App.Treeview",
            background=c["row_even"],
            foreground=c["text_primary"],
            fieldbackground=c["row_even"],
            borderwidth=0,
            rowheight=25,
            font=("Segoe UI", 9),
        )
        style.configure(
            "App.Treeview.Heading",
            background=c["neutral"],
            foreground=c["text_primary"],
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padding=5,
        )
        style.map(
            "App.Treeview",
            background=[("selected", c["accent"])],
            foreground=[("selected", "#ffffff")],
        )
