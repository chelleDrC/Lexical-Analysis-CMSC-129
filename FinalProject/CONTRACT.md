# Final Project Contract

All source files are in the same folder as `main_window.py`, with no subfolders.
`ui_theme.py` provides the shared UI palette, font selection, and rounded
surfaces used by the window panels.
File prefixes: `ui_` for window panels, `lex_` for lexical analysis, `syn_` for
syntax/static semantics, `exe_` for execution.

| Member | Files | Class / function | Called by MainWindow |
|---|---|---|---|
| Richelle De Arce | `main_window.py`, `ui_editor_panel.py`, `compiler.py` | `MainWindow`, `EditorPanel`, `compile_code()`, `run_lexical_analysis()` | `main()`, `get_text()`, `set_text()`, `mark_error_lines(lines)` |
| Johnric Apolinario | `lex_scanner.py`, `lex_data.py`, `ui_token_panel.py` | `Scanner`, `TokenPanel` | `analyze(source_code)` → `LexResult`; `show_token_stream(path, text)`, `show_tokens(tokens)` |
| Mark Jaily Pena | `syn_parser.py`, `syn_data.py`, `ui_variable_panel.py` | `parse(stream, tokens)`, `CompileError`, `VariablePanel` | `parse` is called by `compiler.compile_code`; `show_variables(variables)`, `set_value(name, type, value)` |
| John Andrei Manalo | `exe_interpreter.py`, `ui_console_panel.py` | `run_program(program, io)`, `IOLRuntimeError`, `ConsolePanel` | `show_compile_result(result, file_name, for_execution)`, `start_execution()`, `end_execution(error)`, `write(text, tags)` |

## Data passed between the parts

- `Scanner.analyze` returns `LexResult(tokens, errors, variables)`. Each `Token`
  has `type`, `lexeme` and `line`. Line numbers start at 1.
- `compiler.compile_code(code, source_path)` writes `<name>.tkn` next to the
  `.iol` file and reads it back for the parser. It returns a `CompileResult`
  with `lex_result`, `token_file`, `program`, `errors`, `warnings` and `ok`.
- `syn_parser.parse(stream, tokens)` takes the `(token name, line)` pairs from
  the `.tkn` file plus the Scanner's tokens (for the variable names and
  numbers). It returns `(Program, [CompileError])`.
- `run_program(program, io)` runs a `Program`. The `io` object has
  `write(text)`, `read_input(name, type)` (returns `None` on Cancel) and
  `variable_changed(name, type, value)`. It raises `IOLRuntimeError(line,
  message)` to stop the program.

## Rules

- GUI library: Tkinter (standard library). Each panel's constructor is
  `__init__(self, parent)`.
- UI chrome uses Lato when installed and Segoe UI otherwise; editor, console,
  and token content remain monospaced for readability.
- Each `show_...` method replaces the old content and does not append to it.
- Do not name any file `token.py`. It replaces Python's built-in `token` module
  and breaks the program.
