"""
exe_interpreter.py (John Andrei Manalo)

Program execution for IOL: runs the parse tree made by syn_parser.py.
MainWindow only runs code that compiled with no errors.

The interpreter talks to the window through an "io" object, so the same code
works in the IDE (console + pop-up dialog) and in the unit tests (scripted
inputs):

    io.write(text)                          show text in the console
    io.read_input(name, data_type)          user input as a str, or None if
                                            the user cancelled the dialog
    io.variable_changed(name, type, value)  refresh the Table of Variables

Runtime type checking happens on every BEG: the input must be valid for the
type of the target variable, otherwise execution stops with an error.
"""

from syn_data import (
    Assignment, Declaration, ExpressionStatement, Input, IntLiteral, NewLine,
    Operation, Output, VarRef,
)

DEFAULT_VALUES = {"INT": 0, "STR": ""}


class IOLRuntimeError(Exception):
    """Stops the program. Shown in the console with its line number."""

    def __init__(self, line, message):
        super().__init__(f"Runtime error at line {line}: {message}")
        self.line = line
        self.message = message


def is_integer_input(text):
    """Optional + or - sign, then one or more digits 0-9."""
    if text[:1] in ("+", "-"):
        text = text[1:]
    return text != "" and all(character in "0123456789" for character in text)


def c_divide(left, right):
    """Integer division like C: the result is truncated toward zero."""
    quotient = abs(left) // abs(right)
    return quotient if (left >= 0) == (right >= 0) else -quotient


def c_modulo(left, right):
    """Remainder like C's %: the sign follows the left operand."""
    return left - right * c_divide(left, right)


class Interpreter:

    def __init__(self, program, io):
        self.program = program
        self.io = io
        self.values = {}            # variable name -> current value
        self.types = {}             # variable name -> "INT" / "STR"
        self.at_line_start = True   # True when the console cursor is at column 0

    # ------------------------------------------------------------------
    # Console output
    # ------------------------------------------------------------------

    def write(self, text):
        if text:
            self.io.write(text)
            self.at_line_start = text.endswith("\n")

    def start_new_line(self):
        if not self.at_line_start:
            self.write("\n")

    # ------------------------------------------------------------------
    # Statements
    # ------------------------------------------------------------------

    def run(self):
        for statement in self.program.statements:
            self.execute(statement)
        self.start_new_line()

    def execute(self, statement):
        if isinstance(statement, Declaration):
            if statement.value is None:
                value = DEFAULT_VALUES[statement.data_type]
            else:
                value = self.evaluate(statement.value)
            self.store(statement.name, statement.data_type, value)
        elif isinstance(statement, Assignment):
            self.store(statement.name, self.types[statement.name],
                       self.evaluate(statement.expr))
        elif isinstance(statement, Input):
            self.read_input(statement)
        elif isinstance(statement, Output):
            self.write(str(self.evaluate(statement.expr)))
        elif isinstance(statement, NewLine):
            self.write("\n")
        elif isinstance(statement, ExpressionStatement):
            self.evaluate(statement.expr)

    def store(self, name, data_type, value):
        self.types[name] = data_type
        self.values[name] = value
        self.io.variable_changed(name, data_type, value)

    def read_input(self, statement):
        """BEG name: ask for input, echo it, and check it against the type."""
        name = statement.name
        data_type = self.types[name]
        text = self.io.read_input(name, data_type)
        if text is None:
            raise IOLRuntimeError(statement.line,
                                  f"input for '{name}' was cancelled")

        # Echo like the sample run: "Input for msg1: Hello, world!"
        self.start_new_line()
        self.write(f"Input for {name}: {text}\n")

        if data_type == "INT":
            if not is_integer_input(text.strip()):
                raise IOLRuntimeError(
                    statement.line,
                    f"type mismatch in BEG {name}: '{name}' is an INT variable "
                    f"but the input '{text}' is not an integer")
            self.store(name, data_type, int(text.strip()))
        else:
            # STR takes any text exactly as typed, spaces included.
            self.store(name, data_type, text)

    # ------------------------------------------------------------------
    # Expressions
    # ------------------------------------------------------------------

    def evaluate(self, expr):
        if isinstance(expr, IntLiteral):
            return expr.value
        if isinstance(expr, VarRef):
            return self.values[expr.name]
        if isinstance(expr, Operation):
            left = self.evaluate(expr.left)
            right = self.evaluate(expr.right)
            return self.calculate(expr, left, right)
        raise IOLRuntimeError(getattr(expr, "line", 0), "unknown expression")

    def calculate(self, expr, left, right):
        if expr.op == "ADD":
            return left + right
        if expr.op == "SUB":
            return left - right
        if expr.op == "MULT":
            return left * right
        if right == 0:
            raise IOLRuntimeError(expr.line, f"division by zero in {expr.op}")
        if expr.op == "DIV":
            return c_divide(left, right)
        return c_modulo(left, right)


def run_program(program, io):
    """Runs a compiled program. Raises IOLRuntimeError on a runtime error."""
    interpreter = Interpreter(program, io)
    interpreter.run()
    return interpreter.values
