"""
tests/test_store_locator.py
===========================
Comprehensive Test Suite for Agricultural Store Locator & Input Dealer Module

Covers all 18 requirements:
1. Valid GPS coordinates.
2. Missing coordinates.
3. Invalid numeric coordinates.
4. Out-of-range latitude.
5. Out-of-range longitude.
6. Successful store discovery.
7. Empty search results.
8. Duplicate store removal.
9. Haversine distance calculation.
10. Distance sorting.
11. Search radius filtering.
12. Nominatim failure.
13. Overpass API timeout.
14. Malformed external API responses.
15. Missing contact information.
16. Invalid store records & non-agri filtering.
17. API response structure.
18. Flask endpoint integration.
"""

import json
import math
import unittest
from unittest.mock import patch, MagicMock
import requests

from app import app
from services.store_service import store_service, StoreService


class TestStoreLocator(unittest.TestCase):
    """Automated tests for Agricultural Store Locator Service and Flask API"""

    def setUp(self):
        self.app = app
        self.client = self.app.test_client()
        self.service = store_service

    # =========================================================================
    # 1. Valid GPS coordinates
    # =========================================================================
    def test_01_valid_gps_coordinates(self):
        lat, lon = self.service.validate_coordinates("13.0827", "77.5877")
        self.assertAlmostEqual(lat, 13.0827)
        self.assertAlmostEqual(lon, 77.5877)

        lat2, lon2 = self.service.validate_coordinates(0.0, 0.0)
        self.assertEqual(lat2, 0.0)
        self.assertEqual(lon2, 0.0)

    # =========================================================================
    # 2. Missing coordinates
    # =========================================================================
    def test_02_missing_coordinates(self):
        with self.assertRaises(ValueError):
            self.service.validate_coordinates(None, 77.5877)

        with self.assertRaises(ValueError):
            self.service.validate_coordinates(13.0827, None)

        with self.assertRaises(ValueError):
            self.service.validate_coordinates("", "77.5877")

        with self.assertRaises(ValueError):
            self.service.validate_coordinates("13.0827", "   ")

    # =========================================================================
    # 3. Invalid numeric coordinates
    # =========================================================================
    def test_03_invalid_numeric_coordinates(self):
        with self.assertRaises(ValueError):
            self.service.validate_coordinates("not_a_number", 77.5877)

        with self.assertRaises(ValueError):
            self.service.validate_coordinates(13.0827, "invalid_lon")

        with self.assertRaises(ValueError):
            self.service.validate_coordinates(float("nan"), 77.5877)

        with self.assertRaises(ValueError):
            self.service.validate_coordinates(13.0827, float("inf"))

    # =========================================================================
    # 4. Out-of-range latitude
    # =========================================================================
    def test_04_out_of_range_latitude(self):
        with self.assertRaises(ValueError):
            self.service.validate_coordinates(91.0, 77.5877)

        with self.assertRaises(ValueError):
            self.service.validate_coordinates(-90.5, 77.5877)

    # =========================================================================
    # 5. Out-of-range longitude
    # =========================================================================
    def test_05_out_of_range_longitude(self):
        with self.assertRaises(ValueError):
            self.service.validate_coordinates(13.0827, 180.5)

        with self.assertRaises(ValueError):
            self.service.validate_coordinates(13.0827, -181.0)

    # =========================================================================
    # 6. Successful store discovery
    # =========================================================================
    def test_06_successful_store_discovery(self):
        # Query near Hebbal, Bangalore with 15 km radius
        result = self.service.find_nearby_stores(13.0827, 77.5877, radius_km=15.0, include_osm=False)
        self.assertIn("stores", result)
        self.assertGreater(result["total_found"], 0)

        store = result["stores"][0]
        self.assertIn("name", store)
        self.assertIn("store_type", store)
        self.assertIn("address", store)
        self.assertIn("latitude", store)
        self.assertIn("longitude", store)
        self.assertIn("phone", store)
        self.assertIn("distance_km", store)
        self.assertIn("verified", store)
        self.assertIn("source", store)
        self.assertIn("navigation_url", store)
        self.assertTrue(store["verified"])
        self.assertEqual(store["source"], "verified_db")
        self.assertIn("google.com/maps", store["navigation_url"])

    # =========================================================================
    # 7. Empty search results
    # =========================================================================
    def test_07_empty_search_results(self):
        # Query remote oceanic coordinates where no stores exist
        result = self.service.find_nearby_stores(0.0, 0.0, radius_km=5.0, include_osm=False)
        self.assertEqual(result["total_found"], 0)
        self.assertEqual(len(result["stores"]), 0)
        self.assertEqual(result["farmer_location"]["latitude"], 0.0)
        self.assertEqual(result["farmer_location"]["longitude"], 0.0)

    # =========================================================================
    # 8. Duplicate store removal
    # =========================================================================
    def test_08_duplicate_store_removal(self):
        # Create a mock verified DB store and duplicate OSM store within 50m
        raw_stores = [
            {
                "id": 1,
                "name": "KVK Agri Store",
                "store_type": "Certified Seed Hub",
                "address": "Hebbal Main Road",
                "latitude": 13.0358,
                "longitude": 77.5970,
                "phone": "+91 80 2341 5678",
                "distance_km": 5.3,
                "verified": True,
                "source": "verified_db"
            },
            {
                "id": "osm_node_12345",
                "name": "KVK Agri Store",
                "store_type": "Agricultural Supplies",
                "address": "Bellary Rd, Hebbal",
                "latitude": 13.0359,
                "longitude": 77.5971,
                "phone": "+91 80 2341 5678",
                "distance_km": 5.32,
                "verified": False,
                "source": "osm"
            }
        ]

        deduped = self.service._deduplicate_stores(raw_stores)
        self.assertEqual(len(deduped), 1, "Duplicate store should be merged")
        self.assertEqual(deduped[0]["source"], "verified_db", "Verified DB store should be prioritized over OSM")

    # =========================================================================
    # 9. Haversine distance calculation
    # =========================================================================
    def test_09_haversine_distance_calculation(self):
        # Identical point distance must be exactly 0.0
        d_zero = self.service.calculate_haversine(13.0827, 77.5877, 13.0827, 77.5877)
        self.assertEqual(d_zero, 0.0)

        # Distance between Bangalore (12.9716, 77.5946) and Mysore (12.2958, 76.6394) is approx 128 km
        d_bng_mys = self.service.calculate_haversine(12.9716, 77.5946, 12.2958, 76.6394)
        self.assertAlmostEqual(d_bng_mys, 128.5, delta=5.0)

        # Antipodal points domain clamping test (should not crash with math domain error)
        d_anti = self.service.calculate_haversine(0.0, 0.0, 0.0, 180.0)
        self.assertAlmostEqual(d_anti, 20015.0, delta=10.0)

    # =========================================================================
    # 10. Distance sorting
    # =========================================================================
    def test_10_distance_sorting(self):
        result = self.service.find_nearby_stores(13.0827, 77.5877, radius_km=25.0, include_osm=False)
        stores = result["stores"]
        self.assertGreater(len(stores), 1)

        # Check ascending order
        for i in range(len(stores) - 1):
            self.assertLessEqual(
                stores[i]["distance_km"],
                stores[i + 1]["distance_km"],
                "Stores must be sorted in ascending order of distance"
            )

    # =========================================================================
    # 11. Search radius filtering
    # =========================================================================
    def test_11_search_radius_filtering(self):
        # Query with radius = 5.0 km
        res_5km = self.service.find_nearby_stores(13.0827, 77.5877, radius_km=5.0, include_osm=False)
        for s in res_5km["stores"]:
            self.assertLessEqual(s["distance_km"], 5.0, "Store distance exceeds 5 km radius")

        # Query with radius = 25.0 km
        res_25km = self.service.find_nearby_stores(13.0827, 77.5877, radius_km=25.0, include_osm=False)
        self.assertGreaterEqual(len(res_25km["stores"]), len(res_5km["stores"]))

    # =========================================================================
    # 12. Nominatim failure
    # =========================================================================
    @patch("requests.get")
    def test_12_nominatim_failure(self, mock_get):
        mock_get.side_effect = requests.RequestException("Nominatim connection refused")
        resolved_name = self.service.reverse_geocode_nominatim(13.0827, 77.5877)
        self.assertIn("13.0827", resolved_name)
        self.assertIn("77.5877", resolved_name)

    # =========================================================================
    # 13. Overpass API timeout
    # =========================================================================
    @patch("requests.post")
    def test_13_overpass_api_timeout(self, mock_post):
        mock_post.side_effect = requests.Timeout("Overpass connection timed out")
        osm_stores = self.service.fetch_osm_stores(13.0827, 77.5877, radius_km=15.0)
        self.assertEqual(osm_stores, [], "Timeout must result in graceful empty list")

    # =========================================================================
    # 14. Malformed external API responses
    # =========================================================================
    @patch("requests.post")
    def test_14_malformed_external_api_responses(self, mock_post):
        # Response with invalid JSON / non-dict elements
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {"elements": ["invalid_string", 1234, None, {}]}
        mock_post.return_value = mock_resp

        osm_stores = self.service.fetch_osm_stores(13.0827, 77.5877, radius_km=15.0)
        self.assertEqual(osm_stores, [], "Malformed elements must be skipped safely")

    # =========================================================================
    # 15. Missing contact information
    # =========================================================================
    def test_15_missing_contact_information(self):
        raw_elements = [
            {
                "type": "node",
                "id": 99991,
                "lat": 13.05,
                "lon": 77.58,
                "tags": {
                    "name": "Cauvery Agri Inputs",
                    "shop": "agrarian"
                    # No phone tag present
                }
            }
        ]
        parsed = self.service._parse_overpass_elements(raw_elements, 13.0827, 77.5877, 15.0)
        self.assertEqual(len(parsed), 1)
        self.assertEqual(parsed[0]["phone"], "Not listed in directory")

    # =========================================================================
    # 16. Invalid store records & non-agri filtering
    # =========================================================================
    def test_16_invalid_store_records(self):
        # 1. Non-agri supermarket
        self.assertFalse(self.service._is_valid_agri_element({
            "name": "City Supermarket",
            "shop": "supermarket"
        }))

        # 2. Bank matching 'agri' keyword
        self.assertFalse(self.service._is_valid_agri_element({
            "name": "Agri Development Bank",
            "amenity": "bank"
        }))

        # 3. Jewelry matching 'agri' keyword
        self.assertFalse(self.service._is_valid_agri_element({
            "name": "Agri Gold Jewels",
            "shop": "jewelry"
        }))

        # 4. Valid agrarian shop
        self.assertTrue(self.service._is_valid_agri_element({
            "name": "Kisan Beeja Kendra",
            "shop": "agrarian"
        }))

        # 5. Valid fertilizer shop
        self.assertTrue(self.service._is_valid_agri_element({
            "name": "Sri Rama Fertilizers",
            "shop": "fertilizer"
        }))

    # =========================================================================
    # 17. API response structure
    # =========================================================================
    def test_17_api_response_structure(self):
        result = self.service.find_nearby_stores(13.0827, 77.5877, radius_km=15.0, include_osm=False)
        self.assertIn("farmer_location", result)
        self.assertIn("radius_km", result)
        self.assertIn("total_found", result)
        self.assertIn("verified_count", result)
        self.assertIn("osm_count", result)
        self.assertIn("osm_status", result)
        self.assertIn("stores", result)
        self.assertIn("disclaimer", result)
        self.assertIn("not guarantee live product stock", result["disclaimer"].lower())

    # =========================================================================
    # 18. Flask endpoint integration
    # =========================================================================
    def test_18_flask_endpoint_integration(self):
        # Missing coordinates -> 400
        r_missing = self.client.get("/api/stores/nearby")
        self.assertEqual(r_missing.status_code, 400)
        d_missing = json.loads(r_missing.data)
        self.assertFalse(d_missing["success"])
        self.assertIn("Missing required GPS coordinates", d_missing["error"])

        # Invalid numeric coordinates -> 400
        r_invalid = self.client.get("/api/stores/nearby?lat=abc&lon=77.58")
        self.assertEqual(r_invalid.status_code, 400)
        d_invalid = json.loads(r_invalid.data)
        self.assertIn("Invalid numeric coordinates", d_invalid["error"])

        # Out-of-bounds coordinates -> 400
        r_bounds = self.client.get("/api/stores/nearby?lat=120.0&lon=77.58")
        self.assertEqual(r_bounds.status_code, 400)
        d_bounds = json.loads(r_bounds.data)
        self.assertIn("out of bounds", d_bounds["error"].lower())

        # Invalid radius -> 400
        r_radius = self.client.get("/api/stores/nearby?lat=13.0827&lon=77.5877&radius=-5")
        self.assertEqual(r_radius.status_code, 400)
        d_radius = json.loads(r_radius.data)
        self.assertIn("Search radius out of bounds", d_radius["error"])

        # Valid request -> 200
        r_valid = self.client.get("/api/stores/nearby?lat=13.0827&lon=77.5877&radius=15")
        self.assertEqual(r_valid.status_code, 200)
        d_valid = json.loads(r_valid.data)
        self.assertTrue(d_valid["success"])
        self.assertIn("data", d_valid)
        self.assertGreater(d_valid["data"]["total_found"], 0)


if __name__ == "__main__":
    unittest.main()
