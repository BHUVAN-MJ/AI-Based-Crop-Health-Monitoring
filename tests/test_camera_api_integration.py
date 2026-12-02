import unittest
import json
import base64
from unittest.mock import patch
import numpy as np
import cv2
from app import app
from database.db import db
from tests.test_db_isolation import create_isolated_test_db, cleanup_isolated_test_db


class TestCameraAPIIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_dir, cls.test_db_path, cls.real_db_path = create_isolated_test_db(prefix="test_camera_api_")

    @classmethod
    def tearDownClass(cls):
        cleanup_isolated_test_db(cls.temp_dir, cls.real_db_path)

    def setUp(self):
        self.client = app.test_client()

        # Synthetic green leaf image with lesions
        img = np.zeros((200, 200, 3), dtype=np.uint8)
        img[30:170, 30:170] = [45, 150, 40]
        img[60:90, 60:90] = [20, 180, 210]
        _, buffer = cv2.imencode('.jpg', img)
        self.sample_leaf_b64 = "data:image/jpeg;base64," + base64.b64encode(buffer).decode('utf-8')

    def _get_csrf_token(self):
        resp = self.client.get("/api/csrf-token")
        return resp.get_json()["csrf_token"]

    def _authenticate_farmer(self, user_id=1):
        """Sets up authenticated session and returns valid CSRF token."""
        csrf = self._get_csrf_token()
        with self.client.session_transaction() as sess:
            sess["user_id"] = user_id
            sess["user_role"] = "farmer"
            sess["session_version"] = 1
            sess["csrf_token"] = csrf
        return csrf

    # =========================================================================
    # 1. CAMERA LEAF DETECTION ENDPOINT TESTS
    # =========================================================================
    def test_api_detect_missing_image_returns_400(self):
        resp = self.client.post("/api/camera/detect", json={})
        self.assertEqual(resp.status_code, 400)
        data = resp.get_json()
        self.assertFalse(data["success"])
        self.assertIn("No image data", data["error"])

    def test_api_detect_unsupported_crop(self):
        resp = self.client.post("/api/camera/detect", json={
            "image": self.sample_leaf_b64,
            "manual_crop": "Rice (Paddy)"
        })
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["data"]["status"], "unsupported_crop")
        self.assertIsNone(data["data"]["is_healthy"])
        self.assertTrue(data["data"]["chemical_withheld"])

    def test_api_detect_success(self):
        resp = self.client.post("/api/camera/detect", json={
            "image": self.sample_leaf_b64,
            "manual_crop": "Tomato"
        })
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertIn("status", data["data"])
        self.assertIn("plant_detected", data["data"])
        self.assertTrue(data["data"]["plant_detected"])

    # =========================================================================
    # 2. SCAN SAVE AUTHENTICATION & SECURITY TESTS
    # =========================================================================
    def test_scan_save_unauthenticated_rejected_401(self):
        """Unauthenticated scan-save request is strictly rejected with 401 without saving to DB."""
        initial_count = db.execute_query("SELECT COUNT(*) as cnt FROM disease_scans", fetch_one=True)["cnt"]
        csrf = self._get_csrf_token()
        payload = {
            "user_id": 1,
            "crop_name": "Tomato",
            "disease_name": "Tomato Early Blight",
            "disease_confidence": 92.5,
            "severity_level": "Moderate",
            "affected_area_percent": 18.5
        }
        resp = self.client.post("/api/scan/save", json=payload, headers={"X-CSRFToken": csrf})
        self.assertEqual(resp.status_code, 401)
        data = resp.get_json()
        self.assertFalse(data["success"])
        self.assertIn("Authentication required", data["error"])

        # Verify no database record was created
        final_count = db.execute_query("SELECT COUNT(*) as cnt FROM disease_scans", fetch_one=True)["cnt"]
        self.assertEqual(final_count, initial_count)

    def test_scan_save_missing_csrf_rejected_403(self):
        """Authenticated request missing valid CSRF token is rejected with 403."""
        self._authenticate_farmer(user_id=1)
        payload = {
            "crop_name": "Tomato",
            "disease_name": "Tomato Early Blight",
            "disease_confidence": 92.5,
            "severity_level": "Moderate",
            "affected_area_percent": 18.5
        }
        # Omit CSRF header
        resp = self.client.post("/api/scan/save", json=payload)
        self.assertEqual(resp.status_code, 403)
        data = resp.get_json()
        self.assertFalse(data["success"])
        self.assertIn("CSRF", data["error"])

    def test_scan_save_client_supplied_user_id_cannot_override_session(self):
        """Client-supplied user_id in JSON body cannot override authenticated session user_id."""
        csrf = self._authenticate_farmer(user_id=1)
        # Malicious payload attempts to save under user_id=2
        payload = {
            "user_id": 2,
            "crop_name": "Tomato",
            "disease_name": "Tomato Early Blight",
            "disease_confidence": 91.0,
            "severity_level": "Moderate",
            "affected_area_percent": 14.0
        }
        resp = self.client.post("/api/scan/save", json=payload, headers={"X-CSRFToken": csrf})
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        scan_id = data["data"]["scan_id"]

        # Verify row is strictly bound to session user_id (1), NOT client payload user_id (2)
        row = db.execute_query("SELECT user_id FROM disease_scans WHERE id = %s", (scan_id,), fetch_one=True)
        self.assertEqual(row["user_id"], 1)

    def test_scan_save_farmer_data_isolation_two_accounts(self):
        """Two distinct farmers save scans; each is isolated to their respective session."""
        # Farmer 1 saves a scan
        csrf1 = self._authenticate_farmer(user_id=1)
        resp1 = self.client.post("/api/scan/save", json={
            "crop_name": "Tomato",
            "disease_name": "Tomato Late Blight",
            "disease_confidence": 95.0,
            "severity_level": "Severe",
            "affected_area_percent": 40.0
        }, headers={"X-CSRFToken": csrf1})
        self.assertEqual(resp1.status_code, 200)
        scan1_id = resp1.get_json()["data"]["scan_id"]

        # Farmer 2 saves a scan while attempting to inject user_id=1
        csrf2 = self._authenticate_farmer(user_id=2)
        resp2 = self.client.post("/api/scan/save", json={
            "user_id": 1,  # Attempted cross-tenant spoofing
            "crop_name": "Potato",
            "disease_name": "Potato Late Blight",
            "disease_confidence": 88.0,
            "severity_level": "Early",
            "affected_area_percent": 5.0
        }, headers={"X-CSRFToken": csrf2})
        self.assertEqual(resp2.status_code, 200)
        scan2_id = resp2.get_json()["data"]["scan_id"]

        # Confirm strict isolation in database
        row1 = db.execute_query("SELECT user_id FROM disease_scans WHERE id = %s", (scan1_id,), fetch_one=True)
        row2 = db.execute_query("SELECT user_id FROM disease_scans WHERE id = %s", (scan2_id,), fetch_one=True)
        self.assertEqual(row1["user_id"], 1)
        self.assertEqual(row2["user_id"], 2)

    def test_scan_save_internal_database_error_does_not_expose_raw_details(self):
        """Internal database exceptions return a generic error message without exposing SQL or paths."""
        csrf = self._authenticate_farmer(user_id=1)
        payload = {
            "crop_name": "Tomato",
            "disease_name": "Tomato Early Blight",
            "disease_confidence": 92.5,
            "severity_level": "Moderate",
            "affected_area_percent": 18.5
        }
        orig_execute = db.execute_query

        def failing_insert(query, *args, **kwargs):
            if "INSERT INTO disease_scans" in str(query):
                raise RuntimeError("CRITICAL: SQLite /secret/db.sqlite failure on INSERT INTO disease_scans")
            return orig_execute(query, *args, **kwargs)

        with patch.object(db, "execute_query", side_effect=failing_insert):
            resp = self.client.post("/api/scan/save", json=payload, headers={"X-CSRFToken": csrf})
            self.assertEqual(resp.status_code, 500)
            data = resp.get_json()
            self.assertFalse(data["success"])
            self.assertEqual(data["error"], "An internal server error occurred while saving the scan record.")
            # Verify sensitive details are not leaked
            self.assertNotIn("SQLite", data["error"])
            self.assertNotIn("/secret", data["error"])
            self.assertNotIn("INSERT", data["error"])

    # =========================================================================
    # 3. SEVERITY NORMALIZATION CONTRACT TESTS
    # =========================================================================
    def test_save_scan_severity_minimal_and_low_normalized_to_early(self):
        """Minimal and Low severity levels must be normalized to Early in DB and API response."""
        csrf = self._authenticate_farmer(user_id=1)
        for raw_val in ["Minimal", "Low"]:
            payload = {
                "crop_name": "Tomato",
                "disease_name": "Tomato Early Blight",
                "disease_confidence": 88.0,
                "severity_level": raw_val,
                "affected_area_percent": 2.5 if raw_val == "Minimal" else 8.0
            }
            resp = self.client.post("/api/scan/save", json=payload, headers={"X-CSRFToken": csrf})
            self.assertEqual(resp.status_code, 200)
            data = resp.get_json()
            self.assertTrue(data["success"])
            self.assertEqual(data["data"]["severity_level"], "Early")

            scan_id = data["data"]["scan_id"]
            row = db.execute_query("SELECT severity_level FROM disease_scans WHERE id = %s", (scan_id,), fetch_one=True)
            self.assertEqual(row["severity_level"], "Early")
            self.assertEqual(row["severity_level"], data["data"]["severity_level"])

    def test_save_scan_severity_moderate_and_severe_retained(self):
        """Moderate and Severe severity levels must be saved canonically and match API response."""
        csrf = self._authenticate_farmer(user_id=1)
        for raw_val in ["Moderate", "Severe"]:
            payload = {
                "crop_name": "Tomato",
                "disease_name": "Tomato Late Blight",
                "disease_confidence": 95.0,
                "severity_level": raw_val,
                "affected_area_percent": 22.0 if raw_val == "Moderate" else 48.0
            }
            resp = self.client.post("/api/scan/save", json=payload, headers={"X-CSRFToken": csrf})
            self.assertEqual(resp.status_code, 200)
            data = resp.get_json()
            self.assertTrue(data["success"])
            self.assertEqual(data["data"]["severity_level"], raw_val)

            scan_id = data["data"]["scan_id"]
            row = db.execute_query("SELECT severity_level FROM disease_scans WHERE id = %s", (scan_id,), fetch_one=True)
            self.assertEqual(row["severity_level"], raw_val)
            self.assertEqual(row["severity_level"], data["data"]["severity_level"])

    def test_save_scan_severity_healthy(self):
        """Healthy severity level must be saved canonically as Healthy."""
        csrf = self._authenticate_farmer(user_id=1)
        payload = {
            "crop_name": "Tomato",
            "disease_name": "Tomato Healthy",
            "disease_confidence": 99.0,
            "severity_level": "Healthy",
            "affected_area_percent": 0.0
        }
        resp = self.client.post("/api/scan/save", json=payload, headers={"X-CSRFToken": csrf})
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["data"]["severity_level"], "Healthy")

        scan_id = data["data"]["scan_id"]
        row = db.execute_query("SELECT severity_level FROM disease_scans WHERE id = %s", (scan_id,), fetch_one=True)
        self.assertEqual(row["severity_level"], "Healthy")
        self.assertEqual(row["severity_level"], data["data"]["severity_level"])

    def test_save_scan_severity_invalid_and_missing_fallback(self):
        """Invalid or missing severity inputs must safely fallback to Moderate without error."""
        csrf = self._authenticate_farmer(user_id=1)
        for invalid_val in [None, "", "UnsupportedGarbageLevel", "XYZ"]:
            payload = {
                "crop_name": "Potato",
                "disease_name": "Potato Early Blight",
                "disease_confidence": 80.0,
                "affected_area_percent": 15.0
            }
            if invalid_val is not None:
                payload["severity_level"] = invalid_val

            resp = self.client.post("/api/scan/save", json=payload, headers={"X-CSRFToken": csrf})
            self.assertEqual(resp.status_code, 200)
            data = resp.get_json()
            self.assertTrue(data["success"])
            # Documented fallback policy: Moderate
            self.assertEqual(data["data"]["severity_level"], "Moderate")

            scan_id = data["data"]["scan_id"]
            row = db.execute_query("SELECT severity_level FROM disease_scans WHERE id = %s", (scan_id,), fetch_one=True)
            self.assertEqual(row["severity_level"], "Moderate")
            self.assertEqual(row["severity_level"], data["data"]["severity_level"])


if __name__ == "__main__":
    unittest.main()


