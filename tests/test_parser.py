"""
Unit tests for ARBParser and ICU parsing.
"""

import os
import tempfile
import unittest
from locqa.parser import ARBParser


class TestARBParser(unittest.TestCase):

    def test_extract_placeholders(self):
        text = "Hello {name}, you have {count} items in {location}!"
        placeholders = ARBParser.extract_placeholders(text)
        self.assertEqual(placeholders, ["name", "count", "location"])

    def test_has_balanced_braces(self):
        self.assertTrue(ARBParser.has_balanced_braces("{name} and {count}"))
        self.assertFalse(ARBParser.has_balanced_braces("{name and {count}"))
        self.assertFalse(ARBParser.has_balanced_braces("name} and {count}"))

    def test_parse_icu_plurals(self):
        icu_text = "{count, plural, =0{Нет машин} one{{count} машина} other{{count} машин}}"
        blocks = ARBParser.parse_icu_plurals(icu_text)
        self.assertEqual(len(blocks), 1)
        self.assertEqual(blocks[0]["variable"], "count")
        self.assertEqual(blocks[0]["type"], "plural")
        self.assertIn("one", blocks[0]["clauses"])
        self.assertIn("other", blocks[0]["clauses"])

    def test_load_and_save_arb(self):
        strings = {
            "btn_ok": "Жарайды",
            "welcome": "Қош келдіңіз, {name}!"
        }
        meta = {
            "btn_ok": {"description": "Кнопка OK"}
        }
        global_meta = {"@@locale": "kk"}

        with tempfile.NamedTemporaryFile("w+", delete=False, suffix=".arb", encoding="utf-8") as f:
            temp_path = f.name

        try:
            ARBParser.save(temp_path, strings, meta, global_meta)
            loaded_strings, loaded_meta, loaded_global = ARBParser.load(temp_path)

            self.assertEqual(loaded_strings["btn_ok"], "Жарайды")
            self.assertEqual(loaded_strings["welcome"], "Қош келдіңіз, {name}!")
            self.assertEqual(loaded_meta["btn_ok"]["description"], "Кнопка OK")
            self.assertEqual(loaded_global["@@locale"], "kk")
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)


if __name__ == "__main__":
    unittest.main()
