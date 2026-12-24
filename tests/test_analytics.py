import unittest
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from performance_lab.analytics import Day, METRICS, analyze, read_days


def series(count=42, recent=None):
    data = []
    for i in range(count):
        metrics = dict(sleep_hours=8.,hrv_ms=60.,resting_hr_bpm=50.,
                       training_load=100.,vo2max=50.,ftp_w=250.)
        if i == count - 1 and recent:
            metrics.update(recent)
        data.append(Day(date(2026,1,1)+timedelta(days=i),metrics))
    return data


class AnalyticsTests(unittest.TestCase):
    def test_baseline_excludes_today(self):
        report = analyze(series(recent={"sleep_hours":4.}))
        sleep = report["readiness"]["components"][0]
        self.assertEqual(sleep["baseline"], 8.)
        self.assertEqual(sleep["score"], 25.)
        self.assertEqual(report["recommendation"]["label"], "Recovery emphasis")

    def test_short_history_withholds_readiness(self):
        report = analyze(series(count=5))
        self.assertIsNone(report["readiness"]["score"])
        self.assertIsNone(report["training_load"]["recent_vs_prior_ratio"])

    def test_load_ratio_nonoverlapping(self):
        data = series()
        for item in data[-7:]:
            item.metrics["training_load"] = 150.
        report = analyze(data)
        self.assertEqual(report["training_load"]["recent_vs_prior_ratio"], 1.5)
        self.assertEqual(report["recommendation"]["label"], "Consolidate")

    def test_missing_day_does_not_become_zero(self):
        data = series()
        data[-1].metrics["training_load"] = None
        self.assertIsNone(analyze(data)["training_load"]["recent_vs_prior_ratio"])

    def test_missing_metric_withholds_readiness(self):
        report = analyze(series(recent={"hrv_ms":None}))
        self.assertIsNone(report["readiness"]["score"])

    def test_demo_sparse_performance_measurements(self):
        days = read_days(Path(__file__).parents[1] / "data/demo.csv")
        report = analyze(days)
        self.assertEqual(report["record_count"], 42)
        self.assertGreater(report["performance"]["ftp_w"]["change"], 0)

    def test_csv_rejects_nonfinite(self):
        with TemporaryDirectory() as temp:
            path = Path(temp)/"bad.csv"
            path.write_text("date,"+",".join(METRICS)+"\n2026-01-01,NaN,,,,,\n")
            with self.assertRaisesRegex(ValueError, "row 2"):
                read_days(path)

    def test_csv_rejects_duplicate_dates(self):
        with TemporaryDirectory() as temp:
            path = Path(temp)/"bad.csv"
            row = "2026-01-01,8,60,50,100,50,250\n"
            path.write_text("date,"+",".join(METRICS)+"\n"+row+row)
            with self.assertRaisesRegex(ValueError, "duplicate date"):
                read_days(path)


if __name__ == "__main__":
    unittest.main()
