"""Parse entity heading strings into structured clinical context."""

from __future__ import annotations

import re
from enum import Enum, auto


class HeadingContext(Enum):
    MEDICATION = auto()
    PROBLEM = auto()
    HISTORY = auto()
    FAMILY = auto()
    SOCIAL = auto()
    VITAL = auto()
    LAB_TEST = auto()
    PLAN = auto()
    IMMUNIZATION = auto()
    ALLERGY = auto()
    DISCHARGE = auto()
    UI_NAVIGATION = auto()
    UNKNOWN = auto()


_HEADING_PAGE_RE = re.compile(r"__page_no__\d+$")

_CONTEXT_PATTERNS: list[tuple[HeadingContext, re.Pattern]] = [
    (HeadingContext.UI_NAVIGATION, re.compile(
        r"^x__page_no__"
        r"|cover page"
        r"|info\s*hub"
        r"|quick search"
        r"|fax inbox"
        r"|forms pending",
        re.IGNORECASE,
    )),
    (HeadingContext.FAMILY, re.compile(
        r"family\s+history|family\s+hx",
        re.IGNORECASE,
    )),
    (HeadingContext.SOCIAL, re.compile(
        r"social\s+history|tobacco|alcohol|substance|smoking|drug use"
        r"|county\s+and\s+employer|employment|occupation",
        re.IGNORECASE,
    )),
    (HeadingContext.MEDICATION, re.compile(
        r"medication|med\s+list|meds[\s:]|taking\s+these|pharmacy|drug"
        r"|home\s+med|discharge\s+med|current\s+med|start\s+taking|stop\s+taking",
        re.IGNORECASE,
    )),
    (HeadingContext.IMMUNIZATION, re.compile(
        r"immuniz|vaccin",
        re.IGNORECASE,
    )),
    (HeadingContext.VITAL, re.compile(
        r"vital\s*sign|vitals?\b",
        re.IGNORECASE,
    )),
    (HeadingContext.LAB_TEST, re.compile(
        r"\blab\b|result|recent\s+labs",
        re.IGNORECASE,
    )),
    (HeadingContext.ALLERGY, re.compile(
        r"allerg",
        re.IGNORECASE,
    )),
    (HeadingContext.PROBLEM, re.compile(
        r"problem\s*list|diagnos[ie]s|active\s+problem|resolved\s+problem"
        r"|hospital\s+problem|admitting\s+diagnos|discharge\s+diagnos"
        r"|principal\s+diagnos",
        re.IGNORECASE,
    )),
    (HeadingContext.HISTORY, re.compile(
        r"past\s+medical\s+history|past\s+surgical|surgical\s+history"
        r"|medical\s+history|history\s+of\s+present|interim\s+history"
        r"|pmh\b|psh\b|hpi\b",
        re.IGNORECASE,
    )),
    (HeadingContext.PLAN, re.compile(
        r"assessment\s*(and|/)\s*plan|follow[\s-]*up|care\s+plan|discharge\s+plan"
        r"|discharge\s+order|discharge\s+instruction|plan\s*:"
        r"|special\s+instruction|appointment|future\s+order",
        re.IGNORECASE,
    )),
    (HeadingContext.DISCHARGE, re.compile(
        r"discharge\s+summ|discharge\s+info|discharge\s+doc|hospital\s+course"
        r"|encounter\s+detail|encounter\s+\d",
        re.IGNORECASE,
    )),
]


def strip_page_number(heading: str) -> str:
    return _HEADING_PAGE_RE.sub("", heading).strip()


def classify_heading(heading: str) -> HeadingContext:
    if not heading:
        return HeadingContext.UNKNOWN
    cleaned = strip_page_number(heading).lower()
    if not cleaned:
        return HeadingContext.UNKNOWN
    for ctx, pattern in _CONTEXT_PATTERNS:
        if pattern.search(cleaned):
            return ctx
    return HeadingContext.UNKNOWN


def is_ui_heading(heading: str) -> bool:
    return classify_heading(heading) == HeadingContext.UI_NAVIGATION
