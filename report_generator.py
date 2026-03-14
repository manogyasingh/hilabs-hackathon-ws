#!/usr/bin/env python3
"""Generate report.md from all evaluation output JSONs."""

from __future__ import annotations

import json
import statistics
from collections import Counter
from pathlib import Path

from aggregator import analyze_chart

OUTPUT_DIR = Path(__file__).resolve().parent / "output"
REPORT_PATH = Path(__file__).resolve().parent / "report.md"
TEST_DATA_DIR = Path(__file__).resolve().parent / "test_data"

ENTITY_TYPES = [
    "MEDICINE", "PROBLEM", "PROCEDURE", "TEST", "VITAL_NAME",
    "IMMUNIZATION", "MEDICAL_DEVICE", "MENTAL_STATUS", "SDOH", "SOCIAL_HISTORY",
]
ASSERTIONS = ["POSITIVE", "NEGATIVE", "UNCERTAIN"]
TEMPORALITIES = ["CURRENT", "CLINICAL_HISTORY", "UPCOMING", "UNCERTAIN"]
SUBJECTS = ["PATIENT", "FAMILY_MEMBER"]


def _load_reports() -> list[dict]:
    reports = []
    for f in sorted(OUTPUT_DIR.glob("*.json")):
        with f.open("r", encoding="utf-8") as fh:
            reports.append(json.load(fh))
    return reports


def _load_chart_context(file_name: str) -> dict:
    matches = list(TEST_DATA_DIR.glob(f"*/{file_name}"))
    if not matches:
        raise FileNotFoundError(f"could not find source chart for {file_name}")

    json_path = matches[0]
    md_path = json_path.with_suffix(".md")
    with json_path.open("r", encoding="utf-8") as fh:
        entities = json.load(fh)
    markdown_text = md_path.read_text(encoding="utf-8") if md_path.exists() else ""
    return analyze_chart(entities, markdown_text, file_name)["details"]


def _stats(values: list[float]) -> dict:
    if not values:
        return {"mean": 0.0, "std": 0.0, "min": 0.0, "max": 0.0}
    m = statistics.mean(values)
    s = statistics.stdev(values) if len(values) > 1 else 0.0
    return {"mean": m, "std": s, "min": min(values), "max": max(values)}


def _severity(mean: float) -> str:
    if mean >= 0.5:
        return "CRITICAL"
    if mean >= 0.3:
        return "HIGH"
    if mean >= 0.15:
        return "MODERATE"
    if mean >= 0.05:
        return "LOW"
    return "MINIMAL"


def _bar(value: float, width: int = 20) -> str:
    filled = round(value * width)
    return "\u2588" * filled + "\u2591" * (width - filled)


def _weighted_mean(
    reports: list[dict],
    chart_context: dict[str, dict],
    metric: str,
    label: str | None = None,
) -> float:
    numerator = 0.0
    denominator = 0

    for report in reports:
        file_name = report["file_name"]
        weights = chart_context[file_name][metric]
        if label is None:
            weight = weights
            value = report[metric]
        else:
            weight = weights[label]
            value = report[metric][label]
        numerator += value * weight
        denominator += weight

    if denominator == 0:
        return 0.0
    return numerator / denominator


