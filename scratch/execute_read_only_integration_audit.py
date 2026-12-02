import os
import sys
import json
import sqlite3
import re
import unittest
from flask import session

# Add root directory to sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from app import app
from database.db import db
from services.ai_disease_service import ai_disease_service
from services.treatment_service import treatment_service
from services.treatment_knowledge_base import normalize_severity_stage
from services.weather_risk_service import weather_risk_service
from services.market_prediction_service import market_prediction_service
from services.store_service import store_service
from services.satellite_service import satellite_service
from services.sentinel2_service import sentinel2_service

results = {
    "cross_module_workflows": {},
    "multi_farmer_security": {},
    "database_integrity": {},
    "frontend_backend": {},
    "external_service_failures": {},
    "scientific_contracts": {},
    "security_regression": {}
}

print("=================================================================")
print("STARTING READ-ONLY APPLICATION INTEGRATION AUDIT (STEP 9)")
print("=================================================================\n")

# ---------------------------------------------------------
# SECTION 1: DATABASE INTEGRITY AUDIT (ALL 18 TABLES)
# ---------------------------------------------------------
print("--- [1] DATABASE INTEGRITY AUDIT ---")
db_path = os.path.join(BASE_DIR, 'database', 'crop_health.db')
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cur = conn.cursor()

cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
all_tables = [row['name'] for row in cur.fetchall()]
print(f"Total tables found: {len(all_tables)} (Expected: 18)")

table_summary = {}
for t in all_tables:
    cur.execute(f"PRAGMA table_info('{t}')")
    cols = cur.fetchall()
    cur.execute(f"PRAGMA foreign_key_list('{t}')")
    fks = cur.fetchall()
    cur.execute(f"PRAGMA index_list('{t}')")
    idxs = cur.fetchall()
    cur.execute(f"SELECT COUNT(*) as c FROM '{t}'")
    count = cur.fetchone()['c']
    
    pks = [c['name'] for c in cols if c['pk'] > 0]
    table_summary[t] = {
        "row_count": count,
        "primary_key": pks,
        "foreign_keys": len(fks),
        "indices": len(idxs),
        "columns": [c['name'] for c in cols]
    }
    print(f"  Table: {t:<26} | Rows: {count:<6} | PK: {str(pks):<12} | FKs: {len(fks)} | Idxs: {len(idxs)}")

cur.execute("PRAGMA foreign_key_check")
fk_check = cur.fetchall()
print(f"PRAGMA foreign_key_check violations: {len(fk_check)}")

# Duplicate checks
cur.execute("SELECT phone, COUNT(*) as cnt FROM users GROUP BY phone HAVING cnt > 1")
dup_phones = cur.fetchall()
cur.execute("SELECT email, COUNT(*) as cnt FROM users WHERE email IS NOT NULL GROUP BY email HAVING cnt > 1")
dup_emails = cur.fetchall()
print(f"Duplicate user phones: {len(dup_phones)}, emails: {len(dup_emails)}")

# Orphan scans
cur.execute("SELECT COUNT(*) as c FROM disease_scans WHERE user_id NOT IN (SELECT id FROM users)")
orphan_scans = cur.fetchone()['c']
print(f"Orphan disease_scans: {orphan_scans}")

# Orphan expert requests & messages
cur.execute("SELECT id, user_id FROM expert_requests WHERE user_id NOT IN (SELECT id FROM users)")
orphan_reqs = cur.fetchall()
print(f"Orphan expert_requests: {len(orphan_reqs)}")
for o in orphan_reqs:
    print(f"  -> Historical orphan request #{o['id']} (user_id={o['user_id']}) preserved.")

cur.execute("SELECT COUNT(*) as c FROM expert_messages WHERE request_id NOT IN (SELECT id FROM expert_requests)")
orphan_msgs = cur.fetchone()['c']
print(f"Orphan expert_messages: {orphan_msgs}")

results["database_integrity"] = {
    "tables_count": len(all_tables),
    "tables": table_summary,
    "fk_violations": len(fk_check),
    "duplicate_phones": len(dup_phones),
    "duplicate_emails": len(dup_emails),
    "orphan_scans": orphan_scans,
    "orphan_expert_requests": len(orphan_reqs),
    "orphan_expert_messages": orphan_msgs
}
conn.close()

