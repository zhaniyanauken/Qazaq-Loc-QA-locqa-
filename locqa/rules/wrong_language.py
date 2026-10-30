"""
Rule: wrong_language
Detects text in the wrong language (e.g., Uzbek or English inserted into Kazakh ARB).
"""

import re
from typing import Dict, List, Optional, Set
from .base import BaseRule, RuleContext
from ..models import Finding, Severity, IssueType


# Characteristic Uzbek words (in Latin or Cyrillic)
UZBEK_MARKER_WORDS: Set[str] = {
    "uchun", "bosing", "kerak", "yo'q", "bo'lim", "o'yin", "soat",
    "xush", "kelibsiz", "haqida", "saqlash", "yopish", "o'chirish",
    "bekor", "qilish", "yangi", "foydalanuvchi", "parol", "shahar",
    "sozlamalar", "mashina", "boshlash", "chiqish", "kirish",
    # Uzbek Cyrillic markers
    "бўлим", "ўйин", "керак", "йўқ", "соат", "созламалар", "босинг"
}

# English phrases that accidentally end up in target
ENGLISH_COMMON_UI: Dict[str, str] = {
    "cancel": "Бас тарту",
    "confirm": "Растау",
    "settings": "Баптаулар",
    "save": "Сақтау",
    "delete": "Жою",
    "close": "Жабу",
    "back": "Артқа",
    "next": "Келесі",
    "start": "Бастау",
    "play": "Ойнау",
    "profile": "Профиль",
    "login": "Кіру",
    "register": "Тіркелу",
    "logout": "Шығу"
}


class WrongLanguageRule(BaseRule):
    rule_id = IssueType.WRONG_LANGUAGE.value
    description = "Текст на другом языке (например, узбекский перевод или английские фразы в казахском файле)"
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

        target_clean = target.strip()
        target_lower = target_clean.lower()
        words = re.findall(r"[a-zA-Zа-яәғқңөұүһіА-ЯӘҒҚҢӨҰҮҺІ'`]+", target_lower)

        # 1. Check for Uzbek language markers
        found_uzbek_words = [w for w in words if w in UZBEK_MARKER_WORDS]
        # Also check for Uzbek Cyrillic 'ў' or 'Ў'
        has_uzbek_char = "ў" in target_lower

        if found_uzbek_words or has_uzbek_char:
            marker_desc = ", ".join(found_uzbek_words) if found_uzbek_words else "символ 'ў'"
            evidence = (
                f"Обнаружен текст на узбекском языке в казахском файле локализации: {marker_desc}."
            )
            return [
                Finding(
                    key=key,
                    issue_type=self.rule_id,
                    severity=self.default_severity.value,
                    source=source or "",
                    target=target,
                    evidence=evidence,
                    suggestion="",
                    confidence=0.98,
                    reviewed_by_human=True
                )
            ]

        # 2. Check for English interface strings when target language is Kazakh
        if target_lower in ENGLISH_COMMON_UI and source and source.strip().lower() != target_lower:
            kk_suggestion = ENGLISH_COMMON_UI[target_lower]
            evidence = f"В целевом казахском переводе оставлен английский текст '{target}'"
            return [
                Finding(
                    key=key,
                    issue_type=self.rule_id,
                    severity=self.default_severity.value,
                    source=source,
                    target=target,
                    evidence=evidence,
                    suggestion=kk_suggestion,
                    confidence=0.96,
                    reviewed_by_human=True
                )
            ]

        return []
