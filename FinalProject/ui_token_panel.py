"""
ui_token_panel.py (Johnric Apolinario)

Tokenized-code display for the IDE (Show Tokenized Code). Shows the token
stream from the .tkn file line by line, next to the code line it came from.
"""

import tkinter as tk
from tkinter import ttk

from ui_theme import COLORS, ui_font_family

TOKEN_FONT = ("Consolas", 11)


class TokenPanel(tk.Frame):

    def __init__(self, parent):
        super().__init__(parent, background=COLORS["surface"])

        scrollbar = ttk.Scrollbar(
            self,
            style="IOL.Vertical.TScrollbar",
        )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.text = tk.Text(self, state=tk.DISABLED, wrap=tk.NONE,
                            font=TOKEN_FONT, padx=6, pady=4,
                            yscrollcommand=scrollbar.set,
                            background=COLORS["console"],
                            foreground=COLORS["text"],
                            insertbackground=COLORS["blue"],
                            selectbackground="#CFE0FF",
                            selectforeground=COLORS["navy"],
                            relief=tk.FLAT,
                            highlightthickness=1,
                            highlightbackground=COLORS["border"],
                            highlightcolor=COLORS["blue"],
                            borderwidth=0)
        self.text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.text.yview)

        self.text.tag_configure("line_number", foreground=COLORS["muted"])
        self.text.tag_configure("token", foreground=COLORS["blue"])
        self.text.tag_configure("error", foreground=COLORS["error"])
        self.text.tag_configure(
            "heading",
            font=(ui_font_family(self), 10, "bold"),
            foreground=COLORS["navy"],
        )

    def show_tokens(self, tokens):
        """Lists every token: line number, token name and lexeme (PE02 view)."""
        self.text.config(state=tk.NORMAL)
        self.text.delete("1.0", tk.END)
        for token in tokens:
            tag = "error" if token.type == "ERR_LEX" else "token"
            self.text.insert(tk.END, f"{token.line}: ", "line_number")
            self.text.insert(tk.END, f"{token.type}  {token.lexeme}\n", tag)
        self.text.config(state=tk.DISABLED)

    def show_token_stream(self, token_file, stream_text):
        """Shows the .tkn file content with code line numbers."""
        self.text.config(state=tk.NORMAL)
        self.text.delete("1.0", tk.END)
        self.text.insert(tk.END, f"Token stream: {token_file}\n\n", "heading")

        lines = stream_text.splitlines()
        width = len(str(len(lines)))
        for number, line in enumerate(lines, start=1):
            tag = "error" if "ERR_LEX" in line.split() else "token"
            self.text.insert(tk.END, f"{number:>{width}} | ", "line_number")
            self.text.insert(tk.END, line + "\n", tag)
        self.text.config(state=tk.DISABLED)

    def get_text(self):
        return self.text.get("1.0", "end-1c")
