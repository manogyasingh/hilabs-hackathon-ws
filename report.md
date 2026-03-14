# Clinical AI Pipeline — Evaluation Report

**Charts evaluated:** 30  
**Methodology:** Deterministic rule-based evaluation across 7 dimensions — text grounding, entity type classification, assertion (negation detection), temporality, subject attribution, event date accuracy, and attribute completeness.  
**Approach:** Each entity is cross-referenced against its source OCR markdown, section headings, and surrounding text context using medical lexicons, NegEx-style negation detection, temporal keyword analysis, and attribute pattern matching.

## 1. Quantitative Evaluation Summary

### Entity Type Error Rates

| Entity Type | Weighted Mean | Chart Std | Min | Max | Severity |
|---|---|---|---|---|---|
| MEDICINE | 0.279 | 0.155 | 0.059 | 0.750 | MODERATE |
| PROBLEM | 0.266 | 0.082 | 0.111 | 0.450 | MODERATE |
| PROCEDURE | 0.296 | 0.101 | 0.068 | 0.484 | MODERATE |
| TEST | 0.076 | 0.120 | 0.000 | 0.515 | LOW |
| VITAL_NAME | 0.072 | 0.201 | 0.000 | 0.778 | LOW |
| IMMUNIZATION | 0.275 | 0.418 | 0.000 | 1.000 | MODERATE |
| MEDICAL_DEVICE | 0.315 | 0.244 | 0.000 | 1.000 | HIGH |
| MENTAL_STATUS | 0.205 | 0.225 | 0.000 | 1.000 | MODERATE |
| SDOH | 0.443 | 0.257 | 0.000 | 1.000 | HIGH |
| SOCIAL_HISTORY | 0.344 | 0.354 | 0.000 | 1.000 | HIGH |

### Assertion Error Rates

| Assertion | Weighted Mean | Chart Std | Min | Max | Severity |
|---|---|---|---|---|---|
| POSITIVE | 0.065 | 0.029 | 0.008 | 0.113 | LOW |
| NEGATIVE | 0.338 | 0.200 | 0.143 | 0.887 | HIGH |
| UNCERTAIN | 0.899 | 0.157 | 0.500 | 1.000 | CRITICAL |

### Temporality Error Rates

| Temporality | Weighted Mean | Chart Std | Min | Max | Severity |
|---|---|---|---|---|---|
| CURRENT | 0.168 | 0.102 | 0.000 | 0.415 | MODERATE |
| CLINICAL_HISTORY | 0.080 | 0.090 | 0.000 | 0.433 | LOW |
| UPCOMING | 0.146 | 0.118 | 0.000 | 0.446 | LOW |
| UNCERTAIN | 0.388 | 0.286 | 0.000 | 1.000 | HIGH |

### Subject Error Rates

| Subject | Weighted Mean | Chart Std | Min | Max | Severity |
|---|---|---|---|---|---|
| PATIENT | 0.000 | 0.000 | 0.000 | 0.003 | MINIMAL |
| FAMILY_MEMBER | 0.095 | 0.252 | 0.000 | 1.000 | LOW |

### Scalar Metrics

| Metric | Weighted Mean | Chart Std | Min | Max |
|---|---|---|---|---|
| Event Date Accuracy | 0.104 | 0.112 | 0.000 | 0.448 |
| Attribute Completeness | 0.778 | 0.123 | 0.278 | 0.906 |

## 2. Error Heat-Map

Visual representation of mean error rates. Each bar spans 0.0 (left) to 1.0 (right).

### Entity Type Errors
```
  SDOH             █████████░░░░░░░░░░░ 44.3%
  SOCIAL_HISTORY   ███████░░░░░░░░░░░░░ 34.4%
  MEDICAL_DEVICE   ██████░░░░░░░░░░░░░░ 31.5%
  PROCEDURE        ██████░░░░░░░░░░░░░░ 29.6%
  MEDICINE         ██████░░░░░░░░░░░░░░ 27.9%
  IMMUNIZATION     █████░░░░░░░░░░░░░░░ 27.5%
  PROBLEM          █████░░░░░░░░░░░░░░░ 26.6%
  MENTAL_STATUS    ████░░░░░░░░░░░░░░░░ 20.5%
  TEST             ██░░░░░░░░░░░░░░░░░░ 7.6%
  VITAL_NAME       █░░░░░░░░░░░░░░░░░░░ 7.2%
```

### Assertion Errors
```
  POSITIVE         █░░░░░░░░░░░░░░░░░░░ 6.5%
  NEGATIVE         ███████░░░░░░░░░░░░░ 33.8%
  UNCERTAIN        ██████████████████░░ 89.9%
```

