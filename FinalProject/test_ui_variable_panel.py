"""Unit tests for ui_variable_panel.py (Mark Jaily Pena)."""

import unittest
import tkinter as tk

from lex_data import Variable
from ui_variable_panel import VariablePanel


class VariablePanelTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Create a hidden Tk root for widget instantiation
        cls.root = tk.Tk()
        cls.root.withdraw()

    @classmethod
    def tearDownClass(cls):
        cls.root.destroy()

    def setUp(self):
        self.panel = VariablePanel(self.root)

    def tearDown(self):
        self.panel.destroy()

    def test_initial_state_is_empty(self):
        self.assertEqual(self.panel.count(), 0)
        self.assertEqual(self.panel.get_variables(), [])

    def test_show_variables_displays_entries(self):
        variables = [
            Variable("num", "INT"),
            Variable("result", "INT"),
            Variable("message", "STR"),
        ]
        self.panel.show_variables(variables)

        self.assertEqual(self.panel.count(), 3)
        self.assertEqual(
            self.panel.get_variables(),
            [("num", "INT"), ("result", "INT"), ("message", "STR")],
        )

    def test_show_variables_deduplicates_identifiers(self):
        """Ensures that duplicate variable names are not added to the table."""
        variables = [
            Variable("counter", "INT"),
            Variable("counter", "INT"),
            Variable("total", "INT"),
            Variable("counter", "STR"),  # Duplicate name with different or same type
        ]
        self.panel.show_variables(variables)

        # Only unique identifier names should be inserted
        self.assertEqual(self.panel.count(), 2)
        self.assertEqual(
            self.panel.get_variables(),
            [("counter", "INT"), ("total", "INT")],
        )

    def test_show_variables_replaces_old_content(self):
        """Ensures show_variables clears old content instead of appending."""
        self.panel.show_variables([Variable("old_var", "INT")])
        self.assertEqual(self.panel.get_variables(), [("old_var", "INT")])

        self.panel.show_variables([Variable("new_var", "STR")])
        self.assertEqual(self.panel.get_variables(), [("new_var", "STR")])

    def test_show_variables_with_empty_list_clears_table(self):
        self.panel.show_variables([Variable("temp", "INT")])
        self.assertEqual(self.panel.count(), 1)

        self.panel.show_variables([])
        self.assertEqual(self.panel.count(), 0)
        self.assertEqual(self.panel.get_variables(), [])

    def test_clear_method_removes_all_rows(self):
        self.panel.show_variables([Variable("a", "INT"), Variable("b", "STR")])
        self.assertEqual(self.panel.count(), 2)

        self.panel.clear()
        self.assertEqual(self.panel.count(), 0)

    def test_value_is_empty_after_compile(self):
        self.panel.show_variables([Variable("num", "INT")])
        self.assertEqual(self.panel.get_value("num"), "")
        self.assertIsNone(self.panel.get_value("missing"))

    def test_set_value_updates_the_row(self):
        self.panel.show_variables([Variable("num", "INT"),
                                   Variable("msg", "STR")])
        self.panel.set_value("num", "INT", 9)
        self.panel.set_value("msg", "STR", "Hello, world!")

        self.assertEqual(self.panel.get_value("num"), "9")
        self.assertEqual(self.panel.get_value("msg"), '"Hello, world!"')
        self.assertEqual(self.panel.count(), 2)

    def test_set_value_keeps_spaces_in_str(self):
        self.panel.show_variables([Variable("msg", "STR")])
        self.panel.set_value("msg", "STR", "result is: ")
        self.assertEqual(self.panel.get_value("msg"), '"result is: "')

    def test_set_value_adds_a_missing_row(self):
        self.panel.set_value("x", "INT", 0)
        self.assertEqual(self.panel.get_variables(), [("x", "INT")])
        self.assertEqual(self.panel.get_value("x"), "0")

    def test_show_variables_clears_old_values(self):
        self.panel.show_variables([Variable("num", "INT")])
        self.panel.set_value("num", "INT", 5)
        self.panel.show_variables([Variable("num", "INT")])
        self.assertEqual(self.panel.get_value("num"), "")

    def test_show_variables_accepts_tuples_and_dicts(self):
        self.panel.show_variables([("a", "INT"), {"name": "b", "type": "STR"},
                                   "skipped"])
        self.assertEqual(self.panel.get_variables(),
                         [("a", "INT"), ("b", "STR")])


if __name__ == "__main__":
    unittest.main()
