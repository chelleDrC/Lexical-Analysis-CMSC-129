"""Lexical analyzer for the official IOL language specification.

IOL (Integer-Oriented Language) is case-sensitive. Whitespace separates
lexemes, and the scanner returns one of the following token categories:

* the keyword itself, for reserved words such as ``INT`` and ``PRINT``
* ``IDENT`` for variable names
* ``INT_LIT`` for integer literals
* ``ERR_LEX`` for invalid lexemes

The scanner also collects variable declarations for the variables panel.
Syntax and semantic checks such as whether a variable was declared before
use belong to later compiler phases.
"""

from lex_data import LexError, LexResult, Token, Variable


# Only the ASCII letters and digits of the IOL EBNF count. Python's
# str.isalpha()/isdigit() also accept letters like "é" and digits like "²",
# which IOL does not allow (and int("²") would fail later).
LETTERS = frozenset("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
DIGITS = frozenset("0123456789")


def is_letter(character):
    return character in LETTERS


def is_digit(character):
    return character in DIGITS


KEYWORDS = {
    "IOL",
    "LOI",
    "INT",
    "STR",
    "INTO",
    "IS",
    "BEG",
    "PRINT",
    "NEWLN",
    "ADD",
    "SUB",
    "MULT",
    "DIV",
    "MOD",
}


class Scanner:
    """Scans IOL source code into tokens, errors, and variable declarations."""

    def analyze(self, source_code):
        tokens = []
        errors = []
        variables = []

        lines = source_code.splitlines()
        for line_number, line in enumerate(lines, start=1):
            position = 0

            while position < len(line):
                character = line[position]

                if character.isspace():
                    position += 1
                    continue

                if is_letter(character):
                    start = position
                    position += 1
                    while position < len(line) and (
                        is_letter(line[position]) or is_digit(line[position])
                    ):
                        position += 1

                    if position < len(line) and not line[position].isspace():
                        position = self._consume_invalid_lexeme(line, position)
                        lexeme = line[start:position]
                        self._record_error(tokens, errors, lexeme, line_number)
                        continue

                    lexeme = line[start:position]
                    token_type = lexeme if lexeme in KEYWORDS else "IDENT"
                    tokens.append(Token(token_type, lexeme, line_number))
                    continue

                if is_digit(character):
                    start = position
                    position += 1
                    while position < len(line) and is_digit(line[position]):
                        position += 1

                    # An identifier must begin with a letter. A digit
                    # immediately followed by letters is one invalid lexeme,
                    # not a valid integer followed by an identifier.
                    if position < len(line) and is_letter(line[position]):
                        while position < len(line) and (
                            is_letter(line[position]) or is_digit(line[position])
                        ):
                            position += 1
                        lexeme = line[start:position]
                        self._record_error(tokens, errors, lexeme, line_number)
                        continue

                    if position < len(line) and not line[position].isspace():
                        position = self._consume_invalid_lexeme(line, position)
                        lexeme = line[start:position]
                        self._record_error(tokens, errors, lexeme, line_number)
                        continue

                    lexeme = line[start:position]
                    tokens.append(Token("INT_LIT", lexeme, line_number))
                    continue

                # IOL has word-based operations. Symbols such as +, =, and
                # quotation marks are not valid IOL lexemes.
                start = position
                position += 1
                while position < len(line) and not line[position].isspace():
                    position += 1

                lexeme = line[start:position]
                self._record_error(tokens, errors, lexeme, line_number)

        variables = self._collect_variables(tokens)
        return LexResult(tokens, errors, variables)

    def _consume_invalid_lexeme(self, line, position):
        """Moves to the end of a whitespace-delimited invalid lexeme."""
        while position < len(line) and not line[position].isspace():
            position += 1
        return position

    def _record_error(self, tokens, errors, lexeme, line_number):
        """Adds both the ERR_LEX token and its console/reporting data."""
        tokens.append(Token("ERR_LEX", lexeme, line_number))
        errors.append(LexError(lexeme, line_number))

    def _collect_variables(self, tokens):
        """Collect declarations of the form ``INT name`` or ``STR name``."""
        variables = []
        declared_names = set()

        for index, token in enumerate(tokens):
            if token.type not in ("INT", "STR"):
                continue

            if index + 1 >= len(tokens):
                continue

            name_token = tokens[index + 1]
            if name_token.type != "IDENT" or name_token.lexeme in declared_names:
                continue

            variables.append(Variable(name_token.lexeme, token.type))
            declared_names.add(name_token.lexeme)

        return variables
