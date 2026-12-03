"""
main_window.py (Richelle De Arce)

IOL Studio: the IDE for the Integer-Oriented Language, and the program entry
point (main function).

Layout (same as the sample layout in the project handout):

    +---------------------------------------------------------------+
    | Menu: File / Edit / Run / Help  + toolbar                      |
    +------------------------------------------+--------------------+
    | Code editor (tab label = file name)      | Table of Variables |
    +------------------------------------------+ Used               |
    | Console | Tokenized Code                 |                    |
    +------------------------------------------+--------------------+
    | status bar                                                     |

Run:
    python main_window.py
"""

import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

import compiler
from exe_interpreter import IOLRuntimeError, run_program
from ui_console_panel import ConsolePanel
from ui_editor_panel import EditorPanel
from ui_token_panel import TokenPanel
from ui_variable_panel import VariablePanel
from ui_theme import (
    COLORS,
    RoundedButton,
    RoundedCard,
    apply_theme,
    ui_font_family,
)

IDE_NAME = "IOL Studio"
SOURCE_EXTENSION = ".iol"
IOL_FILE_TYPES = [("IOL source files", "*.iol"), ("All files", "*.*")]
DEFAULT_BASENAME = "untitled"

# action -> (key sequences, text shown in the menu)
# Letter keys are bound in both cases: with Caps Lock on, Tk reports Ctrl+S as
# <Control-S> and Ctrl+Shift+S as <Control-Shift-s>.
SHORTCUTS = {
    "new": (("<Control-n>", "<Control-N>"), "Ctrl+N"),
    "open": (("<Control-o>", "<Control-O>"), "Ctrl+O"),
    "save": (("<Control-s>", "<Control-S>"), "Ctrl+S"),
    "save_as": (("<Control-Shift-S>", "<Control-Shift-s>"), "Ctrl+Shift+S"),
    "compile": (("<F7>", "<Control-b>", "<Control-B>"), "F7 / Ctrl+B"),
    "tokens": (("<F8>", "<Control-t>", "<Control-T>"), "F8 / Ctrl+T"),
    "execute": (("<F5>", "<Control-r>", "<Control-R>"), "F5 / Ctrl+R"),
}

QUICK_REFERENCE = """IOL - Integer-Oriented Language (quick reference)

Program      IOL  ...statements...  LOI
Define       INT x        INT x IS expr        STR s
Assign       INTO x IS expr
Input        BEG x              (pop-up dialog)
Output       PRINT expr         (literal, variable or numerical expression)
New line     NEWLN
Expressions  prefix notation:  ADD a b  SUB a b  MULT a b  DIV a b  MOD a b
             e.g.  PRINT ADD 1 MULT 2 3   ->  1 + (2 * 3) = 7

Shortcuts    Compile Code         F7 / Ctrl+B
             Show Tokenized Code  F8 / Ctrl+T
             Execute Code         F5 / Ctrl+R
"""


class ConsoleIO:
    """Connects the interpreter to the console, BEG dialog and variable table."""

    def __init__(self, window):
        self.window = window

    def write(self, text):
        self.window.console_panel.write(text, "output")

    def read_input(self, name, data_type):
        self.window.root.update_idletasks()
        return simpledialog.askstring(f"BEG {name}",
                                      f"Input for {name} ({data_type}):",
                                      parent=self.window.root)

    def variable_changed(self, name, data_type, value):
        self.window.variable_panel.set_value(name, data_type, value)


