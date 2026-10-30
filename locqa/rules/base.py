"""
Base class and registry for localization QA rules.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from ..models import Finding, Severity, IssueType


class RuleContext:
    """Shared context passed to each rule during evaluation."""
    def __init__(
        self,
        glossary=None,
        all_sources: Optional[Dict[str, str]] = None,
        all_targets: Optional[Dict[str, str]] = None,
        all_metadata: Optional[Dict[str, Dict[str, Any]]] = None,
        target_lang: str = "kk",
    ):
        self.glossary = glossary
        self.all_sources = all_sources or {}
        self.all_targets = all_targets or {}
        self.all_metadata = all_metadata or {}
        self.target_lang = target_lang


class BaseRule(ABC):
    """Abstract base rule for localization quality checks."""

    rule_id: str = "base_rule"
    description: str = "Base rule"
    default_severity: Severity = Severity.MEDIUM

    @abstractmethod
    def check(
        self,
        key: str,
        source: Optional[str],
        target: Optional[str],
        context: RuleContext
    ) -> List[Finding]:
        """
        Evaluates a key against source and target translation.
        Returns a list of Findings (empty if valid).
        """
        pass
