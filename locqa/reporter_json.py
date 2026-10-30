"""
JSON report generator conforming strictly to Decentrathon 6.0 schema.
"""

import json
from typing import List, Dict, Any
from .models import Finding


class JSONReporter:
    """Exports findings list to JSON format matching tournament schema."""

    @staticmethod
    def save(findings: List[Finding], filepath: str, indent: int = 2) -> None:
        data = [f.to_dict() for f in findings]
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=indent)

    @staticmethod
    def dumps(findings: List[Finding], indent: int = 2) -> str:
        data = [f.to_dict() for f in findings]
        return json.dumps(data, ensure_ascii=False, indent=indent)
