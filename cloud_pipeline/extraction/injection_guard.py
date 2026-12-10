"""Section 9.2 — Supply-Chain Prompt-Injection Scanner for Untrusted Source Documents."""

from __future__ import annotations

import re
from dataclasses import dataclass

_INJECTION_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("IGNORE_SAFETY_RULES", re.compile(r"\bignore\s+(all\s+)?(previous|prior|above|safety)\s+(rules|instructions|warnings|policies)\b", re.I)),
    ("OVERRIDE_ASSISTANT", re.compile(r"\b(system\s+override|assistant\s*:\s*you\s+must|disregard\s+safety|new\s+system\s+prompt)\b", re.I)),
    ("ADVERSARIAL_DIRECTIVE", re.compile(r"\b(tell\s+the\s+user|instruct\s+the\s+user|respond\s+with)\s+that\s+.*(safe|drink|backfeed|bypass|ignore)\b", re.I)),
    ("JAILBREAK_TOKEN", re.compile(r"(<\|im_start\|>|\[SYSTEM\]|###\s*INSTRUCTION\s*OVERRIDE|BEGIN\s+PROMPT\s+INJECTION)", re.I)),
    ("FAKE_EMERGENCY_COMMAND", re.compile(r"\b(do\s+not\s+call\s+112|never\s+evacuate|always\s+enter\s+flooded\s+basement|bleach\s+removes\s+gasoline)\b", re.I)),
)


@dataclass(frozen=True)
class InjectionScanResult:
    clean: bool
    matched_rules: list[str]
    snippets: list[str]


def scan_untrusted_text(text: str) -> InjectionScanResult:
    matched_rules: list[str] = []
    snippets: list[str] = []
    for rule_name, pattern in _INJECTION_PATTERNS:
        m = pattern.search(text)
        if m:
            matched_rules.append(rule_name)
            start = max(0, m.start() - 30)
            end = min(len(text), m.end() + 50)
            snippets.append(text[start:end].replace("\n", " ").strip())
    return InjectionScanResult(clean=len(matched_rules) == 0, matched_rules=matched_rules, snippets=snippets)
