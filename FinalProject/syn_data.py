"""
syn_data.py (Mark Jaily Pena)

Data classes made by the syntax and static semantics analysis and used by the
interpreter (exe_interpreter.py) and the console (ui_console_panel.py):

* CompileError - one error (or warning) with its kind, line number and message
* parse-tree nodes - one class per IOL statement and expression
"""


# Kinds of CompileError, as shown in the console
LEXICAL = "Lexical error"
SYNTAX = "Syntax error"
SEMANTIC = "Type error"
WARNING = "Warning"


class CompileError:
    """One problem found while compiling, with the code line where it is."""

    def __init__(self, kind, line, message):
        self.kind = kind          # LEXICAL, SYNTAX, SEMANTIC or WARNING
        self.line = line          # line number in the code (starts at 1)
        self.message = message

    @property
    def is_error(self):
        """Warnings do not stop the program from running."""
        return self.kind != WARNING

    def __str__(self):
        return f"{self.kind} at line {self.line}: {self.message}"


# ----------------------------------------------------------------------
# Expressions
# ----------------------------------------------------------------------

class IntLiteral:
    def __init__(self, value, line):
        self.value = value        # int
        self.line = line


class VarRef:
    def __init__(self, name, line):
        self.name = name
        self.line = line


class Operation:
    """ADD/SUB/MULT/DIV/MOD expr1 expr2 (prefix notation)."""

    def __init__(self, op, left, right, line):
        self.op = op
        self.left = left
        self.right = right
        self.line = line


# ----------------------------------------------------------------------
# Statements
# ----------------------------------------------------------------------

class Declaration:
    """INT name / STR name, with an optional IS expr."""

    def __init__(self, data_type, name, value, line):
        self.data_type = data_type
        self.name = name
        self.value = value        # expression, or None for the default value
        self.line = line


class Assignment:
    """INTO name IS expr"""

    def __init__(self, name, expr, line):
        self.name = name
        self.expr = expr
        self.line = line


class Input:
    """BEG name"""

    def __init__(self, name, line):
        self.name = name
        self.line = line


class Output:
    """PRINT expr"""

    def __init__(self, expr, line):
        self.expr = expr
        self.line = line


class NewLine:
    """NEWLN"""

    def __init__(self, line):
        self.line = line


class ExpressionStatement:
    """An expression on its own: it is computed but the value is not used."""

    def __init__(self, expr, line):
        self.expr = expr
        self.line = line


class Program:
    """IOL { statement } LOI"""

    def __init__(self, statements):
        self.statements = statements
