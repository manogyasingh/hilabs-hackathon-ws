"""Aggregate per-entity evaluation flags into chart-level error rates."""

from __future__ import annotations

import re
from collections import Counter, defaultdict

from evaluators.text_grounding import build_grounding_context, evaluate_grounding
from evaluators.entity_type import evaluate_entity_type
from evaluators.assertion import evaluate_assertion
from evaluators.temporality import evaluate_temporality
from evaluators.subject import evaluate_subject
from evaluators.date_accuracy import evaluate_dates
from evaluators.completeness import evaluate_completeness
from utils.heading_parser import classify_heading
from utils.medical_lexicon import suggest_entity_type

ENTITY_TYPES = [
    "MEDICINE", "PROBLEM", "PROCEDURE", "TEST", "VITAL_NAME",
    "IMMUNIZATION", "MEDICAL_DEVICE", "MENTAL_STATUS", "SDOH", "SOCIAL_HISTORY",
]
ASSERTIONS = ["POSITIVE", "NEGATIVE", "UNCERTAIN"]
TEMPORALITIES = ["CURRENT", "CLINICAL_HISTORY", "UPCOMING", "UNCERTAIN"]
SUBJECTS = ["PATIENT", "FAMILY_MEMBER"]


def _safe_rate(errors: int, total: int) -> float:
    if total == 0:
        return 0.0
    return round(errors / total, 4)


def _normalize_entity_key(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower().strip())


def _suggested_type(entity: dict) -> str | None:
    heading_ctx = classify_heading(entity.get("heading", ""))
    return suggest_entity_type(
        entity.get("entity", ""),
        heading_context=heading_ctx.name,
    )


def _find_inconsistent_entities(entities: list[dict]) -> set[int]:
    """Find entities whose type conflicts with other occurrences of the same text.

    Uses selective rules:
      - if there is a unique majority type for the same text, only minority
        occurrences are flagged
      - if there is no majority, use the local type suggestion as a tie-breaker

    Returns a set of entity indices that should be considered inconsistent.
    """
    groups: dict[str, list[tuple[int, str, str | None]]] = defaultdict(list)
    for i, entity in enumerate(entities):
        key = _normalize_entity_key(entity.get("entity", ""))
        etype = entity.get("entity_type", "")
        if key and etype:
            groups[key].append((i, etype, _suggested_type(entity)))

    inconsistent_indices: set[int] = set()
    for members in groups.values():
        if len(members) < 2:
            continue
        type_counts = Counter(etype for _, etype, _ in members)
        types_seen = set(type_counts)
        if len(types_seen) > 1:
            most_common = type_counts.most_common()
            highest_count = most_common[0][1]
            majority_types = {etype for etype, count in most_common if count == highest_count}

            if len(majority_types) == 1:
                majority_type = next(iter(majority_types))
                for idx, etype, suggested in members:
                    if etype == majority_type:
                        continue
                    if suggested and suggested == etype and suggested != majority_type:
                        continue
                    inconsistent_indices.add(idx)
                continue

            for idx, etype, suggested in members:
                if suggested and suggested in types_seen and suggested != etype:
                    inconsistent_indices.add(idx)

    return inconsistent_indices


def analyze_chart(
    entities: list[dict],
    markdown_text: str,
    file_name: str,
) -> dict:
    """Run all evaluators and return chart-level metrics plus diagnostics."""

    type_total: dict[str, int] = {t: 0 for t in ENTITY_TYPES}
    type_errors: dict[str, int] = {t: 0 for t in ENTITY_TYPES}

    assertion_total: dict[str, int] = {a: 0 for a in ASSERTIONS}
    assertion_errors: dict[str, int] = {a: 0 for a in ASSERTIONS}

    temporality_total: dict[str, int] = {t: 0 for t in TEMPORALITIES}
    temporality_errors: dict[str, int] = {t: 0 for t in TEMPORALITIES}

    subject_total: dict[str, int] = {s: 0 for s in SUBJECTS}
    subject_errors: dict[str, int] = {s: 0 for s in SUBJECTS}

    inconsistent = _find_inconsistent_entities(entities)
    grounding_context = build_grounding_context(markdown_text)
    grounding_errors = 0
    type_mismatch_errors = 0
    consistency_errors = 0
    grounding_reason_counts: Counter[str] = Counter()
    type_reason_counts: Counter[str] = Counter()

    for i, entity in enumerate(entities):
        etype = entity.get("entity_type", "")
        assertion = entity.get("assertion", "")
        temporality = entity.get("temporality", "")
        subject = entity.get("subject", "")

        grounding_result = evaluate_grounding(entity, grounding_context)
        type_result = evaluate_entity_type(entity)
        entity_has_type_error = type_result["is_error"] or i in inconsistent

        if grounding_result["is_error"]:
            grounding_errors += 1
            grounding_reason_counts.update(grounding_result["reasons"])

        if type_result["is_error"]:
            type_mismatch_errors += 1
            type_reason_counts.update(type_result["reasons"])

        if i in inconsistent:
            consistency_errors += 1

        if etype in type_total:
            type_total[etype] += 1
            if entity_has_type_error:
                type_errors[etype] += 1

        assertion_result = evaluate_assertion(entity)
        if assertion in assertion_total:
            assertion_total[assertion] += 1
            if assertion_result["is_error"]:
                assertion_errors[assertion] += 1

        temporality_result = evaluate_temporality(entity)
        if temporality in temporality_total:
            temporality_total[temporality] += 1
            if temporality_result["is_error"]:
                temporality_errors[temporality] += 1

        subject_result = evaluate_subject(entity)
        if subject in subject_total:
            subject_total[subject] += 1
            if subject_result["is_error"]:
                subject_errors[subject] += 1

    date_result = evaluate_dates(entities, markdown_text)
    completeness_result = evaluate_completeness(entities)

    report = {
        "file_name": file_name,
        "entity_type_error_rate": {
            t: _safe_rate(type_errors[t], type_total[t]) for t in ENTITY_TYPES
        },
        "assertion_error_rate": {
            a: _safe_rate(assertion_errors[a], assertion_total[a]) for a in ASSERTIONS
        },
        "temporality_error_rate": {
            t: _safe_rate(temporality_errors[t], temporality_total[t]) for t in TEMPORALITIES
        },
        "subject_error_rate": {
            s: _safe_rate(subject_errors[s], subject_total[s]) for s in SUBJECTS
        },
        "event_date_accuracy": round(date_result["event_date_accuracy"], 4),
        "attribute_completeness": round(completeness_result["attribute_completeness"], 4),
    }
    details = {
        "total_entities": len(entities),
        "entity_type_error_rate": type_total,
        "assertion_error_rate": assertion_total,
        "temporality_error_rate": temporality_total,
        "subject_error_rate": subject_total,
        "grounding_errors": grounding_errors,
        "type_mismatch_errors": type_mismatch_errors,
        "consistency_errors": consistency_errors,
        "grounding_reason_counts": dict(grounding_reason_counts),
        "type_reason_counts": dict(type_reason_counts),
        "event_date_accuracy": date_result["total_dates"],
        "attribute_completeness": completeness_result["total_expected"],
    }
    return {"report": report, "details": details}


def aggregate_chart(
    entities: list[dict],
    markdown_text: str,
    file_name: str,
) -> dict:
    """Run all evaluators and aggregate into the required output schema."""
    return analyze_chart(entities, markdown_text, file_name)["report"]
