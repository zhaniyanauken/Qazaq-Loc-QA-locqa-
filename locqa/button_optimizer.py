"""
Button & UI length optimizer with short, elegant synonyms for mobile game interfaces.
Prevents text clipping, wrapping, and UI distortion in Grand Mobile buttons and tabs.
"""

import re
from typing import Dict, List, Optional, Any, Tuple


# Concise, natural synonyms for mobile game UI buttons (Kazakh)
KK_BUTTON_SYNONYMS: Dict[str, List[str]] = {
    # Verbose phrases -> [Concise Primary, Short Alternative]
    "жалға алу үшін басыңыз": ["Жалға алу", "Жалдау"],
    "жалға алу үшін": ["Жалға алу", "Жалдау"],
    "сатып алу батырмасын басыңыз": ["Сатып алу", "Алу"],
    "сатып алу үшін": ["Сатып алу", "Алу"],
    "серверге кіру үшін осында басыңыз": ["Кіру"],
    "серверге кіру": ["Кіру"],
    "көліктен дереу шығу үшін басыңыз": ["Шығу"],
    "көліктен шығу": ["Шығу"],
    "қаруды қолыңызға тағып алыңыз": ["Тағу", "Қолдану"],
    "көлікті шеберханада толық жөндеу": ["Жөндеу"],
    "көлікті жөндеу": ["Жөндеу"],
    "жанармай құю станциясында толтыру": ["Құю", "Жанармай"],
    "жанармай құю": ["Құю", "Жанармай"],
    "ойыншыларға көмек көрсету бөлімі": ["Көмек"],
    "көмек көрсету": ["Көмек"],
    "автокөлікті тюнингтеу және жақсарту": ["Тюнинг"],
    "көлік баптаулары": ["Тюнинг"],
    "ақпаратты толық сақтау қажет": ["Сақтау"],
    "деректерді сақтау": ["Сақтау"],
    "артқа қарай қайту үшін басыңыз": ["Артқа"],
    "артқа қайту": ["Артқа"],
    "бас тартып терезені жабу": ["Бас тарту", "Жабу"],
    "бас тарту қажет": ["Бас тарту"],
    "растап келісім беру": ["Растау"],
    "өтінішті растау": ["Растау"],
    "баптаулар бөліміне өту": ["Баптаулар"],
    "негізгі баптаулар": ["Баптаулар"],
    "жаңа хабарлама жазу": ["Жазу"],
    "тапсырысты қабылдау": ["Қабылдау"],
    "тапсырысты аяқтау": ["Аяқтау"],
}

# Concise synonyms for mobile UI buttons (Uzbek)
UZ_BUTTON_SYNONYMS: Dict[str, List[str]] = {
    "ijaraga olish uchun bosing": ["Ijaraga", "Ijara"],
    "ijaraga olish": ["Ijaraga", "Ijara"],
    "sotib olish tugmasini bosing": ["Sotib olish", "Olish"],
    "sotib olish uchun": ["Sotib olish", "Olish"],
    "serverga kirish uchun bosing": ["Kirish"],
    "serverga kirish": ["Kirish"],
    "mashinadan tezda chiqish": ["Chiqish"],
    "mashinadan chiqish": ["Chiqish"],
    "saqlash va davom etish": ["Saqlash"],
    "ma'lumotlarni saqlash": ["Saqlash"],
    "tasdiqlash uchun bosing": ["Tasdiqlash"],
    "bekor qilish tugmasi": ["Bekor qilish", "Bekor"],
    "orqaga qaytish uchun": ["Orqaga"],
    "sozlamalar bo'limi": ["Sozlamalar"],
    "yordam ko'rsatish": ["Yordam"],
    "buyurtmani qabul qilish": ["Qabul qilish"],
    "buyurtmani yakunlash": ["Tugatish", "Yakunlash"],
}

# Verbose filler patterns that cause length overflow in mobile UI buttons
VERBOSE_FILLERS = re.compile(
    r"\s+(?:үшін\s+басыңыз|үшін\s+басу|батырмасын\s+басыңыз|батырмасы|жасау\s+үшін|ету\s+үшін|"
    r"uchun\s+bosing|tugmasini\s+bosing|tugmasi|qilish\s+uchun)$",
    re.IGNORECASE
)


class ButtonOptimizer:
    """Evaluates and suggests compact, elegant synonyms for UI elements."""

    MAX_BUTTON_LENGTH = 16  # Recommended max characters for mobile buttons
    MAX_TAB_LENGTH = 12     # Recommended max characters for navigation tabs

    @classmethod
    def optimize(
        cls,
        key: str,
        text: str,
        lang: str = "kk",
        source_text: str = ""
    ) -> Dict[str, Any]:
        """
        Analyzes UI text length, checks for mobile overflow, and provides short synonyms.
        """
        clean_text = text.strip()
        length = len(clean_text)

        is_button = any(s in key.lower() for s in ["_btn", "_button", "_action", "button"])
        is_tab = any(s in key.lower() for s in ["_tab", "tab", "_nav", "_lbl", "_label"])

        max_allowed = cls.MAX_BUTTON_LENGTH if is_button else (cls.MAX_TAB_LENGTH if is_tab else 25)
        is_overflow = length > max_allowed and (is_button or is_tab or (source_text and len(source_text) <= 12 and length >= 20))

        synonyms_dict = KK_BUTTON_SYNONYMS if lang.lower().startswith("kk") else UZ_BUTTON_SYNONYMS

        recommended = clean_text
        candidates: List[str] = []

        # 1. Exact dictionary match for verbose phrases
        lower_text = clean_text.lower()
        if lower_text in synonyms_dict:
            candidates = synonyms_dict[lower_text]
            recommended = candidates[0]
        else:
            # 2. Heuristic filler stripping
            stripped = VERBOSE_FILLERS.sub("", clean_text)
            if stripped != clean_text:
                recommended = stripped
                candidates = [stripped]

        # 3. Capitalization matching
        if clean_text.isupper() and recommended != clean_text:
            recommended = recommended.upper()

        saving = length - len(recommended)

        return {
            "key": key,
            "original": clean_text,
            "original_length": length,
            "is_overflow": is_overflow,
            "max_recommended": max_allowed,
            "recommended_synonym": recommended if recommended != clean_text else "",
            "recommended_length": len(recommended) if recommended != clean_text else length,
            "char_saving": max(0, saving),
            "candidates": candidates,
            "is_button": is_button,
            "is_tab": is_tab
        }
