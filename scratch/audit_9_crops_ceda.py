import os
import sys
import json
import ssl
import time
import urllib.request
import urllib.error
import numpy as np

try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))
except ImportError:
    pass

api_key = os.getenv("CEDA_API_KEY", "").strip()
if not api_key:
    print("[ERROR] CEDA_API_KEY is missing from .env")
    sys.exit(1)

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json",
    "Accept": "application/json"
}

BASE_URL = "https://api.ceda.ashoka.edu.in/v1"

# All 9 crops with their respective CEDA commodity IDs and primary state IDs
CROPS_CONFIG = [
    {"crop": "Tomato", "comm_id": 78, "comm_name": "Tomato", "state_id": 29, "state_name": "Karnataka"},
    {"crop": "Potato", "comm_id": 24, "comm_name": "Potato", "state_id": 9, "state_name": "Uttar Pradesh"},
    {"crop": "Corn (Maize)", "comm_id": 4, "comm_name": "Maize", "state_id": 29, "state_name": "Karnataka"},
    {"crop": "Wheat", "comm_id": 1, "comm_name": "Wheat", "state_id": 3, "state_name": "Punjab"},
    {"crop": "Rice (Paddy)", "comm_id": 2, "comm_name": "Paddy(Dhan)(Common)", "state_id": 29, "state_name": "Karnataka"},
    {"crop": "Bell Pepper", "comm_id": 164, "comm_name": "Capsicum", "state_id": 27, "state_name": "Maharashtra"},
    {"crop": "Cotton", "comm_id": 15, "comm_name": "Cotton", "state_id": 24, "state_name": "Gujarat"},
    {"crop": "Apple", "comm_id": 17, "comm_name": "Apple", "state_id": 2, "state_name": "Himachal Pradesh"},
    {"crop": "Grape", "comm_id": 22, "comm_name": "Grapes", "state_id": 27, "state_name": "Maharashtra"},
]

def query_crop_history(cfg, from_date="2024-01-01", to_date="2025-10-31", timeout=60):
    url = f"{BASE_URL}/agmarknet/prices"
    payload = {
        "commodity_id": cfg["comm_id"],
        "state_id": cfg["state_id"],
        "from_date": from_date,
        "to_date": to_date
    }
    t0 = time.time()
    try:
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=HEADERS)
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            el = time.time() - t0
            raw = resp.read().decode("utf-8")
            data = json.loads(raw)
            recs = data.get("output", {}).get("data", [])
            return {"status": resp.status, "elapsed": round(el, 2), "records": recs, "error": None}
    except urllib.error.HTTPError as e:
        el = time.time() - t0
        return {"status": e.code, "elapsed": round(el, 2), "records": [], "error": f"HTTP {e.code}: {e.reason}"}
    except Exception as e:
        el = time.time() - t0
        return {"status": 0, "elapsed": round(el, 2), "records": [], "error": str(e)}

results = []

print("="*70)
print("AUDITING HISTORICAL CEDA DATA AVAILABILITY FOR ALL 9 SUPPORTED CROPS")
print("="*70)

for idx, cfg in enumerate(CROPS_CONFIG):
    print(f"\n[{idx+1}/9] Querying {cfg['crop']} (CEDA ID {cfg['comm_id']}) in {cfg['state_name']} (State ID {cfg['state_id']})...")
    res = query_crop_history(cfg)
    
    # Handle rate limit retry if needed
    if res["status"] == 429:
        print("  [429 Rate Limit] Cooling down for 35 seconds...")
        time.sleep(35)
        res = query_crop_history(cfg)

    recs = res["records"]
    dates = sorted(list({r["date"].split("T")[0] for r in recs if "date" in r}))
    
    if recs:
        modals = [float(r["modal_price"]) for r in recs if r.get("modal_price") is not None]
        mins = [float(r["min_price"]) for r in recs if r.get("min_price") is not None]
        maxs = [float(r["max_price"]) for r in recs if r.get("max_price") is not None]
        valid_count = sum(1 for r in recs if 0 < float(r.get("min_price", 0)) <= float(r.get("modal_price", 0)) <= float(r.get("max_price", 0)))
        
        earliest = dates[0]
        latest = dates[-1]
        distinct_dates = len(dates)
        
        p_min = round(float(np.min(modals)), 2) if modals else 0
        p_max = round(float(np.max(modals)), 2) if modals else 0
        p_mean = round(float(np.mean(modals)), 2) if modals else 0
        p_std = round(float(np.std(modals)), 2) if modals else 0
        
        status_eval = "Feasible (>=28 dates)" if distinct_dates >= 28 else "Insufficient (<28 dates)"
        
        entry = {
            "crop": cfg["crop"],
            "commodity_id": cfg["comm_id"],
            "state": cfg["state_name"],
            "state_id": cfg["state_id"],
            "status": "Available",
            "total_records": len(recs),
            "distinct_dates": distinct_dates,
            "earliest_date": earliest,
            "latest_date": latest,
            "modal_min": p_min,
            "modal_max": p_max,
            "modal_mean": p_mean,
            "modal_std": p_std,
            "valid_price_ratio": f"{valid_count}/{len(recs)}",
            "forecasting_feasibility": status_eval,
            "elapsed_sec": res["elapsed"]
        }
        print(f"  -> SUCCESS! Records: {len(recs)}, Distinct Dates: {distinct_dates} ({earliest} to {latest})")
        print(f"     Modal Range: ₹{p_min} - ₹{p_max} (Mean: ₹{p_mean}, Std: ₹{p_std})")
        print(f"     Feasibility: {status_eval}")
    else:
        entry = {
            "crop": cfg["crop"],
            "commodity_id": cfg["comm_id"],
            "state": cfg["state_name"],
            "state_id": cfg["state_id"],
            "status": "No Data / Error",
            "total_records": 0,
            "distinct_dates": 0,
            "earliest_date": None,
            "latest_date": None,
            "modal_min": 0,
            "modal_max": 0,
            "modal_mean": 0,
            "modal_std": 0,
            "valid_price_ratio": "0/0",
            "forecasting_feasibility": "No Historical Data",
            "error": res["error"],
            "elapsed_sec": res["elapsed"]
        }
        print(f"  -> NO RECORDS or ERROR: {res['error']}")

    results.append(entry)
    # Polite delay to prevent rate limiting
    time.sleep(8)

with open("scratch/audit_9_crops_results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print("\nAudit complete! Results written to scratch/audit_9_crops_results.json")

