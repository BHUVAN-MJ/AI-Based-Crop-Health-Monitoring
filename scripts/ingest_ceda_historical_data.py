"""
Ingest Verified CEDA Historical AGMARKNET Price Records
======================================================
Imports genuine multi-date historical price observations into the production
market_prices table, enabling chronological machine learning time-series
forecasting (Ridge Regression) for multi-day horizons (3-day, 7-day, 10-day).
"""

import os
import sys
import csv
import sqlite3
from datetime import datetime

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB_PATH = os.path.join(BASE_DIR, "database", "crop_health.db")
CSV_PATH = os.path.join(BASE_DIR, "data", "ceda_karnataka_tomato_test.csv")

def ingest_ceda_csv():
    if not os.path.exists(CSV_PATH):
        print(f"[Error] Source CSV not found at {CSV_PATH}")
        sys.exit(1)

    print("=" * 60)
    print("INGESTING CEDA HISTORICAL AGMARKNET MARKET DATA")
    print("=" * 60)
    print(f"Source file: {CSV_PATH}")
    print(f"Target DB:   {DB_PATH}")

    with open(CSV_PATH, "r", encoding="utf-8") as f:
        reader = list(csv.DictReader(f))

    print(f"Total rows to process from CSV: {len(reader)}")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Verify table exists
    cursor.execute("SELECT COUNT(*) FROM market_prices;")
    before_count = cursor.fetchone()[0]
    print(f"Pre-ingestion market_prices count: {before_count}")

    inserted = 0
    duplicates = 0

    for r in reader:
        crop_name = r.get("commodity_name", "Tomato").strip()
        state_name = r.get("state_name", "Karnataka").strip()
        market_name = f"{state_name} (State Benchmark)"
        district_name = state_name
        variety = "Standard"
        price_date = r.get("date", "").strip()
        min_p = round(float(r.get("min_price", 0)), 2)
        modal_p = round(float(r.get("modal_price", 0)), 2)
        max_p = round(float(r.get("max_price", 0)), 2)
        unit = "Rs/Quintal"
        source_url = "https://api.ceda.ashoka.edu.in/v1/agmarknet/prices"
        resource_id = "ceda_agmarknet_v1"
        data_provenance = "official_ceda_agmarknet"

        # Sanity check
        if min_p <= 0 or modal_p < min_p or max_p < modal_p:
            print(f"[Warning] Invalid price bounds on {price_date}: min={min_p}, modal={modal_p}, max={max_p}")
            continue

        try:
            cursor.execute("""
                INSERT OR IGNORE INTO market_prices (
                    crop_name, market_name, state_name, district_name, variety,
                    min_price, max_price, modal_price, price_date, unit,
                    source_url, resource_id, data_provenance
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
            """, (
                crop_name, market_name, state_name, district_name, variety,
                min_p, max_p, modal_p, price_date, unit,
                source_url, resource_id, data_provenance
            ))
            if cursor.rowcount > 0:
                inserted += 1
            else:
                duplicates += 1
        except Exception as e:
            print(f"[Error] Failed to insert record for {price_date}: {e}")

    conn.commit()

    cursor.execute("SELECT COUNT(*), COUNT(DISTINCT price_date), MIN(price_date), MAX(price_date) FROM market_prices WHERE crop_name = 'Tomato';")
    total_tomato, tomato_dates, min_d, max_d = cursor.fetchone()

    cursor.execute("SELECT COUNT(*), COUNT(DISTINCT price_date) FROM market_prices;")
    total_db, total_dates = cursor.fetchone()

    conn.close()

    print("\n" + "=" * 60)
    print("INGESTION COMPLETE")
    print("=" * 60)
    print(f"Records inserted:     {inserted}")
    print(f"Duplicates skipped:   {duplicates}")
    print(f"Total Tomato records: {total_tomato}")
    print(f"Distinct Tomato dates:{tomato_dates} (Range: {min_d} to {max_d})")
    print(f"Total database count: {total_db} across {total_dates} distinct trading dates")
    print("=" * 60)

if __name__ == "__main__":
    ingest_ceda_csv()

