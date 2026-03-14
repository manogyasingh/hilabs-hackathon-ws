"""Verify temporality labels using heading context and text keywords."""

from __future__ import annotations

import re

from utils.heading_parser import HeadingContext, classify_heading

_HEADING_TEMPORALITY: dict[HeadingContext, str] = {
    HeadingContext.HISTORY: "CLINICAL_HISTORY",
    HeadingContext.FAMILY: "CLINICAL_HISTORY",
}

_HEADING_CURRENT: set[HeadingContext] = {
    HeadingContext.MEDICATION,
    HeadingContext.VITAL,
    HeadingContext.LAB_TEST,
}

_HISTORY_KEYWORDS = re.compile(
    r"\bhistory\s+of\b|\bh/o\b|\bprior\b|\bprevious(?:ly)?\b"
    r"|\bpast\b|\bago\b|\bformer(?:ly)?\b|\bremote\b|\blong[\s-]*standing\b"
    r"|\bpre[\s-]*existing\b|\bknown\b.*\bhistory\b",
    re.IGNORECASE,
)

_UPCOMING_KEYWORDS = re.compile(
    r"\bschedul(?:ed|e)\b|\bplan\s+to\b|\bwill\s+be\b|\bupcoming\b"
    r"|\bfollow[\s-]*up\b|\bin\s+\d+\s+(?:day|week|month)"
    r"|\bpending\b|\bto\s+be\s+done\b|\bpost[\s-]*discharge\b"
    r"|\brefer(?:ral|red)\b.*\bfollow\b",
    re.IGNORECASE,
)

_CURRENT_KEYWORDS = re.compile(
    r"\bcurrent(?:ly)?\b|\bactive(?:ly)?\b|\bongoing\b|\bpresent(?:ing|s)?\b"
    r"|\bat\s+this\s+time\b|\btoday\b|\bon\s+admission\b",
    re.IGNORECASE,
)

_UNCERTAIN_TEMPORALITY_KEYWORDS = re.compile(
    r"\bunknown\b|\bunclear\b|\bundetermined\b|\bunspecified\b|\btbd\b"
    r"|\bto be determined\b|\bnot specified\b|\btiming unclear\b"
    r"|\bdate unknown\b|\bwhen available\b|\bpending scheduling\b",
    re.IGNORECASE,
)


def _detect_temporality_from_text(text: str) -> str | None:
    if not text:
        return None
    if _HISTORY_KEYWORDS.search(text):
        return "CLINICAL_HISTORY"
    if _UPCOMING_KEYWORDS.search(text):
        return "UPCOMING"
    if _CURRENT_KEYWORDS.search(text):
        return "CURRENT"
    return None


def _has_temporal_uncertainty(text: str) -> bool:
    return bool(text and _UNCERTAIN_TEMPORALITY_KEYWORDS.search(text))


def evaluate_temporality(entity: dict) -> dict:
    """Evaluate whether the temporality label is consistent with evidence.

    Returns:
      - is_error: bool
      - reasons: list[str]
    """
    assigned = entity.get("temporality", "")
    heading = entity.get("heading", "")
    text = entity.get("text", "")
    reasons: list[str] = []

    if not assigned or assigned not in {"CURRENT", "CLINICAL_HISTORY", "UPCOMING", "UNCERTAIN"}:
        return {"is_error": False, "reasons": []}

    heading_ctx = classify_heading(heading)
    heading_expected = _HEADING_TEMPORALITY.get(heading_ctx)
    heading_is_current = heading_ctx in _HEADING_CURRENT

    text_expected = _detect_temporality_from_text(text)

    heading_conflict = False
    text_conflict = False
    uncertainty_supported = _has_temporal_uncertainty(text)

    if assigned == "UNCERTAIN":
        if text_expected and not uncertainty_supported:
            reasons.append(
                f"temporality_marked_uncertain_but_text_expects={text_expected}"
            )
        elif heading_expected and not uncertainty_supported:
            reasons.append(
                f"temporality_marked_uncertain_but_heading_expects={heading_expected}"
            )
        elif heading_is_current and not uncertainty_supported:
            reasons.append(
                "temporality_marked_uncertain_but_heading_expects=CURRENT"
            )
        return {
            "is_error": len(reasons) > 0,
            "reasons": reasons,
        }

    if heading_expected and assigned != heading_expected:
        if not (assigned == "CURRENT" and heading_expected == "CLINICAL_HISTORY"):
            heading_conflict = True

    if heading_is_current and assigned == "CLINICAL_HISTORY":
        if not text_expected == "CLINICAL_HISTORY":
            heading_conflict = True

    if text_expected and text_expected != assigned:
        if assigned != "UNCERTAIN":
            text_conflict = True

    if heading_conflict and text_conflict:
        reasons.append(
            f"temporality_conflict_both: assigned={assigned}, "
            f"heading_expects={heading_expected or 'CURRENT'}, text_expects={text_expected}"
        )
    elif heading_conflict and text_expected is None:
        reasons.append(
            f"temporality_conflict_heading: assigned={assigned}, heading_expects={heading_expected or 'CURRENT'}"
        )
    elif text_conflict and not heading_conflict:
        if _is_strong_temporal_mismatch(assigned, text_expected):
            reasons.append(
                f"temporality_conflict_text: assigned={assigned}, text_expects={text_expected}"
            )

    return {
        "is_error": len(reasons) > 0,
        "reasons": reasons,
    }


def _is_strong_temporal_mismatch(assigned: str, detected: str | None) -> bool:
    if detected is None:
        return False
    strong_mismatches = {
        ("CURRENT", "CLINICAL_HISTORY"),
        ("UPCOMING", "CLINICAL_HISTORY"),
        ("CLINICAL_HISTORY", "UPCOMING"),
    }
    return (assigned, detected) in strong_mismatches
