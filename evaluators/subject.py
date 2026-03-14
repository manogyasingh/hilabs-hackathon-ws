"""Verify subject attribution (PATIENT vs FAMILY_MEMBER)."""

from __future__ import annotations

import re

from utils.heading_parser import HeadingContext, classify_heading

_FAMILY_KEYWORDS = re.compile(
    r"\bfather\b|\bmother\b|\bbrother\b|\bsister\b"
    r"|\bpaternal\b|\bmaternal\b"
    r"|\bgrandfather\b|\bgrandmother\b"
    r"|\buncle\b|\baunt\b|\bcousin\b"
    r"|\bson\b|\bdaughter\b"
    r"|\bfamily\s+member\b|\bfamily\s+history\b"
    r"|\bparent\b|\bsibling\b|\bspouse\b",
    re.IGNORECASE,
)

_PATIENT_SELF_KEYWORDS = re.compile(
    r"\bpatient\b|\bhe\b|\bshe\b|\bi\b|\bself\b"
    r"|\badmitted\b|\bpresents?\b|\bcomplains?\b",
    re.IGNORECASE,
)


def evaluate_subject(entity: dict) -> dict:
    """Evaluate whether the subject label is correct.

    Returns:
      - is_error: bool
      - reasons: list[str]
    """
    assigned = entity.get("subject", "")
    heading = entity.get("heading", "")
    text = entity.get("text", "")
    reasons: list[str] = []

    if not assigned or assigned not in {"PATIENT", "FAMILY_MEMBER"}:
        return {"is_error": False, "reasons": []}

    heading_ctx = classify_heading(heading)
    is_family_heading = heading_ctx == HeadingContext.FAMILY
    has_family_keywords = bool(_FAMILY_KEYWORDS.search(text)) if text else False

    if assigned == "PATIENT" and is_family_heading and has_family_keywords:
        reasons.append("family_heading_and_keywords_but_marked_patient")

    if assigned == "FAMILY_MEMBER" and not is_family_heading and not has_family_keywords:
        reasons.append("no_family_evidence_but_marked_family_member")

    return {
        "is_error": len(reasons) > 0,
        "reasons": reasons,
    }
