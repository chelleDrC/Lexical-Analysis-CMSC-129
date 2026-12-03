"""
ui_console_panel.py (John Andrei Manalo)

Built-in console of the IDE: status messages, compile results (lexical,
syntax and static semantics errors with line numbers) and the program's
runtime output.
"""

import tkinter as tk
from tkinter import ttk

from ui_theme import COLORS, ui_font_family

CONSOLE_FONT = ("Consolas", 11)


class ConsolePanel(tk.Frame):

    def __init__(self, parent):
        super().__init__(parent, background=COLORS["surface"])
        scrollbar = ttk.Scrollbar(
            self,
            style="IOL.Vertical.TScrollbar",
        )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.text = tk.Text(self, height=9, state=tk.DISABLED, wrap=tk.WORD,
                            font=CONSOLE_FONT, padx=6, pady=4,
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
        scrollbar.config(command=self.text.yview)

        self.text.tag_configure("success", foreground=COLORS["success"])
        self.text.tag_configure("error", foreground=COLORS["error"])
        self.text.tag_configure("warning", foreground=COLORS["warning"])
        self.text.tag_configure("info", foreground=COLORS["muted"])
        self.text.tag_configure(
            "heading",
            font=(ui_font_family(self), 10, "bold"),
            foreground=COLORS["navy"],
        )
        self.text.tag_configure("output", foreground=COLORS["text"])
        self.text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    # ------------------------------------------------------------------
    # Basic writing
    # ------------------------------------------------------------------

    def clear(self):
        self.text.config(state=tk.NORMAL)
        self.text.delete("1.0", tk.END)
        self.text.config(state=tk.DISABLED)

    def write(self, text, tags="output"):
        """Adds text at the end of the console (it does not clear it)."""
        self.text.config(state=tk.NORMAL)
        self.text.insert(tk.END, text, tags)
        self.text.config(state=tk.DISABLED)
        self.text.see(tk.END)

    def get_text(self):
        return self.text.get("1.0", "end-1c")

    # ------------------------------------------------------------------
    # Lexical analysis result (kept from PE02)
    # ------------------------------------------------------------------

    def show_result(self, errors):
        """Replaces the console content with the lexical analysis result."""
        self.clear()
        self.write_lexical_result(errors)

    def write_lexical_result(self, errors):
        messages = self.build_messages(errors)
        if len(errors) == 0:
            self.write(messages[0] + "\n", "success")
        else:
            self.write(messages[0] + "\n", ("heading", "error"))
            for message in messages[1:]:
                self.write("  " + message + "\n", "error")

    @staticmethod
    def build_messages(errors):
        if len(errors) == 0:
            return ["Lexical analysis successful. No lexical errors found."]

        messages = [f"Lexical analysis failed. Found {len(errors)} lexical error(s):"]
        for error in errors:
            messages.append(f"ERR_LEX: unknown word '{error.lexeme}' at line {error.line}")
        return messages

    # ------------------------------------------------------------------
    # Full compile result
    # ------------------------------------------------------------------

    @staticmethod
    def build_syntax_messages(result):
        """Messages for the syntax and static semantics analysis."""
        if not result.parsed:
            return ["Syntax and static semantics analysis not done: fix the "
                    "lexical errors first."]
        errors = result.syntax_errors
        if not errors:
            return ["Syntax and static semantics analysis successful. No errors "
                    "found."]
        messages = [f"Syntax and static semantics analysis failed. Found "
                    f"{len(errors)} error(s):"]
        messages.extend(str(error) for error in errors)
        return messages

    def show_compile_result(self, result, file_name, for_execution=False):
        """
        Replaces the console content with the result of Compile Code.
        file_name is the name shown to the user, e.g. "test.iol".
        """
        self.clear()
        self.write(f"Compiling {file_name} ...\n\n", "heading")

        self.write_lexical_result(result.lex_result.errors)
        self.write(f"  Token stream saved to {result.token_file}\n", "info")

        messages = self.build_syntax_messages(result)
        if not result.parsed:
            self.write(messages[0] + "\n", "warning")
        elif len(messages) == 1:
            self.write(messages[0] + "\n", "success")
        else:
            self.write(messages[0] + "\n", ("heading", "error"))
            for message in messages[1:]:
                self.write("  " + message + "\n", "error")
        for warning in result.warnings:
            self.write(f"  {warning}\n", "warning")

        self.write("\n")
        if result.ok:
            self.write(self.success_message(file_name, for_execution) + "\n",
                       "success")
        else:
            self.write(f"{file_name} has {len(result.errors)} error(s). Fix "
                       f"them and compile again.\n", "error")

    @staticmethod
    def success_message(file_name, for_execution):
        """'test.iol compiled with no errors found. Program test will now be executed…'"""
        message = f"{file_name} compiled with no errors found."
        if for_execution:
            program_name = file_name.rsplit(".", 1)[0]
            message += f" Program {program_name} will now be executed…"
        return message

    # ------------------------------------------------------------------
    # Program execution
    # ------------------------------------------------------------------

    def start_execution(self):
        self.write("\n\nIOL Execution:\n\n", "heading")

    def end_execution(self, error=None):
        if error is None:
            self.write("\nProgram terminated successfully…\n", "success")
        else:
            self.write(f"\n{error}\n", "error")
            self.write("Program terminated with an error…\n", "error")
