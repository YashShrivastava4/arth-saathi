"""Import optional backend/data CSV files; all money columns are in rupees.

Existing rows for imported IDs are replaced atomically. Demo users 1–4 are
protected. See docs/KNOWLEDGE_BASE.md for the expected columns.
"""
import os
import csv
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import db
from tools import scam_check

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
PROTECTED = {1, 2, 3, 4}


def rupees(value):
    """Convert a non-negative rupee amount to paise using decimal rounding."""
    try:
        amount = Decimal(str(value))
        if not amount.is_finite() or amount < 0:
            raise ValueError("amount must be finite and non-negative")
        paise = int((amount * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
        if paise > 900_000_000_000_000:
            raise ValueError("amount exceeds the supported range")
        return paise
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"Invalid rupee amount: {value!r}") from exc


def _user_id(value):
    if isinstance(value, bool) or not str(value).isascii() or not str(value).isdigit() or int(value) <= 0:
        raise ValueError("user_id must be a positive whole number")
    return int(value)


def read(name):
    """Read backend/data/<name>.csv; optional absent files return an empty list."""
    path = os.path.join(DATA, f"{name}.csv")
    if not os.path.exists(path):
        print(f"  (skip) {name}.csv not found")
        return []
    try:
        with open(path, newline="", encoding="utf-8-sig") as source:
            return list(csv.DictReader(source))
    except (OSError, csv.Error) as exc:
        raise SystemExit(f"Cannot read {name}.csv: {exc}") from None


def load():
    sources = {name: read(name) for name in ("personas", "assets", "transactions", "gullak", "scam_messages")}
    if not sources["personas"]:
        print("No personas to import. Supply backend/data/personas.csv; normal app startup does not need these CSV files.")
        return

    ids = set()
    prepared = {name: [] for name in sources}
    mismatches = []
    for name, rows in sources.items():
        for number, row in enumerate(rows, start=2):
            try:
                uid = _user_id(row["user_id"])
                if uid in PROTECTED:
                    raise ValueError(f"Refusing to overwrite demo user {uid}; use user_id >= 10")
                if name == "personas":
                    if uid in ids:
                        raise ValueError(f"duplicate user_id {uid}")
                    ids.add(uid)
                    values = (
                        uid, row["name"], row["persona"], row["income_pattern"],
                        rupees(row["monthly_income_rupees"]), rupees(row["monthly_expense_rupees"]),
                        rupees(row["buffer_rupees"]), int(row["dependents"]), int(row["land_acres"]),
                        row["category"], int(row["is_taxpayer"]), int(row["is_disabled"]), row["language"],
                    )
                elif uid not in ids:
                    raise ValueError(f"user_id {uid} is not listed in personas.csv")
                elif name == "assets":
                    values = (uid, row["name"], row["category"], rupees(row["value_rupees"]), int(row["trend_bps"]))
                elif name == "transactions":
                    values = (uid, row["category"], rupees(row["amount_rupees"]))
                elif name == "gullak":
                    values = (uid, rupees(row["amount_rupees"]), row.get("note", ""))
                else:
                    language = row.get("language", "en") or "en"
                    result = scam_check(row["sms_text"], language)
                    values = (uid, row["sms_text"], result["risk_score"], result["verdict"], language, result["status"])
                    expected = row.get("expected_verdict", "").strip()
                    if expected and result["verdict"] != expected:
                        mismatches.append(f"scam_messages.csv row {number}: tool said '{result['verdict']}', expected '{expected}'")
                prepared[name].append(values)
            except (KeyError, TypeError, ValueError) as exc:
                raise SystemExit(f"Invalid {name}.csv row {number}: {exc}") from None

    db.init_db()
    connection = db._conn()
    try:
        with connection:
            for uid in sorted(ids):
                for table in ("personas", "assets", "transactions", "gullak", "scam_checks"):
                    connection.execute(f"DELETE FROM {table} WHERE user_id=?", (uid,))
            connection.executemany("INSERT INTO personas VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", prepared["personas"])
            connection.executemany("INSERT INTO assets VALUES (?,?,?,?,?)", prepared["assets"])
            connection.executemany("INSERT INTO transactions(user_id,category,amount_paise) VALUES (?,?,?)", prepared["transactions"])
            connection.executemany("INSERT INTO gullak(user_id,amount_paise,note) VALUES (?,?,?)", prepared["gullak"])
            connection.executemany("INSERT INTO scam_checks(user_id,sms_text,risk_score,verdict,language,status) VALUES (?,?,?,?,?,?)", prepared["scam_messages"])
    finally:
        connection.close()
    for message in mismatches:
        print(f"  NOTE: {message}")
    print(f"Loaded {len(ids)} personas, {len(prepared['assets'])} assets, {len(prepared['transactions'])} transactions, {len(prepared['gullak'])} gullak rows, {len(prepared['scam_messages'])} scam checks ({len(mismatches)} verdict mismatches).")
    print("Select an imported persona using the dashboard's profile dropdown.")


if __name__ == "__main__":
    load()
