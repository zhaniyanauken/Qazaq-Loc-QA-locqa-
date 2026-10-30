"""
Rule: plural_mismatch
Validates Flutter ICU plural and select formats for completeness and syntax.
"""

from typing import List, Optional
from .base import BaseRule, RuleContext
from ..parser import ARBParser
from ..models import Finding, Severity, IssueType


class PluralMismatchRule(BaseRule):
    rule_id = IssueType.PLURAL_MISMATCH.value
    description = "Сломанные или неполные ICU-формы множественного числа (plural/select)"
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

        src_icu = ARBParser.parse_icu_plurals(source)
        tgt_icu = ARBParser.parse_icu_plurals(target)

        # 1. Source uses ICU plural/select, but target does not
        if src_icu and not tgt_icu:
            vars_list = ", ".join(f"{{{b['variable']}}}" for b in src_icu)
            evidence = (
                f"Исходник использует ICU-форму множественного числа/селектора для {vars_list}, "
                "а в переводе ICU-синтаксис отсутствует."
            )
            return [
                Finding(
                    key=key,
                    issue_type=self.rule_id,
                    severity=self.default_severity.value,
                    source=source,
                    target=target,
                    evidence=evidence,
                    suggestion="",
                    confidence=0.96,
                    reviewed_by_human=True
                )
            ]

        # 2. Target uses ICU, let's validate target blocks
        for tgt_block in tgt_icu:
            var_name = tgt_block["variable"]
            clauses = tgt_block["clauses"]

            # In ICU plural, the 'other' clause is strictly mandatory in Flutter
            if tgt_block["type"] == "plural" and "other" not in clauses:
                return [
                    Finding(
                        key=key,
                        issue_type=self.rule_id,
                        severity=self.default_severity.value,
                        source=source,
                        target=target,
                        evidence=f"В блоке множественного числа ICU для '{{{var_name}}}' отсутствует обязательная форма 'other'",
                        suggestion="",
                        confidence=0.97,
                        reviewed_by_human=True
                    )
                ]

        # 3. Target has ICU, but variable doesn't match source
        if src_icu and tgt_icu:
            src_vars = {b["variable"] for b in src_icu}
            tgt_vars = {b["variable"] for b in tgt_icu}
            if src_vars != tgt_vars:
                return [
                    Finding(
                        key=key,
                        issue_type=self.rule_id,
                        severity=self.default_severity.value,
                        source=source,
                        target=target,
                        evidence=f"Переменная ICU plural не совпадает: в исходнике {src_vars}, в переводе {tgt_vars}",
                        suggestion="",
                        confidence=0.95,
                        reviewed_by_human=True
                    )
                ]

        return []
