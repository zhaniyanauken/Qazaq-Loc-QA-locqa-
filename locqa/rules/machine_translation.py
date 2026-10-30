"""
Rule: machine_translation_suspect
Detects machine translation calques, unnatural word order, and Russian grammar copies in Kazakh.
"""

import re
from typing import List, Optional, Tuple
from .base import BaseRule, RuleContext
from ..models import Finding, Severity, IssueType


# Known Russian MT calques in Kazakh
MT_CALQUE_PATTERNS: List[Tuple[re.Pattern, str, str]] = [
    (
        re.compile(r"\bбір\s+(?:кликте|шертуде)\b", re.IGNORECASE),
        "Калька с русского 'в один клик'",
        "бір басумен"
    ),
    (
        re.compile(r"\bүстіне\s+басыңыз\b", re.IGNORECASE),
        "Калька с русского 'нажмите на'",
        "басыңыз"
    ),
    (
        re.compile(r"\b(?:уақыт|ай|күн|жыл)\s+ағымында\b", re.IGNORECASE),
        "Калька с русского 'в течение'",
        "ішінде"
    ),
    (
        re.compile(r"\bқателік\s+бойынша\b", re.IGNORECASE),
        "Калька с русского 'по ошибке'",
        "қателесіп"
    ),
    (
        re.compile(r"\bкезек\s+бойынша\b", re.IGNORECASE),
        "Калька с русского 'по очереди'",
        "кезекпен"
    ),
    (
        re.compile(r"\bқош\s+келдіңіз\s+(?:ішіне|арасына)\b", re.IGNORECASE),
        "Калька с русского 'добро пожаловать в'",
        "қош келдіңіз"
    ),
]

# Verb-initial imperative word order (SVO) typical of Russian MT:
# e.g., "Ашыңыз ...", "Таңдаңыз ...", "Жабыңыз ...", "Өшіріңіз ..." at start of multi-word sentences
SVO_VERB_INITIAL_RE = re.compile(
    r"^(Ашыңыз|Таңдаңыз|Жабыңыз|Өшіріңіз|Қосыңыз|Енгізіңіз|Тексеріңіз)\s+([а-яәғқңөұүһіА-ЯӘҒҚҢӨҰҮҺІ\w\s]+)$",
    re.IGNORECASE
)


class MachineTranslationSuspectRule(BaseRule):
    rule_id = IssueType.MACHINE_TRANSLATION_SUSPECT.value
    description = "Калька, неестественный порядок слов, русская грамматика в казахском тексте"
    default_severity = Severity.MEDIUM

    def check(
        self,
        key: str,
        source: Optional[str],
        target: Optional[str],
        context: RuleContext
    ) -> List[Finding]:
        if not source or not target:
            return []

        findings = []

        # 1. Check known calque patterns
        for pattern, reason, fix in MT_CALQUE_PATTERNS:
            match = pattern.search(target)
            if match:
                matched_str = match.group(0)
                evidence = f"{reason}: обнаружено выражение '{matched_str}'"
                suggestion = pattern.sub(fix, target)
                findings.append(
                    Finding(
                        key=key,
                        issue_type=self.rule_id,
                        severity=self.default_severity.value,
                        source=source,
                        target=target,
                        evidence=evidence,
                        suggestion=suggestion,
                        confidence=0.90,
                        reviewed_by_human=True
                    )
                )

        # 2. Check SVO imperative word order (verb placed first instead of SOV sentence-final)
        svo_match = SVO_VERB_INITIAL_RE.match(target.strip())
        if svo_match and not findings:
            verb = svo_match.group(1)
            rest = svo_match.group(2).strip()
            # If rest has words and doesn't end with a verb
            words = rest.split()
            if len(words) >= 1 and not rest.endswith("?"):
                evidence = (
                    f"Неестественный порядок слов для казахского языка (SVO вместо SOV): глагол-сказуемое '{verb}' "
                    "вынесен в начало предложения под влиянием русской грамматики."
                )
                suggestion = f"{rest} {verb.lower()}"
                findings.append(
                    Finding(
                        key=key,
                        issue_type=self.rule_id,
                        severity=self.default_severity.value,
                        source=source,
                        target=target,
                        evidence=evidence,
                        suggestion=suggestion,
                        confidence=0.86,
                        reviewed_by_human=True
                    )
                )

        return findings
