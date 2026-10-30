"""
Core data models for Qazaq Loc QA.
"""

from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Optional, Dict, Any, List


class Severity(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class IssueType(str, Enum):
    UNTRANSLATED = "untranslated"
    SAME_AS_SOURCE = "same_as_source"
    PLACEHOLDER_MISMATCH = "placeholder_mismatch"
    PLURAL_MISMATCH = "plural_mismatch"
    GLOSSARY_VIOLATION = "glossary_violation"
    LENGTH_OVERFLOW = "length_overflow"
    MACHINE_TRANSLATION_SUSPECT = "machine_translation_suspect"
    INCONSISTENT_TERM = "inconsistent_term"
    SUFFIX_HARMONY = "suffix_harmony"
    ORTHOGRAPHY = "orthography"
    WRONG_LANGUAGE = "wrong_language"


@dataclass
class Finding:
    """
    Quality finding representing an issue in a localized string.
    Strictly follows the Decentrathon 6.0 JSON report schema.
    """
    key: str
    issue_type: str
    severity: str
    source: str
    target: str
    evidence: str
    suggestion: str
    confidence: float
    reviewed_by_human: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "key": self.key,
            "issue_type": self.issue_type,
            "severity": self.severity,
            "source": self.source,
            "target": self.target,
            "evidence": self.evidence,
            "suggestion": self.suggestion,
            "confidence": round(float(self.confidence), 2),
            "reviewed_by_human": bool(self.reviewed_by_human)
        }


@dataclass
class ARBEntry:
    """Represents a single entry in an ARB file."""
    key: str
    value: str
    attributes: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GlossaryEntry:
    """Term from glossary.csv."""
    term_ru: str
    term_kk: str
    term_en: str
    comment: str = ""
    category: str = "general"
    prohibited_kk: List[str] = field(default_factory=list)
    case_sensitive: bool = False
