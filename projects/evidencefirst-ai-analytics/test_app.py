import tempfile
import unittest
from pathlib import Path

import app


HEADERS = "order_id,order_date,region,category,net_sales,cost,units\n"


class EvidenceFirstTests(unittest.TestCase):
    def test_sample_reconciles_with_documented_quality_counts(self):
        rows = app.load_rows(Path(__file__).with_name("sample_data.csv"))
        result = app.analyze(rows)
        self.assertEqual(result["population"]["source_rows"], 184)
        self.assertEqual(result["population"]["valid_rows"], 179)
        self.assertEqual(result["population"]["flagged_rows"], 5)
        self.assertEqual(result["evidence"]["M01"]["value"], 179)

    def test_non_finite_and_blank_numeric_values_are_excluded(self):
        rows = [
            {"order_id": "A", "order_date": "2025-01-01", "region": "North", "category": "Test", "net_sales": "nan", "cost": "2", "units": "1"},
            {"order_id": "B", "order_date": "2025-01-01", "region": "North", "category": "Test", "net_sales": "5", "cost": "", "units": "1"},
            {"order_id": "C", "order_date": "2025-01-01", "region": "North", "category": "Test", "net_sales": "8", "cost": "3", "units": "1"},
        ]
        result = app.analyze(rows)
        self.assertEqual(result["population"]["valid_rows"], 1)
        self.assertEqual(result["population"]["flagged_rows"], 2)
        self.assertEqual(result["metrics"]["M02"]["value"], 8.0)

    def test_non_iso_date_is_rejected(self):
        row = {"order_id": "A", "order_date": "2025-1-1", "region": "North", "category": "Test", "net_sales": "8", "cost": "3", "units": "1"}
        result = app.analyze([row])
        self.assertEqual(result["population"]["valid_rows"], 0)
        self.assertEqual(result["data_quality"]["issue_row_counts"]["invalid_date"], 1)

    def test_duplicate_normalized_headers_are_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.csv"
            path.write_text(HEADERS.replace("net_sales,cost", "net_sales, NET_SALES ,cost"), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unique"):
                app.load_rows(path)

    def test_extra_csv_values_are_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.csv"
            path.write_text(HEADERS + "A,2025-01-01,North,Test,8,3,1,unexpected\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "more values"):
                app.load_rows(path)

    def test_numeric_model_claims_are_not_accepted(self):
        evidence = {"M01": {"name": "valid_orders", "value": 10}}
        response = {
            "summary": "A grounded review of the provided evidence.",
            "insights": [
                {"claim": "The sample contains 10 valid rows.", "evidence_ids": ["M01"]},
                {"claim": "The supplied evidence is ready for review.", "evidence_ids": ["M01"], "possible_explanation": "", "next_check": "Check the source definition."},
            ],
            "content_assets": [{"format": "brief", "text": "The source is ready for review.", "evidence_ids": ["M01"]}],
            "caveats": ["This interpretation needs human review."],
        }
        result = app.validate_model_output(__import__("json").dumps(response), evidence)
        self.assertEqual(len(result["insights"]), 1)
        self.assertNotIn("10", result["summary"])

    def test_numeric_model_summary_is_rejected(self):
        evidence = {"M01": {"name": "valid_orders", "value": 10}}
        response = {"summary": "There are 10 records.", "insights": [{"claim": "Review the evidence.", "evidence_ids": ["M01"]}]}
        with self.assertRaisesRegex(ValueError, "numeric assertion"):
            app.validate_model_output(__import__("json").dumps(response), evidence)


if __name__ == "__main__":
    unittest.main(verbosity=2)

