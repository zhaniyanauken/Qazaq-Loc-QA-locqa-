"""
Universal Linguistic Authority client integrating official Kazakh and Uzbek linguistic portals:
Kazakh:
  - emle.kz (Қазақ тілінің орфографиялық электрондық базасы - Тіл Қазына)
  - sozdikqor.kz (Ұлттық сөздік қор)
  - tbisozdik.kz (Ахмет Байтұрсынұлы атындағы Тіл білімі институты сөздігі)
  - qazcorpus.kz (Қазақ тілінің ұлттық корпусы)
Uzbek:
  - imlo.uz / imlox.uz (O'zbek tilining imlo lug'ati)
  - izoh.uz (O'zbek tilining izohli lug'ati)
  - til.uz (O'zbek tili portali)
"""

import json
import os
import re
import urllib.parse
import urllib.request
from typing import Dict, Any, Optional, List


CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".corpus_cache")


class CorpusCache:
    """Persistent JSON file cache for linguistic portal queries."""
    @staticmethod
    def _get_path(name: str) -> str:
        os.makedirs(CACHE_DIR, exist_ok=True)
        return os.path.join(CACHE_DIR, f"{name}.json")

    @classmethod
    def load(cls, name: str) -> Dict[str, Any]:
        path = cls._get_path(name)
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    @classmethod
    def save(cls, name: str, data: Dict[str, Any]) -> None:
        path = cls._get_path(name)
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass


class KazakhLinguisticAuthority:
    """Authoritative client for official Kazakh dictionaries and corpora."""

    @staticmethod
    def get_emle_url(word: str) -> str:
        clean = re.sub(r"[^\w\s]", "", word).strip()
        first_word = clean.split()[0] if clean else word
        return f"https://emle.kz/kz/search?keyWord={urllib.parse.quote(first_word)}"

    @staticmethod
    def get_sozdikqor_url(word: str) -> str:
        clean = re.sub(r"[^\w\s]", "", word).strip()
        first_word = clean.split()[0] if clean else word
        return f"https://sozdikqor.kz/all_word?word={urllib.parse.quote(first_word)}"

    @staticmethod
    def get_tbisozdik_url(word: str) -> str:
        clean = re.sub(r"[^\w\s]", "", word).strip()
        first_word = clean.split()[0] if clean else word
        return f"https://tbisozdik.kz/indexSoz.php?soz={urllib.parse.quote(first_word)}"

    @staticmethod
    def get_qazcorpus_url(phrase: str) -> str:
        clean = re.sub(r"[\{\}<>\"']", "", phrase).strip()
        return f"https://qazcorpus.kz/_negizgi-korpus/index1.php?soz={urllib.parse.quote(clean)}"

    @classmethod
    def get_portal_links(cls, text: str) -> Dict[str, str]:
        """Returns direct links to all authoritative Kazakh linguistic portals."""
        return {
            "emle_kz": cls.get_emle_url(text),
            "sozdikqor_kz": cls.get_sozdikqor_url(text),
            "tbisozdik_kz": cls.get_tbisozdik_url(text),
            "qazcorpus_kz": cls.get_qazcorpus_url(text),
        }


class UzbekLinguisticAuthority:
    """Authoritative client for official Uzbek dictionaries and language portals."""

    @staticmethod
    def get_imlo_url(word: str) -> str:
        clean = re.sub(r"[^\w\s'`ʻʼ]", "", word).strip()
        first_word = clean.split()[0] if clean else word
        return f"https://imlo.uz/word/{urllib.parse.quote(first_word)}"

    @staticmethod
    def get_izoh_url(word: str) -> str:
        clean = re.sub(r"[^\w\s'`ʻʼ]", "", word).strip()
        first_word = clean.split()[0] if clean else word
        return f"https://izoh.uz/word/{urllib.parse.quote(first_word)}"

    @staticmethod
    def get_til_uz_url() -> str:
        return "https://til.uz/"

    @classmethod
    def get_portal_links(cls, text: str) -> Dict[str, str]:
        """Returns direct links to all authoritative Uzbek linguistic portals."""
        return {
            "imlo_uz": cls.get_imlo_url(text),
            "izoh_uz": cls.get_izoh_url(text),
            "til_uz": cls.get_til_uz_url(),
        }


class UniversalLinguisticAuthority:
    """Unified linguistic authority supporting both Kazakh and Uzbek."""

    @classmethod
    def get_links_for_language(cls, text: str, lang: str = "kk") -> Dict[str, str]:
        if lang.lower().startswith("uz"):
            return UzbekLinguisticAuthority.get_portal_links(text)
        return KazakhLinguisticAuthority.get_portal_links(text)
