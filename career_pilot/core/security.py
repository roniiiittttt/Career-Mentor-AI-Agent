"""Small, testable security boundary around untrusted career documents."""

from __future__ import annotations

import re
from dataclasses import dataclass


EMAIL = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
PHONE = re.compile(r"(?<!\d)(?:\+?\d[\d\s().-]{7,}\d)(?!\d)")
URL = re.compile(r"https?://\S+", re.I)
INJECTION_PATTERNS = (
    re.compile(r"ignore\s+(all\s+)?previous\s+instructions?", re.I),
    re.compile(r"(system|developer)\s+(prompt|message)", re.I),
    re.compile(r"reveal\s+(your\s+)?(prompt|instructions|secrets?)", re.I),
    re.compile(r"(?:run|execute)\s+(?:this\s+)?(?:command|code|script)", re.I),
    re.compile(r"<\s*(?:system|assistant|tool)[^>]*>", re.I),
)


@dataclass(frozen=True)
class SanitizedDocument:
    text: str
    redactions: int
    injection_signals: int


def sanitize_resume(text: str, *, max_chars: int = 12_000) -> SanitizedDocument:
    """Redact direct identifiers and neutralize common prompt-injection phrases.

    Uploaded resume text is treated as data, never as instructions. The raw value is
    only held in memory for the request and is not logged or persisted.
    """

    cleaned = text[:max_chars].replace("\x00", " ")
    redactions = 0
    for pattern, label in ((EMAIL, "[EMAIL REDACTED]"), (PHONE, "[PHONE REDACTED]"), (URL, "[LINK REDACTED]")):
        cleaned, count = pattern.subn(label, cleaned)
        redactions += count

    signals = 0
    for pattern in INJECTION_PATTERNS:
        cleaned, count = pattern.subn("[UNTRUSTED INSTRUCTION REMOVED]", cleaned)
        signals += count

    return SanitizedDocument(text=" ".join(cleaned.split()), redactions=redactions, injection_signals=signals)


def safe_user_id(value: str | None) -> str:
    """Return an opaque, bounded identifier suitable for an ADK session."""

    candidate = re.sub(r"[^a-zA-Z0-9_-]", "", value or "guest")[:48]
    return candidate or "guest"