class MainWindow:

    def __init__(self, root):
        self.root = root
        self.ui_font = apply_theme(root)
        self.root.geometry("1200x780")
        self.root.minsize(820, 520)

        # Path of the file in the editor. None for new code not saved yet.
        self.current_file = None
        # Folder used for the default filename and the file dialogs
        self.workspace = os.getcwd()
        self.untitled_name = self.next_untitled_name()

        # Result of the last compile, and the code it was made from
        self.last_result = None
        self.compiled_code = None   # code of the last compile WITHOUT errors
        self.lexed_code = None      # code of the last .tkn file written

        self.create_menu()
        self.create_toolbar()
        self.create_status_bar()
        self.create_main_area()
        self.bind_shortcuts()

        self.root.protocol("WM_DELETE_WINDOW", self.exit_program)
        self.update_titles()
        self.console_panel.write(
            f"Welcome to {IDE_NAME}. Write IOL code in the editor, then "
            f"Compile (F7) and Execute (F5).\n", "info")
        self.editor_panel.text.focus_set()

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def create_menu(self):
        menu_options = {
            "background": COLORS["surface"],
            "foreground": COLORS["text"],
            "activebackground": COLORS["blue_light"],
            "activeforeground": COLORS["navy"],
            "font": (self.ui_font, 10),
            "borderwidth": 0,
            "relief": tk.FLAT,
        }
        menubar = tk.Menu(self.root, **menu_options)

        file_menu = tk.Menu(menubar, tearoff=False, **menu_options)
        file_menu.add_command(label="New File", command=self.new_file,
                              accelerator=SHORTCUTS["new"][1])
        file_menu.add_command(label="Open File...", command=self.open_file,
                              accelerator=SHORTCUTS["open"][1])
        file_menu.add_separator()
        file_menu.add_command(label="Save", command=self.save_file,
                              accelerator=SHORTCUTS["save"][1])
        file_menu.add_command(label="Save As...", command=self.save_file_as,
                              accelerator=SHORTCUTS["save_as"][1])
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.exit_program)
        menubar.add_cascade(label="File", menu=file_menu)

        edit_menu = tk.Menu(menubar, tearoff=False, **menu_options)
        for label, event, keys in (("Undo", "<<Undo>>", "Ctrl+Z"),
                                   ("Redo", "<<Redo>>", "Ctrl+Y"),
                                   (None, None, None),
                                   ("Cut", "<<Cut>>", "Ctrl+X"),
                                   ("Copy", "<<Copy>>", "Ctrl+C"),
                                   ("Paste", "<<Paste>>", "Ctrl+V"),
                                   ("Select All", "<<SelectAll>>", "Ctrl+A")):
            if label is None:
                edit_menu.add_separator()
            else:
                edit_menu.add_command(label=label, accelerator=keys,
                                      command=lambda e=event: self.edit(e))
        menubar.add_cascade(label="Edit", menu=edit_menu)

        run_menu = tk.Menu(menubar, tearoff=False, **menu_options)
        run_menu.add_command(label="Compile Code", command=self.compile_code,
                             accelerator=SHORTCUTS["compile"][1])
        run_menu.add_command(label="Show Tokenized Code",
                             command=self.show_tokenized_code,
                             accelerator=SHORTCUTS["tokens"][1])
        run_menu.add_separator()
        run_menu.add_command(label="Execute Code", command=self.execute_code,
                             accelerator=SHORTCUTS["execute"][1])
        menubar.add_cascade(label="Run", menu=run_menu)

        help_menu = tk.Menu(menubar, tearoff=False, **menu_options)
        help_menu.add_command(label="IOL Quick Reference",
                              command=self.show_quick_reference)
        help_menu.add_command(label=f"About {IDE_NAME}", command=self.show_about)
        menubar.add_cascade(label="Help", menu=help_menu)

        self.root.config(menu=menubar)

    def create_toolbar(self):
        toolbar = tk.Frame(
            self.root,
            background=COLORS["surface"],
            padx=12,
            pady=9,
            highlightthickness=1,
            highlightbackground=COLORS["border"],
        )
        toolbar.pack(side=tk.TOP, fill=tk.X)
        tk.Label(
            toolbar,
            text="IOL Studio",
            font=(self.ui_font, 14, "bold"),
            foreground=COLORS["navy"],
            background=COLORS["surface"],
        ).pack(side=tk.LEFT, padx=(2, 14))
        tk.Frame(
            toolbar,
            width=1,
            height=28,
            background=COLORS["border"],
        ).pack(side=tk.LEFT, padx=(0, 10))

        buttons = (
            ("New File", self.new_file, "secondary"),
            ("Open File", self.open_file, "secondary"),
            ("Save", self.save_file, "secondary"),
            ("Save As", self.save_file_as, "outline"),
            ("Compile (F7)", self.compile_code, "primary"),
            ("Tokens (F8)", self.show_tokenized_code, "secondary"),
            ("Run (F5)", self.execute_code, "primary"),
        )
        for text, command, variant in buttons:
            RoundedButton(
                toolbar, text=text, command=command, variant=variant
            ).pack(side=tk.LEFT, padx=4)

    def create_status_bar(self):
        status = tk.Frame(
            self.root,
            background=COLORS["blue_light"],
            highlightthickness=1,
            highlightbackground=COLORS["border"],
        )
        status.pack(side=tk.BOTTOM, fill=tk.X)
        label_options = {
            "background": COLORS["blue_light"],
            "foreground": COLORS["navy"],
            "font": (self.ui_font, 9),
            "pady": 5,
        }
        self.status_bar = tk.Label(
            status, text=" Ready", anchor=tk.W, **label_options
        )
        self.status_bar.pack(side=tk.LEFT)
        self.cursor_label = tk.Label(
            status, text="Ln 1, Col 1 ", anchor=tk.E, **label_options
        )
        self.cursor_label.pack(side=tk.RIGHT)

    def create_main_area(self):
        main_area = ttk.PanedWindow(
            self.root,
            orient=tk.HORIZONTAL,
            style="IOL.TPanedwindow",
        )
        main_area.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        left_side = ttk.PanedWindow(
            main_area,
            orient=tk.VERTICAL,
            style="IOL.TPanedwindow",
        )

        # Code editor in a tab labelled with the file name
        self.editor_card = RoundedCard(left_side)
        self.editor_tabs = ttk.Notebook(self.editor_card.content)
        self.editor_tabs.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        self.editor_panel = EditorPanel(self.editor_tabs,
                                        on_change=self.editor_changed)
        self.editor_tabs.add(self.editor_panel, text="")
        self.editor_panel.text.bind("<<Modified>>",
                                    lambda event: self.update_titles())

        # Console and tokenized code share the bottom area
        self.output_card = RoundedCard(left_side)
        self.output_tabs = ttk.Notebook(self.output_card.content)
        self.output_tabs.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        self.console_panel = ConsolePanel(self.output_tabs)
        self.token_panel = TokenPanel(self.output_tabs)
        self.output_tabs.add(self.console_panel, text="  Console  ")
        self.output_tabs.add(self.token_panel, text="  Tokenized Code  ")

        left_side.add(self.editor_card, weight=3)
        left_side.add(self.output_card, weight=2)

        self.variable_panel = VariablePanel(main_area)

        main_area.add(left_side, weight=4)
        main_area.add(self.variable_panel, weight=1)

        # Start with the editor taking about 60% of the height
        def place_divider():
            left_side.update_idletasks()
            left_side.sashpos(0, int(left_side.winfo_height() * 0.6))
        self.root.after(50, place_divider)

        def place_main_divider():
            main_area.update_idletasks()
            main_area.sashpos(0, int(main_area.winfo_width() * 0.72))
        self.root.after(50, place_main_divider)

    def bind_shortcuts(self):
        actions = {"new": self.new_file, "open": self.open_file,
                   "save": self.save_file, "save_as": self.save_file_as,
                   "compile": self.compile_code,
                   "tokens": self.show_tokenized_code,
                   "execute": self.execute_code}
        for action, (sequences, _) in SHORTCUTS.items():
            for sequence in sequences:
                handler = self.shortcut_handler(actions[action])
                # Also bound on the editor itself, so the text box's own key
                # bindings (Ctrl+T = swap letters, Ctrl+O = new line) do not
                # run as well.
                self.editor_panel.text.bind(sequence, handler)
                self.root.bind_all(sequence, handler)

    @staticmethod
    def shortcut_handler(action):
        def handler(_event=None):
            action()
            return "break"
        return handler

    # ------------------------------------------------------------------
    # Titles and status
    # ------------------------------------------------------------------

    def display_name(self):
        """File name shown in the tab and the title bar."""
        if self.current_file:
            return os.path.basename(self.current_file)
        return self.untitled_name

    def update_titles(self):
        star = "*" if self.editor_panel.is_modified() else ""
        self.editor_tabs.tab(self.editor_panel,
                             text=f"  {self.display_name()}{star}  ")
        self.root.title(f"{IDE_NAME} - {self.display_name()}{star}")

    def set_status(self, message):
        self.status_bar.config(text=" " + message)

    def editor_changed(self):
        line, column = self.editor_panel.cursor_position()
        self.cursor_label.config(text=f"Ln {line}, Col {column} ")

    def edit(self, virtual_event):
        self.editor_panel.text.focus_set()
        self.editor_panel.text.event_generate(virtual_event)
        self.editor_panel.changed()

    # ------------------------------------------------------------------
    # File menu
    # ------------------------------------------------------------------

    def next_untitled_name(self):
        """untitled1.iol, untitled2.iol, ... (one that does not exist yet)."""
        number = 1
        while os.path.exists(os.path.join(
                self.workspace, f"{DEFAULT_BASENAME}{number}{SOURCE_EXTENSION}")):
            number += 1
        return f"{DEFAULT_BASENAME}{number}{SOURCE_EXTENSION}"

    def confirm_discard(self):
        """Asks to save unsaved changes. Returns False if the user cancels."""
        if not self.editor_panel.is_modified():
            return True
        answer = messagebox.askyesnocancel(
            IDE_NAME, f"Save changes to {self.display_name()}?",
            parent=self.root)
        if answer is None:
            return False
        if answer:
            return self.save_file()
        return True

    def reset_results(self):
        self.last_result = None
        self.compiled_code = None
        self.lexed_code = None
        self.variable_panel.clear()
        self.token_panel.show_tokens([])

    def new_file(self):
        if not self.confirm_discard():
            return
        self.current_file = None
        self.untitled_name = self.next_untitled_name()
        self.editor_panel.clear()
        self.reset_results()
        self.update_titles()
        self.set_status(f"New file {self.untitled_name}")

    def open_file(self):
        if not self.confirm_discard():
            return
        path = filedialog.askopenfilename(
            parent=self.root, title="Open File", filetypes=IOL_FILE_TYPES,
            initialdir=self.workspace)
        if not path:
            return  # user cancelled
        try:
            # utf-8-sig also reads files that Notepad saved as "UTF-8 with
            # BOM"; the BOM would otherwise be an invisible ERR_LEX character.
            with open(path, "r", encoding="utf-8-sig") as file:
                content = file.read()
        except (OSError, UnicodeDecodeError) as error:
            messagebox.showerror("Error", f"Unable to read file:\n{path}\n"
                                          f"{error}", parent=self.root)
            return

        self.current_file = os.path.normpath(os.path.abspath(path))
        self.workspace = os.path.dirname(self.current_file)
        self.editor_panel.set_text(content)
        self.reset_results()
        self.update_titles()
        self.set_status(f"Opened {self.current_file}")

    def write_source_file(self, path):
        try:
            with open(path, "w", encoding="utf-8") as file:
                file.write(self.editor_panel.get_text())
        except OSError as error:
            messagebox.showerror("Error", f"Unable to save file:\n{path}\n"
                                          f"{error}", parent=self.root)
            return False
        self.current_file = os.path.normpath(os.path.abspath(path))
        self.workspace = os.path.dirname(self.current_file)
        self.editor_panel.set_modified(False)
        self.update_titles()
        self.set_status(f"Saved {self.current_file}")
        return True

    def save_file(self):
        """
        Save: to the same file if it was opened or saved before; new code is
        saved with the default filename (untitledN.iol) in the current folder.
        Returns True if saved.
        """
        if self.current_file:
            return self.write_source_file(self.current_file)

        path = os.path.join(self.workspace, self.untitled_name)
        if os.path.exists(path):  # never overwrite another file silently
            self.untitled_name = self.next_untitled_name()
            path = os.path.join(self.workspace, self.untitled_name)
        if not self.write_source_file(path):
            return False
        self.console_panel.write(
            f"Saved new code as {self.current_file} (default filename). Use "
            f"Save As to choose another name.\n", "info")
        return True

    def save_file_as(self):
        """Save As: to a new file whose name the user chooses."""
        path = filedialog.asksaveasfilename(
            parent=self.root, title="Save As", defaultextension=SOURCE_EXTENSION,
            filetypes=IOL_FILE_TYPES, initialdir=self.workspace,
            initialfile=self.display_name())
        if not path:
            return False
        if not path.lower().endswith(SOURCE_EXTENSION):
            path += SOURCE_EXTENSION
        return self.write_source_file(path)

    def exit_program(self):
        if self.confirm_discard():
            self.root.destroy()

    # ------------------------------------------------------------------
    # Run menu
    # ------------------------------------------------------------------

    def source_path(self):
        """The .iol path; the .tkn file is written next to it."""
        return self.current_file or os.path.join(self.workspace,
                                                 self.untitled_name)

    def compile_code(self, for_execution=False):
        """
        Compile Code: lexical analysis (.tkn file), then syntax analysis and
        static semantics. Returns True if there are no errors.
        """
        code = self.editor_panel.get_text()
        try:
            result = compiler.compile_code(code, self.source_path())
        except OSError as error:
            messagebox.showerror("Error", f"Unable to write the token file:\n"
                                          f"{error}", parent=self.root)
            return False

        self.last_result = result
        self.lexed_code = code
        self.compiled_code = code if result.ok else None

        self.output_tabs.select(self.console_panel)
        self.console_panel.show_compile_result(result, self.display_name(),
                                               for_execution)
        self.variable_panel.show_variables(result.lex_result.variables)
        self.token_panel.show_tokens([])  # cleared until Show Tokenized Code
        self.editor_panel.mark_error_lines(error.line for error in result.errors)

        if result.ok:
            self.set_status("Compiled with no errors. Token file: "
                            f"{result.token_file}")
        else:
            self.set_status(f"Compile failed: {len(result.errors)} error(s)")
        return result.ok

    def show_tokenized_code(self):
        """Show Tokenized Code: shows the .tkn token stream of the editor's code."""
        code = self.editor_panel.get_text()
        if self.last_result is None or self.lexed_code != code:
            # Not compiled yet, or edited since: run lexical analysis again.
            try:
                self.last_result = compiler.run_lexical_analysis(
                    code, self.source_path())
            except OSError as error:
                messagebox.showerror("Error", f"Unable to write the token "
                                              f"file:\n{error}", parent=self.root)
                return
            self.lexed_code = code
            self.compiled_code = None
            self.variable_panel.show_variables(
                self.last_result.lex_result.variables)

        try:
            with open(self.last_result.token_file, "r", encoding="utf-8") as file:
                stream_text = file.read()
        except OSError as error:
            messagebox.showerror("Error", f"Unable to read the token file:\n"
                                          f"{error}", parent=self.root)
            return
        self.token_panel.show_token_stream(self.last_result.token_file,
                                           stream_text)
        self.output_tabs.select(self.token_panel)
        self.set_status(f"Showing {self.last_result.token_file}")

    def execute_code(self):
        """
        Execute Code: runs the code only if it compiled with no errors. Code
        that was not compiled yet (or was edited since) is compiled first.
        """
        code = self.editor_panel.get_text()
        if self.compiled_code != code:
            if not self.compile_code(for_execution=True):
                self.console_panel.write("\nExecution cancelled: the code must "
                                         "compile with no errors first.\n",
                                         "error")
                return
        else:
            self.output_tabs.select(self.console_panel)
            self.console_panel.clear()
            self.console_panel.write(ConsolePanel.success_message(
                self.display_name(), True) + "\n", "success")

        self.variable_panel.show_variables(
            self.last_result.lex_result.variables)
        self.console_panel.start_execution()
        self.set_status("Running ...")
        try:
            run_program(self.last_result.program, ConsoleIO(self))
        except IOLRuntimeError as error:
            self.console_panel.end_execution(error)
            self.editor_panel.mark_error_lines([error.line])
            self.set_status("Program terminated with a runtime error")
            return
        except RecursionError:
            self.console_panel.end_execution("Runtime error: an expression "
                                             "is nested too deeply")
            self.set_status("Program terminated with a runtime error")
            return
        self.console_panel.end_execution()
        self.set_status("Program terminated successfully")

    # ------------------------------------------------------------------
    # Help menu
    # ------------------------------------------------------------------

    def show_quick_reference(self):
        window = tk.Toplevel(self.root)
        window.title(f"{IDE_NAME} - IOL Quick Reference")
        window.configure(background=COLORS["background"])
        text = tk.Text(
            window,
            width=76,
            height=19,
            font=(ui_font_family(window), 11),
            padx=10,
            pady=10,
            background=COLORS["surface"],
            foreground=COLORS["text"],
            insertbackground=COLORS["blue"],
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            highlightcolor=COLORS["blue"],
            borderwidth=0,
        )
        text.insert("1.0", QUICK_REFERENCE)
        text.config(state=tk.DISABLED)
        text.pack(fill=tk.BOTH, expand=True)

    def show_about(self):
        messagebox.showinfo(
            f"About {IDE_NAME}",
            f"{IDE_NAME}\nCompiler and IDE for the Integer-Oriented Language "
            f"(IOL)\n\nCMSC 129 Final Project\nApolinario, De Arce, "
            f"Manalo, Peña", parent=self.root)


def use_sharp_text_on_windows():
    """Avoids blurry text on Windows screens with display scaling."""
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass


def main():
    """Starts the program and opens the IDE."""
    use_sharp_text_on_windows()
    root = tk.Tk()
    MainWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
