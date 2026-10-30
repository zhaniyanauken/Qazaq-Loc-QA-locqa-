"""
Integration client for the National Corpus of the Kazakh Language (qazcorpus.kz)
and the Universal Electronic Dictionary (tbisozdik.kz) by the Akhmet Baitursynuly Institute of Linguistics.
"""

import json
import os
import re
import urllib.parse
import urllib.request
from typing import Dict, Any, Optional, List


CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".corpus_cache")


class CorpusCache:
    """Simple JSON file cache for external linguistic API and web queries."""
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


class TBISozdikClient:
    """
    Client for tbisozdik.kz - Universal Electronic Dictionary of the Kazakh Language
    (Ахмет Байтұрсынұлы атындағы Тіл білімі институты).
    """
    BASE_URL = "https://tbisozdik.kz/indexSoz.php"

    def __init__(self):
        self.cache = CorpusCache.load("tbisozdik")

    def lookup(self, word: str, timeout: int = 5) -> Dict[str, Any]:
        """
        Looks up a word in the official electronic dictionary.
        Returns dictionary containing:
            - word: str
            - found: bool (whether word or its lemma exists in dictionary)
            - lemma: str (normalized canonical lemma)
            - url: str
        """
        word_clean = word.strip().lower()
        if not word_clean:
            return {"word": word, "found": False, "lemma": "", "url": ""}

        if word_clean in self.cache:
            return self.cache[word_clean]

        url = f"{self.BASE_URL}?soz={urllib.parse.quote(word_clean)}"
        result = {
            "word": word_clean,
            "found": False,
            "lemma": word_clean,
            "url": url,
            "source": "tbisozdik.kz (Ахмет Байтұрсынұлы атындағы Тіл білімі институты)"
        }

        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) QazaqLocQA/1.0"}
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                html = resp.read().decode("utf-8", errors="ignore")

                # Parse lemma from HTML: <p id="textInput">\s*(.*?)\s*</p>
                lemma_match = re.search(r'<p\s+id="textInput">\s*([^<\s]+)\s*</p>', html)
                if lemma_match:
                    parsed_lemma = lemma_match.group(1).strip()
                    # Check if dictionary has content
                    has_definition = 'id="audio"' in html or 'circle-text' in html or 'Lema' in html
                    result["found"] = True
                    result["lemma"] = parsed_lemma

                # Check if it was a not found message
                if "сөз табылмады" in html.lower() or "сөзі бойынша нәтиже табылмады" in html.lower():
                    result["found"] = False

        except Exception as e:
            # Fallback when offline
            result["error"] = str(e)

        self.cache[word_clean] = result
        CorpusCache.save("tbisozdik", self.cache)
        return result


class QazCorpusClient:
    """
    Client for qazcorpus.kz - National Corpus of the Kazakh Language
    (Қазақ тілінің ұлттық корпусы).
    """
    BASE_URL = "https://qazcorpus.kz/_negizgi-korpus/index1.php"

    def __init__(self):
        self.cache = CorpusCache.load("qazcorpus")

    def check_frequency(self, phrase: str, timeout: int = 5) -> Dict[str, Any]:
        """
        Checks phrase attestation in the National Corpus.
        Returns:
            - phrase: str
            - attested: bool
            - occurrences_found: bool
            - url: str
        """
        phrase_clean = phrase.strip().lower()
        if not phrase_clean:
            return {"phrase": phrase, "attested": False, "occurrences": 0, "url": ""}

        if phrase_clean in self.cache:
            return self.cache[phrase_clean]

        url = f"{self.BASE_URL}?soz={urllib.parse.quote(phrase_clean)}"
        result = {
            "phrase": phrase_clean,
            "attested": False,
            "occurrences": 0,
            "url": url,
            "source": "qazcorpus.kz (Қазақ тілінің ұлттық корпусы)"
        }

        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) QazaqLocQA/1.0"}
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                html = resp.read().decode("utf-8", errors="ignore")

                # If the page returned sample citation rows in the corpus table
                if phrase_clean in html and "table" in html:
                    # Count approximate occurrences
                    count = html.count(f">{phrase_clean}<") + html.count(phrase_clean)
                    result["attested"] = True
                    result["occurrences"] = max(1, count // 4)

                if "нәтиже табылмады" in html.lower() or "сөз табылмады" in html.lower():
                    result["attested"] = False
                    result["occurrences"] = 0

        except Exception as e:
            result["error"] = str(e)

        self.cache[phrase_clean] = result
        CorpusCache.save("qazcorpus", self.cache)
        return result


class KazakhLinguisticAuthority:
    """
    Combines tbisozdik.kz and qazcorpus.kz to provide authoritative
    validation and direct citation URLs for QA findings.
    """
    def __init__(self):
        self.sozdik = TBISozdikClient()
        self.corpus = QazCorpusClient()

    @staticmethod
    def get_sozdik_url(word: str) -> str:
        """Generates direct reference URL to tbisozdik.kz."""
        clean = re.sub(r"[^\w\s]", "", word).strip()
        first_word = clean.split()[0] if clean else word
        return f"https://tbisozdik.kz/indexSoz.php?soz={urllib.parse.quote(first_word)}"

    @staticmethod
    def get_corpus_url(phrase: str) -> str:
        """Generates direct reference URL to qazcorpus.kz."""
        clean = re.sub(r"[\{\}<>\"']", "", phrase).strip()
        return f"https://qazcorpus.kz/_negizgi-korpus/index1.php?soz={urllib.parse.quote(clean)}"

    def validate_term(self, term: str) -> Dict[str, Any]:
        """Validates term against both the universal dictionary and national corpus."""
        sozdik_info = self.sozdik.lookup(term)
        corpus_info = self.corpus.check_frequency(term)
        return {
            "term": term,
            "in_dictionary": sozdik_info.get("found", False),
            "dictionary_lemma": sozdik_info.get("lemma", ""),
            "sozdik_url": self.get_sozdik_url(term),
            "corpus_attested": corpus_info.get("attested", False),
            "corpus_url": self.get_corpus_url(term)
        }
