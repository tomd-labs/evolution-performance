import unittest
from datetime import date

from performance_lab.analytics import Day, METRICS
from performance_lab.periods import calendar_views


def observation(stamp, load):
    metrics = dict.fromkeys(METRICS)
    metrics["training_load"] = load
    return Day(date.fromisoformat(stamp), metrics)


class CalendarBoundaryTests(unittest.TestCase):
    def test_january_starts_in_previous_iso_year(self):
        weeks = calendar_views([
            observation("2020-12-31", 80),
            observation("2021-01-01", 0),
            observation("2021-01-04", None),
        ])["week"]
        self.assertEqual([w["period"] for w in weeks], ["2020-W53", "2021-W01"])
        previous, current = weeks
        self.assertEqual(previous["calendar_end"], "2021-01-03")
        self.assertEqual(previous["expected_days"], 4)
        self.assertEqual(previous["record_coverage_pct"], 50)
        load = previous["metrics"]["training_load"]
        self.assertEqual(load["observations"], 2)
        self.assertEqual(load["mean_observed"], 40)
        self.assertEqual(current["calendar_start"], "2021-01-04")
        self.assertIsNone(current["metrics"]["training_load"]["sum_observed"])

    def test_missing_leap_day_counts_toward_coverage_only(self):
        views = calendar_views([
            observation("2024-02-28", 60),
            observation("2024-03-01", 90),
        ])
        february, march = views["month"]
        self.assertEqual(february["calendar_end"], "2024-02-29")
        self.assertEqual(february["expected_days"], 2)
        self.assertEqual(february["record_coverage_pct"], 50)
        self.assertEqual(february["metrics"]["training_load"]["mean_observed"], 60)
        self.assertEqual(march["record_coverage_pct"], 100)
        for frequency in ("week", "year"):
            with self.subTest(frequency=frequency):
                period, = views[frequency]
                self.assertEqual(period["expected_days"], 3)
                load = period["metrics"]["training_load"]
                self.assertEqual(load["coverage_pct"], 66.7)
                self.assertEqual(load["mean_observed"], 75)
