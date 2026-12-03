"""
ui_editor_panel.py (Richelle De Arce)

Built-in code editor of the IDE: the text box with line numbers, keyword
coloring and red highlighting of the lines that have errors.
"""

import re
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk

from lex_scanner import KEYWORDS
from ui_theme import COLORS

EDITOR_FONT = ("Consolas", 12)
INT_LIT_PATTERN = re.compile(r"[0-9]+\Z")
IDENT_PATTERN = re.compile(r"[A-Za-z][A-Za-z0-9]*\Z")


class LineNumbers(tk.Canvas):
    """Gutter that shows the code line numbers on the left of the editor."""

    def __init__(self, parent, text_widget):
        super().__init__(parent, width=44, highlightthickness=0,
                         background=COLORS["blue_lighter"])
        self.text_widget = text_widget

    def redraw(self):
        self.delete("all")
        index = self.text_widget.index("@0,0")
        while True:
            info = self.text_widget.dlineinfo(index)
            if info is None:
                break
            self.create_text(38, info[1], anchor="ne",
                             fill=COLORS["muted"],
                             text=index.split(".")[0], font=EDITOR_FONT)
            index = self.text_widget.index(f"{index}+1line")
            if self.text_widget.compare(index, "==", "end"):
                break


class EditorPanel(tk.Frame):

    def __init__(self, parent, on_change=None):
        """on_change(): called after every edit or cursor move."""
        super().__init__(parent, background=COLORS["surface"])
        self.on_change = on_change
        self.highlight_job = None
        self.marked_text = None   # editor text when the error lines were marked

        self.text = tk.Text(self, font=EDITOR_FONT, undo=True, maxundo=-1,
                            wrap=tk.NONE, height=22, padx=6, pady=4,
                            relief=tk.FLAT,
                            background=COLORS["editor"],
                            foreground=COLORS["text"],
                            insertbackground=COLORS["blue"],
                            selectbackground="#CFE0FF",
                            selectforeground=COLORS["navy"],
                            highlightthickness=1,
                            highlightbackground=COLORS["border"],
                            highlightcolor=COLORS["blue"],
                            borderwidth=0)
        # A tab is 4 spaces wide
        tab_width = tkfont.Font(font=self.text.cget("font")).measure("    ")
        self.text.config(tabs=(tab_width,))
        self.line_numbers = LineNumbers(self, self.text)
        y_scroll = ttk.Scrollbar(
            self,
            command=self.text.yview,
            style="IOL.Vertical.TScrollbar",
        )
        x_scroll = ttk.Scrollbar(
            self,
            orient=tk.HORIZONTAL,
            command=self.text.xview,
            style="IOL.Horizontal.TScrollbar",
        )
        self.text.config(yscrollcommand=lambda *args: self.on_scroll(
            y_scroll, *args), xscrollcommand=x_scroll.set)

        self.line_numbers.grid(row=0, column=0, sticky="ns")
        self.text.grid(row=0, column=1, sticky="nsew")
        y_scroll.grid(row=0, column=2, sticky="ns")
        x_scroll.grid(row=1, column=1, sticky="ew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)

        self.text.tag_configure("keyword", foreground=COLORS["blue"],
                                font=EDITOR_FONT + ("bold",))
        self.text.tag_configure("number", foreground=COLORS["warning"])
        self.text.tag_configure("bad", foreground=COLORS["error"], underline=True)
        self.text.tag_configure("error_line", background="#FFF0F0")
        self.text.tag_raise("sel")

        for sequence in ("<KeyRelease>", "<ButtonRelease>", "<Configure>",
                         "<<Paste>>", "<<Cut>>", "<<Undo>>", "<<Redo>>"):
            self.text.bind(sequence, self.changed, add="+")

    # ------------------------------------------------------------------
    # Contract methods (used by MainWindow)
    # ------------------------------------------------------------------

    def get_text(self):
        """Returns the current text in the editor."""
        # "end-1c" leaves out the extra newline that Tkinter adds at the end
        return self.text.get("1.0", "end-1c")

    def set_text(self, content):
        """Replaces the editor content, clears undo history and 'modified'."""
        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", content)
        self.text.edit_reset()
        self.text.edit_modified(False)
        self.text.mark_set(tk.INSERT, "1.0")
        self.text.see("1.0")
        self.changed()

    def clear(self):
        self.set_text("")

    def is_modified(self):
        return bool(self.text.edit_modified())

    def set_modified(self, modified):
        self.text.edit_modified(modified)

    def cursor_position(self):
        line, column = self.text.index(tk.INSERT).split(".")
        return int(line), int(column) + 1

    def mark_error_lines(self, line_numbers):
        """Highlights the given code lines in red until the code is edited."""
        self.text.tag_remove("error_line", "1.0", tk.END)
        for line in line_numbers:
            self.text.tag_add("error_line", f"{line}.0", f"{line}.0 lineend+1c")
        self.marked_text = self.get_text()

    # ------------------------------------------------------------------
    # Events
    # ------------------------------------------------------------------

    def on_scroll(self, scrollbar, *args):
        scrollbar.set(*args)
        self.line_numbers.redraw()

    def changed(self, _event=None):
        self.line_numbers.redraw()
        if self.highlight_job is None:
            self.highlight_job = self.after(150, self.highlight)
        if self.on_change:
            self.on_change()

    def highlight(self):
        """Colors keywords and integer literals; underlines unknown words."""
        self.highlight_job = None
        for tag in ("keyword", "number", "bad"):
            self.text.tag_remove(tag, "1.0", tk.END)
        if self.get_text() != self.marked_text:   # edited since last compile
            self.text.tag_remove("error_line", "1.0", tk.END)

        for row, line in enumerate(self.get_text().split("\n"), start=1):
            for match in re.finditer(r"\S+", line):
                word = match.group()
                if word in KEYWORDS:
                    tag = "keyword"
                elif INT_LIT_PATTERN.match(word):
                    tag = "number"
                elif IDENT_PATTERN.match(word):
                    continue
                else:
                    tag = "bad"
                self.text.tag_add(tag, f"{row}.{match.start()}",
                                  f"{row}.{match.end()}")
        self.line_numbers.redraw()
