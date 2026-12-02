import urllib.request
import json
import ssl
import os
import sqlite3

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
payload = {"commodity_id": 1, "state_id": 3, "from_date": "2024-04-01", "to_date": "2024-06-30"}
req = urllib.request.Request("https://api.ceda.ashoka.edu.in/v1/agmarknet/prices", data=json.dumps(payload).encode("utf-8"), headers=headers)
with urllib.request.urlopen(req, timeout=40, context=ctx) as r:
    data = json.loads(r.read().decode("utf-8"))
    recs = data.get("output", {}).get("data", [])
    print(f"Wheat April-June 2024: {len(recs)} records")

db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "database", "crop_health.db")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()
inserted = 0
for x in recs:
    price_date = x.get("date", "").split("T")[0]
    min_p = round(float(x.get("min_price", 0)), 2)
    modal_p = round(float(x.get("modal_price", 0)), 2)
    max_p = round(float(x.get("max_price", 0)), 2)
    if min_p <= 0 or modal_p < min_p or max_p < modal_p:
        continue
    cursor.execute("""
        INSERT OR IGNORE INTO market_prices (
            crop_name, market_name, state_name, district_name, variety,
            min_price, max_price, modal_price, price_date, unit,
            source_url, resource_id, data_provenance
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, (
        "Wheat", "Punjab (State Benchmark)", "Punjab", "Punjab", "Standard",
        min_p, max_p, modal_p, price_date, "Rs/Quintal",
        "https://api.ceda.ashoka.edu.in/v1/agmarknet/prices", "ceda_agmarknet_v1", "official_ceda_agmarknet"
    ))
    if cursor.rowcount > 0:
        inserted += 1
conn.commit()
cursor.execute("SELECT COUNT(DISTINCT price_date) FROM market_prices WHERE crop_name = 'Wheat';")
print(f"Inserted {inserted} wheat records. Total distinct dates for Wheat: {cursor.fetchone()[0]}")
conn.close()

