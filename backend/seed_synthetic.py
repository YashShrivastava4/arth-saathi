"""Import an optional synthetic_personas.json dataset (amounts are in rupees).

Existing rows for imported IDs are replaced atomically. Demo profiles 1–4 are
protected. The normal application startup does not need this optional dataset.
"""
import os
import json
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import db

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "synthetic_personas.json")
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


def load():
    try:
        with open(DATA, encoding="utf-8") as source:
            document = json.load(source, parse_float=Decimal)
    except FileNotFoundError:
        raise SystemExit(f"Optional dataset not found: {DATA}. Supply synthetic_personas.json before running this importer; normal app startup does not need it.") from None
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"Cannot read synthetic dataset: {exc}") from None

    people = document.get("personas") if isinstance(document, dict) else None
    if not isinstance(people, list) or not people:
        raise SystemExit("Invalid synthetic dataset: 'personas' must be a non-empty list.")

    ids = set()
    prepared = []
    for index, person in enumerate(people, start=1):
        try:
            uid = _user_id(person["user_id"])
            if uid in PROTECTED:
                raise ValueError(f"Refusing to overwrite demo user {uid}; use user_id >= 10")
            if uid in ids:
                raise ValueError(f"duplicate user_id {uid}")
            ids.add(uid)
            profile = (
                uid, person["name"], person["persona"], person["income_pattern"],
                rupees(person["monthly_income"]), rupees(person["monthly_expense"]), rupees(person["buffer"]),
                person["dependents"], person["land_acres"], person["category"],
                person["is_taxpayer"], person["is_disabled"], person["language"],
            )
            assets = [(uid, name, category, rupees(value), int(bps)) for name, category, value, bps in person["assets"]]
            transactions = [(uid, category, rupees(amount)) for category, amount in person["transactions"]]
            savings = [(uid, rupees(amount), note) for amount, note in person["gullak"]]
            prepared.append((uid, profile, assets, transactions, savings))
        except (KeyError, TypeError, ValueError) as exc:
            raise SystemExit(f"Invalid synthetic persona {index}: {exc}") from None

    # Validate the complete dataset before creating or changing database rows.
    db.init_db()
    connection = db._conn()
    try:
        with connection:
            for uid, profile, assets, transactions, savings in prepared:
                for table in ("personas", "assets", "transactions", "gullak"):
                    connection.execute(f"DELETE FROM {table} WHERE user_id=?", (uid,))
                connection.execute("INSERT INTO personas VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", profile)
                connection.executemany("INSERT INTO assets VALUES (?,?,?,?,?)", assets)
                connection.executemany("INSERT INTO transactions(user_id,category,amount_paise) VALUES (?,?,?)", transactions)
                connection.executemany("INSERT INTO gullak(user_id,amount_paise,note) VALUES (?,?,?)", savings)
    finally:
        connection.close()
    print(f"Loaded {len(people)} synthetic personas (user_ids {', '.join(map(str, sorted(ids)))}) into {db.DB_PATH}")
    print("Select an imported persona using the dashboard's profile dropdown.")


if __name__ == "__main__":
    load()
