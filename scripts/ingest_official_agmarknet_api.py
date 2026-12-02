"""
Official AGMARKNET / data.gov.in Direct API Ingestion Engine
============================================================
Fetches genuine agricultural market records from the official data.gov.in API:
  Resource ID: 9ef84268-d588-465a-a308-a864a43d0070
  Resource: Current Daily Price of Various Commodities from Various Markets (Mandi)
  Publisher: Directorate of Marketing & Inspection (DMI), Ministry of Agriculture

Key Integrity Rules:
  - Preserves legitimate variety distinctions (e.g., Hybrid vs Local, Basmati vs Common)
  - Enforces unique key: (crop_name, state_name, market_name, variety, price_date)
  - Strict price bounds validation: 0 < min_price <= modal_price <= max_price
  - Strict date parsing (DD/MM/YYYY -> YYYY-MM-DD)
  - Accumulates daily historical records without overwriting past observations
  - Separates official arrival date (price_date) from retrieval time (retrieval_timestamp)
  - Protects credentials: API keys are masked in all logs and reports
  - Zero synthetic data generation / zero interpolation

Outputs:
  - Updates SQLite market_prices table
  - Saves data/official_agmarknet_historical_prices.csv
  - Saves data/actual_apmc_mandi_prices.json
  - Caches raw government response in data/raw_agmarknet_api_response_2026-11-02.json
"""

import os
import sys
import re
import csv
import json
import sqlite3
import argparse
import time
import urllib.request
import urllib.parse
from datetime import datetime, date, timezone, timedelta
from collections import defaultdict

try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")), ".env"))
except ImportError:
    pass

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(BASE_DIR, "data")
LOGS_DIR = os.path.join(BASE_DIR, "logs")
LOG_FILE = os.path.join(LOGS_DIR, "market_ingestion.log")
OUTPUT_CSV = os.path.join(DATA_DIR, "official_agmarknet_historical_prices.csv")
OUTPUT_JSON = os.path.join(DATA_DIR, "actual_apmc_mandi_prices.json")
RAW_CACHE_FILE = os.path.join(DATA_DIR, "raw_agmarknet_api_response_2026-11-02.json")
DB_PATH = os.path.join(BASE_DIR, "database", "crop_health.db")

RESOURCE_ID = "9ef84268-d588-465a-a308-a864a43d0070"
SOURCE_URL = "https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi"
API_BASE_URL = f"https://api.data.gov.in/resource/{RESOURCE_ID}"

COMMODITY_MAPPING = {
    "Tomato": ["Tomato"],
    "Potato": ["Potato"],
    "Corn (Maize)": ["Maize"],
    "Wheat": ["Wheat"],
    "Rice (Paddy)": ["Paddy(Common)", "Paddy(Fine/Superfine/Grade A)", "Paddy(Basmati)", "Rice"],
    "Bell Pepper": ["Capsicum", "Chilly Capsicum"],
    "Cotton": ["Cotton"],
    "Apple": ["Apple"],
    "Grape": ["Grapes"]
}


def parse_args():
    parser = argparse.ArgumentParser(description="Fetch and Ingest Official Agmarknet Data from data.gov.in")
    parser.add_argument("--api-key", type=str, default=None, help="data.gov.in API key")
    parser.add_argument("--reset-table", action="store_true", help="Clear table before inserting")
    parser.add_argument("--use-cached-raw", action="store_true", help="Use locally cached raw government response if available")
    return parser.parse_args()


def mask_key(key):
    """Completely redacts an API key for output logging without revealing any partial characters."""
    if not key or not str(key).strip():
        return "[Not Configured]"
    return "[REDACTED]"


def log_ingestion_attempt(status, message, details=None):
    """Appends structured audit log of ingestion attempt to logs/market_ingestion.log."""
    try:
        os.makedirs(LOGS_DIR, exist_ok=True)
        utc_dt = datetime.now(timezone.utc)
        utc_str = utc_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
        ist_dt = utc_dt + timedelta(hours=5, minutes=30)
        ist_str = ist_dt.strftime("%Y-%m-%d %H:%M:%S IST")

        entry = f"[{utc_str} / {ist_str}] [STATUS: {status.upper()}] {message}"
        if details:
            entry += f" | Details: {json.dumps(details)}"
        entry += "\n"

        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(entry)
    except Exception as e:
        print(f"[Logging Warning] Failed to write to {LOG_FILE}: {e}")


