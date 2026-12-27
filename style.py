import json
import tkinter as tk
from pathlib import Path
from tkinter import ttk


# Ana renkler
BG_COLOR = "#F4F7FB"
SIDEBAR_COLOR = "#1F2937"
CARD_COLOR = "#FFFFFF"
PRIMARY_COLOR = "#2563EB"
PRIMARY_HOVER = "#1D4ED8"
SUCCESS_COLOR = "#16A34A"
WARNING_COLOR = "#F59E0B"
DANGER_COLOR = "#DC2626"
TEXT_COLOR = "#111827"
MUTED_TEXT = "#6B7280"
BORDER_COLOR = "#E5E7EB"

# Tema Ayarları ekranında seçilen tema, program açılırken uygulanır
THEME_PATH = Path(__file__).resolve().parent / "theme_config.json"

TEMALAR = {
    "Mavi": {},
    "Yesil": {"PRIMARY_COLOR": "#059669", "PRIMARY_HOVER": "#047857", "SIDEBAR_COLOR": "#064E3B"},
    "Mor": {"PRIMARY_COLOR": "#7C3AED", "PRIMARY_HOVER": "#6D28D9", "SIDEBAR_COLOR": "#2E1065"},
    "Koyu": {
        "BG_COLOR": "#111827",
        "SIDEBAR_COLOR": "#030712",
        "CARD_COLOR": "#1F2937",
        "TEXT_COLOR": "#F9FAFB",
        "MUTED_TEXT": "#D1D5DB",
        "BORDER_COLOR": "#374151",
    },
}


def tema_oku():
    try:
        with open(THEME_PATH, encoding="utf-8") as dosya:
            return json.load(dosya).get("tema", "Mavi")
    except (OSError, ValueError):
        return "Mavi"


globals().update(TEMALAR.get(tema_oku(), {}))


def center_window(window, width, height):
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()

    x = int((screen_width / 2) - (width / 2))
    y = int((screen_height / 2) - (height / 2))

    window.geometry(f"{width}x{height}+{x}+{y}")


def setup_treeview_style():
    style = ttk.Style()

    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    style.configure(
        "Treeview",
        background=CARD_COLOR,
        foreground=TEXT_COLOR,
        rowheight=30,
        fieldbackground=CARD_COLOR,
        font=("Arial", 10)
    )

    style.configure(
        "Treeview.Heading",
        background=PRIMARY_COLOR,
        foreground="white",
        font=("Arial", 10, "bold")
    )

    style.map(
        "Treeview",
        background=[("selected", PRIMARY_COLOR)],
        foreground=[("selected", "white")]
    )


def create_title(parent, text, subtitle=None):
    frame = tk.Frame(parent, bg=BG_COLOR)
    frame.pack(fill="x", pady=(10, 20))

    title = tk.Label(
        frame,
        text=text,
        bg=BG_COLOR,
        fg=TEXT_COLOR,
        font=("Arial", 22, "bold")
    )
    title.pack(anchor="w")

    if subtitle:
        sub = tk.Label(
            frame,
            text=subtitle,
            bg=BG_COLOR,
            fg=MUTED_TEXT,
            font=("Arial", 11)
        )
        sub.pack(anchor="w", pady=(4, 0))

    return frame


def create_button(parent, text, command, bg=PRIMARY_COLOR, fg="white", width=22):
    button = tk.Button(
        parent,
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        activebackground=PRIMARY_HOVER,
        activeforeground="white",
        font=("Arial", 11, "bold"),
        width=width,
        height=2,
        bd=0,
        cursor="hand2"
    )
    return button


def create_small_button(parent, text, command, bg=PRIMARY_COLOR, fg="white", width=14):
    button = tk.Button(
        parent,
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        activebackground=PRIMARY_HOVER,
        activeforeground="white",
        font=("Arial", 10, "bold"),
        width=width,
        height=1,
        bd=0,
        cursor="hand2"
    )
    return button


def create_card(parent, bg=CARD_COLOR):
    card = tk.Frame(
        parent,
        bg=bg,
        highlightbackground=BORDER_COLOR,
        highlightthickness=1
    )
    return card