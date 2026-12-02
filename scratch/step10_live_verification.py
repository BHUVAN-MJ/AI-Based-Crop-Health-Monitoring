import os
import sys
import json
import time
import datetime
import urllib.parse
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

load_dotenv()

import requests
from app import app
from services.weather_risk_service import weather_risk_service
from services.satellite_service import satellite_service
from services.sentinel2_service import sentinel2_service
from services.store_service import store_service

report = {
    "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "audit_results": {}
}

print("=================================================================")
print("STEP 10: LIVE API AND EXTERNAL SERVICE VERIFICATION")
print(f"Timestamp: {report['timestamp']}")
print("=================================================================\n")

# ----------------------------------------------------------------------
# 10.1 Environment and Credential Audit
# ----------------------------------------------------------------------
print("--- [10.1] ENVIRONMENT AND CREDENTIAL AUDIT ---")
cred_audit = {}
keys_to_audit = [
    ("DATA_GOV_IN_API_KEY", os.getenv("DATA_GOV_IN_API_KEY")),
    ("COPERNICUS_CDSE_CLIENT_ID / SENTINEL_HUB_CLIENT_ID", os.getenv("COPERNICUS_CDSE_CLIENT_ID") or os.getenv("SENTINEL_HUB_CLIENT_ID")),
    ("COPERNICUS_CDSE_CLIENT_SECRET / SENTINEL_HUB_CLIENT_SECRET", os.getenv("COPERNICUS_CDSE_CLIENT_SECRET") or os.getenv("SENTINEL_HUB_CLIENT_SECRET")),
    ("OPENWEATHERMAP_API_KEY", os.getenv("OPENWEATHERMAP_API_KEY")),
    ("GOOGLE_MAPS_API_KEY", os.getenv("GOOGLE_MAPS_API_KEY")),
]

for name, val in keys_to_audit:
    configured = (val is not None)
    is_empty = (val is None or val.strip() == "")
    status_str = "MISSING" if not configured else ("CONFIGURED BUT EMPTY" if is_empty else "CONFIGURED (NON-EMPTY)")
    cred_audit[name] = {
        "configured": configured,
        "is_empty": is_empty,
        "accessible": True,
        "status": status_str
    }
    print(f"  {name:<55}: {status_str}")

report["audit_results"]["credentials"] = cred_audit

# ----------------------------------------------------------------------
# 10.2 Open-Meteo Live Verification
# ----------------------------------------------------------------------
print("\n--- [10.2] OPEN-METEO LIVE VERIFICATION ---")
open_meteo_url = "https://api.open-meteo.com/v1/forecast"
params = {
    "latitude": 13.0827,
    "longitude": 77.5877,
    "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,rain,weather_code,wind_speed_10m,surface_pressure",
    "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,wind_speed_10m_max",
    "timezone": "auto"
}
req_start = datetime.datetime.now(datetime.timezone.utc).isoformat()
open_meteo_res = {
    "request_url": open_meteo_url,
    "request_time": req_start,
    "classification": None,
    "http_status": None,
    "error": None
}

try:
    resp = requests.get(open_meteo_url, params=params, timeout=10, allow_redirects=False)
    open_meteo_res["http_status"] = resp.status_code
    if resp.status_code == 200:
        data = resp.json()
        current = data.get("current", {})
        temp = current.get("temperature_2m")
        rh = current.get("relative_humidity_2m")
        lat = data.get("latitude")
        lon = data.get("longitude")
        open_meteo_res["fields_present"] = ["temperature_2m", "relative_humidity_2m", "weather_code"] if (temp is not None and rh is not None) else []
        open_meteo_res["temp"] = temp
        open_meteo_res["humidity"] = rh
        open_meteo_res["latitude"] = lat
        open_meteo_res["longitude"] = lon
        open_meteo_res["classification"] = "LIVE PASS"
        print(f"  Live Request Success: HTTP {resp.status_code}")
        print(f"  Coordinates: {lat}° N, {lon}° E | Temp: {temp}°C | Humidity: {rh}%")
    else:
        open_meteo_res["classification"] = "LIVE FAIL"
        print(f"  Live Request Failed: HTTP {resp.status_code}")
except Exception as e:
    open_meteo_res["classification"] = "BLOCKED – NETWORK UNAVAILABLE"
    open_meteo_res["error"] = str(e)
    print(f"  Network/DNS Blocked: {e}")