def validate_api_record(crop_name, raw_record, retrieval_time):
    """
    Validates a raw dictionary record from the official government API.
    Returns (is_valid, cleaned_dict, error_msg).
    """
    try:
        market = raw_record.get("market", "").strip()
        state = raw_record.get("state", "").strip()
        district = raw_record.get("district", state).strip()
        variety = raw_record.get("variety", "Standard").strip()
        grade = raw_record.get("grade", "FAQ").strip()
        raw_date = raw_record.get("arrival_date", "").strip()

        if not market or not state or not raw_date:
            return False, None, "Missing market, state, or arrival date"

        # Parse arrival date (typically DD/MM/YYYY in data.gov.in)
        parsed_date = None
        for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
            try:
                parsed_date = datetime.strptime(raw_date, fmt).date()
                break
            except ValueError:
                pass

        if not parsed_date:
            return False, None, f"Invalid arrival date format: '{raw_date}'"

        # Validate numeric prices
        min_p = float(raw_record.get("min_price", 0))
        max_p = float(raw_record.get("max_price", 0))
        modal_p = float(raw_record.get("modal_price", 0))

        if min_p <= 0:
            return False, None, f"Non-positive min_price: {min_p}"
        if modal_p < min_p:
            return False, None, f"Impossible relation: modal ({modal_p}) < min ({min_p})"
        if max_p < modal_p:
            return False, None, f"Impossible relation: max ({max_p}) < modal ({modal_p})"

        cleaned = {
            "source_url": SOURCE_URL,
            "resource_id": RESOURCE_ID,
            "retrieval_timestamp": retrieval_time,
            "state_name": state,
            "district_name": district,
            "market_name": market,
            "crop_name": crop_name,
            "variety": variety,
            "grade": grade,
            "arrival_date": parsed_date.strftime("%Y-%m-%d"),
            "price_date": parsed_date.strftime("%Y-%m-%d"),
            "min_price": round(min_p, 2),
            "max_price": round(max_p, 2),
            "modal_price": round(modal_p, 2),
            "unit": "Rs/Quintal",
            "data_provenance": "official_agmarknet"
        }
        return True, cleaned, None
    except Exception as e:
        return False, None, f"Exception during validation: {e}"


class NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Strictly disallows following HTTP redirects to prevent SSRF or location redirection."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(req.full_url, code, f"Redirect denied for SSRF security: {code}", headers, fp)


def fetch_commodity_records(api_key, commodity_name, retries=4, delay=2):
    """
    Fetches all records for a given commodity from data.gov.in using pagination and exponential backoff.
    Enforces SSRF defense (HTTPS only, api.data.gov.in domain check, redirect blocking).
    """
    records = []
    offset = 0
    batch_size = 500
    opener = urllib.request.build_opener(NoRedirectHandler())

    while True:
        encoded_comm = urllib.parse.quote(commodity_name)
        url = f"{API_BASE_URL}?api-key={api_key}&format=json&filters[commodity]={encoded_comm}&offset={offset}&limit={batch_size}"
        
        # SSRF Protection: strictly validate host and scheme
        parsed_target = urllib.parse.urlparse(url)
        if parsed_target.scheme.lower() != "https" or parsed_target.hostname.lower() != "api.data.gov.in":
            raise ValueError(f"SSRF violation: Request blocked to untrusted host '{parsed_target.hostname}' or scheme '{parsed_target.scheme}'")

        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
        
        batch_data = None
        for attempt in range(retries):
            try:
                with opener.open(req, timeout=30) as resp:
                    resp_bytes = resp.read()
                    if not resp_bytes:
                        print(f"  [API Warning] Empty response body received at offset {offset}")
                        break
                    batch_data = json.loads(resp_bytes.decode("utf-8"))
                    break
            except urllib.error.HTTPError as he:
                clean_err = re.sub(r"api[-_]?key=[^&\s'\"]+", "api-key=[REDACTED]", str(he))
                if he.code == 401:
                    print(f"  [API Auth Error] HTTP 401 Unauthorized - Invalid API key.")
                    log_ingestion_attempt("AUTH_ERROR", "HTTP 401 Unauthorized", {"commodity": commodity_name, "code": 401})
                    return records
                elif he.code == 403:
                    print(f"  [API Auth Error] HTTP 403 Forbidden - Access denied to data.gov.in resource.")
                    log_ingestion_attempt("FORBIDDEN", "HTTP 403 Forbidden", {"commodity": commodity_name, "code": 403})
                    return records
                elif he.code == 429:
                    print(f"  [API Rate Limit] HTTP 429 Too Many Requests - Throttled.")
                    log_ingestion_attempt("RATE_LIMIT", "HTTP 429 Too Many Requests", {"commodity": commodity_name, "attempt": attempt + 1})
                    time.sleep(delay * (attempt + 2))
                    continue
                elif 300 <= he.code < 400:
                    print(f"  [SSRF Block] HTTP {he.code} Redirect rejected: {clean_err}")
                    log_ingestion_attempt("SECURITY_BLOCK", "SSRF redirect blocked", {"code": he.code})
                    return records
                else:
                    if attempt == retries - 1:
                        print(f"  [API Fetch Error] {commodity_name} at offset {offset}: {clean_err}")
                        log_ingestion_attempt("HTTP_ERROR", clean_err, {"code": he.code})
                        break
                    time.sleep(delay * (attempt + 1))
            except json.JSONDecodeError as je:
                print(f"  [API Parse Error] Malformed JSON response: {je}")
                log_ingestion_attempt("PARSE_ERROR", "Malformed JSON from API", {"commodity": commodity_name})
                break
            except Exception as e:
                clean_err = re.sub(r"api[-_]?key=[^&\s'\"]+", "api-key=[REDACTED]", str(e))
                if attempt == retries - 1:
                    print(f"  [API Fetch Error] {commodity_name} at offset {offset}: {clean_err}")
                    log_ingestion_attempt("FETCH_ERROR", clean_err)
                    break
                time.sleep(delay * (attempt + 1))

        if not batch_data:
            break

        batch = batch_data.get("records", [])
        total = batch_data.get("total", 0)
        records.extend(batch)
        offset += len(batch)

        if offset >= total or len(batch) == 0:
            break

    return records


