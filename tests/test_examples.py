import tempfile
import unittest
from pathlib import Path

from examples.data_quality.check_csv import inspect_csv
from examples.feedback.analyze import load_responses, summarize


ROOT = Path(__file__).resolve().parents[1]


class FeedbackAnalysisTests(unittest.TestCase):
    def test_synthetic_dataset_aggregates_by_month_and_channel(self):
        responses = load_responses(
            ROOT / "examples" / "feedback" / "data" / "synthetic_feedback.csv"
        )
        report = summarize(responses)

        self.assertEqual(report["overall"]["responses"], 12)
        self.assertEqual(sum(row["responses"] for row in report["by_channel"].values()), 12)
        self.assertEqual(list(report["by_month"]), ["2026-01"])

    def test_out_of_range_score_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "responses.csv"
            path.write_text(
                "date,channel,score\n2026-01-01,web,11\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "out of range"):
                load_responses(path)

    def test_blank_score_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "responses.csv"
            path.write_text(
                "date,channel,score\n2026-01-01,web,\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "Invalid score"):
                load_responses(path)


class CsvQualityTests(unittest.TestCase):
    def test_demo_dataset_reports_duplicate_missing_and_invalid_values(self):
        report = inspect_csv(
            ROOT / "examples" / "data_quality" / "data" / "sample.csv"
        )
        codes = {issue["code"] for issue in report["issues"]}

        self.assertFalse(report["valid"])
        self.assertEqual(report["rows_checked"], 4)
        self.assertTrue(
            {"duplicate_id", "score_out_of_range", "missing_channel"}.issubset(codes)
        )

    def test_valid_dataset_has_no_issues(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "valid.csv"
            path.write_text(
                "record_id,date,channel,score\n"
                "demo-001,2026-01-01,web,8\n"
                "demo-002,2026-01-02,email,10\n",
                encoding="utf-8",
            )
            report = inspect_csv(path)

        self.assertTrue(report["valid"])
        self.assertEqual(report["issue_count"], 0)

    def test_blank_score_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "blank_score.csv"
            path.write_text(
                "record_id,date,channel,score\n"
                "demo-001,2026-01-01,web,\n",
                encoding="utf-8",
            )
            report = inspect_csv(path)

        self.assertIn("invalid_score", {issue["code"] for issue in report["issues"]})


if __name__ == "__main__":
    unittest.main()
