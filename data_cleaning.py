from pathlib import Path
import os
import pandas as pd
import sqlite3

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "electricity-bills.csv"
OUTPUT_CSV = BASE_DIR / "cleaned_electricity_bills.csv"
DB_FILE = BASE_DIR / "electricity_bills.db"


def parse_mixed_dates(series: pd.Series) -> pd.Series:
    """Parse ISO YYYY-MM-DD dates first, falling back to day-first formats."""
    cleaned = series.astype("string").str.strip()
    parsed = pd.to_datetime(cleaned, format="%Y-%m-%d", errors="coerce")
    needs_fallback = parsed.isna() & cleaned.notna()
    if needs_fallback.any():
        parsed.loc[needs_fallback] = pd.to_datetime(
            cleaned.loc[needs_fallback], format="mixed", dayfirst=True, errors="coerce"
        )
    return parsed


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # PROBLEM 1: The file contains 6 fully repeated rows. Keeping them would
    # count the same consumer bill more than once in totals and averages.
    # FIX: drop_duplicates() removes only rows that are identical in every column.
    df = df.drop_duplicates()

    # PROBLEM 2: Some area names have inconsistent capitalization and trailing
    # spaces (for example, "kalyan west " and "Kalyan West"). This can split one
    # area into multiple groups in SQL and charts.
    # FIX: trim spaces and use title case so the same area has one standard name.
    for col in ["consumer_no", "consumer_type", "area"]:
        df[col] = df[col].astype("string").str.strip()
    df["consumer_type"] = df["consumer_type"].str.title()
    df["area"] = df["area"].str.title()

    # PROBLEM 3: Four bill amounts contain an "Rs." text prefix, so the amount
    # column is not consistently numeric and cannot be reliably summed.
    # FIX: remove the optional Rs. prefix and commas, then convert the column
    # to numeric. Unparseable values become missing instead of causing an error.
    df["amount_inr"] = (
        df["amount_inr"].astype("string")
        .str.replace(r"(?i)rs\.?\s*", "", regex=True)
        .str.replace(",", "", regex=False)
        .str.strip()
    )
    df["amount_inr"] = pd.to_numeric(df["amount_inr"], errors="coerce")

    # PROBLEM 4: Nine unit readings are blank (eight after deduplication) and
    # three readings are negative. Blank readings cannot be used in consumption
    # totals, and negative kWh values are invalid for this dataset.
    # FIX: convert units to numeric and mark negative readings as missing (NULL).
    # We do not invent or estimate missing consumption values. SQL SUM ignores NULL.
    df["units_kwh"] = pd.to_numeric(df["units_kwh"], errors="coerce")
    df.loc[df["units_kwh"] < 0, "units_kwh"] = pd.NA

    # PROBLEM 5: Dates use mixed formats (YYYY-MM-DD and DD/MM/YYYY), and
    # paid_date is blank for some bills. Parsing YYYY-MM-DD with dayfirst=True
    # directly would swap month/day on ISO dates, so parse ISO dates first and
    # use day-first parsing only for the remaining non-ISO strings. Blank dates
    # become NaT and are later labelled "Unpaid".
    for col in ["bill_date", "due_date", "paid_date"]:
        df[col] = parse_mixed_dates(df[col])

    # PROBLEM 6: Billing month is stored as text (YYYY-MM), not a date value.
    # FIX: append the first day of the month, parse it as a date, and save it
    # back in a consistent YYYY-MM format for sorting and monthly analysis.
    df["bill_month"] = pd.to_datetime(
        df["bill_month"].astype("string").str.strip() + "-01",
        errors="coerce"
    ).dt.strftime("%Y-%m")

    # PROBLEM 7: The source data does not provide a separate payment-status
    # field, so late and unpaid bills cannot be grouped directly.
    # FIX: derive payment_status from paid_date and due_date. A missing paid_date
    # is treated as Unpaid (assignment assumption); a later date is Paid Late.
    df["payment_status"] = "Unpaid"
    paid = df["paid_date"].notna()
    df.loc[paid, "payment_status"] = "Paid On Time"
    df.loc[paid & (df["paid_date"] > df["due_date"]), "payment_status"] = "Paid Late"

    # FIX: calculate days_late for late-payment analysis. Early/on-time payments
    # are set to zero days late; missing dates remain missing (nullable Int64).
    df["days_late"] = (df["paid_date"] - df["due_date"]).dt.days
    df.loc[df["days_late"] < 0, "days_late"] = 0
    df["days_late"] = df["days_late"].astype("Int64")

    # FIX: save all parsed dates in YYYY-MM-DD format so SQLite stores a
    # consistent, easy-to-query date representation.
    for col in ["bill_date", "due_date", "paid_date"]:
        df[col] = df[col].dt.strftime("%Y-%m-%d")

    return df.sort_values(["bill_month", "consumer_no"]).reset_index(drop=True)


