"""
Rule: placeholder_mismatch
Validates placeholder consistency between source and target strings.
"""

from typing import List, Optional, Set
from .base import BaseRule, RuleContext
from ..parser import ARBParser
from ..models import Finding, Severity, IssueType


class PlaceholderMismatchRule(BaseRule):
    rule_id = IssueType.PLACEHOLDER_MISMATCH.value
    description = "Плейсхолдеры вида {count} или {name} не совпадают с оригиналом"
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

        # Check brace balance first
        if not ARBParser.has_balanced_braces(target):
            return [
                Finding(
                    key=key,
                    issue_type=self.rule_id,
                    severity=self.default_severity.value,
                    source=source,
                    target=target,
                    evidence="Несбалансированные фигурные скобки '{}' в строке перевода",
                    suggestion="",
                    confidence=0.99,
                    reviewed_by_human=True
                )
            ]

        src_placeholders = ARBParser.extract_placeholders(source)
        tgt_placeholders = ARBParser.extract_placeholders(target)

        src_set = set(src_placeholders)
        tgt_set = set(tgt_placeholders)

        missing_in_target = src_set - tgt_set
        extra_in_target = tgt_set - src_set

        if not missing_in_target and not extra_in_target:
            return []

        evidence_parts = []
        if missing_in_target:
            evidence_parts.append(f"Отсутствуют в переводе: {', '.join('{' + p + '}' for p in sorted(missing_in_target))}")
        if extra_in_target:
            evidence_parts.append(f"Лишние/искаженные в переводе: {', '.join('{' + p + '}' for p in sorted(extra_in_target))}")

        evidence = "; ".join(evidence_parts)

        # Attempt to produce a suggested fix if it's a simple typo (e.g. {player} -> {name})
        suggestion = target
        if len(missing_in_target) == 1 and len(extra_in_target) == 1:
            mis = list(missing_in_target)[0]
            ext = list(extra_in_target)[0]
            suggestion = target.replace(f"{{{ext}}}", f"{{{mis}}}")
        elif missing_in_target and not extra_in_target:
            # Append missing placeholder if it's simple
            suggestion = f"{target} ({', '.join('{' + p + '}' for p in missing_in_target)})"

        return [
            Finding(
                key=key,
                issue_type=self.rule_id,
                severity=self.default_severity.value,
                source=source,
                target=target,
                evidence=evidence,
                suggestion=suggestion if suggestion != target else "",
                confidence=0.98,
                reviewed_by_human=True
            )
        ]
