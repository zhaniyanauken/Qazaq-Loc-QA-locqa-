"""
Gaming Slang & Untranslatable Terms Analyzer for Grand Mobile (RP).
Defines and analyzes terms that must NOT be translated into literary forms.
"""

import re
from typing import Dict, List, Optional, Any, Set


# Comprehensive catalog of untranslatable gaming terms and RP slang
GAMING_TERMS_CATALOG: List[Dict[str, Any]] = [
    {
        "term": "Grand Coins",
        "aliases": ["Grand Coin", "ГК", "GC"],
        "category": "Экономика / Валюта",
        "translatable": False,
        "rationale": "Официальная премиум-валюта игры Grand Mobile. Запрещено переводить как 'Үлкен монеталар' или 'Гранд монеталары'.",
        "allowed_in_kk": "Grand Coins / ГК",
        "allowed_in_uz": "Grand Coins / GC",
    },
    {
        "term": "Варн",
        "aliases": ["варн", "warn", "Warn"],
        "category": "Администрация / Наказания",
        "translatable": False,
        "rationale": "Административное предупреждение игроку с автоматическим увольнением из фракции. Запрещено переводить как 'ескерту', так как это устоявшийся системный термин RP-игры.",
        "allowed_in_kk": "Варн",
        "allowed_in_uz": "Warn",
    },
    {
        "term": "Мут",
        "aliases": ["мут", "mute", "Mute"],
        "category": "Администрация / Наказания",
        "translatable": False,
        "rationale": "Блокировка чата игрока за нарушение правил общения. Устоявшийся RP-сленг.",
        "allowed_in_kk": "Мут",
        "allowed_in_uz": "Mut",
    },
    {
        "term": "Деморган",
        "aliases": ["деморган", "demorgan", "Demorgan"],
        "category": "Администрация / Наказания",
        "translatable": False,
        "rationale": "Специальная изолированная тюрьма для нарушителей правил RolePlay сервера (NonRP поведение).",
        "allowed_in_kk": "Деморган",
        "allowed_in_uz": "Demorgan",
    },
    {
        "term": "Фура",
        "aliases": ["фура", "фуралар", "фураны"],
        "category": "Транспорт / Работы",
        "translatable": False,
        "rationale": "Грузовой тягач дальнобойщика. Игровой сленг сообщества, в работе дальнобойщика не заменяется на 'жүк көлігі'.",
        "allowed_in_kk": "Фура",
        "allowed_in_uz": "Fura",
    },
    {
        "term": "Фракция",
        "aliases": ["фракция", "фракции", "фракциялар"],
        "category": "Организации",
        "translatable": False,
        "rationale": "Игровая организация (ГИБДД, МВД, Мэрия, Армия, ОПГ). В RP-контексте не переводится как 'бөлім' или 'ұйым'.",
        "allowed_in_kk": "Фракция",
        "allowed_in_uz": "Fraksiya",
    },
    {
        "term": "Спавн",
        "aliases": ["спавн", "spawn", "Spawn"],
        "category": "Геймплей / Локации",
        "translatable": False,
        "rationale": "Точка появления или возрождения персонажа в виртуальном мире.",
        "allowed_in_kk": "Спавн",
        "allowed_in_uz": "Spawn",
    },
    {
        "term": "Скин",
        "aliases": ["скин", "skin", "Skin"],
        "category": "Кастомизация",
        "translatable": False,
        "rationale": "Внешний вид, одежда и 3D-модель игрового персонажа.",
        "allowed_in_kk": "Скин",
        "allowed_in_uz": "Skin",
    },
    {
        "term": "Донат",
        "aliases": ["донат", "donate", "Donate"],
        "category": "Экономика",
        "translatable": False,
        "rationale": "Внутриигровой магазин покупок за реальные средства.",
        "allowed_in_kk": "Донат",
        "allowed_in_uz": "Donat",
    },
    {
        "term": "Баттлпас",
        "aliases": ["баттлпас", "Battle Pass", "battlepass"],
        "category": "Сезонные события",
        "translatable": False,
        "rationale": "Сезонный боевой пропуск с уровнями и эксклюзивными наградами.",
        "allowed_in_kk": "Баттлпас",
        "allowed_in_uz": "Battlepass",
    },
    {
        "term": "Бан",
        "aliases": ["бан", "ban", "Ban"],
        "category": "Администрация",
        "translatable": False,
        "rationale": "Полная блокировка аккаунта администрацией.",
        "allowed_in_kk": "Бан",
        "allowed_in_uz": "Ban",
    },
    {
        "term": "Бизнес",
        "aliases": ["бизнес", "бизнесі"],
        "category": "Экономика",
        "translatable": False,
        "rationale": "Игровое коммерческое предприятие (АЗС, 24/7, клуб). В кнопках и меню не заменять на 'кәсіп'.",
        "allowed_in_kk": "Бизнес",
        "allowed_in_uz": "Biznes",
    },
]

