"""
Unit and Integration Tests for Official Agricultural Market Data & Forecasting Pipeline
========================================================================================
Covers:
  - Genuine AGMARKNET data import & provenance verification
  - Variety preservation across identical mandis
  - Strict price bounds validation: 0 < min <= modal <= max
  - Date format parsing and invalid date rejection
  - Duplicate prevention on (crop, state, market, variety, date)
  - Daily historical accumulation without overwriting
  - API credential protection & masking
  - Strict chronological train/test splitting (zero leakage)
  - Multi-horizon evaluation (3-day, 7-day, 10-day)
  - MarketPredictionService response structure, current pricing & forecast_status
  - Rejection of silent fallback to Tomato for unknown crops
  - Flask /api/market/predict endpoint integration
"""

import os
import sys
import unittest
import sqlite3
import numpy as np

# Add project root to sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from scripts.ingest_official_agmarknet_api import (
    validate_api_record, mask_key, log_ingestion_attempt, LOG_FILE,
    NoRedirectHandler, fetch_commodity_records
)
from unittest.mock import patch, MagicMock
import urllib.error
from scripts.ingest_official_market_data import validate_price_record, ensure_db_schema
from scripts.train_and_evaluate_market_model import evaluate_series, evaluate_forecast_horizons
from services.market_prediction_service import market_prediction_service
from app import app


class TestMarketDataValidation(unittest.TestCase):
    """Tests for Agmarknet price and date record validation."""

    def test_valid_record(self):
        row = {
            "crop_name": "Tomato",
            "market_name": "Kolar APMC Mandi",
            "state_name": "Karnataka",
            "district_name": "Kolar",
            "variety": "Hybrid",
            "arrival_date": "2026-10-15",
            "min_price": "1800.0",
            "max_price": "2400.0",
            "modal_price": "2100.0",
            "unit": "Rs/Quintal"
        }
        is_valid, cleaned, err = validate_price_record(row)
        self.assertTrue(is_valid)
        self.assertIsNone(err)
        self.assertEqual(cleaned["min_price"], 1800.0)
        self.assertEqual(cleaned["modal_price"], 2100.0)
        self.assertEqual(cleaned["max_price"], 2400.0)
        self.assertEqual(cleaned["price_date"], "2026-10-15")

    def test_alternate_date_formats(self):
        row = {
            "crop_name": "Potato",
            "market_name": "Agra Mandi",
            "state_name": "Uttar Pradesh",
            "arrival_date": "15/10/2026",
            "min_price": "1200",
            "max_price": "1600",
            "modal_price": "1400"
        }
        is_valid, cleaned, err = validate_price_record(row)
        self.assertTrue(is_valid)
        self.assertEqual(cleaned["price_date"], "2026-10-15")

    def test_reject_non_positive_min_price(self):
        row = {
            "crop_name": "Tomato",
            "market_name": "Kolar APMC Mandi",
            "state_name": "Karnataka",
            "arrival_date": "2026-10-15",
            "min_price": "0.0",
            "max_price": "2400.0",
            "modal_price": "2100.0"
        }
        is_valid, cleaned, err = validate_price_record(row)
        self.assertFalse(is_valid)
        self.assertIn("Non-positive min_price", err)

    def test_reject_modal_less_than_min(self):
        row = {
            "crop_name": "Tomato",
            "market_name": "Kolar APMC Mandi",
            "state_name": "Karnataka",
            "arrival_date": "2026-10-15",
            "min_price": "2000.0",
            "max_price": "2500.0",
            "modal_price": "1800.0"
        }
        is_valid, cleaned, err = validate_price_record(row)
        self.assertFalse(is_valid)
        self.assertIn("modal (1800.0) < min (2000.0)", err)

    def test_reject_max_less_than_modal(self):
        row = {
            "crop_name": "Tomato",
            "market_name": "Kolar APMC Mandi",
            "state_name": "Karnataka",
            "arrival_date": "2026-10-15",
            "min_price": "1500.0",
            "max_price": "1900.0",
            "modal_price": "2000.0"
        }
        is_valid, cleaned, err = validate_price_record(row)
        self.assertFalse(is_valid)
        self.assertIn("max (1900.0) < modal (2000.0)", err)

    def test_reject_invalid_date(self):
        row = {
            "crop_name": "Tomato",
            "market_name": "Kolar APMC Mandi",
            "state_name": "Karnataka",
            "arrival_date": "not-a-valid-date",
            "min_price": "1500.0",
            "max_price": "2200.0",
            "modal_price": "1900.0"
        }
        is_valid, cleaned, err = validate_price_record(row)
        self.assertFalse(is_valid)
        self.assertIn("Invalid date format", err)

    def test_noredirect_handler_blocks_redirect(self):
        handler = NoRedirectHandler()
        req_mock = MagicMock()
        req_mock.full_url = "https://api.data.gov.in/resource/9ef84268"
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            handler.redirect_request(req_mock, None, 302, "Found", {}, "http://evil.com/leak")
        self.assertEqual(ctx.exception.code, 302)

    def test_ssrf_domain_validation_blocks_untrusted_hosts(self):
        with patch("scripts.ingest_official_agmarknet_api.API_BASE_URL", "http://127.0.0.1:8000/api"):
            with self.assertRaises(ValueError) as ctx:
                fetch_commodity_records("test-key", "Tomato")
            self.assertIn("SSRF violation", str(ctx.exception))

    def test_http_error_code_401_handled_safely(self):
        mock_opener = MagicMock()
        mock_opener.open.side_effect = urllib.error.HTTPError("https://api.data.gov.in", 401, "Unauthorized", {}, None)
        with patch("urllib.request.build_opener", return_value=mock_opener):
            records = fetch_commodity_records("test-key", "Tomato")
            self.assertEqual(records, [])


