"""
Glossary manager and terminology checker with Kazakh morphological awareness.
"""

import csv
import re
from typing import Dict, List, Optional, Set, Tuple
from .models import GlossaryEntry


# Common Kazakh inflectional endings (case, plural, possessive, etc.)
KK_AFFIXES = [
    # Plural
    "лар", "лер", "дар", "дер", "тар", "тер",
    # Possessive
    "ым", "ім", "ың", "ің", "ыңыз", "іңіз", "сы", "сі", "ы", "і",
    # Case affixes
    "ның", "нің", "дың", "дің", "тың", "тің",  # Genitive
    "ға", "ге", "қа", "ке", "на", "не",          # Dative
    "ны", "ні", "ты", "ті", "ды", "ді", "н",     # Accusative
    "да", "де", "та", "те", "нда", "нде",        # Locative
    "дан", "ден", "тан", "тен", "нан", "нен",    # Ablative
    "мен", "бен", "пен"                          # Instrumental
]


class Glossary:
    """Manages gaming terminology and validates translations against glossary."""

    def __init__(self):
        self.entries: List[GlossaryEntry] = []
        self._by_ru: Dict[str, GlossaryEntry] = {}
        self._by_en: Dict[str, GlossaryEntry] = {}

    def load_csv(self, filepath: str) -> None:
        """Loads terms from a CSV file (term_ru, term_kk, term_en, comment)."""
        with open(filepath, "r", encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            header = next(reader, None)
            if not header:
                return

            # Detect column indices
            col_map = {h.strip().lower(): idx for idx, h in enumerate(header)}
            ru_idx = col_map.get("term_ru", col_map.get("ru", 0))
            kk_idx = col_map.get("term_kk", col_map.get("kk", 1))
            en_idx = col_map.get("term_en", col_map.get("en", 2))
            comm_idx = col_map.get("comment", col_map.get("comments", 3))

            for row in reader:
                if not row or len(row) <= max(ru_idx, kk_idx):
                    continue
                term_ru = row[ru_idx].strip()
                term_kk = row[kk_idx].strip()
                term_en = row[en_idx].strip() if len(row) > en_idx else ""
                comment = row[comm_idx].strip() if len(row) > comm_idx else ""

                if not term_ru or not term_kk:
                    continue

                entry = GlossaryEntry(
                    term_ru=term_ru,
                    term_kk=term_kk,
                    term_en=term_en,
                    comment=comment
                )
                self.add_entry(entry)

    def add_entry(self, entry: GlossaryEntry) -> None:
        self.entries.append(entry)
        self._by_ru[entry.term_ru.lower()] = entry
        if entry.term_en:
            self._by_en[entry.term_en.lower()] = entry

    @staticmethod
    def _build_ru_pattern(term: str) -> str:
        term_lower = term.lower().strip()
        # If term has spaces, handle inflection on the last word
        if " " in term_lower:
            parts = term_lower.split()
            last_word_pattern = Glossary._build_ru_pattern(parts[-1])
            return r"(?<!\w)" + r"\s+".join(re.escape(p) for p in parts[:-1]) + r"\s+" + last_word_pattern

        # Russian inflection rules
        if term_lower.endswith(("ия", "ие")):
            stem = term_lower[:-2] + "и"
            return r"(?<!\w)" + re.escape(stem) + r"(?:я|и|ю|ей|ею|е|ям|ями|ях)?(?!\w)"
        elif term_lower.endswith("ья"):
            stem = term_lower[:-2]
            return r"(?<!\w)" + re.escape(stem) + r"(?:ья|ьи|ью|ьей|ье|ьям|ьями|ьях)?(?!\w)"
        elif term_lower.endswith(("а", "я")):
            stem = term_lower[:-1]
            return r"(?<!\w)" + re.escape(stem) + r"(?:а|я|ы|и|е|у|ю|ой|ей|ою|ею|ам|ям|ами|ями|ах|ях)?(?!\w)"
        elif term_lower.endswith("ь"):
            stem = term_lower[:-1]
            return r"(?<!\w)" + re.escape(stem) + r"(?:ь|я|ю|ем|е|ей|ям|ями|ях)?(?!\w)"
        else:
            # Word ends in consonant
            return r"(?<!\w)" + re.escape(term_lower) + r"(?:а|у|ом|е|ы|ов|ам|ами|ах)?(?!\w)"

    def find_ru_matches(self, text: str) -> List[Tuple[GlossaryEntry, str]]:
        """
        Finds all glossary terms present in a Russian text (with declension awareness).
        Returns list of (GlossaryEntry, matched_surface_word).
        """
        if not text:
            return []
        matches = []
        text_lower = text.lower()

        # Sort entries by term length descending so longer phrases match first
        sorted_entries = sorted(self.entries, key=lambda e: len(e.term_ru), reverse=True)

        for entry in sorted_entries:
            pattern = self._build_ru_pattern(entry.term_ru)
            m = re.search(pattern, text_lower)
            if m:
                matches.append((entry, m.group(0)))
        return matches

    def contains_kk_term(self, text: str, target_term: str) -> bool:
        """
        Checks if text contains the Kazakh term or its inflected forms (e.g. term + affix).
        """
        if not text or not target_term:
            return False

        text_lower = text.lower()
        target_lower = target_term.lower()

        # Exact word match
        exact_pattern = r"(?<![\w])" + re.escape(target_lower) + r"(?![\w])"
        if re.search(exact_pattern, text_lower):
            return True

        # Inflected match (term + common Kazakh affixes)
        # Handle consonant changes like к->г, п->б if stem ends with voiceless
        stem = target_lower
        alt_stem = stem
        if stem.endswith("қ"):
            alt_stem = stem[:-1] + "ғ"
        elif stem.endswith("к"):
            alt_stem = stem[:-1] + "г"
        elif stem.endswith("п"):
            alt_stem = stem[:-1] + "б"

        affix_regex = "|".join(KK_AFFIXES)
        inflect_pattern = (
            r"(?<![\w])(?:" + re.escape(stem) + r"|" + re.escape(alt_stem) +
            r")(?:-" + affix_regex + r"|(?:(?:" + affix_regex + r"){1,3}))(?![\w])"
        )
        if re.search(inflect_pattern, text_lower):
            return True

        return False
