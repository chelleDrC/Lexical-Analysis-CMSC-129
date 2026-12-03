"""Shared colors, typography, and rounded Tkinter surfaces for IOL Studio."""

import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk


COLORS = {
    "background": "#F2F6FC",
    "surface": "#FFFFFF",
    "editor": "#FBFDFF",
    "console": "#F8FAFE",
    "text": "#1E293B",
    "muted": "#64748B",
    "navy": "#173B70",
    "blue": "#2563EB",
    "blue_hover": "#1D4ED8",
    "blue_light": "#EAF2FF",
    "blue_lighter": "#F3F7FF",
    "border": "#D8E2F0",
    "success": "#16804A",
    "error": "#B42332",
    "warning": "#946200",
}

REQUESTED_FONT = "Lato"
FALLBACK_FONT = "Segoe UI"


def apply_theme(root):
    """Apply the shared blue palette and select Lato when it is installed."""
    try:
        families = {family.casefold() for family in tkfont.families(root)}
    except tk.TclError:
        families = set()

    family = REQUESTED_FONT if REQUESTED_FONT.casefold() in families else FALLBACK_FONT
    root._iol_font_family = family
    root.configure(background=COLORS["background"])
    root.option_add("*Font", (family, 10))

    style = ttk.Style(root)
    if "clam" in style.theme_names():
        style.theme_use("clam")

    style.configure(
        "TNotebook",
        background=COLORS["background"],
        borderwidth=0,
        tabmargins=(2, 2, 2, 0),
    )
    style.configure(
        "TNotebook.Tab",
        background=COLORS["blue_light"],
        foreground=COLORS["muted"],
        padding=(14, 8),
        borderwidth=0,
        font=(family, 10, "bold"),
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", COLORS["blue"]), ("active", "#DCE9FF")],
        foreground=[("selected", COLORS["surface"]), ("active", COLORS["navy"])],
    )
    style.configure("IOL.TPanedwindow", background=COLORS["background"])
    style.configure(
        "Treeview",
        background=COLORS["surface"],
        fieldbackground=COLORS["surface"],
        foreground=COLORS["text"],
        rowheight=30,
        borderwidth=0,
        font=(family, 10),
    )
    style.configure(
        "Treeview.Heading",
        background=COLORS["blue_light"],
        foreground=COLORS["navy"],
        relief="flat",
        padding=(8, 8),
        font=(family, 9, "bold"),
    )
    style.map(
        "Treeview",
        background=[("selected", "#DCE9FF")],
        foreground=[("selected", COLORS["navy"])],
    )
    style.configure(
        "IOL.Vertical.TScrollbar",
        background="#C7D6EA",
        troughcolor=COLORS["blue_lighter"],
        bordercolor=COLORS["blue_lighter"],
        arrowcolor=COLORS["navy"],
        relief="flat",
    )
    style.configure(
        "IOL.Horizontal.TScrollbar",
        background="#C7D6EA",
        troughcolor=COLORS["blue_lighter"],
        bordercolor=COLORS["blue_lighter"],
        arrowcolor=COLORS["navy"],
        relief="flat",
    )
    return family


def ui_font_family(widget):
    return getattr(widget._root(), "_iol_font_family", REQUESTED_FONT)


def _rounded_points(width, height, radius):
    radius = min(radius, width / 2, height / 2)
    return (
        radius, 0,
        width - radius, 0,
        width, 0,
        width, radius,
        width, height - radius,
        width, height,
        width - radius, height,
        radius, height,
        0, height,
        0, height - radius,
        0, radius,
        0, 0,
        radius, 0,
    )


class RoundedButton(tk.Canvas):
    """A keyboard-focusable canvas button with a rounded blue treatment."""

    VARIANTS = {
        "primary": (COLORS["blue"], COLORS["surface"], COLORS["blue_hover"]),
        "secondary": (COLORS["blue_light"], COLORS["navy"], "#DCE9FF"),
        "outline": (COLORS["surface"], COLORS["navy"], COLORS["blue_lighter"]),
    }

    def __init__(self, parent, text, command, variant="secondary", height=36):
        self.text = text
        self.command = command
        self.variant = variant
        self.hovered = False
        self.font = tkfont.Font(
            root=parent,
            family=ui_font_family(parent),
            size=9,
            weight="bold",
        )
        width = self.font.measure(text) + 32
        super().__init__(
            parent,
            width=width,
            height=height,
            background=COLORS["surface"],
            highlightthickness=0,
            borderwidth=0,
            takefocus=True,
            cursor="hand2",
        )
        self.bind("<Configure>", self._draw)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._invoke)
        self.bind("<Return>", self._invoke)
        self.bind("<space>", self._invoke)
        self.bind("<FocusIn>", self._draw)
        self.bind("<FocusOut>", self._draw)
        self._draw()

    def _draw(self, _event=None):
        self.delete("all")
        width = max(self.winfo_width(), int(self.cget("width")))
        height = max(self.winfo_height(), int(self.cget("height")))
        fill, foreground, hover_fill = self.VARIANTS[self.variant]
        if self.hovered:
            fill = hover_fill
        self.create_polygon(
            _rounded_points(width - 1, height - 1, 12),
            smooth=True,
            splinesteps=20,
            fill=fill,
            outline=COLORS["border"] if self.variant == "outline" else fill,
            width=1,
        )
        self.create_text(
            width / 2,
            height / 2,
            text=self.text,
            font=self.font,
            fill=foreground,
        )
        if self.focus_get() == self:
            self.create_polygon(
                _rounded_points(width - 5, height - 5, 10),
                smooth=True,
                splinesteps=20,
                fill="",
                outline=COLORS["blue"],
                width=1,
            )

    def _on_enter(self, _event=None):
        self.hovered = True
        self._draw()

    def _on_leave(self, _event=None):
        self.hovered = False
        self._draw()

    def _invoke(self, _event=None):
        self.command()
        return "break"


class RoundedCard(tk.Frame):
    """A padded frame whose canvas-drawn border has rounded corners."""

    def __init__(self, parent, radius=16, inset=6):
        super().__init__(parent, background=COLORS["background"], borderwidth=0)
        self.radius = radius
        self.inset = inset
        self.canvas = tk.Canvas(
            self,
            background=COLORS["background"],
            highlightthickness=0,
            borderwidth=0,
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self._shape = self.canvas.create_polygon(
            0, 0, 0, 0,
            fill=COLORS["surface"],
            outline=COLORS["border"],
            width=1,
            smooth=True,
            splinesteps=20,
        )
        self.content = tk.Frame(self.canvas, background=COLORS["surface"])
        self._window = self.canvas.create_window(
            inset, inset, anchor=tk.NW, window=self.content
        )
        self.canvas.bind("<Configure>", self._resize)

    def _resize(self, event):
        width = max(event.width - 1, 1)
        height = max(event.height - 1, 1)
        self.canvas.coords(self._shape, *_rounded_points(width, height, self.radius))
        self.canvas.coords(self._window, self.inset, self.inset)
        self.canvas.itemconfigure(
            self._window,
            width=max(width - self.inset * 2, 1),
            height=max(height - self.inset * 2, 1),
        )
        self.canvas.tag_lower(self._shape)
