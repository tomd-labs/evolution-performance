import io
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from tempfile import TemporaryDirectory

from performance_lab.analytics import read_days
from performance_lab.cli import main


class CsvHeaderTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "daily.csv"

    def test_cli_separates_missing_and_unknown_names(self):
        self.path.write_text(
            "date,sleep_hours,hrv_ms,resting_hr_bpm,training_load,vo2_max,ftp\n",
            encoding="utf-8",
        )
        errors = io.StringIO()
        with redirect_stderr(errors), self.assertRaises(SystemExit) as caught:
            main([str(self.path)])
        self.assertEqual(caught.exception.code, 2)
        self.assertIn("Missing required CSV columns: ftp_w, vo2max", errors.getvalue())
        self.assertIn("unknown extra columns: ftp, vo2_max", errors.getvalue())

    def test_missing_date_only(self):
        self.path.write_text(
            "sleep_hours,hrv_ms,resting_hr_bpm,training_load,vo2max,ftp_w\n",
            encoding="utf-8",
        )
        with self.assertRaisesRegex(ValueError, "^Missing required CSV columns: date$"):
            read_days(self.path)

    def test_extra_column_alone_remains_compatible(self):
        self.path.write_text(
            "date,sleep_hours,hrv_ms,resting_hr_bpm,training_load,vo2max,ftp_w,note\n"
            "2024-01-01,8,50,60,0,45,200,rest\n",
            encoding="utf-8",
        )
        record, = read_days(self.path)
        self.assertEqual(record.metrics["training_load"], 0)
        self.assertNotIn("note", record.metrics)
