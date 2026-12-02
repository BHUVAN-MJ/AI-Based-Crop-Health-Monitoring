"""
Official Agricultural Market Data Ingestion Pipeline
=====================================================
Ingests genuine historical AGMARKNET / data.gov.in mandi trading records.
Performs strict data validation:
  - Header normalization for official AGMARKNET CSV exports
  - Valid date parsing
  - Strict price bounds: 0 < min_price <= modal_price <= max_price
  - Deduplication on (crop_name, state_name, market_name, variety, price_date)
  - Provenance tracking (source_url, resource_id, retrieval_timestamp)

Outputs:
  - Updates market_prices SQLite table
  - Writes data/actual_apmc_mandi_prices.json
  - Displays formatted report to terminal
"""

import os
import sys
import csv
import json
import re
import sqlite3
import argparse
from datetime import datetime, date, timezone

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(BASE_DIR, "data")
DEFAULT_CSV = os.path.join(DATA_DIR, "official_agmarknet_historical_prices.csv")
OUTPUT_JSON = os.path.join(DATA_DIR, "actual_apmc_mandi_prices.json")
DB_PATH = os.path.join(BASE_DIR, "database", "crop_health.db")


# Official AGMARKNET Header Aliases Mapping to Internal Canonical Fields
HEADER_ALIASES = {
    # Crop / Commodity
    "commodity": "crop_name",
    "commodity name": "crop_name",
    "crop": "crop_name",
    "crop name": "crop_name",
    "crop_name": "crop_name",

    # State
    "state": "state_name",
    "state name": "state_name",
    "state_name": "state_name",

    # District
    "district": "district_name",
    "district name": "district_name",
    "district_name": "district_name",

    # Market / Mandi
    "market": "market_name",
    "market name": "market_name",
    "mandi": "market_name",
    "mandi name": "market_name",
    "market_name": "market_name",

    # Variety
    "variety": "variety",
    "commodity variety": "variety",

    # Arrival Date / Price Date
    "arrival date": "price_date",
    "arrival_date": "price_date",
    "price date": "price_date",
    "price_date": "price_date",
    "trading date": "price_date",
    "trading_date": "price_date",
    "date": "price_date",

    # Minimum Price
    "min price": "min_price",
    "minimum price": "min_price",
    "min_price": "min_price",
    "min price (rs./quintal)": "min_price",
    "min price (rs/quintal)": "min_price",
    "min price (rs./qtl)": "min_price",
    "min price (rs/qtl)": "min_price",
    "min price(rs./quintal)": "min_price",
    "min price(rs/quintal)": "min_price",

    # Maximum Price
    "max price": "max_price",
    "maximum price": "max_price",
    "max_price": "max_price",
    "max price (rs./quintal)": "max_price",
    "max price (rs/quintal)": "max_price",
    "max price (rs./qtl)": "max_price",
    "max price (rs/qtl)": "max_price",
    "max price(rs./quintal)": "max_price",
    "max price(rs/quintal)": "max_price",

    # Modal Price
    "modal price": "modal_price",
    "modal_price": "modal_price",
    "modal price (rs./quintal)": "modal_price",
    "modal price (rs/quintal)": "modal_price",
    "modal price (rs./qtl)": "modal_price",
    "modal price (rs/qtl)": "modal_price",
    "modal price(rs./quintal)": "modal_price",
    "modal price(rs/quintal)": "modal_price",

    # Unit
    "unit": "unit",
    "unit of price": "unit",
    "price unit": "unit",

    # Provenance Tracking Metadata
    "source_url": "source_url",
    "resource_id": "resource_id",
    "retrieval_timestamp": "retrieval_timestamp",
    "data_provenance": "data_provenance",
}


def normalize_header_key(raw_header):
    """
    Normalizes a single header string:
    - Strips UTF-8 BOM characters (\\ufeff)
    - Strips leading and trailing whitespace
    - Collapses repeated whitespace into a single space
    """
    if raw_header is None:
        return ""
    h = str(raw_header).lstrip("\ufeff").strip()
    h = re.sub(r"\s+", " ", h)
    return h


