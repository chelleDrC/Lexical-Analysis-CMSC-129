"""
syn_parser.py (Mark Jaily Pena)

Syntax analysis and analysis of static semantics for IOL.

Method: Recursive Descent Parsing (one method per grammar rule).
Input:  the token stream read from the .tkn file, as (token name, line) pairs.
        The .tkn file only has token names (IDENT, INT_LIT, ...), so the
        parser also gets the Token list from the Scanner to know WHICH
        variable or number each IDENT / INT_LIT is.
Output: the parse tree (syn_data.Program) and the list of CompileError.

Grammar:
    program     -> IOL { statement } LOI
    statement   -> declaration | assignment | input | output | NEWLN
    declaration -> ( INT | STR ) IDENT [ IS expr ]
    assignment  -> INTO IDENT IS expr
    input       -> BEG IDENT
    output      -> PRINT expr
    expr        -> INT_LIT | IDENT | operator expr expr
    operator    -> ADD | SUB | MULT | DIV | MOD

Static semantics (checked while parsing, since IOL runs top to bottom with
no loops or branches):
    * a variable must be defined before it is used
    * a variable cannot be defined twice
    * ADD/SUB/MULT/DIV/MOD need two numerical (INT) expressions
    * the value given to a variable must match the variable's type

After a syntax error the parser skips to the next statement keyword and goes
on (panic-mode recovery), so all errors are listed, not only the first one.
"""

from lex_scanner import KEYWORDS
from syn_data import (
    SEMANTIC, SYNTAX, WARNING, Assignment, CompileError, Declaration,
    ExpressionStatement, Input, IntLiteral, NewLine, Operation, Output,
    Program, VarRef,
)

DATA_TYPES = ("INT", "STR")
OPERATORS = ("ADD", "SUB", "MULT", "DIV", "MOD")
STATEMENT_KEYWORDS = ("INT", "STR", "INTO", "BEG", "PRINT", "NEWLN")
SYNC_TOKENS = STATEMENT_KEYWORDS + ("LOI",)


class _StopStatement(Exception):
    """Raised after a syntax error to skip the rest of the statement."""


