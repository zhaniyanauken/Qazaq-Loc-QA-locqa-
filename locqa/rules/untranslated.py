"""
Rule: untranslated
Checks for keys missing in target file or having empty text.
"""

from typing import List, Optional
from .base import BaseRule, RuleContext
from ..models import Finding, Severity, IssueType


class UntranslatedRule(BaseRule):
    rule_id = IssueType.UNTRANSLATED.value
    description = "Строка отсутствует в целевом языке или пустая"
    default_severity = Severity.HIGH

    def check(
        self,
        key: str,
        source: Optional[str],
        target: Optional[str],
        context: RuleContext
    ) -> List[Finding]:
        if source is None:
            return []

        # Target missing or completely empty/whitespace
        if target is None or target.strip() == "":
            # Attempt to suggest translation if in glossary or identical acronym
            suggestion = ""
            if context.glossary:
                ru_matches = context.glossary.find_ru_matches(source)
                if ru_matches and len(ru_matches) == 1 and ru_matches[0][0].term_ru.lower() == source.strip().lower():
                    suggestion = ru_matches[0][0].term_kk

            evidence = "Ключ полностью отсутствует в целевом файле" if target is None else "Строка перевода пустая или содержит только пробелы"

            return [
                Finding(
                    key=key,
                    issue_type=self.rule_id,
                    severity=self.default_severity.value,
                    source=source,
                    target=target or "",
                    evidence=evidence,
                    suggestion=suggestion,
                    confidence=1.0,
                    reviewed_by_human=True
                )
            ]

        return []