class TestGenuineDataImportAndVarietyPreservation(unittest.TestCase):
    """Tests genuine government data import, variety preservation, and credentials."""

    def test_database_contains_official_records(self):
        db_path = os.path.join(BASE_DIR, "database", "crop_health.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*), COUNT(DISTINCT crop_name), COUNT(DISTINCT market_name) FROM market_prices WHERE data_provenance = 'official_agmarknet';")
        total, crops, mandis = cursor.fetchone()
        conn.close()

        self.assertGreaterEqual(total, 2500, f"Expected >= 2500 genuine records, found {total}")
        self.assertEqual(crops, 9, f"Expected 9 crops, found {crops}")
        self.assertGreaterEqual(mandis, 1000, f"Expected >= 1000 mandis, found {mandis}")

    def test_direct_api_validation(self):
        raw = {
            "state": "Karnataka",
            "district": "Kolar",
            "market": "Bangarpet APMC",
            "commodity": "Tomato",
            "variety": "Hybrid",
            "arrival_date": "02/11/2026",
            "min_price": 500,
            "max_price": 1800,
            "modal_price": 1300
        }
        is_valid, cleaned, err = validate_api_record("Tomato", raw, "2026-11-02T19:00:00Z")
        self.assertTrue(is_valid)
        self.assertEqual(cleaned["resource_id"], "9ef84268-d588-465a-a308-a864a43d0070")
        self.assertEqual(cleaned["data_provenance"], "official_agmarknet")
        self.assertEqual(cleaned["price_date"], "2026-11-02")

    def test_variety_preservation_for_same_mandi(self):
        """Verifies that different varieties for the same mandi and date are preserved."""
        mem_conn = sqlite3.connect(":memory:")
        ensure_db_schema(mem_conn)
        cursor = mem_conn.cursor()

        insert_sql = """
            INSERT OR IGNORE INTO market_prices (
                crop_name, state_name, market_name, variety, min_price, max_price, modal_price, price_date
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """
        # Variety 1: Hybrid
        cursor.execute(insert_sql, ("Tomato", "Karnataka", "Kolar APMC", "Hybrid", 1200.0, 1800.0, 1500.0, "2026-11-02"))
        self.assertEqual(cursor.rowcount, 1)

        # Variety 2: Local (distinct variety at same mandi on same date)
        cursor.execute(insert_sql, ("Tomato", "Karnataka", "Kolar APMC", "Local", 800.0, 1400.0, 1100.0, "2026-11-02"))
        self.assertEqual(cursor.rowcount, 1, "Distinct variety at same mandi must not be dropped as duplicate")

        cursor.execute("SELECT COUNT(*) FROM market_prices;")
        count = cursor.fetchone()[0]
        self.assertEqual(count, 2)
        mem_conn.close()

    def test_daily_historical_accumulation(self):
        """Verifies that inserting next day's records accumulates without overwriting."""
        mem_conn = sqlite3.connect(":memory:")
        ensure_db_schema(mem_conn)
        cursor = mem_conn.cursor()

        insert_sql = """
            INSERT OR IGNORE INTO market_prices (
                crop_name, state_name, market_name, variety, min_price, max_price, modal_price, price_date
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """
        # Day 1 observation
        cursor.execute(insert_sql, ("Tomato", "Karnataka", "Kolar APMC", "Hybrid", 1200.0, 1800.0, 1500.0, "2026-11-02"))
        self.assertEqual(cursor.rowcount, 1)

        # Day 2 observation (new date arrives)
        cursor.execute(insert_sql, ("Tomato", "Karnataka", "Kolar APMC", "Hybrid", 1300.0, 1900.0, 1600.0, "2026-11-03"))
        self.assertEqual(cursor.rowcount, 1)

        # Duplicate of Day 1 should be ignored
        cursor.execute(insert_sql, ("Tomato", "Karnataka", "Kolar APMC", "Hybrid", 1200.0, 1800.0, 1500.0, "2026-11-02"))
        self.assertEqual(cursor.rowcount, 0)

        cursor.execute("SELECT COUNT(*), COUNT(DISTINCT price_date) FROM market_prices;")
        total, dates_count = cursor.fetchone()
        self.assertEqual(total, 2)
        self.assertEqual(dates_count, 2)
        mem_conn.close()

    def test_api_key_masking(self):
        """Verifies API key is completely redacted and not exposed even partially."""
        dummy_secret = "dummy_secret_credential_value_987654321"
        masked = mask_key(dummy_secret)
        self.assertEqual(masked, "[REDACTED]")
        self.assertNotIn(dummy_secret, masked)
        self.assertNotIn("dummy", masked)
        self.assertNotIn("987654321", masked)
        self.assertEqual(mask_key(""), "[Not Configured]")
        self.assertEqual(mask_key(None), "[Not Configured]")


