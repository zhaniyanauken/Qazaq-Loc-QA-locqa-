"""
Comprehensive unit tests for all 11 QA rule engines.
"""

import unittest
from locqa.models import Finding, IssueType, Severity
from locqa.rules.base import RuleContext
from locqa.rules.untranslated import UntranslatedRule
from locqa.rules.same_as_source import SameAsSourceRule
from locqa.rules.placeholder import PlaceholderMismatchRule
from locqa.rules.plural import PluralMismatchRule
from locqa.rules.glossary_violation import GlossaryViolationRule
from locqa.rules.length_overflow import LengthOverflowRule
from locqa.rules.machine_translation import MachineTranslationSuspectRule
from locqa.rules.inconsistent_term import InconsistentTermRule
from locqa.rules.suffix_harmony import SuffixHarmonyRule
from locqa.rules.orthography import OrthographyRule
from locqa.rules.wrong_language import WrongLanguageRule
from locqa.glossary import Glossary, GlossaryEntry


class TestAllRules(unittest.TestCase):

    def setUp(self):
        self.glossary = Glossary()
        self.glossary.add_entry(GlossaryEntry(term_ru="фракция", term_kk="фракция", term_en="Faction"))
        self.glossary.add_entry(GlossaryEntry(term_ru="семья", term_kk="отбасы", term_en="Family"))
        self.glossary.add_entry(GlossaryEntry(term_ru="Grand Coins", term_kk="Grand Coins", term_en="Grand Coins"))
        self.glossary.add_entry(GlossaryEntry(term_ru="бизнес", term_kk="бизнес", term_en="Business"))
        self.glossary.add_entry(GlossaryEntry(term_ru="варн", term_kk="варн", term_en="Warn"))
        self.glossary.add_entry(GlossaryEntry(term_ru="настройки", term_kk="баптаулар", term_en="Settings"))

        self.context = RuleContext(
            glossary=self.glossary,
            all_sources={"key1": "Настройки", "key2": "Настройки", "key3": "Настройки"},
            all_targets={"key1": "Баптаулар", "key2": "Баптаулар", "key3": "Параметрлер"}
        )

    # 1. untranslated
    def test_untranslated(self):
        rule = UntranslatedRule()
        # Missing
        f = rule.check("test_key", "Войти", None, self.context)
        self.assertEqual(len(f), 1)
        self.assertEqual(f[0].issue_type, IssueType.UNTRANSLATED.value)

        # Empty
        f_empty = rule.check("test_key", "Войти", "   ", self.context)
        self.assertEqual(len(f_empty), 1)

        # Present
        f_ok = rule.check("test_key", "Войти", "Кіру", self.context)
        self.assertEqual(len(f_ok), 0)

    # 2. same_as_source (with exemption filter)
    def test_same_as_source(self):
        rule = SameAsSourceRule()

        # Real Russian text copy-pasted
        f_bad = rule.check("garage_title", "Гараж игрока", "Гараж игрока", self.context)
        self.assertEqual(len(f_bad), 1)
        self.assertEqual(f_bad[0].issue_type, IssueType.SAME_AS_SOURCE.value)

        # Brand / Acronym exemption
        f_brand = rule.check("app_name", "Grand Mobile", "Grand Mobile", self.context)
        self.assertEqual(len(f_brand), 0)

        # Number exemption
        f_num = rule.check("counter", "100/1000", "100/1000", self.context)
        self.assertEqual(len(f_num), 0)

        # Token exemption
        f_tok = rule.check("user_nick", "<nick>", "<nick>", self.context)
        self.assertEqual(len(f_tok), 0)

    # 3. placeholder_mismatch
    def test_placeholder_mismatch(self):
        rule = PlaceholderMismatchRule()

        # Missing placeholder
        f_mis = rule.check("key_ph", "Привет, {name}!", "Сәлем!", self.context)
        self.assertEqual(len(f_mis), 1)
        self.assertEqual(f_mis[0].issue_type, IssueType.PLACEHOLDER_MISMATCH.value)

        # Typos in placeholder
        f_typo = rule.check("key_ph", "Осталось {count} шт", "Қалды {cnt} дана", self.context)
        self.assertEqual(len(f_typo), 1)

        # Unbalanced braces
        f_unb = rule.check("key_ph", "Текст {a}", "Текст {a", self.context)
        self.assertEqual(len(f_unb), 1)

    # 4. plural_mismatch
    def test_plural_mismatch(self):
        rule = PluralMismatchRule()

        src_icu = "{count, plural, one{{count} машина} other{{count} машин}}"
        # Target missing ICU
        f_missing = rule.check("cars_plur", src_icu, "{count} машина", self.context)
        self.assertEqual(len(f_missing), 1)

        # Target missing 'other'
        tgt_no_other = "{count, plural, one{{count} көлік}}"
        f_no_other = rule.check("cars_plur", src_icu, tgt_no_other, self.context)
        self.assertEqual(len(f_no_other), 1)

        # Valid ICU
        tgt_valid = "{count, plural, one{{count} көлік} other{{count} көлік}}"
        f_valid = rule.check("cars_plur", src_icu, tgt_valid, self.context)
        self.assertEqual(len(f_valid), 0)

    # 5. glossary_violation
    def test_glossary_violation(self):
        rule = GlossaryViolationRule()

        # Prohibited translation: 'бөлім' for 'фракция'
        f = rule.check("factions_join", "Вступить во фракцию", "Бөлімге кіру", self.context)
        self.assertEqual(len(f), 1)
        self.assertEqual(f[0].issue_type, IssueType.GLOSSARY_VIOLATION.value)

        # Valid translation with inflection: 'фракцияға кіру'
        f_ok = rule.check("factions_join", "Вступить во фракцию", "Фракцияға кіру", self.context)
        self.assertEqual(len(f_ok), 0)

    # 6. length_overflow
    def test_length_overflow(self):
        rule = LengthOverflowRule()

        # Overflow on button
        f_overflow = rule.check(
            "garage_rent_button",
            "Арендовать",
            "Жалға алу үшін басыңыз",
            self.context
        )
        self.assertEqual(len(f_overflow), 1)
        self.assertEqual(f_overflow[0].issue_type, IssueType.LENGTH_OVERFLOW.value)
        self.assertEqual(f_overflow[0].suggestion, "Жалға алу")

        # Normal button
        f_normal = rule.check("btn_ok", "ОК", "Жарайды", self.context)
        self.assertEqual(len(f_normal), 0)

    # 7. machine_translation_suspect
    def test_machine_translation_suspect(self):
        rule = MachineTranslationSuspectRule()

        # Calque 'в один клик' -> 'бір кликте'
        f_calque = rule.check("buy_promo", "Покупка в один клик", "Бір кликте сатып алу", self.context)
        self.assertEqual(len(f_calque), 1)
        self.assertEqual(f_calque[0].issue_type, IssueType.MACHINE_TRANSLATION_SUSPECT.value)

        # SVO verb-initial order: "Ашыңыз баптауларды"
        f_svo = rule.check("open_set", "Откройте настройки", "Ашыңыз баптауларды", self.context)
        self.assertEqual(len(f_svo), 1)

    # 8. inconsistent_term
    def test_inconsistent_term(self):
        rule = InconsistentTermRule()

        # key3 translated as "Параметрлер" while key1, key2 are "Баптаулар"
        f = rule.check("key3", "Настройки", "Параметрлер", self.context)
        self.assertEqual(len(f), 1)
        self.assertEqual(f[0].issue_type, IssueType.INCONSISTENT_TERM.value)
        self.assertEqual(f[0].suggestion, "Баптаулар")

        # key1 matches majority
        f_dominant = rule.check("key1", "Настройки", "Баптаулар", self.context)
        self.assertEqual(len(f_dominant), 0)

    # 9. suffix_harmony & reformulation
    def test_suffix_harmony(self):
        rule = SuffixHarmonyRule()

        # Synharmonic conflict with player name
        f = rule.check("quest_target", "Идите к {name}", "{name}-ға барыңыз", self.context)
        self.assertEqual(len(f), 1)
        self.assertEqual(f[0].issue_type, IssueType.SUFFIX_HARMONY.value)
        self.assertEqual(f[0].suggestion, "{name} ойыншысына барыңыз")

        # Dynamic level affix
        f_lvl = rule.check("level_req", "Выше {lvl} уровня", "{lvl}-ден жоғары", self.context)
        self.assertEqual(len(f_lvl), 1)
        self.assertEqual(f_lvl[0].suggestion, "{lvl} деңгейінен жоғары")

    # 10. orthography
    def test_orthography(self):
        rule = OrthographyRule()

        # Russian substitutes in Kazakh words: 'кате' -> 'қате', 'жане' -> 'және'
        f = rule.check("err_box", "Ошибка сети", "Байланыс кате орын алды", self.context)
        self.assertEqual(len(f), 1)
        self.assertEqual(f[0].issue_type, IssueType.ORTHOGRAPHY.value)
        self.assertIn("қате", f[0].suggestion)

    # 11. wrong_language
    def test_wrong_language(self):
        rule = WrongLanguageRule()

        # Uzbek words inside Kazakh file
        f_uz = rule.check("menu_btn", "Нажмите для меню", "Menyuni ochish uchun bosing", self.context)
        self.assertEqual(len(f_uz), 1)
        self.assertEqual(f_uz[0].issue_type, IssueType.WRONG_LANGUAGE.value)

        # Untranslated English in Kazakh
        f_en = rule.check("btn_cancel", "Отмена", "Cancel", self.context)
        self.assertEqual(len(f_en), 1)
        self.assertEqual(f_en[0].suggestion, "Бас тарту")


if __name__ == "__main__":
    unittest.main()
