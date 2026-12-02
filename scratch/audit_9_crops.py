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

# Let's inspect the latest dates for all 9 supported crops
# 1. Tomato (78, Karnataka 29)
# 2. Potato (24, UP 9)
# 3. Maize (4, Karnataka 29)
# 4. Wheat (1, Punjab 3)
# 5. Rice (3, Karnataka 29)
# 6. Cotton (15, Gujarat 24)
# 7. Apple (17, HP 2)
# 8. Grapes (22, Maharashtra 27)
# 9. Capsicum (164, Karnataka 29)

crops_to_test = [
    {"name": "Tomato", "id": 78, "state_id": 29, "state_name": "Karnataka"},
    {"name": "Potato", "id": 24, "state_id": 9, "state_name": "Uttar Pradesh"},
    {"name": "Maize", "id": 4, "state_id": 29, "state_name": "Karnataka"},
    {"name": "Wheat", "id": 1, "state_id": 3, "state_name": "Punjab"},
    {"name": "Rice", "id": 3, "state_id": 29, "state_name": "Karnataka"},
    {"name": "Cotton", "id": 15, "state_id": 24, "state_name": "Gujarat"},
    {"name": "Apple", "id": 17, "state_id": 2, "state_name": "Himachal Pradesh"},
    {"name": "Grapes", "id": 22, "state_id": 27, "state_name": "Maharashtra"},
    {"name": "Capsicum", "id": 164, "state_id": 29, "state_name": "Karnataka"},
]

url = "https://api.ceda.ashoka.edu.in/v1/agmarknet/prices"
results = {}

for c in crops_to_test:
    payload = {
        "commodity_id": c["id"],
        "state_id": c["state_id"],
        "from_date": "2024-01-01",
        "to_date": "2025-12-31"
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
            has_2025 = any("2025" in d for d in dates)
            has_2026 = any("2026" in d for d in dates)
            
            # Count 2024 vs 2025
            count_2024 = sum(1 for d in dates if d.startswith("2024"))
            count_2025 = sum(1 for d in dates if d.startswith("2025"))
            
            # Check price validity 0 < min <= modal <= max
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
                "has_2025": has_2025,
                "count_2025": count_2025,
                "has_2026": has_2026,
                "valid_price_ratio": f"{valid_p}/{len(recs)}",
                "elapsed": round(el, 2),
                "status": r.status
            }
            results[c["name"]] = res_entry
            print(f"  -> Records: {len(recs)}, Dates: {len(dates)} ({min_d} to {max_d}) | 2024: {count_2024}, 2025: {count_2025} | Time: {el:.2f}s")
    except Exception as e:
        print(f"  -> Error: {e} ({time.time()-t0:.2f}s)")
        results[c["name"]] = {"crop": c["name"], "error": str(e)}

with open("scratch/crops_freshness_audit.json", "w") as f:
    json.dump(results, f, indent=2)
print("\nSaved full audit to scratch/crops_freshness_audit.json")

