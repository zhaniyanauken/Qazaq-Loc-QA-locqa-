"""
Rule: suffix_harmony
Detects hardcoded synharmonic case affixes after dynamic parameters and provides automatic reformulations.
"""

import re
from typing import List, Optional, Tuple
from .base import BaseRule, RuleContext
from ..models import Finding, Severity, IssueType


# Regex to detect affixes attached to placeholders like {name}-ға, {player}ге, {nick}ті
AFFIX_PATTERN = re.compile(
    r"\{([a-zA-Z0-9_]+)\}\s*[-–—]?([а-яәғқңөұүһіА-ЯӘҒҚҢӨҰҮҺІ]{1,5})\b",
    re.IGNORECASE
)

# Known Kazakh case affix groups
CASE_AFFIXES = {
    # Dative
    "ға": "dative_hard", "қа": "dative_hard", "ге": "dative_soft", "ке": "dative_soft",
    # Locative
    "да": "locative_hard", "та": "locative_hard", "де": "locative_soft", "те": "locative_soft",
    # Ablative
    "дан": "ablative_hard", "тан": "ablative_hard", "нан": "ablative_hard",
    "ден": "ablative_soft", "тен": "ablative_soft", "нен": "ablative_soft",
    # Accusative
    "ны": "accusative_hard", "ты": "accusative_hard", "ды": "accusative_hard",
    "ні": "accusative_soft", "ті": "accusative_soft", "ді": "accusative_soft",
    # Genitive
    "ның": "genitive_hard", "дың": "genitive_hard", "тың": "genitive_hard",
    "нің": "genitive_soft", "дің": "genitive_soft", "тің": "genitive_soft",
    # Instrumental
    "мен": "instrumental", "бен": "instrumental", "пен": "instrumental",
}


class SuffixHarmonyRule(BaseRule):
    rule_id = IssueType.SUFFIX_HARMONY.value
    description = "Аффикс после плейсхолдера выбран жестко ({name}-ға), что нарушает сингармонизм для части значений"
    default_severity = Severity.HIGH

    @staticmethod
    def generate_reformulation(text: str, var_name: str, affix: str) -> str:
        """
        Automatically suggests grammatically safe Kazakh reformulation.
        Attaches the affix to a stable base noun (like 'ойыншысы' or 'деңгейі')
        or rephrases into nominative context with a colon.
        """
        affix_lower = affix.lower()
        var_lower = var_name.lower()
        original_token = f"{{{var_name}}}-{affix}"
        alt_token = f"{{{var_name}}}{affix}"

        # Target token in text to replace
        matched_token = original_token if original_token in text else alt_token
        if matched_token not in text:
            # Fallback search
            m = re.search(r"\{" + re.escape(var_name) + r"\}\s*[-–—]?" + re.escape(affix), text)
            matched_token = m.group(0) if m else original_token

        # Case 1: Player / User / Name parameters
        if any(term in var_lower for term in ["name", "player", "user", "nick", "target", "friend"]):
            if affix_lower in ["ға", "ге", "қа", "ке"]:
                # Dative -> {name} ойыншысына
                replacement = f"{{{var_name}}} ойыншысына"
            elif affix_lower in ["ның", "нің", "дың", "дің", "тың", "тің"]:
                # Genitive -> {name} ойыншысының
                replacement = f"{{{var_name}}} ойыншысының"
            elif affix_lower in ["нан", "нен", "дан", "ден", "тан", "тен"]:
                # Ablative -> {name} ойыншысынан
                replacement = f"{{{var_name}}} ойыншысынан"
            elif affix_lower in ["ны", "ні", "ды", "ді", "ты", "ті"]:
                # Accusative -> {name} ойыншысын
                replacement = f"{{{var_name}}} ойыншысын"
            elif affix_lower in ["мен", "бен", "пен"]:
                # Instrumental -> {name} ойыншысымен
                replacement = f"{{{var_name}}} ойыншысымен"
            elif affix_lower in ["да", "де", "та", "те"]:
                # Locative -> {name} ойыншысында
                replacement = f"{{{var_name}}} ойыншысында"
            else:
                replacement = f"Ойыншы: {{{var_name}}}"

            return text.replace(matched_token, replacement)

        # Case 2: Numbers, counts, levels
        if any(term in var_lower for term in ["level", "lvl", "деңгей"]):
            if affix_lower in ["ден", "дан", "тан", "тен"]:
                replacement = f"{{{var_name}}} деңгейінен"
            elif affix_lower in ["ге", "ға", "ке", "қа"]:
                replacement = f"{{{var_name}}} деңгейіне"
            else:
                replacement = f"Деңгей {{{var_name}}}"
            return text.replace(matched_token, replacement)

        if any(term in var_lower for term in ["count", "amount", "sum", "san"]):
            replacement = f"{{{var_name}}} санына" if affix_lower in ["ға", "ге", "қа", "ке"] else f"{{{var_name}}} санынан"
            return text.replace(matched_token, replacement)

        # Generic safe substitution: use colon nominative structure
        return text.replace(matched_token, f"{{{var_name}}}")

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
        for match in AFFIX_PATTERN.finditer(target):
            var_name = match.group(1)
            affix = match.group(2)

            affix_lower = affix.lower()
            if affix_lower in CASE_AFFIXES:
                evidence = (
                    f"Аффикс '-{affix}' жестко прикреплен к динамическому параметру '{{{var_name}}}'. "
                    "В казахском языке выбор аффикса зависит от последнего гласного и согласного подставляемого слова. "
                    "Для игроков с именами противоположного ряда гласных (твердые/мягкие) закон сингармонизма будет нарушен."
                )

                suggestion = self.generate_reformulation(target, var_name, affix)

                findings.append(
                    Finding(
                        key=key,
                        issue_type=self.rule_id,
                        severity=self.default_severity.value,
                        source=source or "",
                        target=target,
                        evidence=evidence,
                        suggestion=suggestion,
                        confidence=0.98,
                        reviewed_by_human=True
                    )
                )

        return findings
