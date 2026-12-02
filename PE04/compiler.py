"""
compiler.py (Richelle De Arce)

Compile pipeline used by MainWindow:

    1. Lexical analysis of the editor's code (Scanner, lex_scanner.py)
    2. Write the token stream to the .tkn file (same name and folder as the
       .iol file)
    3. If there are no lexical errors, syntax analysis and static semantics
       follow immediately, reading the token stream back from the .tkn file
       (syn_parser.py)
"""

import os

from lex_scanner import Scanner
from syn_data import LEXICAL, SYNTAX, CompileError
from syn_parser import parse

TOKEN_FILE_EXTENSION = ".tkn"


class CompileResult:
    """Everything produced by one Compile Code."""

    def __init__(self, lex_result, token_file):
        self.lex_result = lex_result    # LexResult from the Scanner
        self.token_file = token_file    # path of the .tkn file
        self.program = None             # syn_data.Program, None if not parsed
        self.parse_errors = []          # CompileError list (errors + warnings)
        self.parsed = False             # False when stopped by lexical errors

    @property
    def lexical_errors(self):
        """Lexical errors as CompileError, with the same message format."""
        return [CompileError(LEXICAL, error.line,
                             f"ERR_LEX: unknown word '{error.lexeme}'")
                for error in self.lex_result.errors]

    @property
    def syntax_errors(self):
        return [error for error in self.parse_errors if error.is_error]

    @property
    def warnings(self):
        return [error for error in self.parse_errors if not error.is_error]

    @property
    def errors(self):
        return self.lexical_errors + self.syntax_errors

    @property
    def ok(self):
        return self.parsed and not self.errors


def token_file_path(source_path):
    """sample.iol -> sample.tkn (same folder)."""
    return os.path.splitext(source_path)[0] + TOKEN_FILE_EXTENSION


def build_token_stream(tokens):
    """
    Converts the token list to text. Each lexeme is replaced by its token
    name, and tokens stay on the same line number as in the source code.

    Example: source line "INT num IS 0" becomes "INT IDENT IS INT_LIT".
    """
    lines = []  # each item is the list of token names on one line
    for token in tokens:
        # Add empty lines until the token's line exists, keeping blank lines
        while len(lines) < token.line:
            lines.append([])
        lines[token.line - 1].append(token.type)
    return "\n".join(" ".join(line_tokens) for line_tokens in lines) + "\n"


def write_token_file(tokens, path):
    with open(path, "w", encoding="utf-8") as file:
        file.write(build_token_stream(tokens))


def read_token_file(path):
    """Reads a .tkn file back as a list of (token name, line number)."""
    stream = []
    with open(path, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            for token_name in line.split():
                stream.append((token_name, line_number))
    return stream


def run_lexical_analysis(source_code, source_path):
    """Scanner + .tkn file. Raises OSError if the .tkn file cannot be written."""
    lex_result = Scanner().analyze(source_code)
    path = token_file_path(source_path)
    write_token_file(lex_result.tokens, path)
    return CompileResult(lex_result, path)


def compile_code(source_code, source_path):
    """Runs the whole compile. Raises OSError if the .tkn file cannot be written."""
    result = run_lexical_analysis(source_code, source_path)
    if result.lex_result.errors:
        return result  # syntax analysis needs a token stream with no ERR_LEX

    # Syntax analysis reads the generated token stream file.
    stream = read_token_file(result.token_file)
    if [name for name, _ in stream] != [t.type for t in result.lex_result.tokens]:
        result.parse_errors = [CompileError(
            SYNTAX, 1, f"the token file {result.token_file} does not match the "
                       f"code (was it changed?). Compile again.")]
        return result

    try:
        result.program, errors = parse(stream, result.lex_result.tokens)
    except RecursionError:
        errors = [CompileError(SYNTAX, 1, "an expression is nested too deeply")]
    result.parse_errors = sorted(errors, key=lambda error: error.line)
    result.parsed = True
    return result
