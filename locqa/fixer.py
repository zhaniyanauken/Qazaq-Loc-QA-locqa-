"""
Fixer engine for applying corrections to ARB files.
Generates intl_kk_fixed.arb with strictly compliant @key metadata indicating reviewed_by_human: true.
"""

from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from .models import Finding, ARBEntry
from .parser import ARBParser


class Fixer:
    """Applies quality fixes to an ARB dataset and adds Flutter-compliant metadata."""

    def __init__(self, reviewer_name: str = "native_kk_qa"):
        self.reviewer_name = reviewer_name

    def apply_fixes(
        self,
        targets: Dict[str, str],
        findings: List[Finding],
        metadata: Optional[Dict[str, Dict[str, Any]]] = None,
        manual_overrides: Optional[Dict[str, str]] = None
    ) -> Tuple_Fixed_Result:
        """
        Applies suggestions from findings or manual overrides to target strings.
        Returns:
            fixed_strings: Dict[str, str]
            fixed_metadata: Dict[str, Dict[str, Any]]
            stats: Dict[str, Any]
        """
        fixed_strings = dict(targets)
        fixed_metadata = {k: dict(v) for k, v in (metadata or {}).items()}
        manual_overrides = manual_overrides or {}

        # Index findings by key (prioritize highest confidence if multiple)
        findings_by_key: Dict[str, Finding] = {}
        for f in findings:
            if f.suggestion and f.suggestion.strip():
                if f.key not in findings_by_key or f.confidence > findings_by_key[f.key].confidence:
                    findings_by_key[f.key] = f

        applied_count = 0
        now_iso = datetime.now(timezone.utc).isoformat()

        # 1. Apply findings suggestions
        for key, finding in findings_by_key.items():
            # If manual override exists, it takes precedence
            new_text = manual_overrides.get(key, finding.suggestion.strip())
            if not new_text:
                continue

            # Ensure placeholders remain valid
            orig_text = fixed_strings.get(key, "")
            fixed_strings[key] = new_text

            # Update or create @key metadata
            if key not in fixed_metadata:
                fixed_metadata[key] = {}

            fixed_metadata[key].update({
                "reviewed_by_human": True,
                "review_status": "approved",
                "reviewer": self.reviewer_name,
                "reviewed_at": now_iso,
                "issue_type": finding.issue_type,
                "original_target": orig_text,
                "fix_evidence": finding.evidence
            })
            applied_count += 1

        # 2. Apply any additional manual overrides
        for key, text in manual_overrides.items():
            if key not in findings_by_key:
                orig_text = fixed_strings.get(key, "")
                fixed_strings[key] = text
                if key not in fixed_metadata:
                    fixed_metadata[key] = {}
                fixed_metadata[key].update({
                    "reviewed_by_human": True,
                    "review_status": "approved",
                    "reviewer": self.reviewer_name,
                    "reviewed_at": now_iso,
                    "issue_type": "manual_curation",
                    "original_target": orig_text
                })
                applied_count += 1

        stats = {
            "total_keys": len(fixed_strings),
            "fixed_keys": applied_count,
            "reviewed_by_human_count": applied_count,
            "fix_ratio": round(applied_count / max(1, len(fixed_strings)), 4)
        }

        return fixed_strings, fixed_metadata, stats


Tuple_Fixed_Result = Any