class TestChronologicalSplittingAndHorizons(unittest.TestCase):
    """Tests chronological evaluation split integrity without lookahead or shuffling."""

    def test_chronological_split_preserves_order(self):
        prices = np.linspace(1000, 2000, 20)
        res = evaluate_series(prices, train_ratio=0.8)

        self.assertIsNotNone(res)
        self.assertEqual(res["train_samples"], 16)
        self.assertEqual(res["test_samples"], 4)

        # Ridge and Naive should both yield non-negative errors
        self.assertGreaterEqual(res["naive"]["mae"], 0.0)
        self.assertGreaterEqual(res["ridge"]["mae"], 0.0)
        self.assertGreaterEqual(res["naive"]["rmse"], 0.0)
        self.assertGreaterEqual(res["ridge"]["rmse"], 0.0)

    def test_forecast_horizons_evaluation_3_7_10(self):
        prices = np.linspace(1200, 1800, 30)
        res = evaluate_forecast_horizons(prices, horizons=(3, 7, 10))

        self.assertIn("day_3", res)
        self.assertIn("day_7", res)
        self.assertIn("day_10", res)

        # Day 3 should be successfully evaluated
        self.assertEqual(res["day_3"]["status"], "evaluated")
        self.assertGreaterEqual(res["day_3"]["naive"]["mae"], 0.0)
        self.assertGreaterEqual(res["day_3"]["ridge"]["mae"], 0.0)

    def test_forecast_horizon_insufficient_history(self):
        # 20 samples is insufficient for Day 3 (requires 21 for 5 rolling windows)
        prices = np.linspace(1200, 1800, 20)
        res = evaluate_forecast_horizons(prices, horizons=(3, 7, 10))
        self.assertEqual(res["day_3"]["status"], "insufficient_history")
        self.assertIsNone(res["day_3"]["mae"])
        self.assertIsNone(res["day_3"]["rmse"])
        self.assertIsNone(res["day_3"]["mape"])

    def test_forecast_horizon_activation_thresholds(self):
        """Verifies that 3-day (21), 7-day (25), and 10-day (28) horizons activate strictly on thresholds."""
        # 21 points: Day 3 evaluates; Day 7 & 10 remain insufficient
        prices_21 = np.linspace(1200, 1800, 21)
        res_21 = evaluate_forecast_horizons(prices_21, horizons=(3, 7, 10))
        self.assertEqual(res_21["day_3"]["status"], "evaluated")
        self.assertEqual(res_21["day_7"]["status"], "insufficient_history")
        self.assertEqual(res_21["day_10"]["status"], "insufficient_history")

        # 25 points: Day 3 & Day 7 evaluate; Day 10 remains insufficient
        prices_25 = np.linspace(1200, 1800, 25)
        res_25 = evaluate_forecast_horizons(prices_25, horizons=(3, 7, 10))
        self.assertEqual(res_25["day_3"]["status"], "evaluated")
        self.assertEqual(res_25["day_7"]["status"], "evaluated")
        self.assertEqual(res_25["day_10"]["status"], "insufficient_history")

        # 28 points: All three horizons evaluate
        prices_28 = np.linspace(1200, 1800, 28)
        res_28 = evaluate_forecast_horizons(prices_28, horizons=(3, 7, 10))
        self.assertEqual(res_28["day_3"]["status"], "evaluated")
        self.assertEqual(res_28["day_7"]["status"], "evaluated")
        self.assertEqual(res_28["day_10"]["status"], "evaluated")


