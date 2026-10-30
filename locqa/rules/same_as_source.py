"""
Rule: same_as_source
Detects untranslated Russian copy-pastes while strictly exempting brands, acronyms, and numbers.
"""

import re
from typing import List, Optional, Set
from .base import BaseRule, RuleContext
from ..models import Finding, Severity, IssueType


# Legitimate exceptions: brands, gaming acronyms, universal tokens
EXEMPT_TOKENS: Set[str] = {
    "grand mobile", "grand coins", "grand coin", "гк",
    "discord", "vk", "telegram", "youtube", "tiktok", "google play", "app store",
    "vip", "premium", "pro", "fps", "gps", "id", "pin", "exp", "lvl", "level",
    "hp", "mp", "rp", "dm", "db", "sk", "tk", "mg", "ooc", "ic", "afk", "faq",
    "sms", "hud", "ping", "online", "donate", "pass", "skin", "bmw", "mercedes",
    "audi", "toyota", "nissan", "porsche", "lada", "vaz", "url", "ok", "battle pass",
    "battlepass", "pass", "top", "rank", "bonus", "promo", "code"
}

# Regex to check if text is only numbers, currency symbols, punctuation, or single letters
NUMERIC_PUNCT_REGEX = re.compile(r"^[\d\s\.,:\-%+/$€₸₽<>\{\}_=\[\]()#№!?'\"\\/|–—]+$")

# Regex to test presence of Cyrillic letters
CYRILLIC_REGEX = re.compile(r"[а-яёА-ЯЁ]")


class SameAsSourceRule(BaseRule):
    rule_id = IssueType.SAME_AS_SOURCE.value
    description = "Строка дословно совпадает с русской (без учета брендов, ников, цифр)"
    default_severity = Severity.HIGH

    def check(
        self,
        key: str,
        source: Optional[str],
        target: Optional[str],
        context: RuleContext
    ) -> List[Finding]:
        if not source or not target:
            return []

        src_clean = source.strip()
        tgt_clean = target.strip()

        # If strings differ, this rule does not apply
        if src_clean != tgt_clean:
            return []

        # Exemption 1: Pure numbers, punctuation, currencies, version strings
        if NUMERIC_PUNCT_REGEX.match(src_clean):
            return []

        # Exemption 2: Pure placeholder tokens like "{name}" or "<nick>"
        if src_clean.startswith("{") and src_clean.endswith("}"):
            return []
        if src_clean.startswith("<") and src_clean.endswith(">"):
            return []

        # Exemption 3: Known brand names or acronyms
        lower_val = src_clean.lower()
        if lower_val in EXEMPT_TOKENS:
            return []

        # Exemption 4: Non-Cyrillic single codes or English tech terms
        if not CYRILLIC_REGEX.search(src_clean):
            return []

        # Exemption 5: Very short single abbreviations like "ID", "LVL", "OK"
        if len(src_clean) <= 3 and src_clean.isupper():
            return []

        # If it contains Russian words and identical to Russian source -> finding!
        suggestion = ""
        if context.glossary:
            ru_matches = context.glossary.find_ru_matches(src_clean)
            if ru_matches and len(ru_matches) == 1 and ru_matches[0][0].term_ru.lower() == lower_val:
                suggestion = ru_matches[0][0].term_kk

        evidence = (
            f"Строка '{src_clean}' в казахском ARB полностью совпадает с русским исходником. "
            "Не является брендом, цифрой или общепринятым сокращением."
        )

        return [
            Finding(
                key=key,
                issue_type=self.rule_id,
                severity=self.default_severity.value,
                source=source,
                target=target,
                evidence=evidence,
                suggestion=suggestion,
                confidence=0.98,
                reviewed_by_human=True
            )
        ]
