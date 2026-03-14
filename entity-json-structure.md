# Entity JSON Structure

## Main Entity Fields

| Field Name | Type | Possible Values | Description | Example |
| --- | --- | --- | --- | --- |
| entity | string | Any text | The extracted entity text | "aspirin", "hypertension", "blood test" |
| entity_type | enum | IMMUNIZATION, MEDICAL_DEVICE, MEDICINE, MENTAL_STATUS, PROBLEM, PROCEDURE, SDOH, SOCIAL_HISTORY, TEST, VITAL_NAME | Type of medical entity | MEDICINE → "aspirin 100mg" |
| assertion | enum | "", NEGATIVE, POSITIVE, UNCERTAIN | Whether entity is present/absent/uncertain | POSITIVE = entity confirmed |
| temporality | enum | "", CLINICAL_HISTORY, CURRENT, UNCERTAIN, UPCOMING | When entity occurs | CURRENT = currently active |
| subject | enum | "", FAMILY_MEMBER, PATIENT | Who entity relates to | PATIENT = relates to patient |
| heading | string | Any text | Section heading where entity found | "Discharge Summary__page_no__1" |
| text | string | Any text | Full text context | "Patient presents with..." |
| metadata_from_qa | object | See QA Structure below | QA-extracted metadata | See examples below |

## Entity Type Examples

| Entity Type | Example Entities |
| --- | --- |
| IMMUNIZATION | flu vaccine, covid-19 vaccine, tetanus shot |
| MEDICINE | aspirin, ibuprofen, metformin, lisinopril, atorvastatin |
| PROBLEM | hypertension, diabetes, asthma, depression, anxiety |
| PROCEDURE | blood test, x-ray, mri scan, physical exam, surgery |
| TEST | glucose, cholesterol, hemoglobin, creatinine, blood pressure |
| MEDICAL_DEVICE | pacemaker, insulin pump, cpap machine, hearing aid |
| VITAL_NAME | blood pressure, heart rate, temperature, respiratory rate |

## Assertion Values

| Value | Meaning |
| --- | --- |
| POSITIVE | Entity is present/confirmed |
| NEGATIVE | Entity is absent/denied |
| UNCERTAIN | Entity presence is uncertain |
| "" (empty) | No assertion specified |

## Temporality Values

| Value | Meaning |
| --- | --- |
| CURRENT | Currently active |
| UPCOMING | Scheduled for future |
| CLINICAL_HISTORY | Historical/past |
| UNCERTAIN | Temporal status unclear |
| "" (empty) | No temporality specified |

## QA Data Structure (metadata_from_qa)

### Overview

- Type: Object (can be empty {} or contain data)

- Presence: Present in 100% of records (across all 52 files analyzed)
- Records with data: 2,610 (23.2%)
- Records empty {}: 8,651 (76.8%)

- Total records analyzed: 11,261 across 52 files

### Structure

```
{
  "relations": [
    {
      "entity": "string - extracted value from text",
      "entity_score": "float (0.0-1.0) - confidence score, typically 1.0",
      "entity_type": "string - type of QA entity (see table below)",
      "entity_span": {
        "start": "int - start character position in text (0-indexed)",
        "end": "int - end character position (exclusive)"
      },
      "entity_source": "string - source of extraction, typically 'MODEL'"
    }
  ],
  "count": "int - number of relations in the array"
}
```

### Empty metadata_from_qa

Many records have an empty metadata_from_qa object:

```
{
  "metadata_from_qa": {}
}
```

### QA Entity Types

| QA Entity Type | Description | Example Values |
| --- | --- | --- |
| STRENGTH | Medication strength | "100", "200", "500", "1000" |
| UNIT | Unit of measurement | "mg", "g", "ml", "mcg", "units" |
| DOSE | Dosage amount | "1 tablet", "2 tablets", "1 cap", "0.5 mg" |
| ROUTE | Administration route | "orally", "topically", "intravenously", "inhalation" |
| FREQUENCY | How often | "once daily", "twice daily", "three times a day", "as needed" |
| FORM | Medication form | "tablet", "capsule", "inhaler", "injection", "cream" |
| DURATION | How long | "7 days", "10 days", "14 days", "30 days", "ongoing" |
| STATUS | Current status | "current", "past", "discontinued", "active" |
| exact_date | Exact date | "2024-12-13", "2015-07-29" |
| derived_date | Derived/inferred date | Date calculated from context |
| TEST_VALUE | Test result value | "6.4", "133", "5.5" |
| TEST_UNIT | Test unit | "mg/dL", "mmol/L", "%" |
| VITAL_NAME_UNIT | Vital sign unit | "mmHg", "bpm", "°F" |
| VITAL_NAME_VALUE | Vital sign value | "120/80", "72", "98.6" |
| VALUE | Generic value | Various |
|  |  |  |

Frequency indicates number of occurrences in the dataset

### Example QA Data
