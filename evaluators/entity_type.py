"""Verify entity_type classification using medical lexicon and heading context."""

from __future__ import annotations

from utils.heading_parser import HeadingContext, classify_heading
from utils.medical_lexicon import suggest_entity_type

_HEADING_TO_EXPECTED_TYPES: dict[HeadingContext, set[str]] = {
    HeadingContext.MEDICATION: {"MEDICINE"},
    HeadingContext.PROBLEM: {"PROBLEM"},
    HeadingContext.VITAL: {"VITAL_NAME", "TEST"},
    HeadingContext.LAB_TEST: {"TEST", "VITAL_NAME"},
    HeadingContext.IMMUNIZATION: {"IMMUNIZATION", "MEDICINE"},
    HeadingContext.FAMILY: {"PROBLEM", "SOCIAL_HISTORY", "MEDICINE"},
    HeadingContext.SOCIAL: {"SOCIAL_HISTORY", "SDOH", "PROBLEM"},
    HeadingContext.ALLERGY: {"MEDICINE", "PROBLEM"},
}

_HEADING_CONFLICTS: dict[HeadingContext, set[str]] = {
    HeadingContext.MEDICATION: {"PROCEDURE", "VITAL_NAME", "IMMUNIZATION", "SDOH"},
    HeadingContext.VITAL: {"MEDICINE", "PROCEDURE", "SOCIAL_HISTORY"},
    HeadingContext.LAB_TEST: {"MEDICINE", "PROCEDURE", "SOCIAL_HISTORY"},
}


def evaluate_entity_type(entity: dict) -> dict:
    """Evaluate whether entity_type is correct.

    Returns:
      - is_error: bool
      - reasons: list[str]
    """
    entity_text = entity.get("entity", "")
    assigned_type = entity.get("entity_type", "")
    heading = entity.get("heading", "")
    reasons: list[str] = []

    heading_ctx = classify_heading(heading)
    suggested = suggest_entity_type(entity_text, heading_context=heading_ctx.name)

    lexicon_mismatch = False
    heading_mismatch = False

    if suggested and suggested != assigned_type:
        lexicon_mismatch = True

    if heading_ctx in _HEADING_CONFLICTS:
        if assigned_type in _HEADING_CONFLICTS[heading_ctx]:
            heading_mismatch = True

    if heading_ctx in _HEADING_TO_EXPECTED_TYPES:
        expected = _HEADING_TO_EXPECTED_TYPES[heading_ctx]
        if assigned_type not in expected and suggested and suggested in expected:
            heading_mismatch = True

    if lexicon_mismatch and heading_mismatch:
        reasons.append(f"type_mismatch_both_signals: suggested={suggested}, heading_ctx={heading_ctx.name}")
    elif lexicon_mismatch and suggested:
        if _is_strong_mismatch(assigned_type, suggested):
            reasons.append(f"type_mismatch_lexicon: suggested={suggested}")
    elif heading_mismatch:
        reasons.append(f"type_mismatch_heading: heading_ctx={heading_ctx.name}")

    return {
        "is_error": len(reasons) > 0,
        "reasons": reasons,
    }


def _is_strong_mismatch(assigned: str, suggested: str) -> bool:
    """Some mismatches are more serious than others."""
    mild_overlaps = {
        frozenset({"PROBLEM", "SOCIAL_HISTORY"}),
        frozenset({"PROBLEM", "MENTAL_STATUS"}),
        frozenset({"TEST", "VITAL_NAME"}),
        frozenset({"PROCEDURE", "TEST"}),
        frozenset({"MEDICINE", "IMMUNIZATION"}),
    }
    pair = frozenset({assigned, suggested})
    return pair not in mild_overlaps
