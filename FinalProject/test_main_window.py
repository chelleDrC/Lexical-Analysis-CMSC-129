"""
test_main_window.py (Richelle De Arce)

Checks for the IDE window: keyboard shortcuts and opening files.

Run:
    python -m unittest test_main_window.py
"""

import os
import tempfile
import tkinter as tk
import unittest
from unittest import mock

import main_window
from main_window import SHORTCUTS, MainWindow


class ShortcutTests(unittest.TestCase):

    def test_letter_shortcuts_work_with_caps_lock(self):
        """With Caps Lock on, Tk reports Ctrl+S as <Control-S>."""
        for action, (sequences, _) in SHORTCUTS.items():
            letters = [s for s in sequences if s.startswith("<Control-")]
            keys = {s.rsplit("-", 1)[1].rstrip(">") for s in letters}
            for key in keys:
                self.assertIn(key.lower(), keys, action)
                self.assertIn(key.upper(), keys, action)

    def test_save_as_needs_shift(self):
        """Ctrl+S (even with Caps Lock) must not run Save As."""
        save_as = SHORTCUTS["save_as"][0]
        self.assertTrue(all("Shift" in sequence for sequence in save_as))
        self.assertIn("<Control-S>", SHORTCUTS["save"][0])


class OpenFileTests(unittest.TestCase):

    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.window = MainWindow(self.root)
        self.folder = tempfile.mkdtemp()

    def tearDown(self):
        self.root.destroy()

    def open_bytes(self, data):
        path = os.path.join(self.folder, "code.iol")
        with open(path, "wb") as file:
            file.write(data)
        with mock.patch.object(main_window.filedialog, "askopenfilename",
                               return_value=path):
            self.window.open_file()
        return path

    def test_open_file_with_utf8_bom(self):
        """Notepad's "UTF-8 with BOM" files must compile like any other."""
        self.open_bytes(b"\xef\xbb\xbfIOL PRINT 1 LOI")
        self.assertEqual(self.window.editor_panel.get_text(), "IOL PRINT 1 LOI")
        self.assertTrue(self.window.compile_code())

    def test_open_file_with_windows_line_endings(self):
        self.open_bytes(b"IOL\r\nPRINT 2\r\nLOI\r\n")
        self.assertEqual(self.window.editor_panel.get_text(),
                         "IOL\nPRINT 2\nLOI\n")
        self.assertTrue(self.window.compile_code())


if __name__ == "__main__":
    unittest.main()