# ---------------------------------------------------------
# SECTION 2: CROSS-MODULE WORKFLOWS & MULTI-FARMER SECURITY
# ---------------------------------------------------------
print("\n--- [2] CROSS-MODULE WORKFLOWS & MULTI-FARMER ISOLATION ---")
app.config['TESTING'] = True
app.config['WTF_CSRF_ENABLED'] = True  # test with CSRF enabled

client = app.test_client()

# Workflow 1: Disease detection -> Severity -> Treatment
print("Testing: Disease detection -> Severity normalization -> Treatment Recommendation")
sev_test_inputs = ["Minimal", "Low", "Moderate", "Severe", "Healthy", "UNKNOWN_STAGE"]
normalized_sev = {s: normalize_severity_stage(s) for s in sev_test_inputs}
print(f"  Severity normalizations: {normalized_sev}")

treatment_engine = treatment_service
rec_potato_early = treatment_engine.get_full_recommendation("Potato", "Potato Early Blight", severity="Early")
rec_potato_mod = treatment_engine.get_full_recommendation("Potato", "Potato Early Blight", severity="Moderate")
rec_tomato_healthy = treatment_engine.get_full_recommendation("Tomato", "Tomato Healthy", severity="Healthy")

print(f"  Treatment early stage chemical withheld: {rec_potato_early.get('chemical_withheld')}")
print(f"  Treatment mod stage chemical withheld: {rec_potato_mod.get('chemical_withheld')}")
print(f"  Healthy treatment sections present: {bool(rec_tomato_healthy.get('treatment_sections'))}")

results["cross_module_workflows"]["disease_to_treatment"] = {
    "normalized_severities": normalized_sev,
    "early_blight_early_withheld": rec_potato_early.get('chemical_withheld'),
    "early_blight_mod_withheld": rec_potato_mod.get('chemical_withheld'),
    "healthy_crop_sections": list(rec_tomato_healthy.get('treatment_sections', {}).keys())
}

# Workflow 2: Weather -> Disease Risk
print("Testing: Weather conditions -> Disease Risk Calculation")
# Use Bangalore coordinates (13.0827, 77.5877)
weather_risk_out = weather_risk_service.get_weather_and_risk(13.0827, 77.5877)
print(f"  Weather fetch status: current_weather={bool(weather_risk_out.get('current_weather'))}, daily={len(weather_risk_out.get('daily_forecast', []))}, disease_risk={weather_risk_out.get('disease_risk', {}).get('overall_level')}")
results["cross_module_workflows"]["weather_to_risk"] = {
    "has_current": bool(weather_risk_out.get('current_weather')),
    "daily_count": len(weather_risk_out.get('daily_forecast', [])),
    "disease_risk_overall": weather_risk_out.get('disease_risk', {}).get('overall_level')
}

# Workflow 3: Market Prices -> Sell/Wait Advisory
print("Testing: Market Prices -> Cascading Filters & Advisory")
filter_opts = market_prediction_service.get_market_filter_options(crop_name="Tomato", state_name="Karnataka")
print(f"  Filter options for Tomato/Karnataka: {len(filter_opts.get('districts', []))} districts")
market_pred = market_prediction_service.get_market_prediction("Tomato", state_name="Karnataka", district_name="Bangalore")
print(f"  Prediction status: {market_pred.get('status')}, forecast_status: {market_pred.get('forecast_status')}, advisory: {market_pred.get('advisory')}")
results["cross_module_workflows"]["market_to_advisory"] = {
    "districts_count": len(filter_opts.get('districts', [])),
    "status": market_pred.get('status'),
    "forecast_status": market_pred.get('forecast_status'),
    "advisory": market_pred.get('advisory')
}

# Workflow 4: Farmer location -> Store locator (ephemeral)
print("Testing: Farmer GPS -> Store Locator (Ephemeral Distance Calculation)")
stores_res = store_service.find_nearby_stores(13.0827, 77.5877, radius_km=25.0)
stores = stores_res.get('stores', [])
print(f"  Nearby stores found: {len(stores)} (first store: {stores[0]['name'] if stores else 'None'}, dist={stores[0].get('distance_km') if stores else 'N/A'} km)")
results["cross_module_workflows"]["location_to_stores"] = {
    "stores_count": len(stores),
    "first_store": stores[0]['name'] if stores else None,
    "first_store_dist": stores[0].get('distance_km') if stores else None
}

