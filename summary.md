# Project Summary

## Problem

HiLabs hackathon challenge: design an evaluation and reliability framework for a clinical AI pipeline that extracts structured medical entities from OCR-processed medical charts. We are given 30 charts, each with an OCR markdown file and an extracted entities JSON file. The goal is not to improve the model, but to systematically evaluate where it performs well, where it fails, and propose guardrails.

## Deliverables (all complete)

| Deliverable | Status | Description |
|---|---|---|
| `output/` | 30 JSONs | One evaluation report per chart, matching the required schema |
| `report.md` | Complete | Quantitative summary, error heat-maps, systemic weaknesses, proposed guardrails |
| `test.py` | Complete | Entry point: `python test.py input.json output.json` |

## Architecture

```
test.py                        Entry point
aggregator.py                  Runs all evaluators, aggregates into output schema
report_generator.py            Generates report.md from all output JSONs
evaluators/
  text_grounding.py            Entity exists in markdown? UI chrome filter
  entity_type.py               Entity type classification verification
  assertion.py                 Assertion (negation) verification
  temporality.py               Temporality verification
  subject.py                   Subject attribution verification
  date_accuracy.py             Event date accuracy
  completeness.py              Attribute completeness (metadata_from_qa)
utils/
  heading_parser.py            Parse heading format into clinical section context
  medical_lexicon.py           600+ term medical dictionary, drug suffixes, section labels
  negation.py                  NegEx-style negation/uncertainty detection
scripts/
  run_all.py                   Batch runner for all charts
```

## Approach

Fully deterministic, rule-based evaluation with no LLM dependency. Each entity is cross-referenced against its source OCR markdown using 8 evaluation dimensions:

1. **Text Grounding** -- Does the entity actually appear in the markdown? Flags UI chrome, section labels, tokenization artifacts.
2. **Entity Type** -- Cross-checks assigned type against a medical lexicon (600+ terms) and heading context, with context-aware disambiguation for overlapping terms (e.g., potassium as supplement vs lab value).
3. **Assertion** -- NegEx-style negation detection with pseudo-negation exclusions (gram negative, without contrast) and pseudo-uncertainty exclusions (most likely, suggestive of, appears stable).
4. **Temporality** -- Validates temporal labels against heading context (Past Medical History → CLINICAL_HISTORY) and text keywords (history of, scheduled, plan to).
5. **Subject** -- Verifies PATIENT vs FAMILY_MEMBER using family keyword detection and heading analysis.
6. **Date Accuracy** -- Validates date format, plausibility, and temporal consistency.
7. **Attribute Completeness** -- Checks expected vs extracted attributes for MEDICINE, TEST, and VITAL_NAME entities.
8. **Cross-Entity Consistency** -- Detects identical entity text with conflicting type assignments across sections.

## Key Findings

| Dimension | Rate | Severity | Finding |
|---|---|---|---|
| SDOH entity type | 61.4% error | CRITICAL | Medical conditions misclassified as social determinants |
| UNCERTAIN assertion | 89.5% error | CRITICAL | Pipeline almost never correctly identifies uncertainty |
| PROCEDURE entity type | 48.1% error | HIGH | Polluted by UI chrome, section labels, admin items |
| SOCIAL_HISTORY type | 48.4% error | HIGH | Conditions like hypothyroidism misclassified |
| NEGATIVE assertion | 39.4% error | HIGH | Negation detection unreliable |
| MEDICINE entity type | 34.7% error | HIGH | Boundary errors, non-drug items in med sections |
| Event date accuracy | 29.4% | LOW | Most date metadata missing or inconsistent |
| Attribute completeness | 75.5% | GOOD | Decent but 24.5% of expected attributes missed |
| Subject attribution | <1% error | MINIMAL | Pipeline handles PATIENT vs FAMILY_MEMBER well |

## Conversation Timeline

1. **Read problem statement and explored codebase.** Found 30 charts in `test_data/`, a scaffold `test.py` that delegated everything to an LLM via OpenRouter, a placeholder `report.md`, and one sample output file.

2. **Strategized the approach.** Identified that the original LLM-only approach was unreliable, non-reproducible, and shallow. Proposed a hybrid rule-based evaluation framework with 7 evaluator modules that cross-reference entities against source markdown.

3. **Built the evaluation framework.** Created the full module structure: `utils/` (heading_parser, medical_lexicon, negation), `evaluators/` (7 modules), `aggregator.py`, rewrote `test.py`, ran all 30 charts, and generated `report.md` with real quantitative findings.

4. **Audited for compliance and quality.** Verified all problem statement requirements are met (schema, file naming, test.py usage, report sections). Identified 9 improvement areas.

5. **Implemented all 9 improvements:**
   - Added MENTAL_STATUS and SDOH term sets to the medical lexicon
   - Broadened section label patterns to catch more non-clinical entities
   - Added pseudo-uncertainty exclusions to reduce false positive assertion errors
   - Added context-aware disambiguation for overlapping terms (potassium, pt, stent)
   - Added heading parser patterns for follow-up, encounter details, employment
   - Added error handling for malformed JSON input
   - Added cross-entity consistency check for conflicting type assignments
   - Regenerated all 30 outputs and the report
   - Added requirements.txt