# Application integration & fallback test
app_weather = weather_risk_service.get_weather_and_risk(13.0827, 77.5877, "Tomato")
open_meteo_res["app_integration_status"] = "SUCCESS" if app_weather.get("current_weather") else "FAILED"
open_meteo_res["used_fallback"] = (open_meteo_res["classification"] != "LIVE PASS")
print(f"  Application integration: {open_meteo_res['app_integration_status']} (Fallback to local DB cache used: {open_meteo_res['used_fallback']})")
report["audit_results"]["open_meteo"] = open_meteo_res

# ----------------------------------------------------------------------
# 10.3 Government AGMARKNET API (data.gov.in)
# ----------------------------------------------------------------------
print("\n--- [10.3] GOVERNMENT AGMARKNET API (data.gov.in) ---")
agmarknet_res = {
    "classification": None,
    "http_status": None,
    "details": None
}
data_gov_key = (os.getenv("DATA_GOV_IN_API_KEY") or "").strip()
if not data_gov_key:
    agmarknet_res["classification"] = "BLOCKED – CREDENTIALS MISSING"
    agmarknet_res["details"] = "DATA_GOV_IN_API_KEY is not configured or is empty in .env. Live calls safely suppressed to protect against auth failure."
    print("  Status: BLOCKED – CREDENTIALS MISSING (DATA_GOV_IN_API_KEY is empty in .env)")
else:
    # If key existed, a limited test GET would be made
    agmarknet_res["classification"] = "CREDENTIAL_CONFIGURED_PENDING"
report["audit_results"]["agmarknet"] = agmarknet_res

# ----------------------------------------------------------------------
# 10.4 Copernicus Sentinel-2 Verification
# ----------------------------------------------------------------------
print("\n--- [10.4] COPERNICUS SENTINEL-2 (CDSE) ---")
cdse_res = {
    "classification": None,
    "http_status": None,
    "details": None
}
cdse_id = (os.getenv("COPERNICUS_CDSE_CLIENT_ID") or os.getenv("SENTINEL_HUB_CLIENT_ID") or "").strip()
cdse_secret = (os.getenv("COPERNICUS_CDSE_CLIENT_SECRET") or os.getenv("SENTINEL_HUB_CLIENT_SECRET") or "").strip()

if not cdse_id or not cdse_secret:
    cdse_res["classification"] = "BLOCKED – CREDENTIALS NOT CONFIGURED"
    cdse_res["details"] = "Copernicus CDSE OAuth2 credentials (COPERNICUS_CDSE_CLIENT_ID / COPERNICUS_CDSE_CLIENT_SECRET) are not configured in .env."
    print("  Status: BLOCKED – CREDENTIALS NOT CONFIGURED")
else:
    cdse_res["classification"] = "CREDENTIAL_CONFIGURED_PENDING"

# Test application behavior with missing credentials
client = app.test_client()
s2_resp = client.post("/api/satellite/sentinel2/analyze", json={
    "latitude": 13.0827,
    "longitude": 77.5877,
    "crop_type": "Tomato"
})
s2_data = s2_resp.get_json() or {}
cdse_res["app_handles_missing_credentials_safely"] = (
    s2_resp.status_code == 200 and s2_data.get("data", {}).get("status") == "credentials_not_configured"
)
print(f"  App handles missing credentials gracefully: {cdse_res['app_handles_missing_credentials_safely']}")
report["audit_results"]["sentinel2"] = cdse_res

# ----------------------------------------------------------------------
# 10.5 ESRI World Imagery Verification
# ----------------------------------------------------------------------
print("\n--- [10.5] ESRI WORLD IMAGERY LIVE VERIFICATION ---")
esri_tile_url = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/17/60730/93784"
esri_res = {
    "request_url": esri_tile_url,
    "request_time": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "classification": None,
    "http_status": None,
    "content_type": None,
    "bytes_received": 0
}

try:
    resp = requests.get(esri_tile_url, timeout=10, allow_redirects=False)
    esri_res["http_status"] = resp.status_code
    esri_res["content_type"] = resp.headers.get("Content-Type")
    esri_res["bytes_received"] = len(resp.content)
    if resp.status_code == 200 and "image" in str(esri_res["content_type"]).lower():
        esri_res["classification"] = "LIVE PASS"
        print(f"  Live Tile Request Success: HTTP {resp.status_code} ({esri_res['content_type']}, {len(resp.content)} bytes)")
    else:
        esri_res["classification"] = "LIVE FAIL"
        print(f"  Live Tile Request Failed: HTTP {resp.status_code}")
except Exception as e:
    esri_res["classification"] = "BLOCKED – NETWORK UNAVAILABLE"
    esri_res["error"] = str(e)
    print(f"  Network/DNS Blocked: {e}")