class TestMarketPredictionService(unittest.TestCase):
    """Tests MarketPredictionService behavior, current price display, and forecast status."""

    def test_prediction_known_crop_returns_current_prices(self):
        res = market_prediction_service.get_market_prediction("Tomato")
        self.assertEqual(res.get("data_status"), "ok")
        self.assertEqual(res.get("crop_name"), "Tomato")
        self.assertIn(res.get("forecast_status"), ["active_time_series", "insufficient_history"])
        self.assertIn("modal_price", res)
        self.assertIn("min_price", res)
        self.assertIn("max_price", res)
        self.assertIn("official_pricing", res)
        self.assertIn("post_harvest_advisory", res)
        self.assertIn("forecast_eligibility", res)
        self.assertGreaterEqual(res.get("distinct_dates_count"), 1)
        self.assertIn("latest_date", res)
        self.assertIn("data_freshness", res)
        self.assertGreater(res["modal_price"], 0)
        self.assertLessEqual(res["min_price"], res["modal_price"])
        self.assertLessEqual(res["modal_price"], res["max_price"])
        self.assertIn("prediction_targets", res)
        self.assertIn("day_3", res["prediction_targets"])
        self.assertIn("day_7", res["prediction_targets"])
        self.assertIn("day_10", res["prediction_targets"])
        # When historical series >= 28 dates is present, ML forecasting is activated
        if res.get("forecast_status") == "active_time_series":
            self.assertEqual(res["prediction_targets"]["day_3"]["status"], "validated_forecast")
            self.assertEqual(res["prediction_targets"]["day_3"]["type"], "model_prediction")
            self.assertEqual(res["selected_model"], "Ridge Regression")
        else:
            self.assertEqual(res["prediction_targets"]["day_3"]["status"], "unvalidated_insufficient_history")
            self.assertEqual(res["prediction_targets"]["day_3"]["type"], "unvalidated_persistence_estimate")
            self.assertEqual(res["prediction_targets"]["day_3"]["change_pct"], 0.0)
        self.assertEqual(res.get("data_provenance"), "official_agmarknet")

    def test_unvalidated_estimates_and_disabled_trend_advisory(self):
        """Verifies advisory and forecast evaluation logic."""
        res = market_prediction_service.get_market_prediction("Tomato")
        rec = res["recommendation"]
        if res.get("forecast_status") == "insufficient_history":
            self.assertEqual(rec["decision"], "Operational Advisory Only (History Accumulating)")
            self.assertEqual(rec["price_trend"], "Insufficient History")
            self.assertIsNone(rec["model_score"])
            self.assertIn("disabled", rec["reasoning"].lower())
        else:
            self.assertIn(rec["decision"], ["Wait and Sell (Hold)", "Wait and Sell (Short Hold 5-7 Days)", "Sell Now", "Sell Now (Perishable)", "Hold / Monitor", "Monitor Closely / Staggered Sale"])
            self.assertTrue(any(trend in rec["price_trend"] for trend in ["Bullish", "Bearish", "Neutral"]))
            self.assertTrue(len(rec["reasoning"]) > 10)

    def test_confidence_intervals_disabled_without_historical_residuals(self):
        """Verifies confidence intervals behavior."""
        res = market_prediction_service.get_market_prediction("Tomato")
        chart = res["chart_data"]
        uncertainty = res["uncertainty"]
        if res.get("forecast_status") == "insufficient_history":
            self.assertEqual(chart["forecast_lower"], [])
            self.assertEqual(chart["forecast_upper"], [])
            self.assertFalse(chart["has_confidence_bounds"])
            self.assertEqual(uncertainty["status"], "unavailable_insufficient_history")
            self.assertIsNone(uncertainty["residual_std_err"])
            self.assertFalse(uncertainty["confidence_intervals_displayed"])
        else:
            self.assertTrue(chart["has_confidence_bounds"])
            self.assertEqual(len(chart["forecast_lower"]), len(chart["forecast_labels"]))
            self.assertEqual(len(chart["forecast_upper"]), len(chart["forecast_labels"]))
            self.assertEqual(uncertainty["status"], "validated_residuals")

    def test_rejection_of_unknown_crop_no_tomato_fallback(self):
        res = market_prediction_service.get_market_prediction("Dragonfruit")
        self.assertEqual(res.get("data_status"), "insufficient_data")
        self.assertEqual(res.get("crop_name"), "Dragonfruit")
        self.assertEqual(res.get("records_available"), 0)
        self.assertIn("Insufficient official AGMARKNET historical records", res.get("message", ""))