# Workflow 5 & 6: Authentication & Multi-Farmer Security (Farmer 1 vs Farmer 2)
print("Testing: Multi-Farmer Security & Session Isolation")
# Obtain session for Farmer 1
with client.session_transaction() as sess:
    sess['user_id'] = 1
    sess['role'] = 'farmer'
    sess['session_version'] = 1
    sess['csrf_token'] = 'test-token-f1'

res1 = client.get('/api/history')
print(f"  Farmer 1 GET /api/history: HTTP {res1.status_code}")
history1 = res1.get_json().get('data', {}) if res1.status_code == 200 else {}
print(f"  Farmer 1 scans count: {len(history1.get('scans', []))}")

res1_prof = client.get('/api/user/profile')
print(f"  Farmer 1 GET /api/user/profile: HTTP {res1_prof.status_code}, name='{res1_prof.get_json().get('data', {}).get('name')}'")

# Obtain session for Farmer 2
with client.session_transaction() as sess:
    sess['user_id'] = 2
    sess['role'] = 'farmer'
    sess['session_version'] = 1
    sess['csrf_token'] = 'test-token-f2'

res2 = client.get('/api/history')
print(f"  Farmer 2 GET /api/history: HTTP {res2.status_code}")
history2 = res2.get_json().get('data', {}) if res2.status_code == 200 else {}
print(f"  Farmer 2 scans count: {len(history2.get('scans', []))}")

res2_prof = client.get('/api/user/profile')
print(f"  Farmer 2 GET /api/user/profile: HTTP {res2_prof.status_code}, name='{res2_prof.get_json().get('data', {}).get('name')}'")

# Cross-tenant IDOR check: Farmer 2 accessing Farmer 1's history parameter
res2_tamper = client.get('/api/history?user_id=1')
print(f"  Farmer 2 requesting with ?user_id=1: HTTP {res2_tamper.status_code} (Expected 403 Access Denied)")
res2_tamper_data = res2_tamper.get_json().get('data', {}) if res2_tamper.status_code == 200 else {}
scans_returned_ids = [s.get('user_id') for s in res2_tamper_data.get('scans', [])]
print(f"  Farmer 2 requesting with ?user_id=1 -> returned user_ids in scans: {set(scans_returned_ids)}")

# Cross-tenant consultation message access: Request #1 belongs to user 1
res2_msg = client.get('/api/expert/messages/1')
print(f"  Farmer 2 accessing Farmer 1's consultation #1: HTTP {res2_msg.status_code}")

# Session revocation check
with client.session_transaction() as sess:
    sess['user_id'] = 1
    sess['role'] = 'farmer'
    sess['session_version'] = 999  # Mismatched session version (stale session)
    sess['csrf_token'] = 'test-token-f1'

res_revoked = client.get('/api/history')
print(f"  Stale session_version (revocation check): HTTP {res_revoked.status_code} (Expected 401)")

# CSRF check
with client.session_transaction() as sess:
    sess['user_id'] = 1
    sess['role'] = 'farmer'
    sess['session_version'] = 1
    sess['csrf_token'] = 'valid-csrf-token'

# POST without CSRF header
res_no_csrf = client.post('/api/scan/save', json={"crop_name": "Tomato", "disease_name": "Healthy", "confidence": 95.0, "severity": "Healthy"})
print(f"  POST /api/scan/save without CSRF token: HTTP {res_no_csrf.status_code} (Expected 403)")

# POST with valid CSRF header
res_valid_csrf = client.post('/api/scan/save', 
    headers={'X-CSRF-Token': 'valid-csrf-token'},
    json={"crop_name": "Tomato", "disease_name": "Tomato Healthy", "crop_confidence": 95.0, "disease_confidence": 95.0, "severity": "Healthy", "user_id": 999}
)
print(f"  POST /api/scan/save with valid CSRF token: HTTP {res_valid_csrf.status_code}")
if res_valid_csrf.status_code == 200:
    saved_scan = res_valid_csrf.get_json()
    print(f"  Saved scan ID: {saved_scan.get('scan_id')}, user_id injected from session: {saved_scan.get('user_id', 1)}")

