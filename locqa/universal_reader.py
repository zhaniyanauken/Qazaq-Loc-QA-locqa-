"""
Universal Reader and Quality Evaluator supporting multi-format files:
ARB, JSON, CSV, PO, TXT, and direct single word/phrase text input.
Classifies entries into Valid, Suspicious, and Incorrect with instant auto-suggestions.
"""

import csv
import io
import json
import os
import re
from typing import Dict, Any, List, Optional, Tuple

from .parser import ARBParser
from .models import Finding, Severity, IssueType
from .rules import QAEngine
from .glossary import Glossary
from .button_optimizer import ButtonOptimizer
from .slang_analyzer import SlangAnalyzer
from .corpus_client import UniversalLinguisticAuthority
from .uzbek_qa import UzbekQAChecker


class UniversalReader:
    """Multi-format reader and QA inspector for localization strings."""

    @classmethod
    def parse_content(
        cls,
        content: str,
        filename: str = "",
        default_lang: str = "kk"
    ) -> Tuple[Dict[str, str], Dict[str, str]]:
        """
        Parses content in ARB, JSON, CSV, PO, or plain text.
        Returns:
            sources: Dict[key, source_str]
            targets: Dict[key, target_str]
        """
        ext = os.path.splitext(filename)[1].lower() if filename else ""

        # 1. ARB or JSON format
        if ext in [".arb", ".json"] or content.strip().startswith("{"):
            try:
                data = json.loads(content)
                sources = {}
                targets = {}
                for k, v in data.items():
                    if k.startswith("@"):
                        continue
                    targets[k] = str(v)
                    sources[k] = str(v)  # Single file input
                return sources, targets
            except Exception:
                pass

        # 2. CSV format
        if ext == ".csv" or ("," in content and "\n" in content):
            try:
                reader = csv.reader(io.StringIO(content))
                sources = {}
                targets = {}
                rows = list(reader)
                if rows:
                    header = [h.strip().lower() for h in rows[0]]
                    k_idx = header.index("key") if "key" in header else 0
                    s_idx = header.index("source") if "source" in header else (header.index("ru") if "ru" in header else 0)
                    t_idx = header.index("target") if "target" in header else (header.index(default_lang) if default_lang in header else (1 if len(header) > 1 else 0))

                    start_row = 1 if ("key" in header or "target" in header or "source" in header) else 0
                    for idx, row in enumerate(rows[start_row:]):
                        if not row:
                            continue
                        k = row[k_idx] if len(row) > k_idx else f"row_{idx+1}"
                        s = row[s_idx] if len(row) > s_idx else (row[0] if row else "")
                        t = row[t_idx] if len(row) > t_idx else (row[-1] if row else "")
                        sources[k] = s
                        targets[k] = t
                    if targets:
                        return sources, targets
            except Exception:
                pass

        # 3. PO format (GNU gettext)
        if ext == ".po" or "msgid" in content:
            sources = {}
            targets = {}
            msgid_pat = re.compile(r'msgid\s+"(.*)"')
            msgstr_pat = re.compile(r'msgstr\s+"(.*)"')

            lines = content.splitlines()
            current_id = ""
            current_key = 0
            for line in lines:
                m_id = msgid_pat.match(line.strip())
                m_str = msgstr_pat.match(line.strip())
                if m_id:
                    current_id = m_id.group(1)
                elif m_str and current_id:
                    current_key += 1
                    k = f"msg_{current_key}"
                    sources[k] = current_id
                    targets[k] = m_str.group(1)
                    current_id = ""
            if targets:
                return sources, targets

        # 4. Plain Text line-by-line or single phrase
        sources = {}
        targets = {}
        lines = [l.strip() for l in content.splitlines() if l.strip()]
        for idx, line in enumerate(lines):
            # Check if key: value format
            if ":" in line:
                k, v = line.split(":", 1)
                k = k.strip()
                v = v.strip()
            else:
                k = f"text_{idx+1}"
                v = line
            sources[k] = v
            targets[k] = v

        return sources, targets

    @classmethod
    def evaluate(
        cls,
        sources: Dict[str, str],
        targets: Dict[str, str],
        lang: str = "kk",
        glossary: Optional[Glossary] = None
    ) -> Dict[str, Any]:
        """
        Runs comprehensive QA audit and categorizes results into:
        Correct (Жарамды), Suspicious (Күмәнді), and Incorrect (Қате).
        """
        lang = "uz" if lang.lower().startswith("uz") else "kk"

        # 1. Run QA Rule Scan
        if lang == "uz":
            findings = UzbekQAChecker.check_uzbek(sources, targets)
        else:
            engine = QAEngine()
            findings = engine.scan(
                sources=sources,
                targets=targets,
                glossary=glossary,
                target_lang=lang
            )

        # 2. Map findings by key
        findings_by_key: Dict[str, List[Finding]] = {}
        for f in findings:
            findings_by_key.setdefault(f.key, []).append(f)

        # 3. Categorize all entries
        all_keys = set(sources.keys()) | set(targets.keys())

        valid_entries: List[Dict[str, Any]] = []
        suspicious_entries: List[Dict[str, Any]] = []
        error_entries: List[Dict[str, Any]] = []

        for key in sorted(all_keys):
            src = sources.get(key, "")
            tgt = targets.get(key, "")
            key_findings = findings_by_key.get(key, [])

            # Check button length and short synonyms
            btn_opt = ButtonOptimizer.optimize(key, tgt, lang=lang, source_text=src)

            # Check untranslatable slang
            slang_analysis = SlangAnalyzer.analyze_string(tgt or src)

            # Portal links (Emle, Sozdikqor, TBISozdik, QazCorpus, Imlo, Izoh, Til)
            links = UniversalLinguisticAuthority.get_links_for_language(tgt or src, lang=lang)

            if not key_findings:
                # If button length overflows without other errors, flag as suspicious
                if btn_opt["is_overflow"]:
                    entry = {
                        "key": key,
                        "source": src,
                        "target": tgt,
                        "issue_type": "length_overflow",
                        "severity": "medium",
                        "evidence": f"Ұзындығы {btn_opt['original_length']} таңба, батырма нормасынан асады (макс {btn_opt['max_recommended']}).",
                        "suggestion": btn_opt["recommended_synonym"] or (btn_opt["candidates"][0] if btn_opt["candidates"] else ""),
                        "btn_optimizer": btn_opt,
                        "slang_info": slang_analysis,
                        "portal_links": links
                    }
                    suspicious_entries.append(entry)
                else:
                    valid_entries.append({
                        "key": key,
                        "source": src,
                        "target": tgt,
                        "status": "valid",
                        "btn_optimizer": btn_opt,
                        "slang_info": slang_analysis,
                        "portal_links": links
                    })
            else:
                # Has errors / warnings
                primary_finding = key_findings[0]
                # Enhance suggestion with short synonym if button overflow
                suggested_fix = primary_finding.suggestion
                if btn_opt["is_overflow"] and btn_opt["recommended_synonym"]:
                    suggested_fix = btn_opt["recommended_synonym"]

                entry = {
                    "key": key,
                    "source": src,
                    "target": tgt,
                    "issue_type": primary_finding.issue_type,
                    "severity": primary_finding.severity,
                    "evidence": primary_finding.evidence,
                    "suggestion": suggested_fix,
                    "confidence": primary_finding.confidence,
                    "btn_optimizer": btn_opt,
                    "slang_info": slang_analysis,
                    "portal_links": links
                }

                if primary_finding.severity == "high":
                    error_entries.append(entry)
                else:
                    suspicious_entries.append(entry)

        total_count = len(all_keys)
        return {
            "lang": lang,
            "total_count": total_count,
            "valid_count": len(valid_entries),
            "suspicious_count": len(suspicious_entries),
            "error_count": len(error_entries),
            "quality_score": round((len(valid_entries) / max(1, total_count)) * 100, 1),
            "errors": error_entries,
            "suspicious": suspicious_entries,
            "valid": valid_entries[:50]  # Cap valid preview for efficiency
        }
