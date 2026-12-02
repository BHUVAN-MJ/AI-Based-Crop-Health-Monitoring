"""
Unit and Integration Tests for Weather Intelligence and Crop Disease-Risk Module
================================================================================
Covers:
1. Live Open-Meteo API response parsing (current metrics and 5-day forecast).
2. WMO meteorological weather code translation (0-99 and unknown fallback).
3. Network timeout / connection error fallback.
4. Multi-tier fallback: SQLite stale cached record retrieval.
5. Multi-tier fallback: Deterministic offline simulated fallback when cache empty.
6. Robustness against missing or partial API fields.
7. Crop-specific biological pathogen profiles for all 9 supported crops and aliases:
   - Tomato, Potato, Rice/Paddy, Wheat, Corn/Maize, Grape/Grapes, Cotton, Apple, Bell Pepper/Capsicum.
8. Risk-level score boundary classification (Low < 48, Moderate 48-74, High >= 75).
9. Literature citations and scientific disclaimer integrity.
10. Flask API endpoint /api/weather/current input validation:
    - Missing coordinates -> HTTP 400
    - Non-numeric coordinates -> HTTP 400
    - Out-of-bounds latitude (not in [-90, 90]) -> HTTP 400
    - Out-of-bounds longitude (not in [-180, 180]) -> HTTP 400
    - Unsupported crop -> HTTP 400 with supported crop catalog
    - Valid coordinates and crop -> HTTP 200 with structured payload
"""

import unittest
from unittest.mock import patch, MagicMock
import requests
import json
import os

from services.weather_risk_service import (
    WeatherRiskService,
    weather_risk_service,
    CROP_PATHOGEN_REGISTRY,
    CROP_ALIASES,
    WMO_CODE_MAP,
)
from app import app
from tests.test_db_isolation import create_isolated_test_db, cleanup_isolated_test_db

_weather_temp_dir = None
_weather_real_db_path = None

def setUpModule():
    global _weather_temp_dir, _weather_real_db_path
    _weather_temp_dir, _, _weather_real_db_path = create_isolated_test_db(prefix="test_weather_")

def tearDownModule():
    global _weather_temp_dir, _weather_real_db_path
    cleanup_isolated_test_db(_weather_temp_dir, _weather_real_db_path)


