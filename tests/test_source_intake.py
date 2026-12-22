"""Synthetic header-only fixtures; no claim of real dataset validation."""
import csv
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_sources import inspect_sources, SOURCE_FILES


class SourceIntakeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.directory = Path(self.tmp.name)

    def fixture(self):
        for name, columns in SOURCE_FILES.items():
            with (self.directory / name).open("w", encoding="utf-8", newline="") as f:
                csv.writer(f).writerow(columns)

    def test_missing_sources(self):
        report = inspect_sources(self.directory)
        self.assertFalse(report["ready"])
        self.assertEqual(len(report["files"]), 9)
        self.assertTrue(all(f["status"] == "missing" for f in report["files"]))

    def test_contract_and_hash(self):
        self.fixture()
        report = inspect_sources(self.directory)
        self.assertTrue(report["ready"])
        self.assertTrue(all(len(f["sha256"]) == 64 for f in report["files"]))

    def test_missing_required_column(self):
        self.fixture()
        (self.directory / "olist_orders_dataset.csv").write_text("order_id\n")
        report = inspect_sources(self.directory)
        self.assertFalse(report["ready"])
        self.assertIn("order_status", report["files"][0]["missing_columns"])

    def test_duplicate_header(self):
        self.fixture()
        name = "olist_orders_dataset.csv"
        (self.directory / name).write_text(",".join((*SOURCE_FILES[name], "order_id")) + "\n")
        self.assertEqual(inspect_sources(self.directory)["files"][0]["duplicate_headers"], ["order_id"])


if __name__ == "__main__":
    unittest.main()
