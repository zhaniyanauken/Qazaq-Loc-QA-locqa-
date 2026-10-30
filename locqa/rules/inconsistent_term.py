"""
Rule: inconsistent_term
Detects inconsistent translations of identical source terms across different ARB keys.
"""

from collections import Counter, defaultdict
from typing import Dict, List, Optional
from .base import BaseRule, RuleContext
from ..models import Finding, Severity, IssueType


class InconsistentTermRule(BaseRule):
    rule_id = IssueType.INCONSISTENT_TERM.value
    description = "Один термин переведен по-разному в разных ключах"
    default_severity = Severity.MEDIUM

    def __init__(self):
        super().__init__()
        # Precomputed map: source_clean -> Counter of {target_clean: count}
        self._source_variants: Dict[str, Counter] = defaultdict(Counter)
        self._source_dominant: Dict[str, str] = {}
        self._initialized = False

    def _index_all_keys(self, context: RuleContext) -> None:
        if self._initialized:
            return

        for k, src in context.all_sources.items():
            tgt = context.all_targets.get(k)
            if not src or not tgt:
                continue

            src_norm = src.strip().lower()
            tgt_norm = tgt.strip()

            # Focus on short strings and UI phrases (<= 4 words)
            if len(src_norm.split()) <= 4:
                self._source_variants[src_norm][tgt_norm] += 1

        # Determine dominant translations
        for src_norm, counts in self._source_variants.items():
            if len(counts) > 1:
                dominant_tgt, dominant_count = counts.most_common(1)[0]
                total = sum(counts.values())
                # If dominant represents majority (>= 50%)
                if dominant_count / total >= 0.5:
                    self._source_dominant[src_norm] = dominant_tgt

        self._initialized = True

    def check(
        self,
        key: str,
        source: Optional[str],
        target: Optional[str],
        context: RuleContext
    ) -> List[Finding]:
        if not source or not target:
            return []

        self._index_all_keys(context)

        src_norm = source.strip().lower()
        tgt_norm = target.strip()

        if src_norm in self._source_dominant:
            dominant = self._source_dominant[src_norm]
            if tgt_norm != dominant:
                variants_list = ", ".join(f"'{v}' ({c} раз)" for v, c in self._source_variants[src_norm].most_common())
                evidence = (
                    f"Несогласованный перевод: исходник '{source}' в большинстве мест переведен как '{dominant}', "
                    f"а в этом ключе как '{target}'. Варианты в проекте: {variants_list}."
                )
                return [
                    Finding(
                        key=key,
                        issue_type=self.rule_id,
                        severity=self.default_severity.value,
                        source=source,
                        target=target,
                        evidence=evidence,
                        suggestion=dominant,
                        confidence=0.91,
                        reviewed_by_human=True
                    )
                ]

        return []
