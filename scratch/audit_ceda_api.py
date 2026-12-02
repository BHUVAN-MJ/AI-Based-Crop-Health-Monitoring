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
if not api_key:
    print("[ERROR] CEDA_API_KEY not found in .env")
    sys.exit(1)

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

BASE_URL = "https://api.ceda.ashoka.edu.in/v1"
HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json",
    "Accept": "application/json"
}

def make_request(url, method="GET", payload=None, timeout=60):
    start = time.time()
    data_bytes = json.dumps(payload).encode("utf-8") if payload else None
    req = urllib.request.Request(url, data=data_bytes, headers=HEADERS, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            elapsed = time.time() - start
            raw = resp.read().decode("utf-8")
            data = json.loads(raw)
            return {
                "status": resp.status,
                "elapsed": round(elapsed, 2),
                "data": data,
                "error": None
            }
    except urllib.error.HTTPError as e:
        elapsed = time.time() - start
        body = e.read().decode("utf-8", errors="replace")
        return {
            "status": e.code,
            "elapsed": round(elapsed, 2),
            "data": None,
            "error": f"HTTP {e.code}: {e.reason} - {body[:200]}"
        }
    except Exception as e:
        elapsed = time.time() - start
        return {
            "status": 0,
            "elapsed": round(elapsed, 2),
            "data": None,
            "error": str(e)
        }

print("="*60)
print("AUDIT SCRIPT INITIALIZED")
print("="*60)

# TASK 1: Commodities
print("\n--- TASK 1: Querying /v1/agmarknet/commodities ---")
res_comm = make_request(f"{BASE_URL}/agmarknet/commodities")
print(f"Status: {res_comm['status']}, Time: {res_comm['elapsed']}s")
commodities = []
if res_comm["data"]:
    commodities = res_comm["data"].get("output", {}).get("data", [])
    print(f"Total commodities returned: {len(commodities)}")

# Check duplicates
comm_ids = [c["commodity_id"] for c in commodities]
comm_names = [c["commodity_name"] for c in commodities]
print(f"Distinct IDs: {len(set(comm_ids))}, Distinct Names: {len(set(comm_names))}")

# Check supported project crops
target_crops = ["Tomato", "Potato", "Maize", "Wheat", "Rice", "Paddy", "Capsicum", "Bell Pepper", "Cotton", "Apple", "Grapes"]
matched_crops = {}
for c in commodities:
    c_name = c["commodity_name"]
    for t in target_crops:
        if t.lower() in c_name.lower():
            matched_crops.setdefault(t, []).append(c)

print("\nMatched Project Crops in CEDA Catalog:")
for t, matches in matched_crops.items():
    print(f"  {t}: {matches}")

# TASK 2: Geographies
print("\n--- TASK 2: Querying /v1/agmarknet/geographies ---")
res_geo = make_request(f"{BASE_URL}/agmarknet/geographies")
print(f"Status: {res_geo['status']}, Time: {res_geo['elapsed']}s")
geographies = []
if res_geo["data"]:
    geographies = res_geo["data"].get("output", {}).get("data", [])
    print(f"Total geography entries (state-district rows): {len(geographies)}")

# Analyze states & districts
states_dict = {}
for g in geographies:
    s_id = g.get("census_state_id")
    s_name = g.get("census_state_name")
    d_id = g.get("census_district_id")
    d_name = g.get("census_district_name")
    if s_id not in states_dict:
        states_dict[s_id] = {"name": s_name, "districts": {}}
    if d_id:
        states_dict[s_id]["districts"][d_id] = d_name

print(f"Total distinct states: {len(states_dict)}")
total_districts = sum(len(s["districts"]) for s in states_dict.values())
print(f"Total distinct districts: {total_districts}")

karnataka_info = states_dict.get(29)
if karnataka_info:
    print(f"Karnataka (ID 29): Total districts = {len(karnataka_info['districts'])}")
    dist_names = list(karnataka_info['districts'].values())
    print(f"Sample Karnataka districts: {dist_names[:10]}")

# Save state & commodity mappings for next steps
with open("scratch/audit_metadata.json", "w", encoding="utf-8") as f:
    json.dump({
        "commodities_count": len(commodities),
        "states_count": len(states_dict),
        "districts_count": total_districts,
        "matched_crops": matched_crops,
        "karnataka_districts": karnataka_info["districts"] if karnataka_info else {}
    }, f, indent=2)
print("\nMetadata saved to scratch/audit_metadata.json")

