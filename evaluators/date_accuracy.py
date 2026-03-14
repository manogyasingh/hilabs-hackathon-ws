"""Evaluate event date accuracy using format validation and temporal consistency.

Since dates in the OCR markdown are anonymized as placeholders ([ENCOUNTER_DATE],
[SERVICE_DATE], etc.), we cannot cross-reference extracted dates against source text.
Instead we check:
  1. Date format validity
  2. Temporal plausibility (reasonable year range)
  3. Consistency with entity temporality labels
"""

from __future__ import annotations

import re
from datetime import datetime

from utils.heading_parser import HeadingContext, classify_heading

_VALID_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_REASONABLE_YEAR_RANGE = (1920, 2030)

_PLACEHOLDER_RE = re.compile(
    r"\[(?:encounter_date|service_date|dob|date|admission_date|discharge_date)\]",
    re.IGNORECASE,
)

_EXPLICIT_DATE_RE = re.compile(
    r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}/\d{1,2}/(?:\d{2}|\d{4})\b",
    re.IGNORECASE,
)

_DATE_CUE_RE = re.compile(
    r"\bdate\b|\bdated\b|\bon\b|\bas of\b|\bperformed\b|\bresult(?:ed|s)?\b"
    r"|\bappointment\b|\bfollow[\s-]*up\b|\bvisit\b|\bencounter\b"
    r"|\badmission\b|\bdischarge\b|\bscheduled\b|\bbiopsy\b|\bsurgery\b",
    re.IGNORECASE,
)

_DATE_RELEVANT_ENTITY_TYPES = {
    "PROCEDURE",
    "TEST",
    "IMMUNIZATION",
}

_DATE_RELEVANT_HEADINGS = {
    HeadingContext.DISCHARGE,
    HeadingContext.IMMUNIZATION,
    HeadingContext.LAB_TEST,
    HeadingContext.PLAN,
}

_DATE_CONTEXT_WINDOW = 100


def _is_valid_date(date_str: str) -> bool:
    """Check if a date string is a valid, plausible date."""
    if not _VALID_DATE_RE.match(date_str.strip()):
        try:
            datetime.strptime(date_str.strip(), "%m/%d/%Y")
            return True
        except ValueError:
            try:
                datetime.strptime(date_str.strip(), "%m/%d/%y")
                return True
            except ValueError:
                return False

    try:
        dt = datetime.strptime(date_str.strip(), "%Y-%m-%d")
        return _REASONABLE_YEAR_RANGE[0] <= dt.year <= _REASONABLE_YEAR_RANGE[1]
    except ValueError:
        return False


def _is_temporally_consistent(date_str: str, temporality: str) -> bool:
    """Check if date is consistent with the temporality label."""
    try:
        for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y"):
            try:
                dt = datetime.strptime(date_str.strip(), fmt)
                break
            except ValueError:
                continue
        else:
            return True  # can't parse, give benefit of doubt

        now = datetime(2025, 1, 1)
        if temporality == "UPCOMING" and dt < now:
            return False
        if temporality == "CLINICAL_HISTORY" and dt > now:
            return False
        return True
    except Exception:
        return True


def _extract_entity_dates(entity: dict) -> list[tuple[str, str]]:
    """Extract (date_value, entity_type) pairs from metadata_from_qa."""
    dates: list[tuple[str, str]] = []
    metadata = entity.get("metadata_from_qa")
    if not isinstance(metadata, dict) or not metadata:
        return dates

    relations = metadata.get("relations")
    if not isinstance(relations, list):
        return dates

    for rel in relations:
        if not isinstance(rel, dict):
            continue
        etype = rel.get("entity_type", "")
        value = rel.get("entity", "")
        if etype in ("exact_date", "derived_date") and value:
            dates.append((str(value), etype))

    return dates


def _entity_context_window(entity_text: str, context_text: str) -> str:
    """Return a local window around the entity mention when possible."""
    if not context_text:
        return ""
    if not entity_text:
        return context_text

    context_lower = context_text.lower()
    entity_lower = entity_text.lower().strip()
    pos = context_lower.find(entity_lower)
    if pos == -1:
        return context_text

    start = max(0, pos - _DATE_CONTEXT_WINDOW)
    end = min(len(context_text), pos + len(entity_text) + _DATE_CONTEXT_WINDOW)
    return context_text[start:end]


def _expects_date(entity: dict) -> bool:
    """Heuristically decide whether an entity should carry date metadata.

    We require both a date signal in the local context and some evidence that the
    entity describes a dated event, instead of counting every entity that shares a
    note-level placeholder.
    """
    entity_type = entity.get("entity_type", "")
    temporality = entity.get("temporality", "")
    heading = entity.get("heading", "")
    text = entity.get("text", "")
    entity_text = entity.get("entity", "")

    local_text = _entity_context_window(entity_text, text)
    heading_ctx = classify_heading(heading)
    has_date_signal = bool(
        _PLACEHOLDER_RE.search(local_text)
        or _EXPLICIT_DATE_RE.search(local_text)
        or _DATE_CUE_RE.search(local_text)
        or _DATE_CUE_RE.search(heading)
    )

    if not has_date_signal:
        return False

    if temporality in {"UPCOMING", "CLINICAL_HISTORY"}:
        return True

    if entity_type in _DATE_RELEVANT_ENTITY_TYPES:
        return True

    if heading_ctx in _DATE_RELEVANT_HEADINGS:
        return True

    return False


def _count_expected_dates(entities: list[dict], markdown_text: str) -> int:
    """Estimate how many entities should have had dates extracted."""
    missing = 0
    for entity in entities:
        entity_dates = _extract_entity_dates(entity)
        if entity_dates:
            continue
        if _expects_date(entity):
            missing += 1
    return missing


def evaluate_dates(entities: list[dict], markdown_text: str) -> dict:
    """Evaluate date accuracy across all entities in a chart.

    Returns:
      - event_date_accuracy: float (0-1)
      - total_dates: int
      - valid_dates: int
    """
    total_dates = 0
    valid_dates = 0

    for entity in entities:
        temporality = entity.get("temporality", "")
        for date_str, date_type in _extract_entity_dates(entity):
            total_dates += 1
            is_valid = _is_valid_date(date_str)
            is_consistent = _is_temporally_consistent(date_str, temporality)
            if is_valid and is_consistent:
                valid_dates += 1

    missing_dates = _count_expected_dates(entities, markdown_text)

    total_with_missing = total_dates + missing_dates
    if total_with_missing == 0:
        return {
            "event_date_accuracy": 0.5,
            "total_dates": 0,
            "valid_dates": 0,
        }

    accuracy = valid_dates / total_with_missing

    return {
        "event_date_accuracy": accuracy,
        "total_dates": total_with_missing,
        "valid_dates": valid_dates,
    }
