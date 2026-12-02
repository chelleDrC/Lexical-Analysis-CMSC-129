# CMSC 129: Principles of Compiler Design
## Programming Exercise 04: Custom Programming Language Implementation
### Group Documentation Report (DRAFT)

**Group members:** Johnric Apolinario, Richelle De Arce, John Andrei Manalo, Mark Jaily Peña

> Draft. Before submission: add screenshots where marked **[screenshot]**, fill
> in the member sections (`DOCUMENTATION_Member1-4.md`) and export to PDF.


## 1. Program Description

**IOL Studio** is a compiler and IDE for the **Integer-Oriented Language (IOL)**.
IOL has integer values, string input, prefix arithmetic, and input/output
commands. The program is written in Python using only the standard library
(Tkinter). It builds on our PE02 lexical analyzer.

The user writes or opens an `.iol` file in the editor and then:

1. **Compile Code (F7):** lexical analysis writes the token stream to
   `<name>.tkn`, then syntax analysis and static semantics read that file and
   report every error with its line number.
2. **Show Tokenized Code (F8):** shows the `.tkn` token stream.
3. **Execute Code (F5):** runs the program if it compiled with no errors. `BEG`
   asks for input in a pop-up dialog and checks its type at runtime.

**[screenshot of the IDE]**


## 2. Parts, Modules, and Functions

```
editor code ─► Scanner ─► <name>.tkn ─► Parser + type checks ─► parse tree ─► Interpreter
              lex_scanner   compiler.py   syn_parser.py           syn_data.py    exe_interpreter.py
                  │                            │                                     │
         lexical errors,              syntax and type errors               console output, BEG dialog,
         variable list                                                     runtime errors, variable values
```

| Part | Files | Purpose |
|---|---|---|
| IDE and program flow | `main_window.py`, `ui_editor_panel.py`, `compiler.py` | Window, menus, shortcuts, files, editor, compile pipeline, `.tkn` file |
| Lexical analysis | `lex_scanner.py`, `lex_data.py`, `ui_token_panel.py` | Tokens, lexical errors, variable list, tokenized code display |
| Syntax and static semantics | `syn_parser.py`, `syn_data.py`, `ui_variable_panel.py` | Recursive descent parser, type checking, parse tree, Table of Variables Used |
| Program execution | `exe_interpreter.py`, `ui_console_panel.py` | Running the parse tree, BEG runtime type check, console |

### 2.1 Lexical Analysis

| Token name | Lexemes |
|---|---|
| the keyword itself | `IOL LOI INT STR IS INTO BEG PRINT NEWLN ADD SUB MULT DIV MOD` (case-sensitive) |
| `INT_LIT` | `digit {digit}` |
| `IDENT` | `letter {letter \| digit}` |
| `ERR_LEX` | anything else, e.g. `-3`, `2name`, `a_b`, `"hi"` |

The `.tkn` file keeps the code's lines: `INT num IS 0` becomes `INT IDENT IS INT_LIT`.

### 2.2 Syntax Analysis and Static Semantics (Recursive Descent)

```
program     → IOL { statement } LOI
statement   → declaration | assignment | input | output | NEWLN
declaration → ( INT | STR ) IDENT [ IS expr ]
assignment  → INTO IDENT IS expr
input       → BEG IDENT
output      → PRINT expr
expr        → INT_LIT | IDENT | operator expr expr
operator    → ADD | SUB | MULT | DIV | MOD
```

Static checks: a variable is defined before use, a variable is not defined
twice, operations get two INT operands, and assigned values match the
variable's type. Example message from the handout case:

`Type error at line 5: Incompatible types found for the operation ADD: expected two numerical expressions but one given is not [str]`

### 2.3 Program Execution

| Statement | Behavior |
|---|---|
| `INT x` / `STR s` | default value 0 / "" (empty string) |
| `... IS e`, `INTO x IS e` | store the value of `e` |
| `BEG x` | pop-up dialog; echo `Input for x: value`; INT input must be an integer, otherwise a runtime error stops the program |
| `PRINT e` | print the value (no newline) |
| `NEWLN` | print a newline |

`DIV` / `MOD` follow C (truncation toward zero). Division by zero is a runtime
error.


## 3. User Manual

1. Run `python main_window.py` (or `IOLStudio.exe`).
2. **File → New File / Open File** (Ctrl+N / Ctrl+O). The editor tab shows the
   file name; `*` means unsaved changes.
3. **Save** (Ctrl+S) saves to the same file; new code gets the default name
   `untitledN.iol`. **Save As** (Ctrl+Shift+S) asks for a name.
4. **Run → Compile Code** (F7). The console lists the results, and error lines
   turn red in the editor. **[screenshot]**
5. **Run → Show Tokenized Code** (F8) opens the Tokenized Code tab. **[screenshot]**
6. **Run → Execute Code** (F5). Type each BEG input in the pop-up. The Table of
   Variables Used shows the values. **[screenshot]**
7. **Help → IOL Quick Reference** shows the language summary.


## 4. Work Distribution to Members

| Member | Part | Files |
|---|---|---|
| **Richelle De Arce** | IDE and program flow | `main_window.py`, `ui_editor_panel.py`, `compiler.py` |
| **Johnric Apolinario** | Lexical analysis | `lex_scanner.py`, `lex_data.py`, `ui_token_panel.py` |
| **Mark Jaily Peña** | Syntax analysis and static semantics | `syn_parser.py`, `syn_data.py`, `ui_variable_panel.py` |
| **John Andrei Manalo** | Program execution, tests, packaging | `exe_interpreter.py`, `ui_console_panel.py`, samples, `test_*.py`, `build.bat` |


## 5. Testing

`python -m unittest discover` runs 35 tests. They cover the PE02 scanner and
variable panel tests, the `.tkn` file, the handout's syntax and type error
examples, and the handout's sample run. The `error_*.iol` files show each kind
of error in the IDE.