def to_supabase_records(clean: pd.DataFrame) -> list[dict]:
    """Convert cleaned DataFrame rows to JSON-serializable dicts for Supabase."""
    records = []
    for row in clean.to_dict(orient="records"):
        records.append({
            "consumer_no": str(row["consumer_no"]),
            "consumer_type": str(row["consumer_type"]),
            "area": str(row["area"]),
            "bill_month": str(row["bill_month"]),
            "units_kwh": None if pd.isna(row["units_kwh"]) else float(row["units_kwh"]),
            "amount_inr": float(row["amount_inr"]),
            "bill_date": None if pd.isna(row["bill_date"]) else str(row["bill_date"]),
            "due_date": None if pd.isna(row["due_date"]) else str(row["due_date"]),
            "paid_date": None if pd.isna(row["paid_date"]) else str(row["paid_date"]),
            "payment_status": str(row["payment_status"]),
            "days_late": None if pd.isna(row["days_late"]) else int(row["days_late"]),
        })
    return records


def sync_to_supabase(clean: pd.DataFrame) -> None:
    """Upsert cleaned bills into Supabase when credentials are configured."""
    try:
        from dotenv import load_dotenv
        load_dotenv(BASE_DIR / ".env")
    except ImportError:
        pass

    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_SERVICE_ROLE_KEY") or os.getenv("SUPABASE_KEY")
    if not url or not key:
        print("Supabase sync skipped (SUPABASE_URL / key not configured).")
        return

    try:
        from supabase import create_client
        client = create_client(url, key)
        records = to_supabase_records(clean)
        client.table("electricity_bills").upsert(
            records, on_conflict="consumer_no,bill_month"
        ).execute()
        print(f"Supabase table synced: {len(records)} rows upserted to electricity_bills")
    except Exception as exc:
        print(f"Supabase sync skipped/failed: {exc}")
        print("Hint: Run supabase_setup.sql in Supabase SQL Editor and check write permissions.")


def main():
    raw = pd.read_csv(INPUT_FILE)
    clean = clean_data(raw)

    # Save the cleaned file for review and future use.
    clean.to_csv(OUTPUT_CSV, index=False)

    # Load the cleaned data into SQLite for the required SQL analysis.
    with sqlite3.connect(DB_FILE) as conn:
        clean.to_sql("electricity_bills", conn, if_exists="replace", index=False)

    print(f"Original rows: {len(raw)}")
    print(f"Rows after removing exact duplicates: {len(clean)}")
    print(f"Missing/invalid unit values after cleaning: {clean['units_kwh'].isna().sum()}")
    print(f"Unpaid bills (missing paid_date): {clean['payment_status'].eq('Unpaid').sum()}")
    print(f"Late-paid bills: {clean['payment_status'].eq('Paid Late').sum()}")
    print(f"Cleaned CSV: {OUTPUT_CSV.name}")
    print(f"SQLite database: {DB_FILE.name}")
    sync_to_supabase(clean)


if __name__ == "__main__":
    main()
