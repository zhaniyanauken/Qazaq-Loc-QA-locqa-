"""
ARB and ICU syntax parser for Flutter localization files.
Handles JSON with metadata keys (@key, @@locale), ICU placeholders, and plurals.
"""

import json
import re
from typing import Dict, Any, List, Tuple, Optional
from .models import ARBEntry


# Pattern for simple placeholders like {count}, {name}, {userId}
PLACEHOLDER_REGEX = re.compile(r"\{([a-zA-Z0-9_]+)\}")

# Pattern for ICU plural/select blocks like {count, plural, ...}
ICU_BLOCK_REGEX = re.compile(
    r"\{([a-zA-Z0-9_]+),\s*(plural|select|choice)\s*,\s*(.+)\}",
    re.DOTALL
)

# Pattern for ICU clauses inside a plural/select, e.g. =0{...} one{...} other{...}
ICU_CLAUSE_REGEX = re.compile(r"(=\d+|[a-zA-Z]+)\s*\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}")


class ARBParser:
    """Parser and writer for Flutter ARB localization files."""

    @staticmethod
    def load(filepath: str) -> Tuple[Dict[str, str], Dict[str, Dict[str, Any]], Dict[str, Any]]:
        """
        Loads an ARB file.
        Returns:
            strings: Dict[key, translated_string]
            metadata: Dict[key, metadata_dict] (e.g., @key attributes)
            global_meta: Dict[key, value] (e.g., @@locale, @@last_modified)
        """
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
        except UnicodeDecodeError:
            with open(filepath, "r", encoding="utf-8-sig") as f:
                data = json.load(f)

        strings: Dict[str, str] = {}
        metadata: Dict[str, Dict[str, Any]] = {}
        global_meta: Dict[str, Any] = {}

        for k, v in data.items():
            if k.startswith("@@"):
                global_meta[k] = v
            elif k.startswith("@"):
                target_key = k[1:]
                metadata[target_key] = v if isinstance(v, dict) else {"description": str(v)}
            else:
                strings[k] = str(v)

        return strings, metadata, global_meta

    @staticmethod
    def save(
        filepath: str,
        strings: Dict[str, str],
        metadata: Optional[Dict[str, Dict[str, Any]]] = None,
        global_meta: Optional[Dict[str, Any]] = None,
        indent: int = 2
    ) -> None:
        """
        Writes strings and metadata back to ARB format, guaranteed to be valid JSON
        compatible with `flutter gen-l10n`.
        """
        output: Dict[str, Any] = {}

        # 1. Global metadata first (e.g. @@locale)
        if global_meta:
            for k, v in global_meta.items():
                output[k] = v

        # 2. Key-value pairs with their associated @key metadata right after
        metadata = metadata or {}
        for k in sorted(strings.keys()):
            output[k] = strings[k]
            if k in metadata and metadata[k]:
                output[f"@{k}"] = metadata[k]

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=indent)

    @staticmethod
    def extract_placeholders(text: str) -> List[str]:
        """Extracts simple placeholders like ['count', 'name']."""
        if not text:
            return []
        matches = PLACEHOLDER_REGEX.findall(text)
        # Deduplicate while preserving order
        seen = set()
        result = []
        for m in matches:
            if m not in seen:
                seen.add(m)
                result.append(m)
        return result

    @staticmethod
    def parse_icu_plurals(text: str) -> List[Dict[str, Any]]:
        """
        Parses ICU plural/select blocks in a string.
        Returns list of dicts with variable, type, and parsed clauses.
        """
        if not text:
            return []
        blocks = []
        for match in ICU_BLOCK_REGEX.finditer(text):
            var_name = match.group(1).strip()
            block_type = match.group(2).strip()
            body = match.group(3).strip()

            clauses = {}
            for clause_match in ICU_CLAUSE_REGEX.finditer(body):
                selector = clause_match.group(1).strip()
                clause_content = clause_match.group(2).strip()
                clauses[selector] = clause_content

            blocks.append({
                "variable": var_name,
                "type": block_type,
                "raw": match.group(0),
                "clauses": clauses
            })
        return blocks

    @staticmethod
    def has_balanced_braces(text: str) -> bool:
        """Checks if all curly braces are properly balanced."""
        if not text:
            return True
        count = 0
        for char in text:
            if char == "{":
                count += 1
            elif char == "}":
                count -= 1
                if count < 0:
                    return False
        return count == 0
