"""Verify assertion labels using NegEx-style negation detection."""

from __future__ import annotations

from utils.negation import Polarity, detect_polarity

_POLARITY_TO_ASSERTION = {
    Polarity.POSITIVE: "POSITIVE",
    Polarity.NEGATIVE: "NEGATIVE",
    Polarity.UNCERTAIN: "UNCERTAIN",
}

_ASSERTION_TO_POLARITY = {
    "POSITIVE": Polarity.POSITIVE,
    "NEGATIVE": Polarity.NEGATIVE,
    "UNCERTAIN": Polarity.UNCERTAIN,
}


def evaluate_assertion(entity: dict) -> dict:
    """Evaluate whether the assertion label matches detected polarity.

    Returns:
      - is_error: bool
      - reasons: list[str]
    """
    entity_text = entity.get("entity", "")
    context_text = entity.get("text", "")
    assigned = entity.get("assertion", "")
    reasons: list[str] = []

    if not assigned or assigned not in _ASSERTION_TO_POLARITY:
        return {"is_error": False, "reasons": []}

    if not context_text:
        return {"is_error": False, "reasons": []}

    detected = detect_polarity(entity_text, context_text)
    detected_assertion = _POLARITY_TO_ASSERTION[detected]

    if detected_assertion != assigned:
        if assigned == "POSITIVE" and detected == Polarity.NEGATIVE:
            reasons.append("negation_cue_found_but_marked_positive")
        elif assigned == "NEGATIVE" and detected == Polarity.POSITIVE:
            reasons.append("no_negation_cue_but_marked_negative")
        elif assigned == "POSITIVE" and detected == Polarity.UNCERTAIN:
            reasons.append("uncertainty_cue_found_but_marked_positive")
        elif assigned == "NEGATIVE" and detected == Polarity.UNCERTAIN:
            reasons.append("uncertainty_cue_found_but_marked_negative")
        elif assigned == "UNCERTAIN" and detected == Polarity.POSITIVE:
            reasons.append("no_uncertainty_cue_but_marked_uncertain")
        elif assigned == "UNCERTAIN" and detected == Polarity.NEGATIVE:
            reasons.append("negation_cue_found_but_marked_uncertain")

    return {
        "is_error": len(reasons) > 0,
        "reasons": reasons,
    }