# Application service fallback verification
sat_analysis = satellite_service.analyze_field(13.0827, 77.5877, "Test Field", "Tomato")
esri_res["app_integration_status"] = "SUCCESS" if sat_analysis.get("has_vegetation") is not None else "FAILED"
esri_res["used_synthetic_fallback"] = (esri_res["classification"] != "LIVE PASS")
print(f"  Application integration: {esri_res['app_integration_status']} (Offline synthetic RGB proxy fallback used: {esri_res['used_synthetic_fallback']})")
report["audit_results"]["esri"] = esri_res

# ----------------------------------------------------------------------
# 10.6 Nominatim Verification
# ----------------------------------------------------------------------
print("\n--- [10.6] NOMINATIM REVERSE GEOCODING VERIFICATION ---")
nominatim_url = "https://nominatim.openstreetmap.org/reverse"
nom_params = {
    "format": "jsonv2",
    "lat": 13.0827,
    "lon": 77.5877,
    "zoom": 14,
    "addressdetails": 1
}
nom_headers = {
    "User-Agent": "CropHealthMonitor/1.0 (agri-audit@local.internal)"
}
nom_res = {
    "request_url": nominatim_url,
    "request_time": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "classification": None,
    "http_status": None
}

try:
    resp = requests.get(nominatim_url, params=nom_params, headers=nom_headers, timeout=5, allow_redirects=False)
    nom_res["http_status"] = resp.status_code
    if resp.status_code == 200:
        data = resp.json()
        display_name = data.get("display_name")
        nom_res["display_name"] = display_name
        nom_res["classification"] = "LIVE PASS"
        print(f"  Live Request Success: HTTP 200 | Address: {display_name[:60]}...")
    else:
        nom_res["classification"] = "LIVE FAIL"
        print(f"  Live Request Failed: HTTP {resp.status_code}")
except Exception as e:
    nom_res["classification"] = "BLOCKED – NETWORK UNAVAILABLE"
    nom_res["error"] = str(e)
    print(f"  Network/DNS Blocked: {e}")

report["audit_results"]["nominatim"] = nom_res

# ----------------------------------------------------------------------
# 10.7 OpenStreetMap Overpass Verification
# ----------------------------------------------------------------------
print("\n--- [10.7] OPENSTREETMAP OVERPASS LIVE VERIFICATION ---")
overpass_url = "https://overpass-api.de/api/interpreter"
overpass_query = """[out:json][timeout:10];
(
  node["shop"="agrarian"](13.0,77.5,13.2,77.7);
);
out body 5;"""
overpass_res = {
    "request_url": overpass_url,
    "request_time": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "classification": None,
    "http_status": None
}

try:
    resp = requests.post(
        overpass_url,
        data={"data": overpass_query},
        headers={"User-Agent": "CropHealthMonitor/1.0", "Content-Type": "application/x-www-form-urlencoded"},
        timeout=10,
        allow_redirects=False
    )
    overpass_res["http_status"] = resp.status_code
    if resp.status_code == 200:
        data = resp.json()
        elems = data.get("elements", [])
        overpass_res["elements_count"] = len(elems)
        overpass_res["classification"] = "LIVE PASS"
        print(f"  Live Overpass Success: HTTP 200 | Elements returned: {len(elems)}")
    else:
        overpass_res["classification"] = "LIVE FAIL"
        print(f"  Live Overpass Failed: HTTP {resp.status_code}")
except Exception as e:
    overpass_res["classification"] = "BLOCKED – NETWORK UNAVAILABLE"
    overpass_res["error"] = str(e)
    print(f"  Network/DNS Blocked: {e}")

# Application store locator fallback check
store_result = store_service.find_nearby_stores(13.0827, 77.5877, radius_km=25.0)
overpass_res["stores_found"] = store_result.get("total_found")
overpass_res["source_breakdown"] = {
    "verified_db": store_result.get("verified_count"),
    "osm": store_result.get("osm_count")
}
print(f"  Store Locator Result: total={store_result.get('total_found')}, verified_db={store_result.get('verified_count')}, osm={store_result.get('osm_count')}")
report["audit_results"]["overpass"] = overpass_res

# Write report to scratch
with open(os.path.join(BASE_DIR, "scratch", "step10_live_audit.json"), "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print("\n=================================================================")
print("STEP 10 AUDIT RUN COMPLETE.")
print("Results written to scratch/step10_live_audit.json")
print("=================================================================")