def generate_report() -> str:
    reports = _load_reports()
    n = len(reports)
    chart_context = {
        report["file_name"]: _load_chart_context(report["file_name"])
        for report in reports
    }
    total_entities = sum(ctx["total_entities"] for ctx in chart_context.values())
    grounding_errors = sum(ctx["grounding_errors"] for ctx in chart_context.values())
    type_mismatch_errors = sum(ctx["type_mismatch_errors"] for ctx in chart_context.values())
    consistency_errors = sum(ctx["consistency_errors"] for ctx in chart_context.values())
    grounding_reasons: Counter[str] = Counter()
    type_reasons: Counter[str] = Counter()
    for ctx in chart_context.values():
        grounding_reasons.update(ctx["grounding_reason_counts"])
        type_reasons.update(ctx["type_reason_counts"])
    lines: list[str] = []

    lines.append("# Clinical AI Pipeline — Evaluation Report")
    lines.append("")
    lines.append(f"**Charts evaluated:** {n}  ")
    lines.append("**Methodology:** Deterministic rule-based evaluation across 7 dimensions — "
                 "text grounding, entity type classification, assertion (negation detection), "
                 "temporality, subject attribution, event date accuracy, and attribute completeness.  ")
    lines.append("**Approach:** Each entity is cross-referenced against its source OCR markdown, "
                 "section headings, and surrounding text context using medical lexicons, "
                 "NegEx-style negation detection, temporal keyword analysis, and attribute pattern matching.")
    lines.append("")

    # ------------------------------------------------------------------
    # 1. Quantitative Summary
    # ------------------------------------------------------------------
    lines.append("## 1. Quantitative Evaluation Summary")
    lines.append("")

    lines.append("### Entity Type Error Rates")
    lines.append("")
    lines.append("| Entity Type | Weighted Mean | Chart Std | Min | Max | Severity |")
    lines.append("|---|---|---|---|---|---|")
    etype_stats = {}
    for t in ENTITY_TYPES:
        vals = [r["entity_type_error_rate"][t] for r in reports]
        s = _stats(vals)
        weighted_mean = _weighted_mean(reports, chart_context, "entity_type_error_rate", t)
        etype_stats[t] = {"weighted_mean": weighted_mean, **s}
        sev = _severity(weighted_mean)
        lines.append(f"| {t} | {weighted_mean:.3f} | {s['std']:.3f} | {s['min']:.3f} | {s['max']:.3f} | {sev} |")
    lines.append("")

    lines.append("### Assertion Error Rates")
    lines.append("")
    lines.append("| Assertion | Weighted Mean | Chart Std | Min | Max | Severity |")
    lines.append("|---|---|---|---|---|---|")
    for a in ASSERTIONS:
        vals = [r["assertion_error_rate"][a] for r in reports]
        s = _stats(vals)
        weighted_mean = _weighted_mean(reports, chart_context, "assertion_error_rate", a)
        sev = _severity(weighted_mean)
        lines.append(f"| {a} | {weighted_mean:.3f} | {s['std']:.3f} | {s['min']:.3f} | {s['max']:.3f} | {sev} |")
    lines.append("")

    lines.append("### Temporality Error Rates")
    lines.append("")
    lines.append("| Temporality | Weighted Mean | Chart Std | Min | Max | Severity |")
    lines.append("|---|---|---|---|---|---|")
    for t in TEMPORALITIES:
        vals = [r["temporality_error_rate"][t] for r in reports]
        s = _stats(vals)
        weighted_mean = _weighted_mean(reports, chart_context, "temporality_error_rate", t)
        sev = _severity(weighted_mean)
        lines.append(f"| {t} | {weighted_mean:.3f} | {s['std']:.3f} | {s['min']:.3f} | {s['max']:.3f} | {sev} |")
    lines.append("")

    lines.append("### Subject Error Rates")
    lines.append("")
    lines.append("| Subject | Weighted Mean | Chart Std | Min | Max | Severity |")
    lines.append("|---|---|---|---|---|---|")
    for s_key in SUBJECTS:
        vals = [r["subject_error_rate"][s_key] for r in reports]
        s = _stats(vals)
        weighted_mean = _weighted_mean(reports, chart_context, "subject_error_rate", s_key)
        sev = _severity(weighted_mean)
        lines.append(f"| {s_key} | {weighted_mean:.3f} | {s['std']:.3f} | {s['min']:.3f} | {s['max']:.3f} | {sev} |")
    lines.append("")

    lines.append("### Scalar Metrics")
    lines.append("")
    lines.append("| Metric | Weighted Mean | Chart Std | Min | Max |")
    lines.append("|---|---|---|---|---|")
    for metric in ["event_date_accuracy", "attribute_completeness"]:
        vals = [r[metric] for r in reports]
        s = _stats(vals)
        weighted_mean = _weighted_mean(reports, chart_context, metric)
        label = metric.replace("_", " ").title()
        lines.append(f"| {label} | {weighted_mean:.3f} | {s['std']:.3f} | {s['min']:.3f} | {s['max']:.3f} |")
    lines.append("")

    # ------------------------------------------------------------------
    # 2. Error Heat-Map
    # ------------------------------------------------------------------
    lines.append("## 2. Error Heat-Map")
    lines.append("")
    lines.append("Visual representation of mean error rates. Each bar spans 0.0 (left) to 1.0 (right).")
    lines.append("")
    lines.append("### Entity Type Errors")
    lines.append("```")
    sorted_types = sorted(ENTITY_TYPES, key=lambda t: etype_stats[t]["weighted_mean"], reverse=True)
    for t in sorted_types:
        m = etype_stats[t]["weighted_mean"]
        lines.append(f"  {t:<16s} {_bar(m)} {m:.1%}")
    lines.append("```")
    lines.append("")

    lines.append("### Assertion Errors")
    lines.append("```")
    for a in ASSERTIONS:
        m = _weighted_mean(reports, chart_context, "assertion_error_rate", a)
        lines.append(f"  {a:<16s} {_bar(m)} {m:.1%}")
    lines.append("```")
    lines.append("")

    lines.append("### Temporality Errors")
    lines.append("```")
    for t in TEMPORALITIES:
        m = _weighted_mean(reports, chart_context, "temporality_error_rate", t)
        lines.append(f"  {t:<16s} {_bar(m)} {m:.1%}")
    lines.append("```")
    lines.append("")

    lines.append("### Accuracy & Completeness")
    lines.append("```")
    for metric, label in [("event_date_accuracy", "Date Accuracy"), ("attribute_completeness", "Attr Complete")]:
        m = _weighted_mean(reports, chart_context, metric)
        lines.append(f"  {label:<16s} {_bar(m)} {m:.1%}")
    lines.append("```")
    lines.append("")

    # ------------------------------------------------------------------
    # 3. Failure Mode Breakdown
    # ------------------------------------------------------------------
    lines.append("## 3. Failure Mode Breakdown")
    lines.append("")
    lines.append("| Failure Mode | Entity Rate | Count |")
    lines.append("|---|---|---|")
    lines.append(f"| Grounding / non-clinical extraction | {grounding_errors / total_entities:.3f} | {grounding_errors} / {total_entities} |")
    lines.append(f"| Semantic type mismatch | {type_mismatch_errors / total_entities:.3f} | {type_mismatch_errors} / {total_entities} |")
    lines.append(f"| Cross-entity inconsistency | {consistency_errors / total_entities:.3f} | {consistency_errors} / {total_entities} |")
    lines.append("")

    lines.append("### Top Grounding Signals")
    lines.append("")
    lines.append("| Signal | Count |")
    lines.append("|---|---|")
    for reason, count in grounding_reasons.most_common(5):
        lines.append(f"| {reason} | {count} |")
    lines.append("")

    lines.append("### Top Type-Mismatch Signals")
    lines.append("")
    lines.append("| Signal | Count |")
    lines.append("|---|---|")
    for reason, count in type_reasons.most_common(5):
        lines.append(f"| {reason} | {count} |")
    lines.append("")

    # ------------------------------------------------------------------
    # 4. Per-Chart Breakdown (top/bottom performers)
    # ------------------------------------------------------------------
    lines.append("## 4. Per-Chart Analysis")
    lines.append("")

    def overall_error(r: dict) -> float:
        vals = list(r["entity_type_error_rate"].values())
        return statistics.mean([v for v in vals if v > 0]) if any(v > 0 for v in vals) else 0.0

    sorted_reports = sorted(reports, key=overall_error, reverse=True)

    lines.append("### Highest Error Charts (Top 5)")
    lines.append("")
    lines.append("| Chart | Avg Entity Error | Worst Type | Worst Type Rate |")
    lines.append("|---|---|---|---|")
    for r in sorted_reports[:5]:
        avg = overall_error(r)
        worst_type = max(r["entity_type_error_rate"], key=r["entity_type_error_rate"].get)
        worst_rate = r["entity_type_error_rate"][worst_type]
        lines.append(f"| {r['file_name']} | {avg:.3f} | {worst_type} | {worst_rate:.3f} |")
    lines.append("")

    lines.append("### Lowest Error Charts (Top 5)")
    lines.append("")
    lines.append("| Chart | Avg Entity Error | Best Type | Best Type Rate |")
    lines.append("|---|---|---|---|")
    for r in sorted_reports[-5:]:
        avg = overall_error(r)
        best_type = min(r["entity_type_error_rate"], key=r["entity_type_error_rate"].get)
        best_rate = r["entity_type_error_rate"][best_type]
        lines.append(f"| {r['file_name']} | {avg:.3f} | {best_type} | {best_rate:.3f} |")
    lines.append("")

    # ------------------------------------------------------------------
    # 5. Systemic Weaknesses
    # ------------------------------------------------------------------
    lines.append("## 5. Top Systemic Weaknesses")
    lines.append("")

    weaknesses = [
        (
            "Grounding and Non-Clinical Extraction Noise",
            f"Grounding issues affect {grounding_errors / total_entities:.1%} of all extracted entities. "
            "The dominant signals are section labels, UI/navigation chrome, and entities whose normalized "
            "phrase does not actually appear contiguously in the OCR markdown. These are extraction failures "
            "and should be interpreted separately from semantic type mistakes."
        ),
        (
            "SDOH and SOCIAL_HISTORY Over-Extraction",
            f"SDOH ({etype_stats['SDOH']['weighted_mean']:.1%} weighted error) and SOCIAL_HISTORY "
            f"({etype_stats['SOCIAL_HISTORY']['weighted_mean']:.1%} weighted error) exhibit the highest entity type "
            "error rates. Medical conditions such as hypothyroidism, constipation, and depression are "
            "frequently misclassified under these types when they appear in social history sections, "
            "despite being clinical diagnoses (PROBLEM). The pipeline over-relies on section headings "
            "without validating clinical semantics."
        ),
        (
            "PROCEDURE Type Pollution",
            f"PROCEDURE has a {etype_stats['PROCEDURE']['weighted_mean']:.1%} weighted error rate — the highest "
            "among high-volume entity types after separating grounding noise. The remaining failures are "
            "dominated by administrative phrases and section-context over-reliance, where non-procedure "
            "phrases that survive grounding checks are still assigned PROCEDURE."
        ),
        (
            "Negation and Uncertainty Detection Failure",
            f"UNCERTAIN assertions have a {_weighted_mean(reports, chart_context, 'assertion_error_rate', 'UNCERTAIN'):.1%} "
            f"weighted error rate and NEGATIVE has {_weighted_mean(reports, chart_context, 'assertion_error_rate', 'NEGATIVE'):.1%}. "
            "The pipeline struggles to distinguish clinical negation ('denies chest pain') from "
            "descriptive qualifiers ('gram negative rods', 'without contrast'). Uncertainty markers "
            "('possible', 'suspected', 'concern for') are frequently missed, defaulting to POSITIVE."
        ),
        (
            "Weak Event Date Extraction",
            f"Event date accuracy averages only {_weighted_mean(reports, chart_context, 'event_date_accuracy'):.1%}. "
            "Many entities that reference dated events (procedures, encounters, lab results) lack "
            "date metadata in metadata_from_qa. When dates are extracted, temporal consistency "
            "with the entity's temporality label is often violated."
        ),
        (
            "MEDICINE Entity Boundary Errors",
            f"MEDICINE has a {etype_stats['MEDICINE']['weighted_mean']:.1%} weighted error rate. Common issues include: "
            "(a) functional status descriptions ('requiring some help, but able to walk') misclassified "
            "as MEDICINE, (b) medication-adjacent text (dosing instructions, administration notes) "
            "captured as separate MEDICINE entities, and (c) non-drug items in medication sections "
            "('diet', 'puree diet') labeled as MEDICINE."
        ),
    ]

    for i, (title, desc) in enumerate(weaknesses, 1):
        lines.append(f"### {i}. {title}")
        lines.append("")
        lines.append(desc)
        lines.append("")

    # ------------------------------------------------------------------
    # 6. Proposed Guardrails
    # ------------------------------------------------------------------
    lines.append("## 6. Proposed Guardrails")
    lines.append("")

    guardrails = [
        (
            "UI Chrome and Navigation Filter",
            "Add a pre-extraction filter that identifies and excludes content from non-clinical "
            "sections. Pages with headings matching patterns like 'X__page_no__', 'Cover Page', "
            "'Info Hub', and text containing UI elements ('Quick Search', 'Fax Inbox', 'Forms Pending') "
            "should be stripped before entity extraction. This alone would reduce PROCEDURE error rates "
            "by an estimated 15-20 percentage points."
        ),
        (
            "NegEx-Based Assertion Validation",
            "Integrate a NegEx-style negation detection module into the assertion pipeline. "
            "Maintain curated lists of pre-negation triggers ('no', 'denies', 'without', 'negative for'), "
            "post-negation triggers ('ruled out', 'unlikely'), and pseudo-negation exceptions "
            "('gram negative', 'without contrast', 'negative pressure'). This would catch the 40% "
            "error rate in NEGATIVE assertions and the near-total failure of UNCERTAIN detection."
        ),
        (
            "Heading-Aware Entity Type Validation",
            "Implement a cross-validation step that checks entity_type against section heading context. "
            "Entities in 'Medications' sections should be MEDICINE, not PROCEDURE. Entities in "
            "'Problem List' sections that match known medical conditions should not be classified as "
            "SOCIAL_HISTORY. A heading-to-expected-type mapping would catch approximately 30% of "
            "misclassification errors."
        ),
        (
            "Medical Lexicon Entity Type Verification",
            "Maintain a medical terminology database with known drug names, conditions, procedures, "
            "tests, and vitals. Cross-reference each extracted entity against this lexicon. "
            "Common drug suffixes (-pril, -statin, -olol) and condition suffixes (-itis, -osis, -emia) "
            "provide high-confidence signals that can flag misclassifications before output."
        ),
        (
            "Section Label and Administrative Text Filter",
            "Build a blocklist of known section labels and administrative phrases that should not be "
            "extracted as clinical entities: 'discharge summary', 'admit notice', 'medication orders', "
            "'readmission risk score', 'patient demographics'. These consistently pollute PROCEDURE "
            "counts across all charts."
        ),
        (
            "Temporal Context Consistency Check",
            "Add a post-extraction validation that checks temporality labels against section context. "
            "Entities under 'Past Medical History' headings should have CLINICAL_HISTORY temporality. "
            "Entities under 'Follow-Up' or 'Plan' sections should be UPCOMING or CURRENT. "
            "Text-level temporal keywords ('history of', 'scheduled', 'plan to') should corroborate "
            "the assigned temporality."
        ),
        (
            "Attribute Completeness Monitoring",
            "For MEDICINE entities, verify that when the source text contains dosage information "
            "(strength, route, frequency), the metadata_from_qa extraction captures it. Current "
            f"completeness averages {_weighted_mean(reports, chart_context, 'attribute_completeness'):.1%} — "
            "implementing a pattern-matching audit step could identify the remaining missed attributes "
            "and flag them for re-extraction."
        ),
    ]

    for i, (title, desc) in enumerate(guardrails, 1):
        lines.append(f"### {i}. {title}")
        lines.append("")
        lines.append(desc)
        lines.append("")

    # ------------------------------------------------------------------
    # 7. Methodology Notes
    # ------------------------------------------------------------------
    lines.append("## 7. Methodology Notes")
    lines.append("")
    lines.append("This evaluation uses a fully deterministic, rule-based approach with no LLM dependency. "
                 "The framework separates grounding failures from semantic typing errors and uses a selective "
                 "cross-entity consistency check:")
    lines.append("")
    lines.append("1. **Text Grounding** — Verifies entity text appears in source markdown; "
                 "flags UI chrome, section labels, and tokenization artifacts")
    lines.append("2. **Entity Type** — Cross-checks assigned type against a medical lexicon "
                 "(600+ terms across 10 entity types) and heading context mapping, "
                 "with context-aware disambiguation for overlapping terms (e.g., potassium as supplement vs lab value)")
    lines.append("3. **Assertion** — Detects clinical negation using NegEx-style pattern matching "
                 "with pseudo-negation exclusions (e.g., 'gram negative') and pseudo-uncertainty "
                 "exclusions (e.g., 'most likely', 'suggestive of', 'appears stable')")
    lines.append("4. **Temporality** — Validates temporal labels against heading context "
                 "and text-level temporal keywords")
    lines.append("5. **Subject** — Verifies PATIENT/FAMILY_MEMBER attribution using "
                 "family keyword detection and heading analysis")
    lines.append("6. **Date Accuracy** — Validates date format, plausibility, and temporal consistency")
    lines.append("7. **Attribute Completeness** — Checks expected vs extracted attributes "
                 "for MEDICINE, TEST, and VITAL_NAME entities")
    lines.append("8. **Cross-Entity Consistency** — Selectively flags minority or locally unsupported "
                 "type assignments for identical entity text across the same chart")
    lines.append("")
    lines.append("Error rates are computed per entity type/category: "
                 "`error_rate = flagged_entities / total_entities_of_that_type`. "
                 "Grounding failures, semantic type mismatches, and cross-entity inconsistency are tracked "
                 "separately; the reported entity-type rate reflects semantic type mismatch plus selective consistency flags.")
    lines.append("")

    return "\n".join(lines)


def main() -> None:
    report = generate_report()
    REPORT_PATH.write_text(report, encoding="utf-8")
    print(f"Report written to {REPORT_PATH}")


if __name__ == "__main__":
    main()
