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

# Let's test a few different districts and crops for /agmarknet/markets
# 1. Tomato (78), Karnataka (29), Kolar (581)
# 2. Potato (24), Uttar Pradesh (9), Agra (146)
# 3. Wheat (1), Punjab (3), Ludhiana (38)
# 4. Maize (4), Karnataka (29), Davanagere (568)

test_cases = [
    {"crop": "Tomato", "comm_id": 78, "state_name": "Karnataka", "state_id": 29, "dist_name": "Kolar", "dist_id": 581},
    {"crop": "Potato", "comm_id": 24, "state_name": "Uttar Pradesh", "state_id": 9, "dist_name": "Agra", "dist_id": 146},
    {"crop": "Wheat", "comm_id": 1, "state_name": "Punjab", "state_id": 3, "dist_name": "Ludhiana", "dist_id": 38},
    {"crop": "Maize", "comm_id": 4, "state_name": "Karnataka", "state_id": 29, "dist_name": "Davanagere", "dist_id": 568},
]

url = "https://api.ceda.ashoka.edu.in/v1/agmarknet/markets"

for tc in test_cases:
    payload = {
        "commodity_id": tc["comm_id"],
        "state_id": tc["state_id"],
        "district_id": tc["dist_id"],
        "indicator": "price"
    }
    print(f"\nTesting /markets for {tc['crop']} in {tc['dist_name']}, {tc['state_name']}...")
    t0 = time.time()
    try:
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=HEADERS)
        with urllib.request.urlopen(req, timeout=45, context=ctx) as r:
            el = time.time() - t0
            data = json.loads(r.read().decode("utf-8"))
            out = data.get("output", {})
            markets = out.get("data", [])
            print(f"Status: {r.status}, Time: {el:.2f}s, Message: '{out.get('message')}', Markets: {len(markets)}")
            if markets:
                print("Sample markets:", markets[:4])
    except urllib.error.HTTPError as e:
        print(f"HTTPError in {time.time()-t0:.2f}s: {e.code} {e.reason} - {e.read().decode('utf-8', errors='replace')[:200]}")
    except Exception as e:
        print(f"Error in {time.time()-t0:.2f}s: {e}")