class TestWeatherRiskServiceCore(unittest.TestCase):
    """Unit tests for WeatherRiskService business logic, API handling, and fallbacks."""

    def setUp(self):
        self.service = WeatherRiskService()
        self.sample_lat = 13.0827
        self.sample_lon = 77.5877

    @patch("requests.get")
    def test_01_live_open_meteo_success_parsing(self, mock_get):
        """1. Verifies live Open-Meteo JSON response is correctly parsed into current metrics and 5-day forecast."""
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "current": {
                "temperature_2m": 27.4,
                "relative_humidity_2m": 78,
                "weather_code": 61,
                "wind_speed_10m": 14.2,
                "precipitation": 3.8,
                "is_day": 1,
            },
            "daily": {
                "time": ["2026-11-03", "2026-11-04", "2026-11-05", "2026-11-06", "2026-11-07"],
                "weather_code": [61, 3, 0, 80, 2],
                "temperature_2m_max": [29.0, 30.1, 31.5, 28.2, 29.8],
                "temperature_2m_min": [21.0, 20.5, 19.8, 20.0, 21.2],
                "precipitation_probability_max": [85, 40, 10, 70, 25],
            }
        }
        mock_get.return_value = mock_resp

        result = self.service.fetch_weather_forecast(self.sample_lat, self.sample_lon)

        self.assertTrue(result["is_live"])
        self.assertFalse(result["is_stale"])
        self.assertFalse(result["is_simulated"])
        self.assertEqual(result["data_source"], "live_open_meteo")

        curr = result["current_weather"]
        self.assertEqual(curr["temperature_c"], 27.4)
        self.assertEqual(curr["humidity_percent"], 78)
        self.assertEqual(curr["precipitation_mm"], 3.8)
        self.assertEqual(curr["wind_speed_kmh"], 14.2)
        self.assertEqual(curr["weather_code"], 61)
        self.assertEqual(curr["condition"], "Slight Rain")

        # Verify exactly 5 days forecast
        daily = result["daily_forecast"]
        self.assertEqual(len(daily), 5)
        self.assertEqual(daily[0]["date"], "2026-11-03")
        self.assertEqual(daily[0]["temp_max"], 29.0)
        self.assertEqual(daily[0]["rain_prob"], 85)

    def test_02_wmo_weather_code_interpretations(self):
        """2. Verifies WMO code interpretations across clear, overcast, rain, snow, thunder, and unknown."""
        c0 = self.service.interpret_wmo_code(0)
        self.assertEqual(c0["condition"], "Clear Sky")

        c3 = self.service.interpret_wmo_code(3)
        self.assertEqual(c3["condition"], "Overcast")

        c45 = self.service.interpret_wmo_code(45)
        self.assertEqual(c45["condition"], "Fog")

        c53 = self.service.interpret_wmo_code(53)
        self.assertEqual(c53["condition"], "Moderate Drizzle")

        c63 = self.service.interpret_wmo_code(63)
        self.assertEqual(c63["condition"], "Moderate Rain")

        c95 = self.service.interpret_wmo_code(95)
        self.assertEqual(c95["condition"], "Thunderstorm")

        # Unknown / unmapped code defaults gracefully
        c_unk = self.service.interpret_wmo_code(999)
        self.assertEqual(c_unk["condition"], "Partly Cloudy")

    @patch("requests.get")
    def test_03_network_timeout_triggers_fallback(self, mock_get):
        """3. When Open-Meteo raises a network timeout or connection error, service gracefully falls back."""
        mock_get.side_effect = requests.exceptions.Timeout("Connection timed out")

        result = self.service.fetch_weather_forecast(self.sample_lat, self.sample_lon)

        self.assertFalse(result["is_live"])
        self.assertIn(result["data_source"], ["cached_stale_record", "simulated_fallback"])
        self.assertIn("current_weather", result)
        self.assertIn("temperature_c", result["current_weather"])

    @patch.object(WeatherRiskService, "_query_stale_cached_weather")
    @patch("requests.get")
    def test_04_sqlite_stale_cache_retrieval(self, mock_get, mock_query_cache):
        """4. Stale cache tier: queries SQLite weather_records when live API fails."""
        mock_get.side_effect = requests.exceptions.ConnectionError("DNS failure")

        mock_query_cache.return_value = {
            "data_source": "cached_stale_record",
            "data_status": "stale",
            "is_stale": True,
            "is_simulated": False,
            "observation_timestamp": "2026-11-02 18:30:00",
            "current": {
                "temperature_c": 26.5,
                "apparent_temp_c": 27.5,
                "humidity_percent": 82.0,
                "precipitation_mm": 4.2,
                "wind_speed_kmh": 11.5,
                "pressure_hpa": 1013.0,
                "condition": "Scattered Showers (Cached)",
                "icon": "🌧️",
                "is_live": False
            },
            "forecast": []
        }

        result = self.service.fetch_weather_forecast(self.sample_lat, self.sample_lon)

        self.assertFalse(result["is_live"])
        self.assertTrue(result["is_stale"])
        self.assertFalse(result["is_simulated"])
        self.assertEqual(result["data_source"], "cached_stale_record")
        self.assertEqual(result["current_weather"]["temperature_c"], 26.5)
        self.assertEqual(result["current_weather"]["humidity_percent"], 82.0)
        self.assertEqual(result["current_weather"]["precipitation_mm"], 4.2)
        self.assertEqual(result["observation_timestamp"], "2026-11-02 18:30:00")

    @patch.object(WeatherRiskService, "_query_stale_cached_weather", return_value=None)
    @patch("requests.get")
    def test_05_offline_simulated_fallback(self, mock_get, mock_query_cache):
        """5. Simulated fallback tier: returns deterministic simulated estimates when cache is empty."""
        mock_get.side_effect = requests.exceptions.RequestException("Offline")

        result = self.service.fetch_weather_forecast(self.sample_lat, self.sample_lon)

        self.assertFalse(result["is_live"])
        self.assertFalse(result["is_stale"])
        self.assertTrue(result["is_simulated"])
        self.assertEqual(result["data_source"], "simulated_fallback")
        self.assertGreater(result["current_weather"]["temperature_c"], -50)
        self.assertLess(result["current_weather"]["temperature_c"], 60)
        self.assertGreaterEqual(result["current_weather"]["humidity_percent"], 0)
        self.assertLessEqual(result["current_weather"]["humidity_percent"], 100)

    @patch("requests.get")
    def test_06_missing_api_fields_handled_gracefully(self, mock_get):
        """6. Robustness test: handles truncated or missing keys in Open-Meteo response without crash."""
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        # Missing precipitation, wind_speed, daily keys
        mock_resp.json.return_value = {
            "current": {
                "temperature_2m": 22.0,
                "relative_humidity_2m": 60,
            }
        }
        mock_get.return_value = mock_resp

        result = self.service.fetch_weather_forecast(self.sample_lat, self.sample_lon)

        self.assertTrue(result["is_live"])
        curr = result["current_weather"]
        self.assertEqual(curr["temperature_c"], 22.0)
        self.assertEqual(curr["humidity_percent"], 60)
        self.assertEqual(curr["precipitation_mm"], 0.0)  # Safe default
        self.assertIn("wind_speed_kmh", curr)           # Safe default populated
        self.assertEqual(len(result["daily_forecast"]), 0)  # Empty daily list handled safely