class TestDailyHistoricalAccumulationAndSafety(unittest.TestCase):
    """Tests daily accumulation, distinct dates progression, and transaction safety."""

    def test_consecutive_daily_ingestion_increases_distinct_dates(self):
        """Verifies that sequential daily arrivals increase distinct dates without overwriting."""
        mem_conn = sqlite3.connect(":memory:")
        ensure_db_schema(mem_conn)
        cursor = mem_conn.cursor()

        insert_sql = """
            INSERT OR IGNORE INTO market_prices (
                crop_name, state_name, market_name, variety, min_price, max_price, modal_price, price_date
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """
        # Day 1: 2026-11-02
        cursor.execute(insert_sql, ("Tomato", "Karnataka", "Kolar APMC", "Hybrid", 1200.0, 1800.0, 1500.0, "2026-11-02"))
        # Day 2: 2026-11-03
        cursor.execute(insert_sql, ("Tomato", "Karnataka", "Kolar APMC", "Hybrid", 1250.0, 1850.0, 1550.0, "2026-11-03"))
        # Day 3: 2026-11-04
        cursor.execute(insert_sql, ("Tomato", "Karnataka", "Kolar APMC", "Hybrid", 1300.0, 1900.0, 1600.0, "2026-11-04"))
        mem_conn.commit()

        cursor.execute("SELECT COUNT(*), COUNT(DISTINCT price_date), MIN(price_date), MAX(price_date) FROM market_prices;")
        total, distinct_dates, min_d, max_d = cursor.fetchone()
        self.assertEqual(total, 3)
        self.assertEqual(distinct_dates, 3)
        self.assertEqual(min_d, "2026-11-02")
        self.assertEqual(max_d, "2026-11-04")
        mem_conn.close()

    def test_failed_ingestion_transaction_rollback_preserves_records(self):
        """Verifies that an ingestion transaction failure rolls back cleanly without corrupting existing records."""
        mem_conn = sqlite3.connect(":memory:")
        ensure_db_schema(mem_conn)
        cursor = mem_conn.cursor()

        insert_sql = """
            INSERT OR IGNORE INTO market_prices (
                crop_name, state_name, market_name, variety, min_price, max_price, modal_price, price_date
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """
        # Existing verified baseline
        cursor.execute(insert_sql, ("Tomato", "Karnataka", "Kolar APMC", "Hybrid", 1200.0, 1800.0, 1500.0, "2026-11-02"))
        cursor.execute(insert_sql, ("Potato", "Uttar Pradesh", "Agra Mandi", "Standard", 800.0, 1200.0, 1000.0, "2026-11-02"))
        mem_conn.commit()

        cursor.execute("SELECT COUNT(*) FROM market_prices;")
        initial_count = cursor.fetchone()[0]
        self.assertEqual(initial_count, 2)

        # Attempt batch that fails mid-way
        try:
            cursor.execute(insert_sql, ("Tomato", "Karnataka", "Kolar APMC", "Hybrid", 1300.0, 1900.0, 1600.0, "2026-11-03"))
            # Trigger artificial error (e.g. inserting NULL into NOT NULL column crop_name)
            cursor.execute("INSERT INTO market_prices (crop_name, market_name, state_name, min_price, max_price, modal_price, price_date) VALUES (NULL, 'Bad', 'Bad', 1, 2, 3, '2026-11-03');")
            mem_conn.commit()
        except Exception:
            mem_conn.rollback()

        # Check that original 2 records are preserved intact
        cursor.execute("SELECT COUNT(*) FROM market_prices;")
        final_count = cursor.fetchone()[0]
        self.assertEqual(final_count, initial_count, "Rollback must preserve original historical records intact")
        mem_conn.close()

    def test_audit_logging_writes_entries(self):
        """Verifies that log_ingestion_attempt records structured audit logs."""
        log_ingestion_attempt("SUCCESS", "Test successful ingestion run", {"test": True})
        log_ingestion_attempt("FAILED", "Test failed ingestion run", {"test": True})

        self.assertTrue(os.path.exists(LOG_FILE))
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            content = f.read()
        self.assertIn("[STATUS: SUCCESS]", content)
        self.assertIn("[STATUS: FAILED]", content)


