import unittest
import json
import sqlite3
from app import app
from tests.test_db_isolation import create_isolated_test_db, cleanup_isolated_test_db

class TestAppEndpoints(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_dir, cls.test_db_path, cls.real_db_path = create_isolated_test_db(prefix="test_app_")

    @classmethod
    def tearDownClass(cls):
        cleanup_isolated_test_db(cls.temp_dir, cls.real_db_path)

    def setUp(self):
        self.client = app.test_client()

    def test_index_route(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"TRCEF", resp.data)

    def test_satellite_api(self):
        resp = self.client.post("/api/satellite/analyze", json={
            "latitude": 13.0827,
            "longitude": 77.5877,
            "field_name": "Test Field",
            "crop_type": "Tomato"
        })
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertTrue(data["success"])
        self.assertIn("grid_matrix", data["data"])

    def test_satellite_non_vegetated_location(self):
        # Coordinates in urban built-up center (Bangalore Majestic / User test coords)
        resp = self.client.post("/api/satellite/analyze", json={
            "latitude": 13.0721,
            "longitude": 77.7922,
            "field_name": "Urban Location",
            "crop_type": "Tomato"
        })
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertTrue(data["success"])
        self.assertFalse(data["data"]["has_vegetation"])
        self.assertEqual(len(data["data"]["grid_matrix"]), 0)
        self.assertIsNone(data["data"]["heatmap_image"])

    def test_weather_api(self):
        resp = self.client.get("/api/weather/current?lat=13.0827&lon=77.5877&crop=Tomato")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertTrue(data["success"])

    def test_market_api(self):
        resp = self.client.get("/api/market/predict?crop=Tomato")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertTrue(data["success"])
        self.assertIn("prediction_targets", data["data"])

    def test_stores_api(self):
        resp = self.client.get("/api/stores/nearby?lat=13.0827&lon=77.5877")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertTrue(data["success"])
        self.assertGreater(data["data"]["total_found"], 0)
    def test_expert_apis(self):
        # 1. Expert list
        list_resp = self.client.get("/api/expert/list")
        self.assertEqual(list_resp.status_code, 200)
        list_data = json.loads(list_resp.data)
        self.assertTrue(list_data["success"])
        self.assertGreaterEqual(len(list_data["data"]), 9)

        # 2. Expert by crop
        crop_resp = self.client.get("/api/expert/by-crop?crop=Potato")
        self.assertEqual(crop_resp.status_code, 200)
        crop_data = json.loads(crop_resp.data)
        self.assertTrue(crop_data["success"])
        self.assertEqual(crop_data["data"]["name"], "Dr. Meera Sharma")

        # 3. Stage treatment
        stage_resp = self.client.get("/api/expert/stage-treatment?crop=Tomato&stage=Early")
        self.assertEqual(stage_resp.status_code, 200)
        stage_data = json.loads(stage_resp.data)
        self.assertTrue(stage_data["success"])
        self.assertEqual(stage_data["data"]["stage"], "Early")
        self.assertIn("organic", stage_data["data"]["treatment"])
        self.assertIn("chemical", stage_data["data"]["treatment"])

    def _authenticate_user(self, user_id=1, role="farmer"):
        token = "test_csrf_token_hex_32_characters_123456"
        with self.client.session_transaction() as sess:
            sess["user_id"] = user_id
            sess["user_role"] = role
            sess["session_version"] = 1
            sess["csrf_token"] = token
        return token

    def test_cross_module_disease_severity_treatment_workflow(self):
        from services.treatment_knowledge_base import normalize_severity_stage
        self.assertEqual(normalize_severity_stage("Minimal"), "Early")
        self.assertEqual(normalize_severity_stage("Severe"), "Severe")

        resp = self.client.get("/api/treatment/recommend?crop=Tomato&disease=Tomato+Early+Blight&severity=Early")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["data"]["crop_name"], "Tomato")
        self.assertIn("treatment_sections", data["data"])

    def test_cross_module_authenticated_farmer_scan_and_history_isolation(self):
        csrf1 = self._authenticate_user(user_id=1)
        resp1 = self.client.post("/api/scan/save", json={
            "crop_name": "Tomato",
            "disease_name": "Tomato Early Blight",
            "severity_level": "Early",
            "crop_confidence": 95.0,
            "disease_confidence": 92.0
        }, headers={"X-CSRFToken": csrf1})
        self.assertEqual(resp1.status_code, 200)
        scan_id = resp1.get_json()["data"]["scan_id"]

        hist1 = self.client.get("/api/history")
        self.assertEqual(hist1.status_code, 200)
        scans1 = [s["id"] for s in hist1.get_json()["data"]["scans"]]
        self.assertIn(scan_id, scans1)

        self._authenticate_user(user_id=2)
        hist2 = self.client.get("/api/history")
        self.assertEqual(hist2.status_code, 200)
        scans2 = [s["id"] for s in hist2.get_json()["data"]["scans"]]
        self.assertNotIn(scan_id, scans2)

    def test_cross_module_weather_risk_assessment_workflow(self):
        resp = self.client.get("/api/weather/current?lat=13.0827&lon=77.5877&crop=Tomato")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertIn("current_weather", data["data"])
        self.assertIn("disease_risk", data["data"])
        risk = data["data"]["disease_risk"]
        self.assertIn("overall_level", risk)

    def test_cross_module_market_cascading_filter_and_advisory_workflow(self):
        opts_resp = self.client.get("/api/market/filter-options?crop=Tomato")
        self.assertEqual(opts_resp.status_code, 200)
        opts = opts_resp.get_json()["data"]
        self.assertIn("Karnataka", opts["states"])

        pred_resp = self.client.get("/api/market/predict?crop=Tomato&state=Karnataka&district=Kolar")
        self.assertEqual(pred_resp.status_code, 200)
        mkt_data = pred_resp.get_json()["data"]
        self.assertEqual(mkt_data["price_label"], "Latest Reported Mandi Price")
        self.assertEqual(mkt_data["unit"], "Rs / Quintal (100 kg)")
        self.assertIn(mkt_data["forecast_status"], ["active_time_series", "insufficient_history"])
        self.assertIn("recommendation", mkt_data)

    def test_cross_module_store_locator_ephemeral_coordinates(self):
        resp = self.client.get("/api/stores/nearby?lat=13.0827&lon=77.5877&radius=25")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertGreater(data["data"]["total_found"], 0)
        for store in data["data"]["stores"][:3]:
            self.assertIn("distance_km", store)
            self.assertIn("name", store)

    def test_production_database_isolation_regression(self):
        """
        Regression test: Proves that executing mutating endpoints in automated tests
        writes strictly to the isolated temporary SQLite database and does NOT modify
        the production database/crop_health.db.
        """
        # 1. Read production database count directly using read-only mode
        prod_conn = sqlite3.connect(f"file:{self.real_db_path}?mode=ro", uri=True)
        prod_scans_before = prod_conn.execute("SELECT COUNT(*) FROM disease_scans").fetchone()[0]
        prod_conn.close()

        # 2. Perform mutating scan save through the Flask test client
        with self.client.session_transaction() as sess:
            sess["user_id"] = 1
            sess["user_role"] = "farmer"
            sess["session_version"] = 1
            sess["csrf_token"] = "test-isolation-regression-token"

        resp = self.client.post(
            "/api/scan/save",
            headers={"X-CSRF-Token": "test-isolation-regression-token"},
            json={
                "crop_name": "Tomato",
                "crop_confidence": 98.5,
                "disease_name": "Tomato Healthy",
                "disease_confidence": 99.1,
                "severity_level": "Healthy",
                "affected_area_percent": 0.0
            }
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data.get("success"))

        # 3. Verify production database row count remains strictly unchanged
        prod_conn = sqlite3.connect(f"file:{self.real_db_path}?mode=ro", uri=True)
        prod_scans_after = prod_conn.execute("SELECT COUNT(*) FROM disease_scans").fetchone()[0]
        prod_conn.close()

        self.assertEqual(
            prod_scans_before, prod_scans_after,
            f"Isolation failure: production database was modified! Before: {prod_scans_before}, After: {prod_scans_after}"
        )

        # 4. Verify that the temporary test database received the new record
        test_conn = sqlite3.connect(self.test_db_path)
        test_scans = test_conn.execute("SELECT COUNT(*) FROM disease_scans").fetchone()[0]
        test_conn.close()
        self.assertGreater(
            test_scans, prod_scans_before,
            "Temporary test database failed to record the write."
        )

if __name__ == "__main__":
    unittest.main()
