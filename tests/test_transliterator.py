"""
Unit tests for official Kazakh Latin transliterator.
"""

import unittest
from locqa.transliterator import KazakhTransliterator


class TestTransliterator(unittest.TestCase):

    def test_transliterate_text(self):
        # Letters: ә->ä, ғ->ğ, қ->q, ң->ñ, ө->ö, ұ->ū, ү->ü, һ->h, і->ı, ш->ş
        cyr = "Қазақстанның әдемі қалалары мен өңірлері"
        lat = KazakhTransliterator.transliterate_text(cyr)
        self.assertIn("Qazaqstannyñ", lat)
        self.assertIn("ädemi", lat)
        self.assertIn("qalalary", lat)
        self.assertIn("öñirleri", lat)

    def test_preserve_placeholders(self):
        cyr_with_ph = "Сәлем, {name}! Сізде {count} Grand Coins бар."
        lat = KazakhTransliterator.transliterate_text(cyr_with_ph)
        # Placeholders must NOT be touched
        self.assertIn("{name}", lat)
        self.assertIn("{count}", lat)
        self.assertTrue(lat.startswith("Sälem, {name}!"))


if __name__ == "__main__":
    unittest.main()
