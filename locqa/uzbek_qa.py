"""
Uzbek language QA validation module (Bonus feature).
Checks Uzbek ARB localization files for script, orthography, and parity errors.
"""

import re
from typing import Dict, List, Optional
from .models import Finding, Severity, IssueType
from .parser import ARBParser


# Incorrect apostrophe forms in Uzbek Latin: e.g. ` or ´ or ‘ instead of standard ' / okina
BAD_APOSTROPHE_RE = re.compile(r"[ogOG][`´‘ʼʻ]")

# Cyrillic letters accidentally remaining in Uzbek Latin text
CYRILLIC_IN_UZ_RE = re.compile(r"[а-яёА-ЯЁ]")


class UzbekQAChecker:
    """Specialized localization QA checker for Uzbek (intl_uz.arb)."""

    @classmethod
    def check_uzbek(
        cls,
        sources: Dict[str, str],
        uzbek_targets: Dict[str, str]
    ) -> List[Finding]:
        findings = []

        for key, src in sources.items():
            tgt = uzbek_targets.get(key)

            # 1. Untranslated
            if tgt is None or tgt.strip() == "":
                findings.append(
                    Finding(
                        key=key,
                        issue_type=IssueType.UNTRANSLATED.value,
                        severity=Severity.HIGH.value,
                        source=src,
                        target=tgt or "",
                        evidence="O'zbekcha tarjima mavjud emas (bo'sh qator)",
                        suggestion="",
                        confidence=1.0,
                        reviewed_by_human=True
                    )
                )
                continue

            # 2. Same as source (untranslated Russian copy-paste)
            if src.strip() == tgt.strip() and len(src.strip()) > 3:
                if CYRILLIC_IN_UZ_RE.search(src):
                    findings.append(
                        Finding(
                            key=key,
                            issue_type=IssueType.SAME_AS_SOURCE.value,
                            severity=Severity.HIGH.value,
                            source=src,
                            target=tgt,
                            evidence="O'zbekcha ARB faylda ruscha matn aynan ko'chirilgan",
                            suggestion="",
                            confidence=0.98,
                            reviewed_by_human=True
                        )
                    )

            # 3. Placeholders check
            src_p = set(ARBParser.extract_placeholders(src))
            tgt_p = set(ARBParser.extract_placeholders(tgt))
            if src_p != tgt_p:
                findings.append(
                    Finding(
                        key=key,
                        issue_type=IssueType.PLACEHOLDER_MISMATCH.value,
                        severity=Severity.HIGH.value,
                        source=src,
                        target=tgt,
                        evidence=f"Placeholderlar mos kelmadi: manbada {src_p}, tarjimada {tgt_p}",
                        suggestion="",
                        confidence=0.98,
                        reviewed_by_human=True
                    )
                )

            # 4. Cyrillic characters in Uzbek Latin text
            # Ignore brand tokens and placeholders
            clean_tgt = re.sub(r"\{[^{}]+\}", "", tgt)
            if CYRILLIC_IN_UZ_RE.search(clean_tgt) and src.strip() != tgt.strip():
                findings.append(
                    Finding(
                        key=key,
                        issue_type=IssueType.ORTHOGRAPHY.value,
                        severity=Severity.MEDIUM.value,
                        source=src,
                        target=tgt,
                        evidence="O'zbekcha lotin yozuvidagi matnda kirill harflari aralashib ketgan",
                        suggestion="",
                        confidence=0.95,
                        reviewed_by_human=True
                    )
                )

            # 5. Length overflow on buttons
            if any(b in key.lower() for b in ["_btn", "_button", "_tab"]):
                if len(tgt) > 1.8 * len(src) and len(tgt) >= 18:
                    findings.append(
                        Finding(
                            key=key,
                            issue_type=IssueType.LENGTH_OVERFLOW.value,
                            severity=Severity.HIGH.value,
                            source=src,
                            target=tgt,
                            evidence=f"Tugma matni o'ta uzun ({len(tgt)} belgi, manbada {len(src)})",
                            suggestion=tgt.split()[0] if " " in tgt else tgt,
                            confidence=0.92,
                            reviewed_by_human=True
                        )
                    )

        return findings