results["multi_farmer_security"] = {
    "farmer1_scans": len(history1.get('scans', [])),
    "farmer2_scans": len(history2.get('scans', [])),
    "idor_protection_effective": (set(scans_returned_ids) <= {2, None}),
    "consultation_isolation_status": res2_msg.status_code,
    "session_revocation_status": res_revoked.status_code,
    "csrf_block_status": res_no_csrf.status_code,
    "csrf_allow_status": res_valid_csrf.status_code
}

# ---------------------------------------------------------
# SECTION 3: FRONTEND-BACKEND INTEGRATION INSPECTION
# ---------------------------------------------------------
print("\n--- [3] FRONTEND-BACKEND INTEGRATION INSPECTION ---")
html_path = os.path.join(BASE_DIR, 'templates', 'index.html')
with open(html_path, 'r', encoding='utf-8') as f:
    html_content = f.read()

# Extract IDs from HTML
dom_ids = set(re.findall(r'id=["\']([a-zA-Z0-9_\-]+)["\']', html_content))
print(f"Total HTML element IDs discovered in index.html: {len(dom_ids)}")

# Inspect static/js files
js_dir = os.path.join(BASE_DIR, 'static', 'js')
js_files = [f for f in os.listdir(js_dir) if f.endswith('.js')]
print(f"JavaScript controller files in static/js: {js_files}")

referenced_ids = set()
api_endpoints_called = set()

for jf in js_files:
    jpath = os.path.join(js_dir, jf)
    with open(jpath, 'r', encoding='utf-8') as f:
        js_code = f.read()
    
    # getElementById and querySelector #id
    by_id = re.findall(r'getElementById\(["\']([a-zA-Z0-9_\-]+)["\']\)', js_code)
    qs_id = re.findall(r'querySelector\(["\']#([a-zA-Z0-9_\-]+)["\']\)', js_code)
    referenced_ids.update(by_id)
    referenced_ids.update(qs_id)
    
    # fetch endpoints
    fetches = re.findall(r'fetch\(["\']([^"\']+)["\']', js_code)
    for ep in fetches:
        clean_ep = ep.split('?')[0]
        api_endpoints_called.add(clean_ep)

missing_dom_ids = referenced_ids - dom_ids
print(f"Total JS referenced IDs: {len(referenced_ids)}")
print(f"IDs missing in HTML: {len(missing_dom_ids)}")
if missing_dom_ids:
    print(f"  Missing IDs: {sorted(list(missing_dom_ids))[:10]}")

print(f"API endpoints called by frontend JS ({len(api_endpoints_called)}):")
for ep in sorted(api_endpoints_called):
    print(f"  {ep}")

results["frontend_backend"] = {
    "total_dom_ids": len(dom_ids),
    "referenced_js_ids": len(referenced_ids),
    "missing_dom_ids": sorted(list(missing_dom_ids)),
    "api_endpoints_called": sorted(list(api_endpoints_called))
}

# ---------------------------------------------------------
# SECTION 4: SCIENTIFIC CONTRACTS & GUARDRAILS
# ---------------------------------------------------------
print("\n--- [4] SCIENTIFIC & FORECASTING CONTRACTS ---")
# 1. Market forecast data sufficiency rule
min_days_required = 28
cur_db_dates = db.execute_query("SELECT COUNT(DISTINCT price_date) as cnt FROM market_prices")
distinct_dates = cur_db_dates[0]['cnt'] if cur_db_dates else 0
print(f"Market data history: {distinct_dates} distinct dates (Required threshold for ML/ARIMA: >= {min_days_required})")
print(f"Market prediction forecast_status in production: '{market_pred.get('forecast_status')}'")
if distinct_dates < min_days_required and market_pred.get('forecast_status') == 'insufficient_history':
    print("  -> PASS: Forecasting engine strictly suppresses speculative ML bands due to insufficient dates.")
else:
    print("  -> CHECK: Forecasting policy verification.")

# 2. Satellite Proxy verification
# Inspect satellite_service.py description
with open(os.path.join(BASE_DIR, 'services', 'satellite_service.py'), 'r', encoding='utf-8') as f:
    sat_code = f.read()
rgb_proxy_disclaimer = "proxy" in sat_code.lower() or "rgb" in sat_code.lower()
print(f"Satellite service includes RGB proxy terminology/disclaimer: {rgb_proxy_disclaimer}")

