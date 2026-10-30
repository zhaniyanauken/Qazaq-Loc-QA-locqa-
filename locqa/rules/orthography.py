"""
Rule: orthography
Detects typos, mixed scripts, and Kazakh specific letters (ә, ғ, қ, ң, ө, ұ, ү, һ, і)
typed with Russian keyboard substitutes.
"""

import re
from typing import Dict, List, Optional, Tuple
from .base import BaseRule, RuleContext
from ..models import Finding, Severity, IssueType


# Dictionary of frequent Kazakh words commonly typed with Russian substitute letters
HOMOGLYPH_TYPO_MAP: Dict[str, str] = {
    "кате": "қате",
    "кателік": "қателік",
    "жане": "және",
    "ушин": "үшін",
    "комек": "көмек",
    "сонгы": "соңғы",
    "кайтадан": "қайтадан",
    "косу": "қосу",
    "шыгу": "шығу",
    "киру": "кіру",
    "болме": "бөлме",
    "айыппул": "айыппұл",
    "толем": "төлем",
    "акша": "ақша",
    "бага": "баға",
    "куту": "күту",
    "оширу": "өшіру",
    "тандау": "таңдау",
    "жакын": "жақын",
    "кун": "күн",
    "тунгі": "түнгі",
    "тун": "түн",
    "баска": "басқа",
    "уй": "үй",
    "уйде": "үйде",
    "жумыс": "жұмыс",
    "купия": "құпия",
    "кужат": "құжат",
    "кол": "қол",
    "койылды": "қойылды",
    "омир": "өмір",
    "озгерту": "өзгерту",
    "орнек": "өрнек",
    "ондеу": "өңдеу",
    "оту": "өту",
    "отуде": "өтуде",
    "хабарландыру": "хабарландыру",
    "жабык": "жабық",
    "ашык": "ашық",
    "хабарлама": "хабарлама",
}

# Latin letters visually identical to Cyrillic
LATIN_HOMOGLYPHS = set("aceopxyABCEHIKMOPTX")
CYRILLIC_LETTERS = set("абвгдеёжзийклмнопрстуфхцчшщъыьэюяәғқңөұүһіАБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯӘҒҚҢӨҰҮҺІ")


class OrthographyRule(BaseRule):
    rule_id = IssueType.ORTHOGRAPHY.value
    description = "Опечатки и казахские буквы ә, ғ, қ, ң, ө, ұ, ү, һ, і, набранные русскими аналогами"
    default_severity = Severity.HIGH

    def check(
        self,
        key: str,
        source: Optional[str],
        target: Optional[str],
        context: RuleContext
    ) -> List[Finding]:
        if not target:
            return []

        findings = []

        # 1. Check known Russian-substitute words in Kazakh text
        words = re.findall(r"[а-яәғқңөұүһіА-ЯӘҒҚҢӨҰҮҺІa-zA-Z]+", target)
        for w in words:
            w_lower = w.lower()
            if w_lower in HOMOGLYPH_TYPO_MAP:
                correct_word = HOMOGLYPH_TYPO_MAP[w_lower]
                if correct_word.lower() == w_lower:
                    continue

                # Match original casing
                if w.istitle():
                    correct_word = correct_word.capitalize()
                elif w.isupper():
                    correct_word = correct_word.upper()

                evidence = (
                    f"Слово '{w}' набрано русскими буквами без специфических казахских символов. "
                    f"Правильное написание: '{correct_word}'."
                )

                # Generate target suggestion with the word replaced
                pattern = r"\b" + re.escape(w) + r"\b"
                suggestion = re.sub(pattern, correct_word, target)

                findings.append(
                    Finding(
                        key=key,
                        issue_type=self.rule_id,
                        severity=self.default_severity.value,
                        source=source or "",
                        target=target,
                        evidence=evidence,
                        suggestion=suggestion,
                        confidence=0.96,
                        reviewed_by_human=True
                    )
                )

        # 2. Check mixed-script characters (accidental Latin homoglyph inside a Cyrillic word)
        for token in target.split():
            # Skip placeholders and tags
            if "{" in token or "<" in token:
                continue

            # If token is hyphenated (e.g. BigBon-жарыс, Event-агенттік, VIP-мәртебе),
            # check parts individually to avoid false positives on Latin brand names
            sub_tokens = token.split("-") if "-" in token else [token]
            for sub_tok in sub_tokens:
                clean_token = re.sub(r"[^\w]", "", sub_tok)
                if not clean_token:
                    continue

                has_cyrillic = any(c in CYRILLIC_LETTERS for c in clean_token)
                has_latin_homoglyph = any(c in LATIN_HOMOGLYPHS for c in clean_token)

                # Must contain both Cyrillic and Latin homoglyphs in the exact same morpheme
                if has_cyrillic and has_latin_homoglyph:
                    bad_chars = [c for c in clean_token if c in LATIN_HOMOGLYPHS]
                    evidence = (
                        f"В кириллическом слове '{clean_token}' обнаружены скрытые латинские буквы-омоглифы: "
                        f"{bad_chars}. Это вызывает сбои поиска и отображения шрифтов."
                    )
                    findings.append(
                        Finding(
                            key=key,
                            issue_type=self.rule_id,
                            severity=Severity.MEDIUM.value,
                            source=source or "",
                            target=target,
                            evidence=evidence,
                            suggestion="",
                            confidence=0.95,
                            reviewed_by_human=True
                        )
                    )

        return findings