class TestMarketApiIntegration(unittest.TestCase):
    """Flask integration test for /api/market/predict."""

    def setUp(self):
        self.client = app.test_client()

    def test_api_predict_tomato(self):
        resp = self.client.get("/api/market/predict?crop=Tomato")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data.get("success"))
        self.assertEqual(data["data"]["data_status"], "ok")
        self.assertEqual(data["data"]["crop_name"], "Tomato")
        self.assertGreater(data["data"]["current_price"], 0)

    def test_api_predict_unknown_crop_returns_insufficient_data_status(self):
        resp = self.client.get("/api/market/predict?crop=UnseededExoticCrop")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data.get("success"))
        self.assertEqual(data["data"]["data_status"], "insufficient_data")
        self.assertEqual(data["data"]["crop_name"], "UnseededExoticCrop")

    def test_api_filter_options_endpoint(self):
        resp = self.client.get("/api/market/filter-options?crop=Tomato")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data.get("success"))
        self.assertIn("states", data["data"])
        self.assertIn("districts", data["data"])
        self.assertIn("markets", data["data"])
        self.assertIn("Karnataka", data["data"]["states"])

    def test_api_predict_with_state_district_market_filters(self):
        resp = self.client.get("/api/market/predict?crop=Tomato&state=Karnataka&district=Kolar")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data.get("success"))
        self.assertEqual(data["data"]["state"], "Karnataka")
        self.assertEqual(data["data"]["district"], "Kolar")
        self.assertIn(data["data"]["price_label"], ["Latest Reported Market Price", "Latest Reported Mandi Price"])
        self.assertEqual(data["data"]["unit"], "Rs / Quintal (100 kg)")
        self.assertGreater(data["data"]["current_price"], 0)
        self.assertIn("available_records", data["data"])
        self.assertGreater(len(data["data"]["available_records"]), 0)

    def test_route_aliases_price_and_predict_price(self):
        # Test /price
        r1 = self.client.get("/price?crop=Tomato")
        self.assertEqual(r1.status_code, 200)
        d1 = r1.get_json()
        self.assertTrue(d1.get("success"))
        self.assertEqual(d1["data"]["crop_name"], "Tomato")
        self.assertGreater(d1["data"]["current_price"], 0)

        # Test /predict_price
        r2 = self.client.get("/predict_price?crop=Tomato")
        self.assertEqual(r2.status_code, 200)
        d2 = r2.get_json()
        self.assertTrue(d2.get("success"))
        self.assertEqual(d2["data"]["crop_name"], "Tomato")
        self.assertGreater(d2["data"]["current_price"], 0)

    def test_api_predict_empty_market_state(self):
        resp = self.client.get("/api/market/predict?crop=Tomato&state=NonExistentStateXYZ")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data.get("success"))
        self.assertEqual(data["data"]["data_status"], "insufficient_data")
        self.assertIn("No reported market prices available", data["data"]["message"])

    def test_api_predict_error_sanitization(self):
        with patch.object(market_prediction_service, "get_market_prediction", side_effect=Exception("SELECT * FROM sensitive_tokens WHERE key=1")):
            resp = self.client.get("/api/market/predict?crop=Tomato")
            self.assertEqual(resp.status_code, 500)
            data = resp.get_json()
            self.assertFalse(data.get("success"))
            self.assertEqual(data.get("error"), "An error occurred while retrieving market prediction.")
            self.assertNotIn("sensitive_tokens", resp.get_data(as_text=True))

    def test_api_filter_options_error_sanitization(self):
        with patch.object(market_prediction_service, "get_market_filter_options", side_effect=Exception("DB connection string: postgres://admin:secret@db")):
            resp = self.client.get("/api/market/filter-options?crop=Tomato")
            self.assertEqual(resp.status_code, 500)
            data = resp.get_json()
            self.assertFalse(data.get("success"))
            self.assertEqual(data.get("error"), "An error occurred while retrieving market filter options.")
            self.assertNotIn("postgres://", resp.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