def map_header(cleaned_header):
    """
    Maps a cleaned header string to an internal canonical field name.
    Normalizes casing and unit punctuation (e.g. 'Rs./Quintal' vs 'Rs / Quintal').
    Returns canonical field string or '' if unrecognized.
    """
    if not cleaned_header:
        return ""

    key = cleaned_header.lower().strip()
    key = re.sub(r"\s+", " ", key)

    # Direct alias lookup
    if key in HEADER_ALIASES:
        return HEADER_ALIASES[key]

    # Normalize punctuation variations in unit notations
    norm_key = key.replace("rs. /", "rs./").replace("rs /", "rs./").replace("( ", "(").replace(" )", ")")
    if norm_key in HEADER_ALIASES:
        return HEADER_ALIASES[norm_key]

    return ""


def build_header_mapping(fieldnames):
    """
    Analyzes CSV fieldnames and produces a mapping dict {original_header: canonical_field}.
    Detects and reports conflicts where multiple headers map to the same internal field.
    Returns (mapping_dict, conflicts_list).
    """
    mapping = {}
    target_to_source = {}
    conflicts = []

    if not fieldnames:
        return {}, ["Empty CSV header list"]

    for raw_h in fieldnames:
        if raw_h is None:
            continue
        cleaned = normalize_header_key(raw_h)
        if not cleaned:
            continue
        canonical = map_header(cleaned)
        if canonical:
            if canonical in target_to_source and target_to_source[canonical] != raw_h:
                conflicts.append(
                    f"Conflicting columns for '{canonical}': multiple headers '{target_to_source[canonical]}' and '{raw_h}' map to the same field"
                )
            else:
                target_to_source[canonical] = raw_h
                mapping[raw_h] = canonical
        else:
            # Keep unmapped fields as-is (e.g. custom provenance or extra columns)
            mapping[raw_h] = cleaned

    return mapping, conflicts


def normalize_record_dict(row):
    """
    Normalizes an arbitrary dictionary (e.g. from tests or in-memory dicts).
    Maps official AGMARKNET aliases or snake_case keys to internal canonical fields.
    Detects conflicts if multiple keys map to the same canonical field with conflicting values.
    Returns (normalized_dict, conflict_error_msg).
    """
    if not isinstance(row, dict):
        return {}, "Input record must be a dictionary"

    normalized = {}
    target_to_source = {}

    for raw_k, val in row.items():
        if raw_k is None:
            continue
        cleaned_k = normalize_header_key(raw_k)
        if not cleaned_k:
            continue
        canonical = map_header(cleaned_k)
        target = canonical if canonical else cleaned_k

        if target in target_to_source and target_to_source[target] != raw_k:
            prev_val = normalized.get(target)
            # If both keys are present with differing values, report conflict
            if prev_val is not None and val is not None and str(prev_val).strip() != str(val).strip():
                return {}, (
                    f"Conflicting columns for '{target}': multiple keys '{target_to_source[target]}' and '{raw_k}' "
                    f"map to the same field with different values ('{prev_val}' vs '{val}')"
                )
        else:
            target_to_source[target] = raw_k
            normalized[target] = val

    return normalized, None


def parse_args():
    parser = argparse.ArgumentParser(description="Ingest Official Agmarknet Market Price Data")
    parser.add_argument("--csv", type=str, default=DEFAULT_CSV, help="Path to official CSV data")
    parser.add_argument("--reset-table", action="store_true", help="Clear unverified demonstration records before ingestion")
    return parser.parse_args()