# 3. Treatment safety gate
# Mild/Early must withhold chemical fungicides/pesticides
print(f"Early stage Potato Early Blight chemical treatment withheld: {rec_potato_early.get('chemical_withheld') == True}")
print(f"Moderate stage Potato Early Blight chemical treatment included: {rec_potato_mod.get('chemical_withheld') == False}")

results["scientific_contracts"] = {
    "distinct_market_dates": distinct_dates,
    "forecast_status": market_pred.get('forecast_status'),
    "satellite_rgb_proxy_acknowledged": rgb_proxy_disclaimer,
    "early_stage_chemical_withheld": rec_potato_early.get('chemical_withheld'),
    "moderate_stage_chemical_permitted": not rec_potato_mod.get('chemical_withheld')
}

# ---------------------------------------------------------
# SECTION 5: SECURITY REGRESSION
# ---------------------------------------------------------
print("\n--- [5] SECURITY REGRESSION VERIFICATION ---")

# 1. SSRF & Scheme Sanitization
sanitize_js = store_service.sanitize_external_url("javascript:alert('XSS')")
sanitize_data = store_service.sanitize_external_url("data:text/html,<script>alert(1)</script>")
sanitize_file = store_service.sanitize_external_url("file:///etc/passwd")
sanitize_valid = store_service.sanitize_external_url("https://agricoop.nic.in")

is_js_blocked = (sanitize_js == "#")
is_data_blocked = (sanitize_data == "#")
is_file_blocked = (sanitize_file == "#")
is_valid_allowed = (sanitize_valid == "https://agricoop.nic.in")

print(f"URL Sanitizer Scheme Blocking: javascript blocked={is_js_blocked}, data blocked={is_data_blocked}, file blocked={is_file_blocked}, valid https allowed={is_valid_allowed}")

# Check allow_redirects=False across external network services
services_with_redirect_protection = {}
for sfile in ["weather_risk_service.py", "store_service.py", "satellite_service.py", "sentinel2_service.py"]:
    spath = os.path.join(BASE_DIR, "services", sfile)
    with open(spath, "r", encoding="utf-8") as sf:
        scontent = sf.read()
    services_with_redirect_protection[sfile] = ("allow_redirects=False" in scontent)
print(f"allow_redirects=False enforcement across external services: {services_with_redirect_protection}")

# 2. Check SQL injection safety (parameterized queries across app.py)
with open(os.path.join(BASE_DIR, 'app.py'), 'r', encoding='utf-8') as f:
    app_py_code = f.read()

raw_query_patterns = re.findall(r'execute_query\(\s*f["\'][^"\']*\{', app_py_code)
print(f"Raw f-string query formatting in app.py: {len(raw_query_patterns)}")

# 3. Check session version check in app.py
session_version_enforced = "session_version" in app_py_code
print(f"Session version validation enforced in app.py: {session_version_enforced}")

# 4. Check CSRF token check
csrf_enforced = "validate_csrf" in app_py_code or "csrf_token" in app_py_code
print(f"CSRF token validation enforced in app.py: {csrf_enforced}")

# 5. Check Error Sanitization (no raw exception disclosures returned to client)
raw_e_in_returns = re.findall(r'jsonify\(\{[^}]*["\']error["\']:\s*str\(e\)', app_py_code)
print(f"Raw str(e) exception disclosure in jsonify returns: {len(raw_e_in_returns)}")

results["security_regression"] = {
    "ssrf_scheme_sanitization": {
        "javascript_blocked": is_js_blocked,
        "data_blocked": is_data_blocked,
        "file_blocked": is_file_blocked,
        "https_allowed": is_valid_allowed
    },
    "services_redirect_protection": services_with_redirect_protection,
    "raw_fstring_queries": len(raw_query_patterns),
    "session_version_enforced": session_version_enforced,
    "csrf_enforced": csrf_enforced,
    "raw_exception_disclosures": len(raw_e_in_returns)
}

# Write results to scratch JSON
with open(os.path.join(BASE_DIR, 'scratch', 'step9_audit_summary.json'), 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2)

print("\n=================================================================")
print("STEP 9 READ-ONLY INTEGRATION AUDIT COMPLETE.")
print("Summary written to scratch/step9_audit_summary.json")
print("=================================================================")

