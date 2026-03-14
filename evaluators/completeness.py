"""Evaluate attribute completeness of metadata_from_qa."""

from __future__ import annotations

import re

_STRENGTH_RE = re.compile(r"\b\d+(?:\.\d+)?\s*(?:mg|g|mcg|ml|units?|meq|%)\b", re.IGNORECASE)
_DOSE_RE = re.compile(r"\b\d+(?:\.\d+)?\s*(?:tablet|tab|cap|capsule|pill|puff|spray|drop|patch|ml)\b", re.IGNORECASE)
_ROUTE_RE = re.compile(r"\b(?:oral(?:ly)?|topical(?:ly)?|intravenous(?:ly)?|iv|im|subq|subcutaneous|inhalation|rectal|ophthalmic|nasal|sublingual|transdermal|po)\b", re.IGNORECASE)
_FREQUENCY_RE = re.compile(r"\b(?:daily|twice\s+daily|bid|tid|qid|once\s+daily|every\s+\d+\s+hours?|prn|as\s+needed|q\d+h|qhs|qam|qpm|bedtime|morning|nightly|weekly|monthly)\b", re.IGNORECASE)
_FORM_RE = re.compile(r"\b(?:tablet|capsule|inhaler|injection|cream|ointment|solution|suspension|syrup|patch|suppository|gel|lotion|drops?|spray|powder|liquid)\b", re.IGNORECASE)
_DURATION_RE = re.compile(r"\b(?:\d+\s+(?:day|week|month|year)s?|ongoing|indefinite|chronic|long[\s-]*term)\b", re.IGNORECASE)

_TEST_VALUE_RE = re.compile(r"\b\d+(?:\.\d+)?\b")
_TEST_UNIT_RE = re.compile(r"\b(?:mg/dl|g/dl|mmol/l|meq/l|u/l|iu/l|ng/ml|pg/ml|%|mmhg|bpm|cells?/ul|x10\^?\d|k/ul)\b", re.IGNORECASE)

_VITAL_VALUE_RE = re.compile(r"\b\d{2,3}(?:/\d{2,3})?\b")
_VITAL_UNIT_RE = re.compile(r"\b(?:mmhg|bpm|°[fc]|breaths?/min|%|lbs?|kg|cm|in|ft)\b", re.IGNORECASE)

_MEDICINE_ATTR_CHECKS = [
    ("STRENGTH", _STRENGTH_RE),
    ("DOSE", _DOSE_RE),
    ("ROUTE", _ROUTE_RE),
    ("FREQUENCY", _FREQUENCY_RE),
    ("FORM", _FORM_RE),
    ("DURATION", _DURATION_RE),
]

_TEST_ATTR_CHECKS = [
    ("TEST_VALUE", _TEST_VALUE_RE),
    ("TEST_UNIT", _TEST_UNIT_RE),
]

_VITAL_ATTR_CHECKS = [
    ("VITAL_NAME_VALUE", _VITAL_VALUE_RE),
    ("VITAL_NAME_UNIT", _VITAL_UNIT_RE),
]


def _get_extracted_types(entity: dict) -> set[str]:
    """Get the set of entity_types present in metadata_from_qa.relations."""
    metadata = entity.get("metadata_from_qa")
    if not isinstance(metadata, dict) or not metadata:
        return set()
    relations = metadata.get("relations")
    if not isinstance(relations, list):
        return set()
    return {rel.get("entity_type", "") for rel in relations if isinstance(rel, dict)}


def _check_attributes(text: str, checks: list[tuple[str, re.Pattern]], extracted: set[str]) -> tuple[int, int]:
    """Return (expected_count, captured_count)."""
    expected = 0
    captured = 0
    for attr_name, pattern in checks:
        if pattern.search(text):
            expected += 1
            if attr_name in extracted:
                captured += 1
    return expected, captured


def evaluate_completeness(entities: list[dict]) -> dict:
    """Evaluate attribute completeness across all entities.

    Returns:
      - attribute_completeness: float (0-1)
      - total_expected: int
      - total_captured: int
    """
    total_expected = 0
    total_captured = 0

    for entity in entities:
        entity_type = entity.get("entity_type", "")
        text = entity.get("text", "")
        if not text:
            continue

        extracted = _get_extracted_types(entity)

        if entity_type == "MEDICINE":
            exp, cap = _check_attributes(text, _MEDICINE_ATTR_CHECKS, extracted)
            total_expected += exp
            total_captured += cap
        elif entity_type == "TEST":
            exp, cap = _check_attributes(text, _TEST_ATTR_CHECKS, extracted)
            total_expected += exp
            total_captured += cap
        elif entity_type == "VITAL_NAME":
            exp, cap = _check_attributes(text, _VITAL_ATTR_CHECKS, extracted)
            total_expected += exp
            total_captured += cap

    if total_expected == 0:
        return {
            "attribute_completeness": 0.5,
            "total_expected": 0,
            "total_captured": 0,
        }

    return {
        "attribute_completeness": total_captured / total_expected,
        "total_expected": total_expected,
        "total_captured": total_captured,
    }
