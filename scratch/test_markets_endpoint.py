import os
import json
import ssl
import time
import urllib.request
from collections import Counter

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

# 1. Inspect duplicate commodity names
with open("scratch/audit_metadata.json", "r") as f:
    meta = json.load(f)

# Let's re-fetch commodities raw to inspect duplicate names
req = urllib.request.Request("https://api.ceda.ashoka.edu.in/v1/agmarknet/commodities", headers=HEADERS)
with urllib.request.urlopen(req, timeout=30, context=ctx) as r:
    data = json.loads(r.read().decode("utf-8"))
    comms = data.get("output", {}).get("data", [])

counts = Counter(c["commodity_name"] for c in comms)
duplicates = {name: [c["commodity_id"] for c in comms if c["commodity_name"] == name] for name, cnt in counts.items() if cnt > 1}
print("Duplicate commodity names:", duplicates)

# 2. Test POST /v1/agmarknet/markets with various parameter combinations
# Let's test with Karnataka (29) and Kolar (581)
# Note: In CEDA geography, what is Kolar's district ID?
req_geo = urllib.request.Request("https://api.ceda.ashoka.edu.in/v1/agmarknet/geographies", headers=HEADERS)
with urllib.request.urlopen(req_geo, timeout=30, context=ctx) as r:
    geo_data = json.loads(r.read().decode("utf-8")).get("output", {}).get("data", [])

kolar_id = None
for g in geo_data:
    if g.get("census_state_id") == 29 and "kolar" in g.get("census_district_name", "").lower():
        kolar_id = g.get("census_district_id")
        print(f"Found Kolar: district_id={kolar_id}, name={g.get('census_district_name')}")
        break

url_markets = "https://api.ceda.ashoka.edu.in/v1/agmarknet/markets"

payloads_to_test = [
    {"name": "state + district + commodity + indicator", "payload": {"commodity_id": 78, "state_id": 29, "district_id": [kolar_id], "indicator": "price"}},
    {"name": "state + district + indicator", "payload": {"state_id": 29, "district_id": [kolar_id], "indicator": "price"}},
    {"name": "commodity + district + indicator", "payload": {"commodity_id": 78, "district_id": [kolar_id], "indicator": "price"}},
    {"name": "district only with indicator", "payload": {"district_id": [kolar_id], "indicator": "price"}},
    {"name": "state + district without list", "payload": {"commodity_id": 78, "state_id": 29, "district_id": kolar_id, "indicator": "price"}},
]

for item in payloads_to_test:
    print(f"\nTesting payload: {item['name']}")
    print(item['payload'])
    t0 = time.time()
    try:
        r = urllib.request.Request(url_markets, data=json.dumps(item['payload']).encode("utf-8"), headers=HEADERS)
        with urllib.request.urlopen(r, timeout=30, context=ctx) as resp:
            el = time.time() - t0
            raw = resp.read().decode("utf-8")
            res = json.loads(raw)
            out = res.get("output", {})
            m_list = out.get("data", [])
            print(f"Status: {resp.status}, Elapsed: {el:.2f}s, Message: {out.get('message')}, Markets count: {len(m_list)}")
            if m_list:
                print("First 3 markets:", m_list[:3])
                break
    except Exception as e:
        print(f"Failed in {time.time()-t0:.2f}s: {e}")