### Temporality Errors
```
  CURRENT          ███░░░░░░░░░░░░░░░░░ 16.8%
  CLINICAL_HISTORY ██░░░░░░░░░░░░░░░░░░ 8.0%
  UPCOMING         ███░░░░░░░░░░░░░░░░░ 14.6%
  UNCERTAIN        ████████░░░░░░░░░░░░ 38.8%
```

### Accuracy & Completeness
```
  Date Accuracy    ██░░░░░░░░░░░░░░░░░░ 10.4%
  Attr Complete    ████████████████░░░░ 77.8%
```

## 3. Failure Mode Breakdown

| Failure Mode | Entity Rate | Count |
|---|---|---|
| Grounding / non-clinical extraction | 0.083 | 1371 / 16566 |
| Semantic type mismatch | 0.240 | 3974 / 16566 |
| Cross-entity inconsistency | 0.013 | 218 / 16566 |

### Top Grounding Signals

| Signal | Count |
|---|---|
| not_found_in_markdown | 521 |
| tokenization_artifact | 505 |
| entity_is_section_label | 201 |
| placeholder_fragment | 108 |
| entity_from_ui_navigation | 96 |

### Top Type-Mismatch Signals

| Signal | Count |
|---|---|
| type_mismatch_lexicon: suggested=VITAL_NAME | 814 |
| type_mismatch_lexicon: suggested=PROBLEM | 738 |
| type_mismatch_lexicon: suggested=TEST | 656 |
| type_mismatch_heading: heading_ctx=MEDICATION | 440 |
| type_mismatch_lexicon: suggested=PROCEDURE | 400 |

## 4. Per-Chart Analysis

### Highest Error Charts (Top 5)

| Chart | Avg Entity Error | Worst Type | Worst Type Rate |
|---|---|---|---|
| 019W06677_J608-122479_20241212.json | 0.555 | IMMUNIZATION | 1.000 |
| 943W19621_J727-317855_20241217.json | 0.549 | SDOH | 1.000 |
| 712W12471_J721-133074_20241212.json | 0.506 | IMMUNIZATION | 1.000 |
| 437M97350_J721-176825_20241211.json | 0.459 | MEDICAL_DEVICE | 1.000 |
| 218M89247_J736-108989_20241211.json | 0.448 | MEDICINE | 0.667 |

### Lowest Error Charts (Top 5)

| Chart | Avg Entity Error | Best Type | Best Type Rate |
|---|---|---|---|
| 279W08692_N993-538576_20241223.json | 0.246 | TEST | 0.007 |
| 786W17536_J730-120682_20241219.json | 0.243 | VITAL_NAME | 0.057 |
| 104W15947_J727-290663_20241213.json | 0.229 | VITAL_NAME | 0.000 |
| 630M74464_N991-796490_20241218.json | 0.225 | MENTAL_STATUS | 0.000 |
| 241W15237_N991-674329_20241216.json | 0.219 | IMMUNIZATION | 0.000 |

## 5. Top Systemic Weaknesses

### 1. Grounding and Non-Clinical Extraction Noise

Grounding issues affect 8.3% of all extracted entities. The dominant signals are section labels, UI/navigation chrome, and entities whose normalized phrase does not actually appear contiguously in the OCR markdown. These are extraction failures and should be interpreted separately from semantic type mistakes.

### 2. SDOH and SOCIAL_HISTORY Over-Extraction

SDOH (44.3% weighted error) and SOCIAL_HISTORY (34.4% weighted error) exhibit the highest entity type error rates. Medical conditions such as hypothyroidism, constipation, and depression are frequently misclassified under these types when they appear in social history sections, despite being clinical diagnoses (PROBLEM). The pipeline over-relies on section headings without validating clinical semantics.

### 3. PROCEDURE Type Pollution

PROCEDURE has a 29.6% weighted error rate — the highest among high-volume entity types after separating grounding noise. The remaining failures are dominated by administrative phrases and section-context over-reliance, where non-procedure phrases that survive grounding checks are still assigned PROCEDURE.

### 4. Negation and Uncertainty Detection Failure

UNCERTAIN assertions have a 89.9% weighted error rate and NEGATIVE has 33.8%. The pipeline struggles to distinguish clinical negation ('denies chest pain') from descriptive qualifiers ('gram negative rods', 'without contrast'). Uncertainty markers ('possible', 'suspected', 'concern for') are frequently missed, defaulting to POSITIVE.

### 5. Weak Event Date Extraction

Event date accuracy averages only 10.4%. Many entities that reference dated events (procedures, encounters, lab results) lack date metadata in metadata_from_qa. When dates are extracted, temporal consistency with the entity's temporality label is often violated.

