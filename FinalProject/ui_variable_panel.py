"""
ui_variable_panel.py (Mark Jaily Pena)

Table of Variables Used for the IOL IDE.
Lists each declared variable once: its name, data type (INT or STR) and,
while the program runs, its current value.

Shared contract:
    MainWindow uses: VariablePanel(parent)
    MainWindow calls: show_variables(variables) after each compile
                      set_value(name, type, value) while the program runs
"""

import tkinter as tk
from tkinter import ttk

from ui_theme import COLORS, RoundedCard, ui_font_family


class VariablePanel(tk.Frame):
    """UI panel that displays the table of variables."""

    def __init__(self, parent):
        super().__init__(
            parent,
            background=COLORS["background"],
            borderwidth=0,
        )
        self.card = RoundedCard(self)
        self.card.pack(fill=tk.BOTH, expand=True)
        body = self.card.content

        heading = tk.Label(
            body,
            text="Table of Variables Used",
            anchor=tk.W,
            background=COLORS["surface"],
            foreground=COLORS["navy"],
            font=(ui_font_family(self), 11, "bold"),
            padx=12,
            pady=12,
        )
        heading.pack(fill=tk.X)
        tk.Frame(
            body,
            height=1,
            background=COLORS["border"],
        ).pack(fill=tk.X)

        table_area = tk.Frame(body, background=COLORS["surface"])
        table_area.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        self.scrollbar = ttk.Scrollbar(
            table_area,
            orient=tk.VERTICAL,
            style="IOL.Vertical.TScrollbar",
        )
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.table = ttk.Treeview(
            table_area,
            columns=("name", "type", "value"),
            show="headings",
            selectmode="browse",
            yscrollcommand=self.scrollbar.set,
        )
        self.scrollbar.config(command=self.table.yview)

        self.table.heading("name", text="Variable Name", anchor=tk.W)
        self.table.heading("type", text="Data Type", anchor=tk.CENTER)
        self.table.heading("value", text="Value", anchor=tk.W)

        self.table.column("name", width=112, minwidth=90, anchor=tk.W)
        self.table.column("type", width=74, minwidth=64, anchor=tk.CENTER)
        self.table.column("value", width=90, minwidth=64, anchor=tk.W)

        self.table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def show_variables(self, variables):
        """
        Replaces the table content with the given variables, each name once.

        Args:
            variables: List of Variable objects (each having .name and .type)
                       or iterable of (name, type) pairs.
        """
        self.clear()

        if not variables:
            return

        seen_names = set()
        for variable in variables:
            # Extract name and type from Variable object, dict, or tuple
            if hasattr(variable, "name") and hasattr(variable, "type"):
                var_name = variable.name
                var_type = variable.type
            elif isinstance(variable, dict):
                var_name = variable.get("name")
                var_type = variable.get("type")
            elif isinstance(variable, (list, tuple)) and len(variable) >= 2:
                var_name = variable[0]
                var_type = variable[1]
            else:
                continue

            # Ensure each identifier appears only once (no duplicates)
            if var_name and var_name not in seen_names:
                seen_names.add(var_name)
                self.table.insert("", tk.END, iid=var_name,
                                  values=(var_name, var_type, ""))

    def set_value(self, name, var_type, value):
        """Shows the current value of a variable (adds its row if missing)."""
        shown = f'"{value}"' if var_type == "STR" else str(value)
        if self.table.exists(name):
            self.table.item(name, values=(name, var_type, shown))
        else:
            self.table.insert("", tk.END, iid=name,
                              values=(name, var_type, shown))
        self.table.selection_set(name)
        self.table.see(name)

    def clear(self):
        """Clears all rows from the variable table."""
        for row in self.table.get_children():
            self.table.delete(row)

    def get_variables(self):
        """Returns the (name, type) pairs shown in the table, for the tests."""
        result = []
        for row_id in self.table.get_children():
            values = self.table.item(row_id, "values")
            if values:
                result.append((values[0], values[1]))
        return result

    def get_value(self, name):
        """Returns the value text shown for a variable ("" if none)."""
        if not self.table.exists(name):
            return None
        return self.table.item(name, "values")[2]

    def count(self):
        """Returns the number of unique variables currently in the table."""
        return len(self.table.get_children())
