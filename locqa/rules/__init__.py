"""
Registry of all 11 localization QA rules.
"""

from typing import List, Dict, Optional, Any
from .base import BaseRule, RuleContext
from .untranslated import UntranslatedRule
from .same_as_source import SameAsSourceRule
from .placeholder import PlaceholderMismatchRule
from .plural import PluralMismatchRule
from .glossary_violation import GlossaryViolationRule
from .length_overflow import LengthOverflowRule
from .machine_translation import MachineTranslationSuspectRule
from .inconsistent_term import InconsistentTermRule
from .suffix_harmony import SuffixHarmonyRule
from .orthography import OrthographyRule
from .wrong_language import WrongLanguageRule
from ..models import Finding


def get_default_rules() -> List[BaseRule]:
    """Returns an ordered list of all 11 default QA rules."""
    return [
        UntranslatedRule(),
        SameAsSourceRule(),
        PlaceholderMismatchRule(),
        PluralMismatchRule(),
        GlossaryViolationRule(),
        LengthOverflowRule(),
        MachineTranslationSuspectRule(),
        InconsistentTermRule(),
        SuffixHarmonyRule(),
        OrthographyRule(),
        WrongLanguageRule(),
    ]


class QAEngine:
    """Orchestrates multi-rule QA scanning over source and target ARB files."""

    def __init__(self, rules: Optional[List[BaseRule]] = None):
        self.rules = rules or get_default_rules()

    def scan(
        self,
        sources: Dict[str, str],
        targets: Dict[str, str],
        metadata: Optional[Dict[str, Dict[str, Any]]] = None,
        glossary=None,
        target_lang: str = "kk"
    ) -> List[Finding]:
        """Runs all QA rules across all keys and collects findings."""
        context = RuleContext(
            glossary=glossary,
            all_sources=sources,
            all_targets=targets,
            all_metadata=metadata or {},
            target_lang=target_lang
        )

        all_findings: List[Finding] = []
        all_keys = set(sources.keys()) | set(targets.keys())

        # Sort keys deterministically
        for key in sorted(all_keys):
            if key == "currencySymbol":
                # Explicitly documented in Grand Mobile handout: currencySymbol uses private-use font char, not an error
                continue

            src = sources.get(key)
            tgt = targets.get(key)

            for rule in self.rules:
                findings = rule.check(key, src, tgt, context)
                if findings:
                    all_findings.extend(findings)

        return all_findings
