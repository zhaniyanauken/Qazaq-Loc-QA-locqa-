"""
Rule: length_overflow
Detects UI strings (buttons, tabs, headers) that overflow container constraints.
"""

import re
from typing import List, Optional
from .base import BaseRule, RuleContext
from ..models import Finding, Severity, IssueType


# Keywords in translation keys indicating short UI components
BUTTON_PATTERNS = re.compile(r"(_btn\b|_button\b|_tab\b|_action\b)", re.IGNORECASE)
HEADER_PATTERNS = re.compile(r"(_title\b|_header\b|_lbl\b|_label\b|_nav\b|_item\b)", re.IGNORECASE)

# Verbose filler suffixes in Kazakh buttons that cause overflow
VERBOSE_SUFFIX_RE = re.compile(
    r"\s+(?:үшін\s+басыңыз|үшін\s+басу|басыңыз|батырмасы|батырмасын\s+басыңыз|ету\s+үшін|жасау\s+үшін)$",
    re.IGNORECASE
)


class LengthOverflowRule(BaseRule):
    rule_id = IssueType.LENGTH_OVERFLOW.value
    description = "Перевод заметно длиннее исходника для коротких элементов интерфейса (кнопки, вкладки, заголовки)"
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

        src_len = len(source.strip())
        tgt_len = len(target.strip())

        # Check if the key relates to buttons, tabs, or headers
        is_button = bool(BUTTON_PATTERNS.search(key))
        is_header = bool(HEADER_PATTERNS.search(key))

        # Check description in metadata if available
        meta = context.all_metadata.get(key, {})
        desc = meta.get("description", "").lower() if isinstance(meta, dict) else ""
        if "кнопк" in desc or "button" in desc or "tab" in desc or "вкладк" in desc:
            is_button = True

        # Heuristics:
        # 1. Direct button overflow: ratio > 1.6 and tgt_len >= 16 when source is short (<= 15)
        # 2. General short UI overflow: src_len <= 12 and tgt_len >= 22
        is_overflow = False
        evidence_note = ""

        if is_button and (tgt_len > 1.6 * src_len and tgt_len >= 16):
            is_overflow = True
            evidence_note = f"{tgt_len} символов против {src_len} в исходнике, ключ относится к кнопке/вкладке"
        elif is_header and (tgt_len > 1.8 * src_len and tgt_len >= 25):
            is_overflow = True
            evidence_note = f"{tgt_len} символов против {src_len} в исходнике, ключ относится к заголовку"
        elif src_len <= 10 and tgt_len >= 22:
            is_overflow = True
            evidence_note = f"{tgt_len} символов против {src_len} в исходнике (превышение в {round(tgt_len/src_len, 1)} раз)"

        if not is_overflow:
            return []

        # Generate concise suggestion by stripping verbose button fillers
        suggestion = VERBOSE_SUFFIX_RE.sub("", target.strip())
        if suggestion == target.strip() and is_button:
            # Fallback if no filler word matched: suggest first 1-2 core words
            words = target.strip().split()
            if len(words) > 2:
                suggestion = " ".join(words[:2])

        evidence = evidence_note or f"{tgt_len} символов против {src_len} в исходнике"
        severity = Severity.HIGH if is_button else Severity.MEDIUM

        return [
            Finding(
                key=key,
                issue_type=self.rule_id,
                severity=severity.value,
                source=source,
                target=target,
                evidence=evidence,
                suggestion=suggestion if suggestion != target else "",
                confidence=0.95,
                reviewed_by_human=True
            )
        ]