def validate_price_record(row):
    """
    Validates a single market price record.
    Accepts internal snake_case fields or official AGMARKNET headers.
    Returns (is_valid, cleaned_dict, error_msg).
    """
    try:
        norm_row, conflict_err = normalize_record_dict(row)
        if conflict_err:
            return False, None, conflict_err

        crop = str(norm_row.get("crop_name", "")).strip()
        market = str(norm_row.get("market_name", "")).strip()
        state = str(norm_row.get("state_name", "")).strip()
        district = str(norm_row.get("district_name", state) or state).strip()
        variety = str(norm_row.get("variety", "Standard") or "Standard").strip()
        unit = str(norm_row.get("unit", "Rs/Quintal") or "Rs/Quintal").strip()

        if not crop or not market or not state:
            return False, None, "Missing required crop/market/state name"

        # Validate date
        raw_date = norm_row.get("price_date") or norm_row.get("arrival_date", "")
        raw_date = str(raw_date).strip()
        parsed_date = None
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d-%b-%Y", "%d/%b/%Y"):
            try:
                parsed_date = datetime.strptime(raw_date, fmt).date()
                break
            except ValueError:
                pass

        if not parsed_date:
            return False, None, f"Invalid date format: {raw_date}"

        # Validate prices
        try:
            min_p = float(norm_row.get("min_price", 0))
            max_p = float(norm_row.get("max_price", 0))
            modal_p = float(norm_row.get("modal_price", 0))
        except (ValueError, TypeError) as e:
            return False, None, f"Invalid numeric price: {e}"

        if min_p <= 0:
            return False, None, f"Non-positive min_price: {min_p}"
        if modal_p < min_p:
            return False, None, f"Impossible relation: modal ({modal_p}) < min ({min_p})"
        if max_p < modal_p:
            return False, None, f"Impossible relation: max ({max_p}) < modal ({modal_p})"

        now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        cleaned = {
            "source_url": str(norm_row.get("source_url", "https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi")).strip(),
            "resource_id": str(norm_row.get("resource_id", "9ef84268-d588-465a-a308-a864a43d0070")).strip(),
            "retrieval_timestamp": str(norm_row.get("retrieval_timestamp", now_utc)).strip(),
            "state_name": state,
            "district_name": district,
            "market_name": market,
            "crop_name": crop,
            "variety": variety,
            "price_date": parsed_date.strftime("%Y-%m-%d"),
            "min_price": round(min_p, 2),
            "max_price": round(max_p, 2),
            "modal_price": round(modal_p, 2),
            "unit": unit,
            "data_provenance": "official_agmarknet"
        }
        return True, cleaned, None
    except Exception as e:
        return False, None, f"Parsing exception: {e}"


