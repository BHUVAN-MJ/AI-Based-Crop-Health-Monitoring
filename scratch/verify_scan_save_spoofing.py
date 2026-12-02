import sqlite3
import os
import sys
import json

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from app import app
from database.db import db

print("=== ISSUE 2: CONTROLLED SCAN-SAVE USER-ID SPOOFING TEST ===")

# Count scans before test
before_counts = db.execute_query("SELECT user_id, COUNT(*) as cnt FROM disease_scans GROUP BY user_id")
print(f"Scans in database before test: {dict([(r['user_id'], r['cnt']) for r in before_counts])}")

app.config['TESTING'] = True
client = app.test_client()

# We will record the scan IDs created and delete ONLY those test scan IDs afterwards to leave the DB completely pristine.
test_created_scan_ids = []

try:
    # -------------------------------------------------------------
    # Test Case 1: Session user_id = 1, Client claims user_id = 999
    # -------------------------------------------------------------
    with client.session_transaction() as sess:
        sess['user_id'] = 1
        sess['role'] = 'farmer'
        sess['session_version'] = 1
        sess['csrf_token'] = 'token-spoof-test-1'

    payload_1 = {
        "user_id": 999,  # Deliberately spoofed client ID
        "crop_name": "Tomato",
        "crop_confidence": 94.5,
        "disease_name": "Tomato Early Blight",
        "disease_confidence": 91.2,
        "severity_level": "Moderate",
        "affected_area_percent": 15.0
    }

    res1 = client.post(
        '/api/scan/save',
        headers={'X-CSRF-Token': 'token-spoof-test-1'},
        json=payload_1
    )
    data1 = res1.get_json()
    scan_id_1 = data1.get('data', {}).get('scan_id')
    test_created_scan_ids.append(scan_id_1)

    # Check the database record
    stored_row_1 = db.execute_query(
        "SELECT id, user_id, crop_name, disease_name, severity_level FROM disease_scans WHERE id = %s",
        (scan_id_1,), fetch_one=True
    )

    print(f"\n[Session 1 Test]")
    print(f"  Authenticated session user_id : 1")
    print(f"  Client-submitted user_id      : {payload_1['user_id']}")
    print(f"  HTTP response status code     : {res1.status_code}")
    print(f"  Database-stored scan ID       : {scan_id_1}")
    print(f"  Database-stored user_id       : {stored_row_1['user_id']}")
    print(f"  Does DB user_id match session?: {stored_row_1['user_id'] == 1}")
    print(f"  Was spoofed user_id ignored?  : {stored_row_1['user_id'] != payload_1['user_id']}")

    # -------------------------------------------------------------
    # Test Case 2: Session user_id = 2, Client claims user_id = 1
    # -------------------------------------------------------------
    with client.session_transaction() as sess:
        sess['user_id'] = 2
        sess['role'] = 'farmer'
        sess['session_version'] = 1
        sess['csrf_token'] = 'token-spoof-test-2'

    payload_2 = {
        "user_id": 1,  # Deliberately spoofed client ID attempting to inject into Farmer 1
        "crop_name": "Potato",
        "crop_confidence": 88.0,
        "disease_name": "Potato Late Blight",
        "disease_confidence": 89.5,
        "severity_level": "Severe",
        "affected_area_percent": 35.0
    }

    res2 = client.post(
        '/api/scan/save',
        headers={'X-CSRF-Token': 'token-spoof-test-2'},
        json=payload_2
    )
    data2 = res2.get_json()
    scan_id_2 = data2.get('data', {}).get('scan_id')
    test_created_scan_ids.append(scan_id_2)

    # Check the database record
    stored_row_2 = db.execute_query(
        "SELECT id, user_id, crop_name, disease_name, severity_level FROM disease_scans WHERE id = %s",
        (scan_id_2,), fetch_one=True
    )

    print(f"\n[Session 2 Test]")
    print(f"  Authenticated session user_id : 2")
    print(f"  Client-submitted user_id      : {payload_2['user_id']}")
    print(f"  HTTP response status code     : {res2.status_code}")
    print(f"  Database-stored scan ID       : {scan_id_2}")
    print(f"  Database-stored user_id       : {stored_row_2['user_id']}")
    print(f"  Does DB user_id match session?: {stored_row_2['user_id'] == 2}")
    print(f"  Was spoofed user_id ignored?  : {stored_row_2['user_id'] != payload_2['user_id']}")

    # -------------------------------------------------------------
    # Verification of Scan Isolation on Retrieval
    # -------------------------------------------------------------
    # Check Farmer 1 history: does it contain scan_id_2 (created by session 2)?
    with client.session_transaction() as sess:
        sess['user_id'] = 1
        sess['role'] = 'farmer'
        sess['session_version'] = 1

    f1_history = client.get('/api/history').get_json().get('data', {}).get('scans', [])
    f1_scan_ids = [s['id'] for s in f1_history]
    print(f"\n[Retrieval Isolation Check]")
    print(f"  Farmer 1 retrieved scan IDs contains scan {scan_id_1} (own scan)?     : {scan_id_1 in f1_scan_ids}")
    print(f"  Farmer 1 retrieved scan IDs contains scan {scan_id_2} (Farmer 2 scan)?: {scan_id_2 in f1_scan_ids}")

    # Check Farmer 2 history: does it contain scan_id_1 (created by session 1)?
    with client.session_transaction() as sess:
        sess['user_id'] = 2
        sess['role'] = 'farmer'
        sess['session_version'] = 1

    f2_history = client.get('/api/history').get_json().get('data', {}).get('scans', [])
    f2_scan_ids = [s['id'] for s in f2_history]
    print(f"  Farmer 2 retrieved scan IDs contains scan {scan_id_2} (own scan)?     : {scan_id_2 in f2_scan_ids}")
    print(f"  Farmer 2 retrieved scan IDs contains scan {scan_id_1} (Farmer 1 scan)?: {scan_id_1 in f2_scan_ids}")

finally:
    # Clean up the 2 test scans immediately to maintain complete database preservation
    for sid in test_created_scan_ids:
        if sid:
            db.execute_query("DELETE FROM disease_scans WHERE id = %s", (sid,), commit=True)
    print(f"\nCleaned up test scan records: {test_created_scan_ids}. Production database is completely restored.")
    after_counts = db.execute_query("SELECT user_id, COUNT(*) as cnt FROM disease_scans GROUP BY user_id")
    print(f"Scans in database after cleanup: {dict([(r['user_id'], r['cnt']) for r in after_counts])}")