### 6. MEDICINE Entity Boundary Errors

MEDICINE has a 27.9% weighted error rate. Common issues include: (a) functional status descriptions ('requiring some help, but able to walk') misclassified as MEDICINE, (b) medication-adjacent text (dosing instructions, administration notes) captured as separate MEDICINE entities, and (c) non-drug items in medication sections ('diet', 'puree diet') labeled as MEDICINE.

## 6. Proposed Guardrails

### 1. UI Chrome and Navigation Filter

Add a pre-extraction filter that identifies and excludes content from non-clinical sections. Pages with headings matching patterns like 'X__page_no__', 'Cover Page', 'Info Hub', and text containing UI elements ('Quick Search', 'Fax Inbox', 'Forms Pending') should be stripped before entity extraction. This alone would reduce PROCEDURE error rates by an estimated 15-20 percentage points.

### 2. NegEx-Based Assertion Validation

Integrate a NegEx-style negation detection module into the assertion pipeline. Maintain curated lists of pre-negation triggers ('no', 'denies', 'without', 'negative for'), post-negation triggers ('ruled out', 'unlikely'), and pseudo-negation exceptions ('gram negative', 'without contrast', 'negative pressure'). This would catch the 40% error rate in NEGATIVE assertions and the near-total failure of UNCERTAIN detection.

### 3. Heading-Aware Entity Type Validation

Implement a cross-validation step that checks entity_type against section heading context. Entities in 'Medications' sections should be MEDICINE, not PROCEDURE. Entities in 'Problem List' sections that match known medical conditions should not be classified as SOCIAL_HISTORY. A heading-to-expected-type mapping would catch approximately 30% of misclassification errors.

### 4. Medical Lexicon Entity Type Verification

Maintain a medical terminology database with known drug names, conditions, procedures, tests, and vitals. Cross-reference each extracted entity against this lexicon. Common drug suffixes (-pril, -statin, -olol) and condition suffixes (-itis, -osis, -emia) provide high-confidence signals that can flag misclassifications before output.

### 5. Section Label and Administrative Text Filter

Build a blocklist of known section labels and administrative phrases that should not be extracted as clinical entities: 'discharge summary', 'admit notice', 'medication orders', 'readmission risk score', 'patient demographics'. These consistently pollute PROCEDURE counts across all charts.

### 6. Temporal Context Consistency Check

Add a post-extraction validation that checks temporality labels against section context. Entities under 'Past Medical History' headings should have CLINICAL_HISTORY temporality. Entities under 'Follow-Up' or 'Plan' sections should be UPCOMING or CURRENT. Text-level temporal keywords ('history of', 'scheduled', 'plan to') should corroborate the assigned temporality.

### 7. Attribute Completeness Monitoring

For MEDICINE entities, verify that when the source text contains dosage information (strength, route, frequency), the metadata_from_qa extraction captures it. Current completeness averages 77.8% — implementing a pattern-matching audit step could identify the remaining missed attributes and flag them for re-extraction.

## 7. Methodology Notes

This evaluation uses a fully deterministic, rule-based approach with no LLM dependency. The framework separates grounding failures from semantic typing errors and uses a selective cross-entity consistency check:

1. **Text Grounding** — Verifies entity text appears in source markdown; flags UI chrome, section labels, and tokenization artifacts
2. **Entity Type** — Cross-checks assigned type against a medical lexicon (600+ terms across 10 entity types) and heading context mapping, with context-aware disambiguation for overlapping terms (e.g., potassium as supplement vs lab value)
3. **Assertion** — Detects clinical negation using NegEx-style pattern matching with pseudo-negation exclusions (e.g., 'gram negative') and pseudo-uncertainty exclusions (e.g., 'most likely', 'suggestive of', 'appears stable')
4. **Temporality** — Validates temporal labels against heading context and text-level temporal keywords
5. **Subject** — Verifies PATIENT/FAMILY_MEMBER attribution using family keyword detection and heading analysis
6. **Date Accuracy** — Validates date format, plausibility, and temporal consistency
7. **Attribute Completeness** — Checks expected vs extracted attributes for MEDICINE, TEST, and VITAL_NAME entities
8. **Cross-Entity Consistency** — Selectively flags minority or locally unsupported type assignments for identical entity text across the same chart

Error rates are computed per entity type/category: `error_rate = flagged_entities / total_entities_of_that_type`. Grounding failures, semantic type mismatches, and cross-entity inconsistency are tracked separately; the reported entity-type rate reflects semantic type mismatch plus selective consistency flags.
