"""
Unit tests for the compile pipeline: .tkn file (compiler.py), syntax analysis
and static semantics (syn_parser.py). Run: python -m unittest discover
"""

import os
import tempfile
import unittest

import compiler
from lex_scanner import Scanner

HERE = os.path.dirname(os.path.abspath(__file__))


def read_sample(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as file:
        return file.read()


class CompilerTestCase(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.folder.cleanup()

    def compile(self, code, name="prog.iol"):
        return compiler.compile_code(code, os.path.join(self.folder.name, name))

    def messages(self, result):
        return [str(error) for error in result.errors]


class TokenFileTests(CompilerTestCase):
    """Johnric / Richelle: the .tkn file."""

    def test_token_file_keeps_line_structure(self):
        result = self.compile("IOL\n\nINT a IS 5 PRINT a\nLOI\n", "lines.iol")
        self.assertTrue(result.token_file.endswith("lines.tkn"))
        with open(result.token_file, encoding="utf-8") as file:
            self.assertEqual(file.read(),
                             "IOL\n\nINT IDENT IS INT_LIT PRINT IDENT\nLOI\n")

    def test_token_file_round_trip(self):
        tokens = Scanner().analyze("IOL\nPRINT ADD 1 x\nLOI").tokens
        path = os.path.join(self.folder.name, "t.tkn")
        compiler.write_token_file(tokens, path)
        self.assertEqual(compiler.read_token_file(path),
                         [("IOL", 1), ("PRINT", 2), ("ADD", 2), ("INT_LIT", 2),
                          ("IDENT", 2), ("LOI", 3)])

    def test_non_ascii_letters_and_digits_are_errors(self):
        result = Scanner().analyze("IOL INT café PRINT ²  LOI")
        self.assertEqual([error.lexeme for error in result.errors],
                         ["café", "²"])


class ParserTests(CompilerTestCase):
    """Mark: syntax analysis and static semantics."""

    def test_handout_sample_compiles(self):
        self.assertTrue(self.compile(read_sample("test.iol")).ok)
        self.assertTrue(self.compile(read_sample("test_with_input.iol")).ok)

    def test_beg_followed_by_operation(self):
        result = self.compile("IOL INT num BEG ADD num num LOI")
        self.assertIn("Syntax error at line 1: expected a variable name after "
                      "BEG but found keyword ADD", self.messages(result))

    def test_incompatible_types_message(self):
        result = self.compile("IOL\nSTR str\nPRINT ADD 4 str\nLOI")
        self.assertIn("Type error at line 3: Incompatible types found for the "
                      "operation ADD: expected two numerical expressions but "
                      "one given is not [str]", self.messages(result))

    def test_missing_or_extra_text_around_iol_loi(self):
        for code in ("PRINT 5 LOI", "IOL PRINT 5", "", "x IOL PRINT 5 LOI",
                     "IOL PRINT 5 LOI 5"):
            self.assertFalse(self.compile(code).ok, code)

    def test_define_before_use_and_no_redefinition(self):
        self.assertFalse(self.compile("IOL PRINT x INT x LOI").ok)
        self.assertFalse(self.compile("IOL INT x IS x LOI").ok)
        self.assertFalse(self.compile("IOL INT x STR x LOI").ok)

    def test_value_must_match_variable_type(self):
        self.assertFalse(self.compile("IOL STR s INT n INTO n IS s LOI").ok)
        self.assertFalse(self.compile("IOL STR s INTO s IS 5 LOI").ok)
        self.assertFalse(self.compile("IOL STR s IS 5 LOI").ok)
        self.assertTrue(self.compile("IOL STR s STR t INTO t IS s LOI").ok)
        self.assertTrue(self.compile("IOL INT a INT b IS ADD a 1 LOI").ok)

    def test_lowercase_keyword_hint(self):
        result = self.compile("IOL INT a\nprint a\nLOI")
        self.assertTrue(any("did you mean PRINT" in message
                            for message in self.messages(result)))

    def test_all_errors_are_listed(self):
        result = self.compile(read_sample("error_syntax.iol"))
        self.assertEqual([error.line for error in result.errors], [3, 4, 5, 7])

    def test_type_error_sample(self):
        result = self.compile(read_sample("error_type.iol"))
        self.assertEqual([error.line for error in result.errors], [5, 6, 7, 8])

    def test_lexical_errors_stop_before_parsing(self):
        result = self.compile(read_sample("error_lexical.iol"))
        self.assertFalse(result.parsed)
        self.assertEqual(len(result.errors), 4)

    def test_lone_expression_is_a_warning(self):
        result = self.compile("IOL ADD 1 2 LOI")
        self.assertTrue(result.ok)
        self.assertEqual(len(result.warnings), 1)


if __name__ == "__main__":
    unittest.main()