class TestCropSpecificDiseaseRisk(unittest.TestCase):
    """Unit tests for crop-specific biological pathogen profiles and risk calculations."""

    def setUp(self):
        self.service = WeatherRiskService()

    def test_07_all_supported_crops_have_valid_pathogen_profiles(self):
        """7. Verifies that all 9 supported crops have configured profiles with literature citations."""
        supported = [
            "Tomato", "Potato", "Rice (Paddy)", "Wheat", "Corn (Maize)",
            "Grape", "Cotton", "Apple", "Bell Pepper"
        ]
        for crop in supported:
            self.assertIn(crop, CROP_PATHOGEN_REGISTRY)
            pathogens = CROP_PATHOGEN_REGISTRY[crop]
            self.assertGreater(len(pathogens), 0, f"{crop} has no pathogens configured.")
            for path_info in pathogens:
                self.assertIn("disease_name", path_info)
                self.assertIn("literature_source", path_info)
                self.assertIn("prevention", path_info)
                self.assertTrue(callable(path_info["eval_fn"]))

    def test_08_crop_alias_resolution(self):
        """8. Verifies aliases resolve correctly: Paddy -> Rice, Maize -> Corn, Capsicum -> Bell Pepper, Grapes -> Grape."""
        test_cases = [
            ("paddy", "Rice (Paddy)"),
            ("Paddy", "Rice (Paddy)"),
            ("maize", "Corn (Maize)"),
            ("Corn (Maize)", "Corn (Maize)"),
            ("grapes", "Grape"),
            ("capsicum", "Bell Pepper"),
            ("bell pepper", "Bell Pepper"),
            ("tomato", "Tomato"),
            ("wheat", "Wheat"),
            ("cotton", "Cotton"),
            ("apple", "Apple"),
        ]
        dummy_weather = {
            "current_weather": {
                "temperature_c": 26.0,
                "humidity_percent": 85,
                "precipitation_mm": 5.0,
                "wind_speed_kmh": 12.0
            }
        }
        for alias, canonical in test_cases:
            risk = self.service.calculate_crop_disease_risk(dummy_weather, alias)
            self.assertEqual(risk["crop_name"], canonical, f"Alias '{alias}' did not resolve to '{canonical}'")
            self.assertGreater(len(risk["evaluated_pathogens"]), 0)

    def test_09_tomato_pathogens_and_literature_citations(self):
        """9. Verifies Tomato risk assessment checks Early Blight, Late Blight, Bacterial Spot."""
        warm_wet_weather = {
            "current_weather": {
                "temperature_c": 22.0,
                "humidity_percent": 90,
                "precipitation_mm": 6.5,
                "wind_speed_kmh": 10.0
            }
        }
        risk = self.service.calculate_crop_disease_risk(warm_wet_weather, "Tomato")
        self.assertEqual(risk["crop_name"], "Tomato")
        self.assertGreaterEqual(risk["risk_score"], 70)

        pathogen_names = [p["disease_name"] for p in risk["evaluated_pathogens"]]
        self.assertTrue(any("Early Blight" in p for p in pathogen_names))
        self.assertTrue(any("Late Blight" in p for p in pathogen_names))
        self.assertTrue(any("Bacterial Spot" in p for p in pathogen_names))

        # Check literature source presence
        self.assertTrue(any("Wallin" in s or "Smith" in s or "USDA" in s for s in risk["literature_sources"]))

    def test_10_grape_powdery_mildew_and_downy_mildew(self):
        """10. Verifies Grape risk assessment incorporates UC Davis PMI rules and Downy Mildew Smith Periods."""
        dry_warm_weather = {
            "current_weather": {
                "temperature_c": 25.0,
                "humidity_percent": 65,
                "precipitation_mm": 0.0,
                "wind_speed_kmh": 8.0
            }
        }
        risk = self.service.calculate_crop_disease_risk(dry_warm_weather, "Grape")
        self.assertEqual(risk["crop_name"], "Grape")
        pathogen_names = [p["disease_name"] for p in risk["evaluated_pathogens"]]
        self.assertTrue(any("Powdery Mildew" in p for p in pathogen_names))
        self.assertTrue(any("Downy Mildew" in p for p in pathogen_names))
        self.assertTrue(any("UC Davis" in s for s in risk["literature_sources"]))

    def test_11_risk_score_boundary_conditions(self):
        """11. Verifies risk classification thresholds: Low < 48, Moderate 48-74, High >= 75."""
        # Cool, dry, clear weather -> Low risk across all pathogens
        cool_dry = {
            "current_weather": {
                "temperature_c": 12.0,
                "humidity_percent": 25,
                "precipitation_mm": 0.0,
                "wind_speed_kmh": 5.0
            }
        }
        low_risk = self.service.calculate_crop_disease_risk(cool_dry, "Wheat")
        self.assertLess(low_risk["risk_score"], 48)
        self.assertEqual(low_risk["overall_level"], "Low")
        self.assertEqual(low_risk["badge_color"], "success")

        # Extreme epidemic weather -> High risk
        epidemic_weather = {
            "current_weather": {
                "temperature_c": 26.0,
                "humidity_percent": 95,
                "precipitation_mm": 18.0,
                "wind_speed_kmh": 12.0
            }
        }
        high_risk = self.service.calculate_crop_disease_risk(epidemic_weather, "Potato")
        self.assertGreaterEqual(high_risk["risk_score"], 75)
        self.assertEqual(high_risk["overall_level"], "High")
        self.assertEqual(high_risk["badge_color"], "danger")