def ensure_db_schema(conn):
    """Ensures market_prices table and variety-preserving unique index exist."""
    cursor = conn.cursor()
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

    # Drop old index if it was only (crop, market, date) to allow distinct varieties
    cursor.execute("DROP INDEX IF EXISTS idx_market_prices_unique;")
    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_market_prices_unique_variety 
        ON market_prices (crop_name, state_name, market_name, variety, price_date);
    """)
    conn.commit()


def main():
    args = parse_args()
    api_key = (args.api_key or os.getenv("DATA_GOV_IN_API_KEY", "")).strip()

    print("=" * 70)
    print("OFFICIAL AGMARKNET MANDI DATA INGESTION (data.gov.in)")
    print("=" * 70)
    print(f"Resource ID: {RESOURCE_ID}")
    print(f"Official Resource: {SOURCE_URL}")
    print(f"API Endpoint: {API_BASE_URL}")
    print(f"API Key: {mask_key(api_key)}")
    print("-" * 70)

    # Require credentials if actively querying live API
    if not args.use_cached_raw and not api_key:
        err_msg = "DATA_GOV_IN_API_KEY is not configured in environment or CLI. Cannot query the data.gov.in AGMARKNET API without credentials."
        print(f"\n[Configuration Error] {err_msg}")
        print("Set DATA_GOV_IN_API_KEY in your environment or use --use-cached-raw. Aborting safely.\n")
        log_ingestion_attempt("FAILED", err_msg, {"reason": "missing_credentials", "api_key": mask_key(api_key)})
        sys.exit(1)

    retrieval_time = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    raw_data_by_crop = {}

    # Check if cached raw response should be used
    if args.use_cached_raw and os.path.exists(RAW_CACHE_FILE):
        print(f"[Cache] Loading verified raw government payload from {RAW_CACHE_FILE}...")
        with open(RAW_CACHE_FILE, "r", encoding="utf-8") as f:
            raw_data_by_crop = json.load(f)
    else:
        for crop_name, commodities in COMMODITY_MAPPING.items():
            print(f"Fetching genuine records for '{crop_name}' ({', '.join(commodities)})...")
            crop_records = []
            for comm in commodities:
                batch = fetch_commodity_records(api_key, comm)
                crop_records.extend(batch)
            raw_data_by_crop[crop_name] = crop_records
            print(f"  -> Fetched {len(crop_records)} raw records from data.gov.in")

        # Cache raw response
        try:
            with open(RAW_CACHE_FILE, "w", encoding="utf-8") as f:
                json.dump(raw_data_by_crop, f, indent=2)
            print(f"[Cache] Saved raw government API payload to {RAW_CACHE_FILE}")
        except Exception as e:
            print(f"[Cache Warning] Could not save raw payload: {e}")

    # Process and validate records with variety-preserving key
    all_raw_count = sum(len(r) for r in raw_data_by_crop.values())
    valid_records = []
    rejected_records = []
    seen_unique_keys = set()
    dedup_count = 0

    for crop_name, raw_records in raw_data_by_crop.items():
        for raw_r in raw_records:
            is_valid, cleaned, err = validate_api_record(crop_name, raw_r, retrieval_time)
            if not is_valid:
                rejected_records.append((crop_name, err))
                continue

            unique_key = (
                cleaned["crop_name"],
                cleaned["state_name"],
                cleaned["market_name"],
                cleaned["variety"],
                cleaned["price_date"]
            )
            if unique_key in seen_unique_keys:
                dedup_count += 1
                continue

            seen_unique_keys.add(unique_key)
            valid_records.append(cleaned)

    print("-" * 70)
    print(f"Total Raw Records Processed : {all_raw_count}")
    print(f"Validation Rejections       : {len(rejected_records)}")
    print(f"Redundant Duplicates Merged : {dedup_count}")
    print(f"Distinct Variety Records    : {len(valid_records)}")

    # Connect to database
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    ensure_db_schema(conn)
    cursor = conn.cursor()

    if args.reset_table:
        print("\n[DB Reset] Resetting table before inserting fresh verified records...")
        cursor.execute("DELETE FROM market_prices;")
        conn.commit()

    # Insert into database with variety preservation & atomic transaction safety
    inserted = 0
    db_duplicates = 0
    try:
        for r in valid_records:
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
                db_duplicates += 1
        conn.commit()
    except Exception as insert_err:
        conn.rollback()
        conn.close()
        clean_err = re.sub(r"api[-_]?key=[^&\s'\"]+", "api-key=[REDACTED]", str(insert_err))
        log_ingestion_attempt("FAILED", f"Database transaction rolled back: {clean_err}")
        raise insert_err

    # Query statistics from DB
    cursor.execute("""
        SELECT COUNT(*), COUNT(DISTINCT crop_name), COUNT(DISTINCT market_name), 
               COUNT(DISTINCT price_date), MIN(price_date), MAX(price_date) 
        FROM market_prices;
    """)
    total_db, num_crops, num_markets, num_dates, min_date, max_date = cursor.fetchone()

    cursor.execute("""
        SELECT crop_name, 
               COUNT(*) as total_obs,
               COUNT(DISTINCT market_name) as unique_mandis,
               COUNT(DISTINCT market_name || ':::' || variety) as unique_market_varieties,
               MIN(modal_price), MAX(modal_price), ROUND(AVG(modal_price), 2)
        FROM market_prices 
        GROUP BY crop_name 
        ORDER BY crop_name;
    """)
    crop_stats = cursor.fetchall()

    # Export ALL cumulative records from DB to ensure historical observations are fully preserved
    cursor.execute("""
        SELECT source_url, resource_id, retrieval_timestamp, state_name, district_name,
               market_name, crop_name, variety, price_date as arrival_date,
               min_price, max_price, modal_price, unit
        FROM market_prices
        ORDER BY price_date ASC, crop_name ASC, state_name ASC, market_name ASC, variety ASC;
    """)
    cumulative_rows = cursor.fetchall()
    fieldnames = [
        "source_url", "resource_id", "retrieval_timestamp", "state_name", "district_name",
        "market_name", "crop_name", "variety", "arrival_date", "min_price", "max_price",
        "modal_price", "unit"
    ]
    cumulative_dicts = []
    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in cumulative_rows:
            row_d = dict(zip(fieldnames, row))
            writer.writerow(row_d)
            cumulative_dicts.append(row_d)

    # Export canonical cumulative JSON
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(cumulative_dicts, f, indent=2)

    conn.close()

    # Structured audit logging
    log_ingestion_attempt("SUCCESS", f"Ingestion completed. DB Total: {total_db}, Inserted: {inserted}, Existing Kept: {db_duplicates}, Distinct Dates: {num_dates} ({min_date} to {max_date})", {
        "inserted": inserted,
        "existing_kept": db_duplicates,
        "total_db": total_db,
        "distinct_dates": num_dates,
        "date_range": f"{min_date} to {max_date}",
        "raw_processed": all_raw_count,
        "rejections": len(rejected_records),
        "api_key": mask_key(api_key)
    })

    # Formatted Terminal Output
    print("\n" + "=" * 65)
    print("ACTUAL AGMARKNET MARKET DATA INGESTION REPORT")
    print("=" * 65 + "\n")
    print(f"Source: AGMARKNET (Directorate of Marketing & Inspection, Govt. of India) / data.gov.in")
    print(f"Dataset retrieval timestamp: {retrieval_time}")
    print(f"Total actual records in DB: {total_db}")
    print(f"Number of supported crops: {num_crops}")
    print(f"Total unique mandis: {num_markets}")
    print(f"Distinct historical dates: {num_dates}")
    print(f"Historical date range: {min_date} to {max_date}\n")
    print("Crop Summary (Observations, Unique Mandis, Crop-Market-Varieties, Price Range):")
    print(f"{'Crop':15} | {'Obs':5} | {'Mandis':6} | {'Varieties':9} | {'Modal Range (Rs/Qtl)':22} | {'Avg Modal'}")
    print("-" * 75)
    for cname, obs, mandis, varieties, p_min, p_max, p_avg in crop_stats:
        print(f"{cname:15} | {obs:5d} | {mandis:6d} | {varieties:9d} | Rs. {p_min:,.0f} to {p_max:,.0f} | Rs. {p_avg:,.0f}")
    print("\n" + "=" * 65 + "\n")
    print(f"Saved verified CSV:  {OUTPUT_CSV}")
    print(f"Saved verified JSON: {OUTPUT_JSON}")


if __name__ == "__main__":
    main()
