"""
Unit tests for program execution (exe_interpreter.py). BEG inputs are
scripted, so no window is opened. Run: python -m unittest discover
"""

import os
import tempfile
import unittest

import compiler
from exe_interpreter import IOLRuntimeError, run_program

HERE = os.path.dirname(os.path.abspath(__file__))


class ScriptedIO:
    """Stands in for the IDE: inputs come from a list, output is collected."""

    def __init__(self, inputs=()):
        self.inputs = list(inputs)
        self.output = []
        self.table = {}

    def write(self, text):
        self.output.append(text)

    def read_input(self, name, data_type):
        return self.inputs.pop(0) if self.inputs else None  # None = Cancel

    def variable_changed(self, name, data_type, value):
        self.table[name] = (data_type, value)

    @property
    def text(self):
        return "".join(self.output)


class InterpreterTests(unittest.TestCase):

    def run_code(self, code, inputs=()):
        with tempfile.TemporaryDirectory() as folder:
            result = compiler.compile_code(code, os.path.join(folder, "p.iol"))
        self.assertTrue(result.ok, [str(error) for error in result.errors])
        io = ScriptedIO(inputs)
        run_program(result.program, io)
        return io

    def test_sample_run_from_handout(self):
        with open(os.path.join(HERE, "test_with_input.iol"),
                  encoding="utf-8") as file:
            io = self.run_code(file.read(), [
                "Hello, world!", "When doubled, the result is: ",
                "When squared, the result is: ", "3"])
        self.assertEqual(io.text, (
            "Input for msg1: Hello, world!\n"
            "Input for msg2: When doubled, the result is: \n"
            "Input for msg3: When squared, the result is: \n"
            "\n"
            "Hello, world!\n"
            "Input for num: 3\n"
            "\n"
            "When doubled, the result is: 6\n"
            "When squared, the result is: 9\n"))
        self.assertEqual(io.table["res"], ("INT", 9))

    def test_c_division_and_modulus(self):
        io = self.run_code("IOL PRINT DIV SUB 0 7 2 NEWLN PRINT MOD SUB 0 7 2 "
                           "NEWLN PRINT DIV 7 2 NEWLN PRINT MOD 7 SUB 0 2 LOI")
        self.assertEqual(io.text.split(), ["-3", "-1", "3", "1"])

    def test_prefix_nesting(self):
        # ADD 1 MULT 2 3 = 1 + (2 * 3);  MULT ADD 1 2 3 = (1 + 2) * 3
        io = self.run_code("IOL PRINT ADD 1 MULT 2 3 NEWLN "
                           "PRINT MULT ADD 1 2 3 LOI")
        self.assertEqual(io.text.split(), ["7", "9"])

    def test_default_values(self):
        io = self.run_code("IOL INT n STR s PRINT n PRINT s LOI")
        self.assertEqual(io.text, "0\n")
        self.assertEqual(io.table["s"], ("STR", ""))

    def test_beg_int_type_mismatch_stops_the_program(self):
        with self.assertRaises(IOLRuntimeError) as caught:
            self.run_code("IOL INT n BEG n PRINT 1 LOI", ["abc"])
        self.assertIn("is not an integer", str(caught.exception))

    def test_beg_int_accepts_sign_and_spaces(self):
        io = self.run_code("IOL INT n BEG n PRINT ADD n 1 LOI", [" -5 "])
        self.assertTrue(io.text.endswith("-4\n"))

    def test_beg_str_keeps_text_as_typed(self):
        io = self.run_code("IOL STR s BEG s PRINT s PRINT 1 LOI", ["12 "])
        self.assertTrue(io.text.endswith("12 1\n"))

    def test_division_by_zero(self):
        with self.assertRaises(IOLRuntimeError):
            self.run_code("IOL INT z PRINT DIV 5 z LOI")

    def test_cancelled_input(self):
        with self.assertRaises(IOLRuntimeError):
            self.run_code("IOL STR s BEG s LOI", [])


if __name__ == "__main__":
    unittest.main()
