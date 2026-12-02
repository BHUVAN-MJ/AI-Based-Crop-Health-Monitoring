import os
import sys
import unittest

# Ensure project root is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from services.market_prediction_service import market_prediction_service

class TestMarketPredictionService(unittest.TestCase):
    def test_market_prediction_targets(self):
        res = market_prediction_service.get_market_prediction("Tomato")
        
        self.assertEqual(res["crop_name"], "Tomato")
        self.assertGreater(res["current_price"], 0)
        
        # Verify actual data is used (Zero synthetic data)
        self.assertFalse(res["is_synthetic"])
        self.assertEqual(res["data_type"], "actual")
        self.assertIn("AGMARKNET", res["data_source"])
        
        # Test 3-day, 7-day, 10-day targets
        targets = res["prediction_targets"]
        self.assertIn("day_3", targets)
        self.assertIn("day_7", targets)
        self.assertIn("day_10", targets)
        self.assertGreater(targets["day_3"]["price"], 0)
        self.assertGreater(targets["day_7"]["price"], 0)
        self.assertGreater(targets["day_10"]["price"], 0)

        # Test recommendation (Operational Advisory when unvalidated; Sell/Wait when validated)
        rec = res["recommendation"]
        self.assertIn(rec["decision"], [
            "Wait and Sell (Hold)", 
            "Wait and Sell (Short Hold 5-7 Days)", 
            "Sell Now", 
            "Sell Now (Perishable)", 
            "Monitor Closely / Staggered Sale",
            "Operational Advisory Only (History Accumulating)"
        ])
        self.assertTrue(len(rec["reasoning"]) > 10)

        # Test Chart.js series data
        chart = res["chart_data"]
        self.assertGreaterEqual(len(chart["historical_labels"]), 14)
        self.assertGreaterEqual(len(chart["forecast_labels"]), 5)

    def test_all_crops_actual_data(self):
        for crop in market_prediction_service.crop_market_profiles.keys():
            res = market_prediction_service.get_market_prediction(crop)
            self.assertFalse(res["is_synthetic"], f"Crop {crop} should not use synthetic data")
            self.assertGreater(res["current_price"], 0)

    def test_filtering_by_state_district_market(self):
        res = market_prediction_service.get_market_prediction(
            crop_name="Tomato",
            state_name="Karnataka",
            district_name="Kolar",
            custom_market="Bangarpet APMC"
        )
        self.assertEqual(res["data_status"], "ok")
        self.assertEqual(res["crop_name"], "Tomato")
        self.assertEqual(res["state"], "Karnataka")
        self.assertEqual(res["district"], "Kolar")
        self.assertIn("Bangarpet", res["market_name"])
        self.assertIn(res["price_label"], ["Latest Reported Market Price", "Latest Reported Mandi Price"])
        self.assertEqual(res["unit"], "Rs / Quintal (100 kg)")
        self.assertGreater(res["modal_price"], 0)
        self.assertLessEqual(res["min_price"], res["modal_price"])
        self.assertLessEqual(res["modal_price"], res["max_price"])

    def test_filter_options_retrieval(self):
        opts = market_prediction_service.get_market_filter_options(crop_name="Tomato")
        self.assertIn("crops", opts)
        self.assertIn("states", opts)
        self.assertIn("districts", opts)
        self.assertIn("markets", opts)
        self.assertIn("Tomato", opts["crops"])
        self.assertIn("Karnataka", opts["states"])

        opts_dist = market_prediction_service.get_market_filter_options(crop_name="Tomato", state_name="Karnataka")
        self.assertIn("Kolar", opts_dist["districts"])

    def test_empty_market_search_state(self):
        res = market_prediction_service.get_market_prediction(
            crop_name="Tomato",
            state_name="NonExistentStateXYZ"
        )
        self.assertEqual(res["data_status"], "insufficient_data")
        self.assertEqual(res["records_available"], 0)
        self.assertEqual(res["current_price"], 0.0)
        self.assertIn("Insufficient official AGMARKNET historical records", res["message"])
        self.assertIn("NonExistentStateXYZ", res["message"])

    def test_price_provenance_and_unit_labels(self):
        res = market_prediction_service.get_market_prediction("Potato")
        self.assertIn(res["price_label"], ["Latest Reported Market Price", "Latest Reported Mandi Price"])
        self.assertEqual(res["unit"], "Rs / Quintal (100 kg)")
        self.assertEqual(res["resource_id"], "9ef84268-d588-465a-a308-a864a43d0070")
        self.assertIn("data.gov.in", res["source_url"])
        self.assertEqual(res["data_provenance"], "official_agmarknet")
        self.assertIn("price_label", res["official_pricing"])
        self.assertIn(res["official_pricing"]["price_label"], ["Latest Reported Market Price", "Latest Reported Mandi Price"])

    def test_available_records_table_data(self):
        res = market_prediction_service.get_market_prediction("Tomato", state_name="Karnataka")
        self.assertIn("available_records", res)
        self.assertIn("total_available_records", res)
        self.assertGreaterEqual(res["total_available_records"], 13)
        self.assertGreaterEqual(len(res["available_records"]), 13)
        
        sample = res["available_records"][0]
        self.assertEqual(sample["crop_name"], "Tomato")
        self.assertEqual(sample["state_name"], "Karnataka")
        self.assertTrue(bool(sample["market_name"]))
        self.assertTrue(bool(sample["district_name"]))
        self.assertGreater(sample["min_price"], 0)
        self.assertGreaterEqual(sample["modal_price"], sample["min_price"])
        self.assertGreaterEqual(sample["max_price"], sample["modal_price"])
        self.assertEqual(sample["price_date"], "2026-11-02")
        self.assertEqual(sample["unit"], "Rs/Quintal")

    def test_available_records_empty_state(self):
        res = market_prediction_service.get_market_prediction("Tomato", state_name="NonExistentState")
        self.assertIn("available_records", res)
        self.assertEqual(res["available_records"], [])
        self.assertEqual(res["total_available_records"], 0)

    def test_all_crops_market_summary_service(self):
        summary = market_prediction_service.get_all_crops_market_summary()
        self.assertEqual(summary["total_crops"], 9)
        self.assertEqual(len(summary["crops"]), 9)
        
        expected_crops = ["Tomato", "Potato", "Corn (Maize)", "Wheat", "Rice (Paddy)", "Bell Pepper", "Cotton", "Apple", "Grape"]
        returned_crops = [c["crop_name"] for c in summary["crops"]]
        for ec in expected_crops:
            self.assertIn(ec, returned_crops)

        for c in summary["crops"]:
            self.assertGreater(c["current_price"], 0)
            self.assertGreater(c["day_3"]["price"], 0)
            self.assertGreater(c["day_7"]["price"], 0)
            self.assertGreater(c["day_10"]["price"], 0)
            self.assertTrue(bool(c["latest_date"]))
            self.assertTrue(bool(c["state"]))
            self.assertTrue(bool(c["market_name"]))
            self.assertIn("recommendation", c)

    def test_all_crops_api_endpoint(self):
        from app import app
        client = app.test_client()
        resp = client.get("/api/market/all-crops")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["data"]["total_crops"], 9)
        self.assertEqual(len(data["data"]["crops"]), 9)

    def test_all_crops_by_specific_state(self):
        from app import app
        client = app.test_client()
        # Test Maharashtra
        resp = client.get("/api/market/all-crops?state=Maharashtra")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()["data"]
        self.assertEqual(data["state_filter"], "Maharashtra")
        self.assertGreaterEqual(data["total_crops"], 9)
        for c in data["crops"]:
            self.assertEqual(c["state"], "Maharashtra")
            self.assertIn("day_3", c)
            self.assertIn("day_7", c)
            self.assertIn("day_10", c)

    def test_all_crops_nationwide_all_states(self):
        from app import app
        client = app.test_client()
        resp = client.get("/api/market/all-crops?state=all")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()["data"]
        self.assertEqual(data["state_filter"], "All States")
        self.assertGreaterEqual(data["total_crops"], 100)

if __name__ == "__main__":
    unittest.main()