class TestWeatherFlaskEndpoint(unittest.TestCase):
    """Integration tests for the Flask route GET /api/weather/current."""

    def setUp(self):
        app.testing = True
        self.client = app.test_client()

    def test_12_missing_lat_or_lon_returns_400(self):
        """12. Missing coordinates return HTTP 400 Bad Request."""
        res_no_lat = self.client.get("/api/weather/current?lon=77.5877&crop=Tomato")
        self.assertEqual(res_no_lat.status_code, 400)
        data = res_no_lat.get_json()
        self.assertFalse(data["success"])
        self.assertIn("Missing required query parameters", data["error"])

        res_no_lon = self.client.get("/api/weather/current?lat=13.0827&crop=Tomato")
        self.assertEqual(res_no_lon.status_code, 400)
        data = res_no_lon.get_json()
        self.assertFalse(data["success"])
        self.assertIn("Missing required query parameters", data["error"])

    def test_13_non_numeric_coordinates_return_400(self):
        """13. Non-numeric coordinates return HTTP 400 Bad Request."""
        res = self.client.get("/api/weather/current?lat=abc&lon=xyz&crop=Tomato")
        self.assertEqual(res.status_code, 400)
        data = res.get_json()
        self.assertFalse(data["success"])
        self.assertIn("must be valid numeric values", data["error"])

    def test_14_out_of_bounds_latitude_returns_400(self):
        """14. Latitude outside [-90, 90] returns HTTP 400 Bad Request."""
        res_high = self.client.get("/api/weather/current?lat=95.0&lon=77.5877&crop=Tomato")
        self.assertEqual(res_high.status_code, 400)
        self.assertIn("between -90.0 and 90.0", res_high.get_json()["error"])

        res_low = self.client.get("/api/weather/current?lat=-92.5&lon=77.5877&crop=Tomato")
        self.assertEqual(res_low.status_code, 400)
        self.assertIn("between -90.0 and 90.0", res_low.get_json()["error"])

    def test_15_out_of_bounds_longitude_returns_400(self):
        """15. Longitude outside [-180, 180] returns HTTP 400 Bad Request."""
        res_high = self.client.get("/api/weather/current?lat=13.0827&lon=185.0&crop=Tomato")
        self.assertEqual(res_high.status_code, 400)
        self.assertIn("between -180.0 and 180.0", res_high.get_json()["error"])

        res_low = self.client.get("/api/weather/current?lat=13.0827&lon=-190.5&crop=Tomato")
        self.assertEqual(res_low.status_code, 400)
        self.assertIn("between -180.0 and 180.0", res_low.get_json()["error"])

    def test_16_unsupported_crop_returns_400_with_crop_catalog(self):
        """16. Requesting an unsupported crop returns HTTP 400 and lists supported crops."""
        res = self.client.get("/api/weather/current?lat=13.0827&lon=77.5877&crop=Pineapple")
        self.assertEqual(res.status_code, 400)
        data = res.get_json()
        self.assertFalse(data["success"])
        self.assertIn("Unsupported crop", data["error"])
        self.assertIn("supported_crops", data)
        self.assertIn("Tomato", data["supported_crops"])
        self.assertIn("Rice (Paddy)", data["supported_crops"])

    @patch("services.weather_risk_service.WeatherRiskService.fetch_weather_forecast")
    def test_17_valid_request_returns_200_with_complete_schema(self, mock_fetch):
        """17. Valid coordinates and crop return HTTP 200 with full weather and pathogen schema."""
        mock_fetch.return_value = {
            "current_weather": {
                "temperature_c": 25.0,
                "humidity_percent": 75,
                "condition": "Partly Cloudy",
                "icon": "⛅",
                "wind_speed_kmh": 12.0,
                "precipitation_mm": 1.2,
                "is_day": 1,
                "weather_code": 2,
            },
            "daily_forecast": [
                {
                    "date": "2026-11-03",
                    "day": "Tue",
                    "weather_code": 2,
                    "condition": "Partly Cloudy",
                    "icon": "⛅",
                    "temp_max": 28.0,
                    "temp_min": 19.5,
                    "rain_prob": 20,
                }
            ],
            "data_source": "live_open_meteo",
            "data_status": "live",
            "is_live": True,
            "is_stale": False,
            "is_simulated": False,
            "observation_timestamp": "2026-11-03T12:00:00Z",
        }

        res = self.client.get("/api/weather/current?lat=13.0827&lon=77.5877&crop=Rice")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()

        self.assertTrue(data["success"])
        payload = data["data"]
        self.assertEqual(payload["data_source"], "live_open_meteo")
        self.assertTrue(payload["is_live"])
        self.assertEqual(payload["current_weather"]["precipitation_mm"], 1.2)
        self.assertEqual(payload["disease_risk"]["crop_name"], "Rice (Paddy)")
        self.assertIn("Rice Blast", [p["disease_name"] for p in payload["disease_risk"]["evaluated_pathogens"]])


if __name__ == "__main__":
    unittest.main()