class Parser:

    def __init__(self, stream, tokens):
        """
        stream: list of (token name, line) read from the .tkn file
        tokens: list of Token from the Scanner, in the same order
        """
        self.stream = stream
        self.tokens = tokens
        self.position = 0
        self.errors = []          # list of CompileError
        self.symbols = {}         # variable name -> (type, line where defined)

    # ------------------------------------------------------------------
    # Reading tokens
    # ------------------------------------------------------------------

    def at_end(self):
        return self.position >= len(self.stream)

    def peek(self):
        """Token name of the current token, or None at the end."""
        if self.at_end():
            return None
        return self.stream[self.position][0]

    def lexeme(self):
        if self.at_end():
            return ""
        return self.tokens[self.position].lexeme

    def line(self):
        if self.at_end():
            return self.stream[-1][1] if self.stream else 1
        return self.stream[self.position][1]

    def advance(self):
        """Returns (token name, lexeme, line) of the current token and moves on."""
        name, line = self.stream[self.position]
        lexeme = self.tokens[self.position].lexeme
        self.position += 1
        return name, lexeme, line

    def describe_current(self):
        """Text for error messages, e.g. "keyword ADD" or "variable name 'x'"."""
        if self.at_end():
            return "the end of the code"
        name = self.peek()
        if name in KEYWORDS:
            return f"keyword {name}"
        if name == "INT_LIT":
            return f"integer literal {self.lexeme()}"
        if name == "IDENT":
            return f"variable name '{self.lexeme()}'"
        return f"'{self.lexeme()}'"

    # ------------------------------------------------------------------
    # Errors
    # ------------------------------------------------------------------

    def syntax_error(self, message, line=None):
        self.errors.append(CompileError(SYNTAX, line or self.line(), message))
        raise _StopStatement()

    def type_error(self, line, message):
        self.errors.append(CompileError(SEMANTIC, line, message))

    def warning(self, line, message):
        self.errors.append(CompileError(WARNING, line, message))

    def expect_variable_name(self, after):
        if self.peek() != "IDENT":
            self.syntax_error(f"expected a variable name after {after} but "
                              f"found {self.describe_current()}")
        _, lexeme, line = self.advance()
        return lexeme, line

    def skip_to_next_statement(self):
        """
        Skips tokens until a statement keyword or LOI. A statement keyword
        written in the wrong case (e.g. 'print') also stops the skip, so the
        "IOL is case-sensitive" error for it is still reported.
        """
        while not self.at_end() and self.peek() not in SYNC_TOKENS:
            if self.peek() == "IDENT" and self.lexeme().upper() in SYNC_TOKENS:
                return
            self.position += 1

    # ------------------------------------------------------------------
    # program -> IOL { statement } LOI
    # ------------------------------------------------------------------

    def parse_program(self):
        statements = []
        if not self.stream:
            self.errors.append(CompileError(
                SYNTAX, 1, "the code is empty: an IOL program starts with IOL "
                           "and ends with LOI"))
            return Program(statements)

        # Before the word IOL there should only be whitespace.
        if self.peek() == "IOL":
            self.advance()
        else:
            first_line = self.line()
            iol_position = next((index for index, (name, _) in
                                 enumerate(self.stream) if name == "IOL"), None)
            if iol_position is None:
                self.errors.append(CompileError(
                    SYNTAX, first_line, f"the code must start with the word "
                    f"IOL but found {self.describe_current()}"))
            else:
                self.errors.append(CompileError(
                    SYNTAX, first_line, f"only whitespace is allowed before the "
                    f"word IOL but found {self.describe_current()}"))
                self.position = iol_position + 1

        while not self.at_end() and self.peek() != "LOI":
            start = self.position
            try:
                statements.append(self.parse_statement())
            except _StopStatement:
                if self.position == start:   # always move forward
                    self.position += 1
                self.skip_to_next_statement()

        if self.at_end():
            self.errors.append(CompileError(
                SYNTAX, self.line(), "missing the word LOI at the end of the "
                                     "program"))
            return Program(statements)

        self.advance()  # LOI
        # After the word LOI there should only be whitespace.
        if not self.at_end():
            self.errors.append(CompileError(
                SYNTAX, self.line(), f"only whitespace is allowed after the "
                f"word LOI but found {self.describe_current()}"))
        return Program(statements)

    # ------------------------------------------------------------------
    # Statements
    # ------------------------------------------------------------------

    def parse_statement(self):
        name = self.peek()
        if name in DATA_TYPES:
            return self.parse_declaration()
        if name == "INTO":
            return self.parse_assignment()
        if name == "BEG":
            return self.parse_input()
        if name == "PRINT":
            return self.parse_output()
        if name == "NEWLN":
            _, _, line = self.advance()
            return NewLine(line)

        if name == "IDENT" and self.lexeme().upper() in KEYWORDS:
            self.syntax_error(
                f"unknown statement '{self.lexeme()}'. IOL is case-sensitive: "
                f"did you mean {self.lexeme().upper()}?")
        if name in OPERATORS or name in ("INT_LIT", "IDENT"):
            line = self.line()
            expr, _ = self.parse_expr("the start of a statement")
            self.warning(line, "this expression is computed but its value is "
                               "not used (use PRINT to show it or INTO ... IS "
                               "to store it)")
            return ExpressionStatement(expr, line)
        if name == "IOL":
            self.syntax_error("the word IOL can only appear once, at the start "
                              "of the program")
        if name == "IS":
            self.syntax_error("IS can only be used in a definition (INT x IS "
                              "...) or an assignment (INTO x IS ...)")
        self.syntax_error(f"expected a statement but found "
                          f"{self.describe_current()}")

    def parse_declaration(self):
        """declaration -> ( INT | STR ) IDENT [ IS expr ]"""
        data_type, _, line = self.advance()
        name, name_line = self.expect_variable_name(data_type)
        value = None
        if self.peek() == "IS":
            self.advance()
            value, value_type = self.parse_expr(
                f"IS in the definition of '{name}'")
            self.check_value_type(data_type, name, value, value_type, line,
                                  "initialize")

        if name in self.symbols:
            first_type, first_line = self.symbols[name]
            self.type_error(name_line, f"variable '{name}' is already defined "
                                       f"at line {first_line} (as {first_type})")
        else:
            self.symbols[name] = (data_type, name_line)
        return Declaration(data_type, name, value, line)

    def parse_assignment(self):
        """assignment -> INTO IDENT IS expr"""
        _, _, line = self.advance()
        name, name_line = self.expect_variable_name("INTO")
        if self.peek() != "IS":
            self.syntax_error(f"expected IS after 'INTO {name}' but found "
                              f"{self.describe_current()}")
        self.advance()
        expr, expr_type = self.parse_expr(f"'INTO {name} IS'")
        target_type = self.lookup(name, name_line)
        if target_type is not None:
            self.check_value_type(target_type, name, expr, expr_type, line,
                                  "assign")
        return Assignment(name, expr, line)

    def parse_input(self):
        """input -> BEG IDENT"""
        _, _, line = self.advance()
        name, name_line = self.expect_variable_name("BEG")
        self.lookup(name, name_line)
        return Input(name, line)

    def parse_output(self):
        """output -> PRINT expr (a literal, a variable or a numerical expression)"""
        _, _, line = self.advance()
        expr, _ = self.parse_expr("PRINT")
        return Output(expr, line)

    # ------------------------------------------------------------------
    # expr -> INT_LIT | IDENT | operator expr expr
    # ------------------------------------------------------------------

    def parse_expr(self, after):
        """Returns (expression node, its type "INT"/"STR", or None if unknown)."""
        name = self.peek()
        if name == "INT_LIT":
            _, lexeme, line = self.advance()
            return IntLiteral(int(lexeme), line), "INT"
        if name == "IDENT":
            _, lexeme, line = self.advance()
            return VarRef(lexeme, line), self.lookup(lexeme, line)
        if name in OPERATORS:
            op, _, line = self.advance()
            left, left_type = self.parse_expr(op)
            right, right_type = self.parse_expr(op)
            self.check_operands(op, line, [(left, left_type),
                                           (right, right_type)])
            return Operation(op, left, right, line), "INT"
        self.syntax_error(f"expected an expression (integer literal, variable, "
                          f"or ADD/SUB/MULT/DIV/MOD) after {after} but found "
                          f"{self.describe_current()}")

    # ------------------------------------------------------------------
    # Static semantics (type checking)
    # ------------------------------------------------------------------

    def lookup(self, name, line):
        """Type of a defined variable; reports an error if it is not defined."""
        if name in self.symbols:
            return self.symbols[name][0]
        self.type_error(line, f"variable '{name}' is used before it is defined "
                              f"(define it first with INT {name} or STR {name})")
        return None

    def check_operands(self, op, line, operands):
        not_numerical = [expression_text(node) for node, kind in operands
                         if kind == "STR"]
        if len(not_numerical) == 1:
            self.type_error(line, f"Incompatible types found for the operation "
                                  f"{op}: expected two numerical expressions "
                                  f"but one given is not [{not_numerical[0]}]")
        elif len(not_numerical) == 2:
            self.type_error(line, f"Incompatible types found for the operation "
                                  f"{op}: expected two numerical expressions "
                                  f"but both given are not "
                                  f"[{not_numerical[0]}, {not_numerical[1]}]")

    def check_value_type(self, target_type, name, expr, expr_type, line, verb):
        if expr_type is None or expr_type == target_type:
            return
        if target_type == "INT":
            self.type_error(line, f"Incompatible types: cannot {verb} INT "
                                  f"variable '{name}' with the STR value "
                                  f"[{expression_text(expr)}]")
        else:
            self.type_error(line, f"Incompatible types: cannot {verb} STR "
                                  f"variable '{name}' with the numerical value "
                                  f"[{expression_text(expr)}] (STR values only "
                                  f"come from BEG or another STR variable)")


def expression_text(node):
    """Writes an expression back in IOL prefix form, for error messages."""
    if isinstance(node, IntLiteral):
        return str(node.value)
    if isinstance(node, VarRef):
        return node.name
    if isinstance(node, Operation):
        return (f"{node.op} {expression_text(node.left)} "
                f"{expression_text(node.right)}")
    return "?"


def parse(stream, tokens):
    """Parses a token stream. Returns (Program, list of CompileError)."""
    parser = Parser(stream, tokens)
    program = parser.parse_program()
    return program, parser.errors
