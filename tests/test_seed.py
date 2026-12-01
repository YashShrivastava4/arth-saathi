"""Optional import safety and SQLite reference-schema regression checks."""
import atexit
from contextlib import redirect_stdout
import csv
import io
import json
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "backend"))
_bootstrap = tempfile.TemporaryDirectory()
atexit.register(_bootstrap.cleanup)
with patch.dict(os.environ, {"DATABASE_PATH": str(Path(_bootstrap.name) / "bootstrap.db")}):
    import db
    import seed_from_csv
    import seed_synthetic


class SeedTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.start_patch(patch.object(db, "DB_PATH", str(self.root / "test.db")))
        self.start_patch(patch.object(seed_synthetic, "DATA", str(self.root / "synthetic_personas.json")))
        self.start_patch(patch.object(seed_from_csv, "DATA", str(self.root)))
        db.init_db()

    def start_patch(self, item):
        self.addCleanup(item.stop)
        return item.start()

    def person(self, uid=10):
        return {
            "user_id": uid, "name": "Sample Person", "persona": "sample worker",
            "income_pattern": "stable", "monthly_income": "1000.005",
            "monthly_expense": "700.25", "buffer": "2000", "dependents": 0,
            "land_acres": 0, "category": "self-employed", "is_taxpayer": 0,
            "is_disabled": 0, "language": "en", "assets": [["Sample asset", "equipment", "100.005", 100]],
            "transactions": [["food", "100.005"]], "gullak": [["25.005", "sample"]],
        }

    def write_json(self, people):
        Path(seed_synthetic.DATA).write_text(json.dumps({"personas": people}))

    def csv_person(self, uid=10):
        person = self.person(uid)
        result = {key: value for key, value in person.items() if key not in {"assets", "transactions", "gullak", "monthly_income", "monthly_expense", "buffer"}}
        result.update({"monthly_income_rupees": person["monthly_income"], "monthly_expense_rupees": person["monthly_expense"], "buffer_rupees": person["buffer"]})
        return result

    def write_csv(self, name, rows):
        with (self.root / f"{name}.csv").open("w", newline="") as target:
            writer = csv.DictWriter(target, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

    def run_quietly(self, loader):
        with redirect_stdout(io.StringIO()):
            loader()

    def test_rupee_conversion_is_decimal_and_rejects_invalid_money(self):
        for module in (seed_from_csv, seed_synthetic):
            self.assertEqual(module.rupees("1.005"), 101)
            self.assertEqual(module.rupees("2.675"), 268)
            self.assertEqual(module.rupees("123456.78"), 12345678)
            for value in ("NaN", "Infinity", "-1", "junk", "99999999999999999"):
                with self.subTest(module=module.__name__, value=value):
                    with self.assertRaises(ValueError):
                        module.rupees(value)

    def test_missing_optional_json_has_helpful_error(self):
        with self.assertRaisesRegex(SystemExit, "Optional dataset not found"):
            seed_synthetic.load()
        self.assertEqual(len(db.get_personas()), 4)

    def test_synthetic_invalid_or_protected_ids_fail_before_any_writes(self):
        for people, expected in (([self.person(), self.person(1)], "demo user 1"), ([self.person(), self.person()], "duplicate user_id"), ([self.person(0)], "positive whole number"), ([self.person(10.5)], "positive whole number")):
            self.write_json(people)
            with self.subTest(expected=expected):
                with self.assertRaisesRegex(SystemExit, expected):
                    seed_synthetic.load()
                self.assertEqual(len(db.get_personas()), 4)
                self.assertEqual(db.get_profile(1)["name"], "Priya")

    def test_synthetic_import_is_idempotent_and_preserves_sample_profiles(self):
        self.write_json([self.person()])
        self.run_quietly(seed_synthetic.load)
        self.run_quietly(seed_synthetic.load)
        self.assertEqual(len(db.get_personas()), 5)
        self.assertEqual(db.get_profile(10)["monthly_income_paise"], 100001)
        self.assertEqual(db.get_assets(10)[0]["value_paise"], 10001)
        self.assertEqual(db.get_gullak(10)["balance_paise"], 2501)
        self.assertEqual(db.get_gullak(1)["balance_paise"], 500000)

    def test_csv_validates_ids_and_child_rows_before_writes(self):
        for rows, expected in (([self.csv_person(1)], "demo user 1"), ([self.csv_person(), self.csv_person()], "duplicate user_id"), ([self.csv_person(-1)], "positive whole number")):
            self.write_csv("personas", rows)
            with self.subTest(expected=expected):
                with self.assertRaisesRegex(SystemExit, expected), redirect_stdout(io.StringIO()):
                    seed_from_csv.load()
                self.assertEqual(len(db.get_personas()), 4)
        self.write_csv("personas", [self.csv_person()])
        self.write_csv("assets", [{"user_id": 11, "name": "Other", "category": "equipment", "value_rupees": 10, "trend_bps": 0}])
        with self.assertRaisesRegex(SystemExit, "not listed in personas.csv"), redirect_stdout(io.StringIO()):
            seed_from_csv.load()
        self.assertEqual(len(db.get_personas()), 4)

    def test_csv_import_is_idempotent_and_scores_scam_rows(self):
        self.write_csv("personas", [self.csv_person()])
        self.write_csv("gullak", [{"user_id": 10, "amount_rupees": "25.005", "note": "sample"}])
        self.write_csv("scam_messages", [{"user_id": 10, "sms_text": "Share your OTP at http://example.invalid to claim a prize", "language": "en", "expected_verdict": "scam"}])
        self.run_quietly(seed_from_csv.load)
        self.run_quietly(seed_from_csv.load)
        self.assertEqual(len(db.get_personas()), 5)
        self.assertEqual(db.get_gullak(10)["balance_paise"], 2501)
        self.assertEqual(len(db.get_scam_checks(10)), 1)
        self.assertEqual(db.get_scam_checks(10)[0]["verdict"], "scam")
        self.assertEqual(db.get_profile(1)["name"], "Priya")

    def test_reference_schema_matches_runtime_tables_without_copying_data(self):
        source = sqlite3.connect(db.DB_PATH)
        reference = sqlite3.connect(":memory:")
        self.addCleanup(source.close)
        self.addCleanup(reference.close)
        reference.executescript((PROJECT / "backend/sql/schema.sql").read_text())
        tables = source.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name").fetchall()
        self.assertEqual(len(tables), 10)
        self.assertEqual(tables, reference.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name").fetchall())
        for (name,) in tables:
            with self.subTest(table=name):
                for pragma in ("table_info", "foreign_key_list", "index_list"):
                    self.assertEqual(source.execute(f"PRAGMA {pragma}({name})").fetchall(), reference.execute(f"PRAGMA {pragma}({name})").fetchall())
                self.assertEqual(reference.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0], 0)
        reference.executescript((PROJECT / "backend/sql/views.sql").read_text())
        self.assertEqual(reference.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='view'").fetchone()[0], 7)


if __name__ == "__main__":
    unittest.main()