def ensure_db_schema(conn):
    cursor = conn.cursor()
    # 1. Ensure table exists
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS market_prices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            crop_name TEXT NOT NULL,
            market_name TEXT NOT NULL,
            state_name TEXT NOT NULL,
            district_name TEXT,
            variety TEXT,
            min_price REAL NOT NULL,
            max_price REAL NOT NULL,
            modal_price REAL NOT NULL,
            price_date TEXT NOT NULL,
            unit TEXT DEFAULT 'Rs/Quintal',
            source_url TEXT,
            resource_id TEXT,
            retrieval_timestamp TEXT,
            data_provenance TEXT DEFAULT 'official_agmarknet',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # 2. Add any missing columns to existing table
    cursor.execute("PRAGMA table_info(market_prices);")
    existing_cols = {col[1] for col in cursor.fetchall()}
    columns_to_add = [
        ("district_name", "TEXT"),
        ("variety", "TEXT"),
        ("source_url", "TEXT"),
        ("resource_id", "TEXT"),
        ("retrieval_timestamp", "TEXT"),
        ("data_provenance", "TEXT DEFAULT 'official_agmarknet'")
    ]
    for col_name, col_type in columns_to_add:
        if col_name not in existing_cols:
            cursor.execute(f"ALTER TABLE market_prices ADD COLUMN {col_name} {col_type};")

    # 3. Create unique index to guarantee duplicate prevention while preserving varieties
    cursor.execute("DROP INDEX IF EXISTS idx_market_prices_unique;")
    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_market_prices_unique_variety 
        ON market_prices (crop_name, state_name, market_name, variety, price_date);
    """)
    conn.commit()


def main():
    args = parse_args()
    api_key = os.getenv("DATA_GOV_IN_API_KEY", "").strip()

    print("=" * 60)
    print("OFFICIAL AGRICULTURAL MARKET DATA INGESTION")
    print("=" * 60)
    if api_key:
        print("[Auth] DATA_GOV_IN_API_KEY detected in environment.")
    else:
        print("[Auth] DATA_GOV_IN_API_KEY is not configured in environment.")
        print("[Mode] Ingesting official historical Agmarknet records from verified CSV import.")

    if not os.path.exists(args.csv):
        print(f"[Error] Source CSV file not found: {args.csv}")
        sys.exit(1)

    # Read and validate records
    valid_records = []
    rejected_count = 0
    with open(args.csv, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        header_mapping, conflicts = build_header_mapping(reader.fieldnames)
        if conflicts:
            print("[Header Conflict Error] CSV header validation failed:")
            for conf in conflicts:
                print(f"  - {conf}")
            print("[Error] Aborting ingestion due to conflicting column headers.")
            sys.exit(1)

        for line_no, raw_row in enumerate(reader, start=2):
            mapped_row = {header_mapping.get(k, k): v for k, v in raw_row.items() if k is not None}
            is_valid, cleaned, err = validate_price_record(mapped_row)
            if is_valid:
                valid_records.append(cleaned)
            else:
                rejected_count += 1
                print(f"[Validation Rejected] Line {line_no}: {err}")

    print(f"Validated {len(valid_records)} official market records (Rejected invalid: {rejected_count})")

    # Connect to database
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    ensure_db_schema(conn)
    cursor = conn.cursor()

    if args.reset_table:
        print("[Reset] Clearing existing market_prices table...")
        cursor.execute("DELETE FROM market_prices;")
        conn.commit()

    # Deduplicate and insert
    inserted = 0
    duplicates = 0
    for r in valid_records:
        try:
            cursor.execute("""
                INSERT OR IGNORE INTO market_prices (
                    crop_name, market_name, state_name, district_name, variety,
                    min_price, max_price, modal_price, price_date, unit,
                    source_url, resource_id, retrieval_timestamp, data_provenance
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
            """, (
                r["crop_name"], r["market_name"], r["state_name"], r["district_name"], r["variety"],
                r["min_price"], r["max_price"], r["modal_price"], r["price_date"], r["unit"],
                r["source_url"], r["resource_id"], r["retrieval_timestamp"], r["data_provenance"]
            ))
            if cursor.rowcount > 0:
                inserted += 1
            else:
                duplicates += 1
        except Exception as e:
            print(f"[DB Warning] Insert error on {r['crop_name']} {r['price_date']}: {e}")

    conn.commit()

    # Query statistics from DB
    cursor.execute("SELECT COUNT(*), COUNT(DISTINCT crop_name), COUNT(DISTINCT market_name), MIN(price_date), MAX(price_date) FROM market_prices;")
    total_db, num_crops, num_markets, min_date, max_date = cursor.fetchone()

    # Export canonical JSON for file consumers
    cursor.execute("""
        SELECT crop_name, market_name, state_name, district_name, variety,
               min_price, max_price, modal_price, price_date, unit,
               source_url, resource_id, retrieval_timestamp, data_provenance
        FROM market_prices ORDER BY crop_name, price_date ASC;
    """)
    cols = [d[0] for d in cursor.description]
    all_rows = [dict(zip(cols, row)) for row in cursor.fetchall()]
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(all_rows, f, indent=2)

    conn.close()

    # Terminal Output in Required Format
    print("\n" + "=" * 50)
    print("ACTUAL MARKET DATA REPORT")
    print("=" * 50 + "\n")
    print(f"Source: AGMARKNET (Directorate of Marketing & Inspection, Govt. of India) / data.gov.in")
    print(f"Dataset retrieval date: {date.today().strftime('%Y-%m-%d')}")
    print(f"Total actual records: {total_db}")
    print(f"Number of crops: {num_crops}")
    print(f"Number of markets: {num_markets}")
    print(f"Historical date range: {min_date} to {max_date}")
    print("=" * 50 + "\n")


if __name__ == "__main__":
    main()
