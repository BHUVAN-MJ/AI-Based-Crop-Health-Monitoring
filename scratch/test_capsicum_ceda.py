import urllib.request
import json
import ssl
import os
import time

try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))
except ImportError:
    pass

api_key = os.getenv("CEDA_API_KEY", "").strip()
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}

tests = [
    {"name": "Capsicum (164) in Karnataka (29)", "payload": {"commodity_id": 164, "state_id": 29, "from_date": "2024-01-01", "to_date": "2025-10-30"}},
    {"name": "Chilly Capsicum (88) in Maharashtra (27)", "payload": {"commodity_id": 88, "state_id": 27, "from_date": "2024-01-01", "to_date": "2025-10-30"}},
    {"name": "Chilly Capsicum (88) in Karnataka (29)", "payload": {"commodity_id": 88, "state_id": 29, "from_date": "2024-01-01", "to_date": "2025-10-30"}},
    {"name": "Capsicum (164) in National (state_id=0)", "payload": {"commodity_id": 164, "state_id": 0, "from_date": "2024-01-01", "to_date": "2025-10-30"}},
    {"name": "Chilly Capsicum (88) in National (state_id=0)", "payload": {"commodity_id": 88, "state_id": 0, "from_date": "2024-01-01", "to_date": "2025-10-30"}},
]

for t in tests:
    req = urllib.request.Request("https://api.ceda.ashoka.edu.in/v1/agmarknet/prices", data=json.dumps(t["payload"]).encode("utf-8"), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=40, context=ctx) as r:
            data = json.loads(r.read().decode("utf-8"))
            recs = data.get("output", {}).get("data", [])
            print(f"{t['name']}: Records = {len(recs)}")
    except Exception as e:
        print(f"{t['name']}: Error = {e}")
    time.sleep(6)

