"""
Kazakh Latin Transliterator according to the official approved national standard.
Preserves Flutter ICU placeholders and evaluates length expansion for UI safety.
"""

import re
from typing import Dict, List, Tuple


# Official Kazakh Latin mapping table
CYR_TO_LAT_MAP = {
    "А": "A", "а": "a",
    "Ә": "Ä", "ә": "ä",
    "Б": "B", "б": "b",
    "В": "V", "в": "v",
    "Г": "G", "г": "g",
    "Ғ": "Ğ", "ғ": "ğ",
    "Д": "D", "д": "d",
    "Е": "E", "е": "e",
    "Ё": "Yo", "ё": "yo",
    "Ж": "J", "ж": "j",
    "З": "Z", "з": "z",
    "И": "İ", "и": "i",
    "Й": "Y", "й": "y",
    "К": "K", "к": "k",
    "Қ": "Q", "қ": "q",
    "Л": "L", "л": "l",
    "М": "M", "м": "m",
    "Н": "N", "н": "n",
    "Ң": "Ñ", "ң": "ñ",
    "О": "O", "о": "o",
    "Ө": "Ö", "ө": "ö",
    "П": "P", "п": "p",
    "Р": "R", "р": "r",
    "С": "S", "с": "s",
    "Т": "T", "т": "t",
    "У": "U", "у": "u",
    "Ұ": "Ū", "ұ": "ū",
    "Ү": "Ü", "ү": "ü",
    "Ф": "F", "ф": "f",
    "Х": "H", "х": "h",
    "Һ": "H", "һ": "h",
    "Ц": "Ts", "ц": "ts",
    "Ч": "Ç", "ч": "ç",
    "Ш": "Ş", "ш": "ş",
    "Щ": "Şş", "щ": "şş",
    "Ъ": "", "ъ": "",
    "Ы": "Y", "ы": "y",
    "І": "İ", "і": "i",
    "Ь": "", "ь": "",
    "Э": "E", "э": "e",
    "Ю": "Yu", "ю": "yu",
    "Я": "Ya", "я": "ya"
}

PLACEHOLDER_TOKEN_RE = re.compile(r"(\{[^{}]+\})")


class KazakhTransliterator:
    """Translates Kazakh Cyrillic text into official Kazakh Latin script."""

    @classmethod
    def transliterate_text(cls, text: str) -> str:
        """
        Transliterates string while keeping ICU placeholders {name}, {count} untouched.
        """
        if not text:
            return ""

        parts = PLACEHOLDER_TOKEN_RE.split(text)
        result_parts = []
        for part in parts:
            if part.startswith("{") and part.endswith("}"):
                # Keep placeholder unchanged
                result_parts.append(part)
            else:
                converted = "".join(CYR_TO_LAT_MAP.get(ch, ch) for ch in part)
                result_parts.append(converted)

        return "".join(result_parts)

    @classmethod
    def transliterate_arb(
        cls,
        strings: Dict[str, str],
        max_button_len: int = 24
    ) -> Tuple[Dict[str, str], List[Dict[str, Any]]]:
        """
        Transliterates an entire ARB file and checks for length overflow in Latin script.
        """
        latin_strings = {}
        overflow_warnings = []

        for key, cyr_val in strings.items():
            lat_val = cls.transliterate_text(cyr_val)
            latin_strings[key] = lat_val

            cyr_len = len(cyr_val)
            lat_len = len(lat_val)
            delta = lat_len - cyr_len

            # Check if key is a button or short UI element
            is_button = any(s in key.lower() for s in ["_btn", "_button", "_tab", "_action"])
            if is_button and lat_len > max_button_len:
                overflow_warnings.append({
                    "key": key,
                    "cyrillic": cyr_val,
                    "latin": lat_val,
                    "cyrillic_len": cyr_len,
                    "latin_len": lat_len,
                    "delta": delta,
                    "reason": f"Latin text exceeds {max_button_len} chars for button"
                })

        return latin_strings, overflow_warnings


Any = object
