import os
import sys
import json
import ssl
import time
import urllib.request
import urllib.error

try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))
except ImportError:
    pass

api_key = os.getenv("CEDA_API_KEY", "").strip()
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json",
    "Accept": "application/json"
}

# Load previously saved results
results = {}
if os.path.exists("scratch/crops_freshness_audit.json"):
    with open("scratch/crops_freshness_audit.json", "r") as f:
        results = json.load(f)

crops_remaining = [
    {"name": "Maize", "id": 4, "state_id": 29, "state_name": "Karnataka"},
    {"name": "Wheat", "id": 1, "state_id": 3, "state_name": "Punjab"},
    {"name": "Rice", "id": 3, "state_id": 29, "state_name": "Karnataka"},
    {"name": "Cotton", "id": 15, "state_id": 24, "state_name": "Gujarat"},
    {"name": "Apple", "id": 17, "state_id": 2, "state_name": "Himachal Pradesh"},
    {"name": "Grapes", "id": 22, "state_id": 27, "state_name": "Maharashtra"},
    {"name": "Capsicum", "id": 164, "state_id": 29, "state_name": "Karnataka"},
]

url = "https://api.ceda.ashoka.edu.in/v1/agmarknet/prices"

print("Waiting 15 seconds to let rate limit window cool down...")
time.sleep(15)

for c in crops_remaining:
    # Skip if already successfully audited with records
    if c["name"] in results and results[c["name"]].get("total_records", 0) > 0:
        continue

    payload = {
        "commodity_id": c["id"],
        "state_id": c["state_id"],
        "from_date": "2024-01-01",
        "to_date": "2025-10-31"
    }
    print(f"\nQuerying {c['name']} (ID {c['id']}) in {c['state_name']} (ID {c['state_id']})...")
    t0 = time.time()
    try:
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=HEADERS)
        with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
            el = time.time() - t0
            data = json.loads(r.read().decode("utf-8"))
            out = data.get("output", {})
            recs = out.get("data", [])
            dates = sorted(list({x['date'].split('T')[0] for x in recs})) if recs else []
            min_d = dates[0] if dates else None
            max_d = dates[-1] if dates else None
            
            count_2024 = sum(1 for d in dates if d.startswith("2024"))
            count_2025 = sum(1 for d in dates if d.startswith("2025"))
            
            valid_p = sum(1 for x in recs if 0 < float(x.get('min_price',0)) <= float(x.get('modal_price',0)) <= float(x.get('max_price',0)))
            
            res_entry = {
                "crop": c["name"],
                "commodity_id": c["id"],
                "state": c["state_name"],
                "state_id": c["state_id"],
                "total_records": len(recs),
                "distinct_dates": len(dates),
                "earliest_date": min_d,
                "latest_date": max_d,
                "has_2024": count_2024 > 0,
                "count_2024": count_2024,
                "has_2025": count_2025 > 0,
                "count_2025": count_2025,
                "has_2026": False,
                "valid_price_ratio": f"{valid_p}/{len(recs)}",
                "elapsed": round(el, 2),
                "status": r.status
            }
            results[c["name"]] = res_entry
            print(f"  -> Records: {len(recs)}, Dates: {len(dates)} ({min_d} to {max_d}) | 2024: {count_2024}, 2025: {count_2025} | Time: {el:.2f}s")
    except urllib.error.HTTPError as e:
        print(f"  -> HTTP Error {e.code}: {e.reason} ({time.time()-t0:.2f}s)")
        results[c["name"]] = {"crop": c["name"], "error": f"HTTP {e.code}: {e.reason}"}
        if e.code == 429:
            print("  Rate limited! Pausing 30 seconds before retry...")
            time.sleep(30)
    except Exception as e:
        print(f"  -> Error: {e} ({time.time()-t0:.2f}s)")
        results[c["name"]] = {"crop": c["name"], "error": str(e)}

    # Polite delay between requests to avoid rate limits
    print("Pausing 10s between requests...")
    time.sleep(10)

with open("scratch/crops_freshness_audit.json", "w") as f:
    json.dump(results, f, indent=2)
print("\nUpdated scratch/crops_freshness_audit.json")

