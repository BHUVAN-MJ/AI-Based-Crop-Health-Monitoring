import os
import sys
import json
import ssl
import time
import urllib.request
import urllib.error
from datetime import datetime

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

BASE_URL = "https://api.ceda.ashoka.edu.in/v1"

def query_ceda_prices(payload, timeout=75):
    url = f"{BASE_URL}/agmarknet/prices"
    start = time.time()
    try:
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=HEADERS)
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
            el = time.time() - start
            data = json.loads(r.read().decode("utf-8"))
            out = data.get("output", {})
            return {
                "status": r.status,
                "elapsed": round(el, 2),
                "message": out.get("message"),
                "records": out.get("data", []),
                "error": None
            }
    except urllib.error.HTTPError as e:
        el = time.time() - start
        return {
            "status": e.code,
            "elapsed": round(el, 2),
            "message": None,
            "records": [],
            "error": f"HTTP {e.code}: {e.reason}"
        }
    except Exception as e:
        el = time.time() - start
        return {
            "status": 0,
            "elapsed": round(el, 2),
            "message": None,
            "records": [],
            "error": str(e)
        }

audit_log = []

# --- 1. Test Mandi-Level Query for Wheat in Punjab (market_id: 1588) ---
print("\n" + "="*60)
print("TEST 1: Mandi-Level Query: Wheat (ID 1) in Punjab (ID 3), Market 1588")
print("="*60)
mandi_payload = {
    "commodity_id": 1,
    "state_id": 3,
    "district_id": [38],
    "market_id": [1588],
    "from_date": "2024-01-01",
    "to_date": "2024-12-31"
}
res_mandi = query_ceda_prices(mandi_payload)
print(f"Status: {res_mandi['status']}, Time: {res_mandi['elapsed']}s, Msg: {res_mandi['message']}, Count: {len(res_mandi['records'])}")
if res_mandi['records']:
    print("Sample mandi record:", res_mandi['records'][0])
    dates = sorted(list({r['date'].split('T')[0] for r in res_mandi['records']}))
    print(f"Date range: {dates[0]} to {dates[-1]}, Distinct dates: {len(dates)}")
audit_log.append({
    "test": "mandi_wheat_punjab_1588",
    "result": res_mandi,
    "count": len(res_mandi['records'])
})

# --- 2. Check Freshness: Does 2025 or 2026 data exist for any commodity? ---
print("\n" + "="*60)
print("TEST 2: Freshness Audit: Checking 2025 and 2026 Data")
print("="*60)
for crop_name, comm_id, st_id in [("Tomato", 78, 29), ("Wheat", 1, 3), ("Potato", 24, 9), ("Rice", 3, 29)]:
    # 2025
    p_2025 = {
        "commodity_id": comm_id,
        "state_id": st_id,
        "from_date": "2025-01-01",
        "to_date": "2025-06-30"
    }
    res_2025 = query_ceda_prices(p_2025, timeout=45)
    print(f"{crop_name} 2025: Status={res_2025['status']}, Msg='{res_2025['message']}', Count={len(res_2025['records'])}, Time={res_2025['elapsed']}s")
    
    # 2026
    p_2026 = {
        "commodity_id": comm_id,
        "state_id": st_id,
        "from_date": "2026-01-01",
        "to_date": "2026-11-05"
    }
    res_2026 = query_ceda_prices(p_2026, timeout=30)
    print(f"{crop_name} 2026: Status={res_2026['status']}, Msg='{res_2026['message']}', Count={len(res_2026['records'])}, Time={res_2026['elapsed']}s")

    audit_log.append({
        "crop": crop_name,
        "2025_count": len(res_2025['records']),
        "2026_count": len(res_2026['records']),
        "msg_2025": res_2025['message'],
        "msg_2026": res_2026['message']
    })

# Save preliminary results
with open("scratch/audit_mandi_freshness.json", "w") as f:
    json.dump(audit_log, f, indent=2)

