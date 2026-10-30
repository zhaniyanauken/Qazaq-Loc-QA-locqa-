"""
Unit tests for QazCorpus and TBISozdik integration.
"""

import unittest
from locqa.corpus_client import KazakhLinguisticAuthority, TBISozdikClient, QazCorpusClient


class TestCorpusIntegration(unittest.TestCase):

    def test_url_generators(self):
        sozdik_url = KazakhLinguisticAuthority.get_sozdik_url("қателік")
        self.assertIn("tbisozdik.kz", sozdik_url)
        self.assertIn("%D2%9B%D0%B0%D1%82%D0%B5%D0%BB%D1%96%D0%BA", sozdik_url)

        corpus_url = KazakhLinguisticAuthority.get_corpus_url("жалға алу")
        self.assertIn("qazcorpus.kz", corpus_url)
        self.assertIn("%D0%B6%D0%B0%D0%BB%D2%93%D0%B0%20%D0%B0%D0%BB%D1%83", corpus_url)

    def test_cached_lookup(self):
        client = TBISozdikClient()
        # Seed cache
        client.cache["тест_сөз"] = {"word": "тест_сөз", "found": True, "lemma": "тест", "url": "https://tbisozdik.kz/"}
        res = client.lookup("тест_сөз")
        self.assertTrue(res["found"])
        self.assertEqual(res["lemma"], "тест")


if __name__ == "__main__":
    unittest.main()
