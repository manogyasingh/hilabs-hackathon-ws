"""Verify that extracted entities are grounded in the source markdown."""

from __future__ import annotations

import re

from utils.heading_parser import is_ui_heading
from utils.medical_lexicon import is_section_label, is_ui_chrome


_TOKENIZATION_ARTIFACT_RE = re.compile(
    r"^\[|^\]|\]$|\[$"
    r"|^\[?\w+_\w+\]"       # placeholder fragments like encounter_date]
    r"|mrn\]|acct\]|dob\]"
)

_PLACEHOLDER_RE = re.compile(
    r"\[(?:patient_name|mrn|dob|encounter_date|service_date|account_number"
    r"|facility_name|provider_name)\]",
    re.IGNORECASE,
)


def _normalize_for_search(text: str) -> str:
    normalized = re.sub(r"[^\w\s/%.-]+", " ", text.lower())
    return re.sub(r"\s+", " ", normalized).strip()


def _tokenize(text: str) -> list[str]:
    return _normalize_for_search(text).split()


def build_grounding_context(markdown_text: str) -> dict:
    normalized_text = _normalize_for_search(markdown_text)
    return {
        "normalized_text": normalized_text,
        "token_set": set(normalized_text.split()),
    }


def entity_in_markdown(entity_text: str, markdown_text: str | dict) -> bool:
    """Check if the entity text appears in the markdown with phrase-level matching."""
    norm_entity = _normalize_for_search(entity_text)
    if isinstance(markdown_text, dict):
        norm_md = markdown_text.get("normalized_text", "")
        token_set = markdown_text.get("token_set", set())
    else:
        norm_md = _normalize_for_search(markdown_text)
        token_set = set(norm_md.split())
    if not norm_entity or not norm_md:
        return False
    if " " in norm_entity:
        return norm_entity in norm_md
    return norm_entity in token_set


def has_tokenization_artifact(entity_text: str) -> bool:
    return bool(_TOKENIZATION_ARTIFACT_RE.search(entity_text.strip()))


def has_placeholder_fragment(entity_text: str) -> bool:
    return bool(_PLACEHOLDER_RE.search(entity_text))


def evaluate_grounding(entity: dict, markdown_text: str | dict) -> dict:
    """Evaluate text grounding for a single entity.

    Returns a dict with:
      - is_error: bool
      - reasons: list[str]
    """
    entity_text = entity.get("entity", "")
    heading = entity.get("heading", "")
    reasons: list[str] = []

    if is_ui_heading(heading):
        reasons.append("entity_from_ui_navigation")

    if is_ui_chrome(entity_text):
        reasons.append("entity_is_ui_chrome")

    if is_section_label(entity_text):
        reasons.append("entity_is_section_label")

    if has_tokenization_artifact(entity_text):
        reasons.append("tokenization_artifact")

    if has_placeholder_fragment(entity_text):
        reasons.append("placeholder_fragment")

    if markdown_text and not entity_in_markdown(entity_text, markdown_text):
        reasons.append("not_found_in_markdown")

    return {
        "is_error": len(reasons) > 0,
        "reasons": reasons,
    }
