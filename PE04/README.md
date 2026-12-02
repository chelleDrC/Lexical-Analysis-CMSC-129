> [!WARNING]
> **Do not merge this branch into `main` yet.** It is the team's review branch for
> the Programming Project. Each member should first check their items in
> [`REVIEW_NOTES.md`](REVIEW_NOTES.md).

# PE04 IOL Studio (Programming Project)

Compiler and IDE for the **Integer-Oriented Language (IOL)**. It builds on the
PE02 lexical analyzer (`lex_scanner.py`, the panels and the `.tkn` writer) and
adds syntax analysis, static semantics (type checking) and program execution.
It uses Python 3 and only the standard library (Tkinter).

## Group Members & Work Distribution

| Member | Part | Files | Documentation |
|---|---|---|---|
| **Richelle De Arce** | **IDE and Program Flow**: window layout, menus, shortcuts, New/Open/Save/Save As, editor tab, compile pipeline and `.tkn` file | `main_window.py`, `ui_editor_panel.py`, `compiler.py` | `DOCUMENTATION_Member1.md` |
| **Johnric Apolinario** | **Lexical Analysis**: scanner, token data classes, Show Tokenized Code panel | `lex_scanner.py`, `lex_data.py`, `ui_token_panel.py` | `DOCUMENTATION_Member2.md` |
| **Mark Jaily Pena** | **Syntax and Static Semantics**: recursive descent parser, type checking, error messages, Table of Variables Used | `syn_parser.py`, `syn_data.py`, `ui_variable_panel.py` | `DOCUMENTATION_Member3.md` |
| **John Andrei Manalo** | **Program Execution**: interpreter, BEG runtime type check, console output, samples, tests, executable | `exe_interpreter.py`, `ui_console_panel.py`, `*.iol` samples, `test_*.py`, `build.bat` | `DOCUMENTATION_Member4.md` |

The class and method contract between the parts is in [`CONTRACT.md`](CONTRACT.md).
The group report draft is [`DOCUMENTATION.md`](DOCUMENTATION.md).

## File Structure

All program files sit together in the PE04 folder, next to the main program file.

```
PE04/
├── main_window.py         Richelle - IDE window, menus, shortcuts, main()
├── ui_editor_panel.py     Richelle - code editor (line numbers, colors)
├── compiler.py            Richelle - compile pipeline, .tkn write/read
├── lex_data.py            Johnric  - Token, LexError, Variable, LexResult
├── lex_scanner.py         Johnric  - lexical analyzer (from PE02)
├── ui_token_panel.py      Johnric  - Tokenized Code tab
├── syn_data.py            Mark     - CompileError and parse-tree classes
├── syn_parser.py          Mark     - recursive descent parser + type checks
├── ui_variable_panel.py   Mark     - Table of Variables Used
├── exe_interpreter.py     Andrei   - program execution
├── ui_console_panel.py    Andrei   - console (compile + runtime output)
├── test_lex_scanner.py    tests (from PE02)
├── test_ui_variable_panel.py
├── test_compiler.py       tests for .tkn, parser, type checks
├── test_interpreter.py    tests for execution
├── test.iol               handout sample code (exactly as in the PDF)
├── test_with_input.iol    handout sample + the missing BEG num
├── arithmetic.iol, error_*.iol   more samples
├── build.bat              builds dist\IOLStudio.exe
└── README.md, CONTRACT.md, DOCUMENTATION.md, REVIEW_NOTES.md
```

## Running

```bash
python main_window.py
```

| Action | Menu | Shortcut |
|---|---|---|
| New / Open file | File | Ctrl+N / Ctrl+O |
| Save / Save As | File | Ctrl+S / Ctrl+Shift+S |
| Compile Code | Run | **F7** or Ctrl+B |
| Show Tokenized Code | Run | **F8** or Ctrl+T |
| Execute Code | Run | **F5** or Ctrl+R |

## Tests

```bash
python -m unittest discover
```

## Building the Executable

Requires `pip install pyinstaller`, the same as PE02/PE03:

```cmd
build.bat
```

Output: `dist\IOLStudio.exe`

## Submission Archive

**`Apolinario_DeArce_Manalo_Pena_PE04.zip`**, which holds the project folder,
`dist\IOLStudio.exe`, the documentation (PDF/DOCX) and the 5-minute video.
