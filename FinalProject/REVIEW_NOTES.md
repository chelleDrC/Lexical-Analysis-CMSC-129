# Final Project Review Notes: Assumptions to Double-Check

When the handout was unclear, we picked one reading and implemented it. Each
item says what is unclear, what the code does now, and where to change it.
Items marked ⚠ have the most impact on grading. Please reply on each of your
items: **keep** or **change**.

---

## Richelle De Arce: IDE and Program Flow (`main_window.py`, `ui_editor_panel.py`, `compiler.py`)

**R1. What "Save" does for a new file.** The handout says Save on new code
uses "a default filename". Right now **Save writes straight to `untitledN.iol`**
in the current folder, **without a dialog**, and the console shows the full
path. Save As always asks for a name. The other way to read it: Save on a new
file opens the Save dialog with `untitled1.iol` filled in. → `save_file()`

**R2. ⚠ Execute when the code is not compiled yet.** The handout says execution
"should work only after the source code ... has been compiled successfully".
Right now **Execute compiles first** when the code was not compiled or was
edited since, and runs only if there are no errors, so code with errors never
runs. The stricter reading: refuse and tell the user to press Compile first.
→ `execute_code()`

**R3. Keyboard shortcuts.** We picked: Compile = **F7** (also Ctrl+B), Show
Tokenized Code = **F8** (also Ctrl+T), Execute = **F5** (also Ctrl+R). Change
them in `SHORTCUTS`.

**R4. Layout.** This follows the handout picture: editor (top left), console
(bottom left) and Table of Variables Used (right). The PE02 Tokenized Code
panel is now a **second tab next to the Console**, and Show Tokenized Code
switches to it.

**R5. One editor tab.** The tab label is the file name, with `*` for unsaved
changes. Only one file is open at a time; New and Open ask to save first.

**R6. IDE name "IOL Studio"** (`IDE_NAME`). The handout once says "the
**FLOPOL** program". We think this is left over from an older spec and treated
it as IOL.

**R7. Tested with real key presses (Dec 2, 2026).** A script drove the real
window with Windows keyboard events, with Caps Lock off and on: New, Open,
Save, Save As, Compile, Show Tokenized Code, Execute, the BEG dialog, the
"Save changes?" prompt and Exit (43 checks, all pass). The Windows file
dialogs themselves were replaced by the script, so please still click through
Open and Save As once by hand. Two bugs were found and fixed: with Caps Lock
on, Ctrl+S opened Save As (and Ctrl+N/O/B/T/R did nothing), and files saved by
Notepad as "UTF-8 with BOM" gave a false lexical error on line 1. Both have
tests in `test_main_window.py`.

---

## Johnric Apolinario: Lexical Analysis (`lex_scanner.py`, `lex_data.py`, `ui_token_panel.py`)

**J1. Change to the PE02 scanner: ASCII only.** Python's `isalpha()` /
`isdigit()` also accept letters like `é` and digits like `²`. `INT café` was
accepted, and `²` would crash the parser (`int("²")`). The scanner now accepts
only `a-z A-Z 0-9`, following the EBNF. This is the only change to the PE02
scanner logic.

**J2. `.tkn` format is the same as PE02:** line N of the `.tkn` file has the
token names of line N of the code, blank lines kept. The parser relies on this
for line numbers. It is written next to the `.iol` file (`test.iol` →
`test.tkn`); for new unsaved code it is `untitledN.tkn` in the current folder.

**J3. Negative numbers are ERR_LEX** (`int → digit {digit}` has no minus sign),
so a program writes `SUB 0 3` instead. Underscores (`a_b`) are ERR_LEX too.

**J4. Wrong-case keywords are identifiers.** `print` is a valid IDENT for the
scanner, as in PE02. The parser then reports
`unknown statement 'print' ... did you mean PRINT?`.

**J5. Show Tokenized Code shows the `.tkn` file content** (token names per
line), not the PE02 list of `line: TYPE lexeme`. The old `show_tokens()` is
still there if you prefer that view.

---

## Mark Jaily Pena: Syntax and Static Semantics (`syn_parser.py`, `syn_data.py`, `ui_variable_panel.py`)

**M1. ⚠ "Input: generated token stream file".** The parser **does** read the
token names from the `.tkn` file. A `.tkn` file has no variable names or number
values (only `IDENT`/`INT_LIT`), so the parser also takes the Scanner's tokens,
matched by position, and checks that the two lists match. Please confirm this
reading. → `compiler.compile_code()`

