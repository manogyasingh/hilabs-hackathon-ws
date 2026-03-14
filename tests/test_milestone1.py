import unittest

from aggregator import analyze_chart, aggregate_chart
from evaluators.date_accuracy import evaluate_dates
from evaluators.temporality import evaluate_temporality
from evaluators.text_grounding import entity_in_markdown
from report_generator import _weighted_mean


class DateAccuracyTests(unittest.TestCase):
    def test_relevant_event_without_date_counts_as_missing(self) -> None:
        entities = [
            {
                "entity": "biopsy",
                "entity_type": "PROCEDURE",
                "temporality": "UPCOMING",
                "heading": "Future Appointments__page_no__1",
                "text": "Biopsy scheduled on [encounter_date] at the next follow-up visit.",
                "metadata_from_qa": {},
            }
        ]

        result = evaluate_dates(entities, "")

        self.assertEqual(result["total_dates"], 1)
        self.assertEqual(result["valid_dates"], 0)
        self.assertEqual(result["event_date_accuracy"], 0.0)

    def test_note_level_placeholder_does_not_force_unrelated_entity_date(self) -> None:
        entities = [
            {
                "entity": "hypertension",
                "entity_type": "PROBLEM",
                "temporality": "CURRENT",
                "heading": "Assessment__page_no__1",
                "text": "Date: [encounter_date]. Patient remains stable with hypertension.",
                "metadata_from_qa": {},
            }
        ]

        result = evaluate_dates(entities, "")

        self.assertEqual(result["total_dates"], 0)
        self.assertEqual(result["valid_dates"], 0)
        self.assertEqual(result["event_date_accuracy"], 0.5)

    def test_extracted_valid_date_is_counted(self) -> None:
        entities = [
            {
                "entity": "colonoscopy",
                "entity_type": "PROCEDURE",
                "temporality": "CLINICAL_HISTORY",
                "heading": "Past Surgical History__page_no__1",
                "text": "Colonoscopy performed on [service_date].",
                "metadata_from_qa": {
                    "relations": [
                        {
                            "entity": "2024-12-01",
                            "entity_type": "exact_date",
                        }
                    ]
                },
            }
        ]

        result = evaluate_dates(entities, "")

        self.assertEqual(result["total_dates"], 1)
        self.assertEqual(result["valid_dates"], 1)
        self.assertEqual(result["event_date_accuracy"], 1.0)


class TemporalityTests(unittest.TestCase):
    def test_uncertain_is_flagged_when_text_clearly_upcoming(self) -> None:
        entity = {
            "entity": "biopsy",
            "temporality": "UNCERTAIN",
            "heading": "Plan__page_no__1",
            "text": "Biopsy is scheduled next week.",
        }

        result = evaluate_temporality(entity)

        self.assertTrue(result["is_error"])
        self.assertIn("temporality_marked_uncertain_but_text_expects=UPCOMING", result["reasons"])

    def test_uncertain_is_allowed_when_timing_is_explicitly_unclear(self) -> None:
        entity = {
            "entity": "follow up",
            "temporality": "UNCERTAIN",
            "heading": "Plan__page_no__1",
            "text": "Follow up timing is unclear and will be determined later.",
        }

        result = evaluate_temporality(entity)

        self.assertFalse(result["is_error"])


class WeightedReportTests(unittest.TestCase):
    def test_weighted_mean_uses_chart_denominators(self) -> None:
        reports = [
            {
                "file_name": "a.json",
                "entity_type_error_rate": {"PROBLEM": 1.0},
                "event_date_accuracy": 0.0,
            },
            {
                "file_name": "b.json",
                "entity_type_error_rate": {"PROBLEM": 0.0},
                "event_date_accuracy": 1.0,
            },
        ]
        chart_context = {
            "a.json": {
                "entity_type_error_rate": {"PROBLEM": 1},
                "event_date_accuracy": 1,
            },
            "b.json": {
                "entity_type_error_rate": {"PROBLEM": 9},
                "event_date_accuracy": 9,
            },
        }

        self.assertAlmostEqual(
            _weighted_mean(reports, chart_context, "entity_type_error_rate", "PROBLEM"),
            0.1,
        )
        self.assertAlmostEqual(
            _weighted_mean(reports, chart_context, "event_date_accuracy"),
            0.9,
        )


class GroundingAndAggregationTests(unittest.TestCase):
    def test_grounding_requires_phrase_level_match(self) -> None:
        markdown = "calcium was normal. mental status remained stable."
        self.assertFalse(entity_in_markdown("calcium stable", markdown))

    def test_grounding_allows_punctuation_normalized_phrase_match(self) -> None:
        markdown = "Specimen source: colon biopsy, biopsy, at 20 cm."
        self.assertTrue(entity_in_markdown("colon biopsy", markdown))

    def test_non_clinical_grounding_error_does_not_inflate_type_metric(self) -> None:
        entities = [
            {
                "entity": "quick search",
                "entity_type": "PROCEDURE",
                "assertion": "POSITIVE",
                "temporality": "CURRENT",
                "subject": "PATIENT",
                "metadata_from_qa": {},
                "heading": "Info Hub__page_no__1",
                "text": "quick search forms pending fax inbox",
            }
        ]

        analysis = analyze_chart(entities, "quick search forms pending fax inbox", "sample.json")

        self.assertEqual(analysis["report"]["entity_type_error_rate"]["PROCEDURE"], 0.0)
        self.assertEqual(analysis["details"]["grounding_errors"], 1)
        self.assertEqual(analysis["details"]["type_mismatch_errors"], 0)

    def test_selective_inconsistency_only_flags_minority_occurrence(self) -> None:
        entities = [
            {
                "entity": "foobar",
                "entity_type": "PROCEDURE",
                "assertion": "POSITIVE",
                "temporality": "CURRENT",
                "subject": "PATIENT",
                "metadata_from_qa": {},
                "heading": "No Heading Found__page_no__1",
                "text": "foobar noted in the chart",
            },
            {
                "entity": "foobar",
                "entity_type": "PROCEDURE",
                "assertion": "POSITIVE",
                "temporality": "CURRENT",
                "subject": "PATIENT",
                "metadata_from_qa": {},
                "heading": "No Heading Found__page_no__2",
                "text": "foobar noted again",
            },
            {
                "entity": "foobar",
                "entity_type": "TEST",
                "assertion": "POSITIVE",
                "temporality": "CURRENT",
                "subject": "PATIENT",
                "metadata_from_qa": {},
                "heading": "No Heading Found__page_no__3",
                "text": "foobar noted a third time",
            },
        ]

        report = aggregate_chart(entities, "foobar noted in the chart foobar noted again foobar noted a third time", "sample.json")

        self.assertEqual(report["entity_type_error_rate"]["PROCEDURE"], 0.0)
        self.assertEqual(report["entity_type_error_rate"]["TEST"], 1.0)


if __name__ == "__main__":
    unittest.main()
