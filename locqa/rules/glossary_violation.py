"""
Rule: glossary_violation
Checks if source gaming terms are translated strictly according to glossary.csv.
"""

import re
from typing import List, Optional
from .base import BaseRule, RuleContext
from ..models import Finding, Severity, IssueType


class GlossaryViolationRule(BaseRule):
    rule_id = IssueType.GLOSSARY_VIOLATION.value
    description = "Термин переведен не по утвержденному глоссарию (фракция, семья, Grand Coins, бизнес, варн)"
    default_severity = Severity.HIGH

    def check(
        self,
        key: str,
        source: Optional[str],
        target: Optional[str],
        context: RuleContext
    ) -> List[Finding]:
        if not source or not target or not context.glossary:
            return []

        # Find any glossary terms present in the Russian source
        matches = context.glossary.find_ru_matches(source)
        if not matches:
            return []

        findings = []
        for entry, matched_ru in matches:
            # Check if target contains the approved Kazakh term (including inflected forms)
            has_approved_term = context.glossary.contains_kk_term(target, entry.term_kk)

            if not has_approved_term:
                evidence = (
                    f"Термин '{entry.term_ru}' из глоссария должен переводиться как '{entry.term_kk}', "
                    f"однако в переводе ('{target}') этот термин не найден или переведен иначе."
                )
                if entry.comment:
                    evidence += f" Примечание глоссария: {entry.comment}."

                # Attempt suggestion by intelligent replacement
                suggestion = ""
                # If target is short or source is single term
                if source.strip().lower() == entry.term_ru.lower():
                    suggestion = entry.term_kk
                else:
                    # Generic substitution guidance
                    suggestion = f"{entry.term_kk} (в контексте '{entry.term_ru}')"

                findings.append(
                    Finding(
                        key=key,
                        issue_type=self.rule_id,
                        severity=self.default_severity.value,
                        source=source,
                        target=target,
                        evidence=evidence,
                        suggestion=suggestion,
                        confidence=0.93,
                        reviewed_by_human=True
                    )
                )

        return findings