**M2. `INT x IS <value>` accepts any numerical expression**, e.g.
`INT y IS ADD x 1`, not only a literal. The handout only says "value".

**M3. STR values.** There are no STR literals, so `STR s IS t` and
`INTO s IS t` are allowed only when `t` is a STR variable. Giving a STR a
number, or an INT a STR, is a type error.

**M4. ⚠ A lone expression as a statement** (a line with only `ADD 4 str`). The
handout's type-error example shows it alone, and it says the statements are
"the expressions and operations". So we **accept it with a Warning**. It is
still type-checked, so `ADD 4 str` gives the handout's exact "Incompatible
types ... [str]" message. The stricter reading makes it a syntax error. →
`parse_statement()`

**M5. Defining a variable twice is an error**, and so is using a variable
before the line that defines it.

**M6. Precedence/associativity.** In prefix notation the order is already
explicit (`ADD 1 MULT 2 3` = `1 + (2 * 3)`), so nothing extra is needed for
"C's precedence and associativity".

**M7. Error recovery.** After a syntax error, the parser skips to the next
statement keyword (INT, STR, INTO, BEG, PRINT, NEWLN, LOI) and continues, so all
errors are listed. An error inside the skipped part shows up only after the
first one is fixed.

**M8. ⚠ Lexical errors stop the compile** before syntax analysis, to avoid many
follow-on errors from ERR_LEX tokens. The handout says syntax analysis "follows
immediately after lexical analysis", which could mean it should always run.

**M9. Table of Variables Used now has a Value column** that updates while the
program runs. Name and Data Type are filled right after lexical analysis, as
the handout asks. The PE02 deduplication and tests are unchanged.

---

## John Andrei Manalo: Program Execution (`exe_interpreter.py`, `ui_console_panel.py`, samples, tests, `build.bat`)

**A1. ⚠ The handout's sample code does not match its sample run.** `test.iol`
in the handout has **no `BEG num`**, but the run shows `Input for num: 3`,
doubled 6 and squared 9. Run as written, the code prints 0 and 0. We kept the
handout code exactly in `test.iol` and added `test_with_input.iol`, with
`BEG num` after the second NEWLN plus one NEWLN. That version gives the
handout's output. Maybe ask the instructor which one they test with.

**A2. Console spacing.** The output of `test_with_input.iol` matches the
handout line by line, except the handout shows **one extra blank line before
`Input for num: 3`**, which no statement produces. Rules used: `PRINT` adds no
newline, `NEWLN` adds one, and each BEG echo (`Input for x: value`) is on its
own line.

**A3. Valid INT input.** We accept an optional sign and surrounding spaces
(`-5`, ` 12 `). Anything else (`abc`, `3.5`, empty) stops the program with a
type-mismatch error. A stricter reading would accept digits only.

**A4. STR input is kept exactly as typed**, trailing spaces included (needed
for `When doubled, the result is: 6`). Cancel in the BEG dialog stops the
program with a runtime error.

**A5. DIV and MOD follow C:** they truncate toward zero (`DIV -7 2` = -3,
`MOD -7 2` = -1). Division by zero stops the program with a runtime error.
There is no 32-bit overflow: Python integers have no limit.

**A6. Executable.** `build.bat` (PyInstaller 6.22, Python 3.13) builds
`dist\IOLStudio.exe` (about 10 MB). The `.exe` was tested with real key
presses: typing a program, Compile (F7), Show Tokenized Code (F8), Execute (F5)
with the BEG dialog (12 gave 144), Save (Ctrl+S wrote `untitled1.iol` and
`untitled1.tkn`), and closing. `dist\` is not in git: rebuild it with
`build.bat` on the laptop that makes the zip, and run it once before zipping.

**A7. ⚠ Zip name.** This is the **Final Project**, so the folder is
`FinalProject/`. The handout's example is `Bonifacio_Rizal_PE04` (surnames +
PE number), but there is no PE number for a final project, so we used
`Apolinario_DeArce_Manalo_Pena_FinalProject.zip`. Ask the instructor if they
want a different suffix.

**A8. Still to do for submission:** the 5-minute video and the zip. The formal documentation
(`DOCUMENTATION.pdf` / `.docx`) is done; each member should read their own
section (4.1 to 4.4).
