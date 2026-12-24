import unittest
from datetime import date
from performance_lab.analytics import Day, METRICS, analyze
from performance_lab.periods import aggregate_periods
from performance_lab.report import render_html


def day(stamp, **values):
    metrics = {k: None for k in METRICS}
    metrics.update(values)
    return Day(date.fromisoformat(stamp), metrics)


class PeriodTests(unittest.TestCase):
    def test_missing_calendar_days_and_zero_load(self):
        result = aggregate_periods([
            day("2026-01-05", training_load=0, sleep_hours=8),
            day("2026-01-07", training_load=100),
            day("2026-01-11", training_load=None, sleep_hours=6),
        ], "week")[0]
        self.assertEqual(result["expected_days"], 7)
        self.assertEqual(result["record_days"], 3)
        self.assertEqual(result["record_coverage_pct"], 42.9)
        self.assertFalse(result["boundary_partial"])
        self.assertEqual(result["metrics"]["training_load"]["sum_observed"], 100)
        self.assertEqual(result["metrics"]["training_load"]["observations"], 2)
        self.assertEqual(result["metrics"]["training_load"]["mean_observed"], 50)
        self.assertEqual(result["metrics"]["sleep_hours"]["mean_observed"], 7)

    def test_calendar_period_without_any_records_is_present(self):
        months = aggregate_periods([
            day("2026-01-25", sleep_hours=8),
            day("2026-03-02", sleep_hours=7),
        ], "month")
        feb = months[1]
        self.assertEqual(feb["period"], "2026-02")
        self.assertEqual(feb["record_days"], 0)
        self.assertEqual(feb["expected_days"], 28)
        self.assertEqual(feb["record_coverage_pct"], 0)
        self.assertIsNone(feb["metrics"]["training_load"]["sum_observed"])
        self.assertTrue(months[0]["boundary_partial"])
        self.assertTrue(months[2]["boundary_partial"])

    def test_leap_year_and_partial_year(self):
        years = aggregate_periods([
            day("2024-01-01"), day("2024-02-29", sleep_hours=7),
            day("2024-12-31"), day("2025-01-05", sleep_hours=8),
        ], "year")
        self.assertEqual(years[0]["calendar_days"], 366)
        self.assertEqual(years[0]["expected_days"], 366)
        self.assertEqual(years[1]["calendar_days"], 365)
        self.assertEqual(years[1]["expected_days"], 5)
        self.assertTrue(years[1]["boundary_partial"])

    def test_iso_week_boundary(self):
        weeks = aggregate_periods([day("2025-12-31"), day("2026-01-05")], "week")
        self.assertEqual([w["period"] for w in weeks], ["2026-W01", "2026-W02"])
        self.assertEqual(weeks[0]["calendar_start"], "2025-12-29")
        self.assertEqual(weeks[0]["expected_days"], 5)

    def test_sparse_metric_latest_date(self):
        result = aggregate_periods([
            day("2026-04-01", ftp_w=200),
            day("2026-04-12", ftp_w=240),
            day("2026-04-30"),
        ], "month")[0]["metrics"]["ftp_w"]
        self.assertEqual(result["latest_observed"], 240)
        self.assertEqual(result["latest_date"], "2026-04-12")
        self.assertEqual(result["observations"], 2)

    def test_empty_input_and_invalid_frequency(self):
        self.assertEqual(aggregate_periods([], "month"), [])
        with self.assertRaisesRegex(ValueError, "Unknown"):
            aggregate_periods([], "quarter")

    def test_html_includes_all_calendar_views(self):
        report = analyze([day("2026-01-01", ftp_w=200), day("2026-01-03", ftp_w=210)])
        html = render_html(report)
        for label in ("Weekly calendar analytics", "Monthly calendar analytics", "Yearly calendar analytics"):
            self.assertIn(label, html)
        self.assertIn("PARTIAL PERIOD", html)
        self.assertIn("gap", html)
        self.assertEqual(len(report["calendar_views"]["week"]), 1)


if __name__ == "__main__":
    unittest.main()
