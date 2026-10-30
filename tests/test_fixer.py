"""
Unit tests for Fixer engine and Flutter compatibility.
"""

import unittest
from locqa.models import Finding
from locqa.fixer import Fixer


class TestFixer(unittest.TestCase):

    def test_apply_fixes_reviewed_by_human(self):
        targets = {
            "garage_rent_button": "Жалға алу үшін басыңыз",
            "btn_ok": "Жарайды"
        }
        metadata = {
            "garage_rent_button": {"description": "Кнопка аренды гаража"}
        }

        finding = Finding(
            key="garage_rent_button",
            issue_type="length_overflow",
            severity="high",
            source="Арендовать",
            target="Жалға алу үшін басыңыз",
            evidence="22 символов против 10 в исходнике",
            suggestion="Жалға алу",
            confidence=0.95,
            reviewed_by_human=True
        )

        fixer = Fixer(reviewer_name="native_kk_qa")
        fixed_strings, fixed_meta, stats = fixer.apply_fixes(
            targets=targets,
            findings=[finding],
            metadata=metadata
        )

        # Value should be updated to suggestion
        self.assertEqual(fixed_strings["garage_rent_button"], "Жалға алу")
        self.assertEqual(fixed_strings["btn_ok"], "Жарайды")

        # @key metadata must contain reviewed_by_human: True
        meta_entry = fixed_meta["garage_rent_button"]
        self.assertTrue(meta_entry.get("reviewed_by_human"))
        self.assertEqual(meta_entry.get("review_status"), "approved")
        self.assertEqual(meta_entry.get("reviewer"), "native_kk_qa")
        self.assertEqual(meta_entry.get("original_target"), "Жалға алу үшін басыңыз")

        self.assertEqual(stats["fixed_keys"], 1)


if __name__ == "__main__":
    unittest.main()
