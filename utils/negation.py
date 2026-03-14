"""NegEx-style clinical negation and uncertainty detection."""

from __future__ import annotations

import re
from enum import Enum, auto


class Polarity(Enum):
    POSITIVE = auto()
    NEGATIVE = auto()
    UNCERTAIN = auto()


_PRE_NEGATION = [
    r"\bno\b", r"\bnot\b", r"\bnone\b", r"\bnever\b",
    r"\bdeni(?:es|ed)\b", r"\bwithout\b", r"\babsence\s+of\b",
    r"\bnegative\s+for\b", r"\bfree\s+of\b", r"\bruled\s+out\b",
    r"\brules\s+out\b", r"\bdo\s+not\b", r"\bdoes\s+not\b",
    r"\bdid\s+not\b", r"\bcannot\b", r"\bno\s+evidence\b",
    r"\bno\s+sign[s]?\s+of\b", r"\bno\s+history\b",
    r"\bfailed\s+to\b", r"\bunremarkable\b",
]

_POST_NEGATION = [
    r"\bruled\s+out\b", r"\bunlikely\b", r"\babsent\b",
    r"\bdenied\b", r"\bnegative\b",
]

_UNCERTAINTY = [
    r"\bpossib(?:le|ly)\b", r"\bprobab(?:le|ly)\b",
    r"\bsuspect(?:ed|s)?\b", r"\bquestionable\b",
    r"\bconcern\s+for\b", r"\bcannot\s+rule\s+out\b",
    r"\bmay\s+be\b", r"\bmight\b", r"\buncertain\b",
    r"\blikely\b", r"\bappears?\s+to\b", r"\bpresumed\b",
    r"\bconsider\b", r"\bequivocal\b", r"\bindeterminate\b",
    r"\bworrisome\b", r"\bsuggestive\b",
]

_PSEUDO_NEGATION = re.compile(
    r"\bgram[\s-]*negative\b"
    r"|\bnegative\s+(?:rods?|cocci|bacill)"
    r"|\bwithout\s+contrast\b"
    r"|\bnegative\s+pressure\b"
    r"|\bnegative\s+predictive\b"
    r"|\bfalse[\s-]*negative\b"
    r"|\bnon[\s-]*negative\b"
    r"|\brh[\s-]*negative\b"
    r"|\btype[\s-]*negative\b"
    r"|\bcovid[\s-]*(?:19[\s-]*)?negative\b",
    re.IGNORECASE,
)

_PSEUDO_UNCERTAINTY = re.compile(
    r"\bconsider\s+(?:\w+\s+)*?(?:prophylaxis|prevention|screening|monitoring|treatment|therapy)"
    r"|\bmost\s+likely\b"
    r"|\bappears?\s+(?:stable|normal|benign|improved|well|intact|clear|appropriate|adequate|consistent)"
    r"|\bsuggestive\s+of\b"
    r"|\blikely\s+(?:related|due|secondary|caused|represents?|reflects?|benign|viral|bacterial)"
    r"|\bprobable\s+(?:cause|etiology|diagnosis|source)"
    r"|\bpresumed\s+(?:cause|etiology|diagnosis|source|viral|bacterial)"
    r"|\bconsistent\s+with\b"
    r"|\bcompatible\s+with\b"
    r"|\bin\s+favor\s+of\b",
    re.IGNORECASE,
)

_PRE_NEG_RE = re.compile("|".join(_PRE_NEGATION), re.IGNORECASE)
_POST_NEG_RE = re.compile("|".join(_POST_NEGATION), re.IGNORECASE)
_UNCERTAINTY_RE = re.compile("|".join(_UNCERTAINTY), re.IGNORECASE)

_WINDOW = 60  # characters


def _has_pseudo_negation(text: str) -> bool:
    return bool(_PSEUDO_NEGATION.search(text))


def _has_pseudo_uncertainty(text: str) -> bool:
    return bool(_PSEUDO_UNCERTAINTY.search(text))


def detect_polarity(entity_text: str, context_text: str) -> Polarity:
    """Detect the likely polarity of an entity given its surrounding text.

    Uses a window around the entity mention to look for negation
    and uncertainty cues while filtering out pseudo-negation and
    pseudo-uncertainty patterns (clinical language that sounds uncertain
    but actually expresses confidence).
    """
    context_lower = context_text.lower()
    entity_lower = entity_text.lower().strip()

    pos = context_lower.find(entity_lower)
    if pos == -1:
        window = context_lower
    else:
        pre_start = max(0, pos - _WINDOW)
        post_end = min(len(context_lower), pos + len(entity_lower) + _WINDOW)
        window = context_lower[pre_start:post_end]

    if _has_pseudo_negation(window):
        cleaned = _PSEUDO_NEGATION.sub("", window)
    else:
        cleaned = window

    if _has_pseudo_uncertainty(cleaned):
        cleaned = _PSEUDO_UNCERTAINTY.sub("", cleaned)

    if _UNCERTAINTY_RE.search(cleaned):
        return Polarity.UNCERTAIN

    entity_pos_in_window = cleaned.find(entity_lower)
    if entity_pos_in_window != -1:
        pre_window = cleaned[:entity_pos_in_window]
        post_window = cleaned[entity_pos_in_window + len(entity_lower):]
    else:
        pre_window = cleaned
        post_window = cleaned

    if _PRE_NEG_RE.search(pre_window):
        return Polarity.NEGATIVE
    if _POST_NEG_RE.search(post_window):
        return Polarity.NEGATIVE

    return Polarity.POSITIVE