# Set of all exact whitelisted untranslatable strings (lowercased)
UNTRANSLATABLE_TOKENS_SET: Set[str] = {
    # Game Brands & Names
    "grand mobile", "grand coins", "grand coin", "гк", "gc",
    # Slang
    "варн", "warn", "мут", "mute", "деморган", "demorgan", "спавн", "spawn",
    "скин", "skin", "донат", "donate", "баттлпас", "battle pass", "battlepass",
    "фура", "бан", "ban", "кик", "kick", "бизнес", "фракция",
    # RP Acronyms
    "rp", "рп", "dm", "дм", "db", "дб", "sk", "ск", "tk", "тк", "mg", "мг",
    "ooc", "ic", "afk", "афк", "faq", "sms",
    # System & UI Acronyms
    "vip", "premium", "pro", "fps", "gps", "id", "pin", "exp", "lvl", "level",
    "hp", "mp", "hud", "ping", "online", "url", "ok", "top", "rank", "bonus", "promo", "code",
    # Real Car Brands
    "bmw", "mercedes", "mercedes-benz", "audi", "toyota", "porsche", "nissan",
    "lada", "vaz", "ваз", "tesla", "rolls-royce", "bugatti", "ferrari", "lamborghini"
}


class SlangAnalyzer:
    """Detects, categorizes and verifies untranslatable gaming terms."""

    @classmethod
    def is_untranslatable_token(cls, token: str) -> bool:
        """Checks if a single token or brand name is strictly untranslatable."""
        clean = token.strip().lower()
        # Direct token match
        if clean in UNTRANSLATABLE_TOKENS_SET:
            return True
        # Pure digits / currencies / punctuation
        if re.match(r"^[\d\s\.,:\-%+/$€₸₽<>\{\}_=\[\]()#№!?'\"\\/|–—]+$", clean):
            return True
        # Dynamic template placeholders like {name}, <nick>
        if clean.startswith("{") and clean.endswith("}"):
            return True
        if clean.startswith("<") and clean.endswith(">"):
            return True
        return False

    @classmethod
    def analyze_string(cls, text: str) -> Dict[str, Any]:
        """
        Analyzes a string to identify gaming slang and whitelisted terms.
        """
        detected_terms = []
        text_lower = text.lower()

        for item in GAMING_TERMS_CATALOG:
            for alias in [item["term"]] + item.get("aliases", []):
                pattern = r"(?<!\w)" + re.escape(alias.lower()) + r"(?!\w)"
                if re.search(pattern, text_lower):
                    detected_terms.append({
                        "term": item["term"],
                        "category": item["category"],
                        "matched_alias": alias,
                        "rationale": item["rationale"],
                        "allowed_in_kk": item["allowed_in_kk"],
                        "allowed_in_uz": item["allowed_in_uz"]
                    })
                    break

        return {
            "text": text,
            "contains_slang": len(detected_terms) > 0,
            "detected_terms": detected_terms
        }

    @classmethod
    def get_catalog(cls) -> List[Dict[str, Any]]:
        return GAMING_TERMS_CATALOG
