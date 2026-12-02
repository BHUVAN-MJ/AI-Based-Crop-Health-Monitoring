import unittest
import numpy as np
import cv2
import requests
from unittest.mock import patch, MagicMock
from services.satellite_service import satellite_service
from database.db import db
from app import app
from tests.test_db_isolation import create_isolated_test_db, cleanup_isolated_test_db


class TestSatelliteServiceHonestyAndIntegrity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_dir, cls.test_db_path, cls.real_db_path = create_isolated_test_db(prefix="test_sat_")

    @classmethod
    def tearDownClass(cls):
        cleanup_isolated_test_db(cls.temp_dir, cls.real_db_path)

    def setUp(self):
        self.client = app.test_client()
    """
    Tests verification of genuine ESRI World Imagery integration,
    GLI (Green Leaf Index) optical formulas, safe error handling on network failure,
    heuristic RGB greenness classification, honest cloud coverage reporting,
    and genuine citation metadata retrieval.
    """

    def test_provider_metadata_authenticity(self):
        """Verifies provider is ESRI World Imagery and no false Sentinel-2/multispectral claims exist."""
        metadata = satellite_service._fetch_satellite_metadata(13.0827, 77.5877)

        # 1. Honest Provider
        self.assertEqual(metadata["provider"], "ESRI World Imagery")
        self.assertNotIn("Sentinel", metadata["provider"])
        self.assertNotIn("ESA", metadata["provider"])

        # 2. Honest Spectral Bands (RGB only, no fake NIR B08)
        self.assertIn("RGB", metadata["spectral_bands"])
        self.assertNotIn("B08", metadata["spectral_bands"])
        self.assertNotIn("NIR", metadata["spectral_bands"].split("(")[0])  # Only in clarifying notice
        self.assertNotIn("B04", metadata["spectral_bands"])

        # 3. Cloud coverage must be strictly 'Not available' (no false clear-tile claims)
        self.assertEqual(metadata["cloud_coverage"], "Not available")

    def test_cloud_coverage_field_correction(self):
        """Verifies cloud coverage does not claim 'Clear composite tile' when metadata is absent."""
        metadata = satellite_service._fetch_satellite_metadata(13.0827, 77.5877)
        self.assertEqual(metadata["cloud_coverage"], "Not available")
        self.assertNotIn("Clear composite tile", metadata["cloud_coverage"])

    def test_esri_citation_layer_parsing_success(self):
        """Verifies ESRI Layer 0 citation attributes are properly extracted when reachable."""
        mock_citation = {
            "acquisition_date": "2026-01-08",
            "acquisition_date_raw": "2026-01-08",
            "native_resolution": "0.5m / pixel (native sensor GSD)",
            "displayed_tile_resolution": "~1.16m / pixel (served Web Mercator tile at zoom 17)",
            "resolution": "Native: 0.5m / pixel (native sensor GSD) | Displayed Tile: ~1.16m / pixel (served Web Mercator tile at zoom 17)",
            "sensor": "WV02 / Vivid Advanced / Vantor",
            "attributes": {"SRC_DATE": 20260108, "SRC_RES": 0.5, "SRC_DESC": "WV02", "MinMapLevel": 12, "MaxMapLevel": 19, "DrawOrder": 80}
        }
        with patch.object(satellite_service, "_fetch_esri_citation_metadata", return_value=mock_citation):
            metadata = satellite_service._fetch_satellite_metadata(13.0827, 77.5877)
            self.assertEqual(metadata["acquisition_date"], "2026-01-08")
            self.assertIn("0.5m / pixel", metadata["native_resolution"])
            self.assertIn("zoom 17", metadata["displayed_tile_resolution"])
            self.assertEqual(metadata["sensor"], "WV02 / Vivid Advanced / Vantor")
            self.assertIn("capture date: 2026-01-08", metadata["status"])

    def test_esri_citation_layer_unavailable_fallback(self):
        """When citation layer is unreachable or blocked by network, fields must be 'Not available', never fabricated."""
        with patch.object(satellite_service, "_fetch_esri_citation_metadata", return_value=None):
            metadata = satellite_service._fetch_satellite_metadata(13.0827, 77.5877)
            self.assertEqual(metadata["acquisition_date"], "Not available")
            self.assertEqual(metadata["native_resolution"], "Not available")
            self.assertEqual(metadata["resolution"], "Not available")
            self.assertEqual(metadata["sensor"], "Not available")
            self.assertIn("capture date not available", metadata["status"])

    def test_multiple_overlapping_citation_footprints_selects_correct_zoom(self):
        """When query returns multiple footprints, selects the footprint covering actual tile zoom (zoom 17)."""
        features = [
            {"attributes": {"MinMapLevel": 0, "MaxMapLevel": 10, "DrawOrder": 10, "SRC_DATE": 20200101, "SRC_DESC": "Landsat"}},
            {"attributes": {"MinMapLevel": 11, "MaxMapLevel": 14, "DrawOrder": 30, "SRC_DATE": 20220601, "SRC_DESC": "MODIS"}},
            {"attributes": {"MinMapLevel": 12, "MaxMapLevel": 19, "DrawOrder": 80, "SRC_DATE": 20260108, "SRC_DESC": "WV02"}}
        ]
        selected = satellite_service._select_citation_footprint(features, target_zoom=17)
        self.assertIsNotNone(selected)
        self.assertEqual(selected["SRC_DESC"], "WV02")
        self.assertEqual(selected["SRC_DATE"], 20260108)

    def test_citation_footprints_draw_order_precedence(self):
        """When multiple footprints cover zoom 17, highest DrawOrder (top rendering layer) takes precedence."""
        features = [
            {"attributes": {"MinMapLevel": 12, "MaxMapLevel": 19, "DrawOrder": 40, "SRC_DATE": 20230501, "SRC_DESC": "OlderLayer"}},
            {"attributes": {"MinMapLevel": 12, "MaxMapLevel": 19, "DrawOrder": 90, "SRC_DATE": 20260108, "SRC_DESC": "TopLayer"}}
        ]
        selected = satellite_service._select_citation_footprint(features, target_zoom=17)
        self.assertIsNotNone(selected)
        self.assertEqual(selected["SRC_DESC"], "TopLayer")

    def test_missing_zoom_metadata_returns_none_not_arbitrary(self):
        """When features lack MinMapLevel/MaxMapLevel metadata, returns None rather than picking arbitrarily."""
        features = [
            {"attributes": {"SRC_DATE": 20250101, "SRC_DESC": "AmbiguousNoZoom"}}
        ]
        selected = satellite_service._select_citation_footprint(features, target_zoom=17)
        self.assertIsNone(selected)

    def test_no_matching_zoom_level_returns_none(self):
        """When footprints only cover other zoom levels (e.g. 1-10), returns None rather than wrong tile metadata."""
        features = [
            {"attributes": {"MinMapLevel": 1, "MaxMapLevel": 10, "DrawOrder": 50, "SRC_DATE": 20210101, "SRC_DESC": "OverviewOnly"}}
        ]
        selected = satellite_service._select_citation_footprint(features, target_zoom=17)
        self.assertIsNone(selected)

    def test_citation_layer_endpoint_is_layer_4_not_layer_0(self):
        """Verifies citation queries target Layer 4 ('Citations') and never confuse Layer 0 ('World Imagery')."""
        self.assertEqual(satellite_service.citation_layer_id, 4)
        self.assertEqual(satellite_service.citation_layer_name, "Citations")
        self.assertIn("/MapServer/4/query", satellite_service.citation_layer_url)
        self.assertNotIn("/MapServer/0/query", satellite_service.citation_layer_url)

        with patch("requests.get") as mock_get:
            mock_resp = MagicMock()
            mock_resp.status_code = 200
            mock_resp.json.return_value = {"features": []}
            mock_get.return_value = mock_resp

            satellite_service._fetch_esri_citation_metadata(13.0827, 77.5877, zoom=17)
            called_url = mock_get.call_args[0][0]
            self.assertIn("/MapServer/4/query", called_url)
            self.assertNotIn("/MapServer/0/query", called_url)

    def test_missing_or_changed_fields_produce_safe_not_available_values(self):
        """When citation feature attributes are missing or schema changes, produces safe 'Not available' values."""
        sparse_feat = {
            "attributes": {
                "MinMapLevel": 12, "MaxMapLevel": 19, "DrawOrder": 80,
                "SRC_DATE": None, "SRC_RES": None, "SRC_DESC": None, "NICE_NAME": None
            }
        }
        with patch("requests.get") as mock_get:
            mock_resp = MagicMock()
            mock_resp.status_code = 200
            mock_resp.json.return_value = {"features": [sparse_feat]}
            mock_get.return_value = mock_resp

            citation = satellite_service._fetch_esri_citation_metadata(13.0827, 77.5877, zoom=17)
            self.assertIsNotNone(citation)
            self.assertEqual(citation["acquisition_date"], "Not available")
            self.assertEqual(citation["native_resolution"], "Not available")
            self.assertEqual(citation["sensor"], "Not available")

    def test_gli_analysis_functions_cleanly_when_citation_metadata_unavailable(self):
        """When citation layer is unreachable (e.g. offline/error), GLI analysis and grid mapping continue safely."""
        mock_tile = np.zeros((256, 256, 3), dtype=np.uint8)
        mock_tile[:, :, 0] = 50
        mock_tile[:, :, 1] = 140
        mock_tile[:, :, 2] = 60

        with patch.object(satellite_service, "_fetch_satellite_tile", return_value=mock_tile):
            with patch.object(satellite_service, "_fetch_esri_citation_metadata", return_value=None):
                res = satellite_service.analyze_field(13.0827, 77.5877, "Test Field", "Tomato")
                self.assertTrue(res["imagery_available"])
                self.assertEqual(res["data_status"], "ok")
                self.assertEqual(len(res["grid_matrix"]), 16)
                self.assertGreater(res["field_analysis"]["rgb_greenness_score"], 0)
                self.assertEqual(res["satellite_info"]["acquisition_date"], "Not available")
                self.assertEqual(res["satellite_info"]["sensor"], "Not available")

    def test_native_versus_displayed_resolution_distinction(self):
        """Verifies distinct separation of native sensor resolution (SRC_RES) and served tile resolution."""
        mock_feat = {
            "attributes": {
                "MinMapLevel": 12, "MaxMapLevel": 19, "DrawOrder": 80,
                "SRC_DATE": 20260108, "SRC_RES": 0.5, "SRC_DESC": "WV02", "NICE_NAME": "Vivid Advanced"
            }
        }
        with patch("requests.get") as mock_get:
            mock_resp = MagicMock()
            mock_resp.status_code = 200
            mock_resp.json.return_value = {"features": [mock_feat]}
            mock_get.return_value = mock_resp

            citation = satellite_service._fetch_esri_citation_metadata(13.0827, 77.5877, zoom=17)
            self.assertIsNotNone(citation)
            self.assertEqual(citation["native_resolution"], "0.5m / pixel (native sensor GSD)")
            self.assertIn("served Web Mercator tile at zoom 17", citation["displayed_tile_resolution"])
            self.assertIn("Native: 0.5m / pixel", citation["resolution"])
            self.assertIn("Displayed Tile:", citation["resolution"])

    def test_deprecated_score_alias_behavior(self):
        """Verifies overall_health_score is retained only as a deprecated alias, with clear deprecation warning."""
        mock_tile = np.zeros((256, 256, 3), dtype=np.uint8)
        mock_tile[:, :, 0] = 50
        mock_tile[:, :, 1] = 140
        mock_tile[:, :, 2] = 60

        with patch.object(satellite_service, "_fetch_satellite_tile", return_value=mock_tile):
            res = satellite_service.analyze_field(13.0827, 77.5877, "North Field", "Tomato")
            fa = res["field_analysis"]

            # Both fields exist with identical value
            self.assertIn("rgb_greenness_score", fa)
            self.assertIn("overall_health_score", fa)
            self.assertEqual(fa["rgb_greenness_score"], fa["overall_health_score"])

            # Deprecation notice exists in result
            self.assertIn("deprecated_fields", res)
            self.assertIn("overall_health_score", res["deprecated_fields"])

    def test_neutral_scouting_messages_no_unsupported_agronomy(self):
        """Verifies cell action recommendations contain neutral scouting notes, not agronomic cultivation commands."""
        mock_tile = np.zeros((256, 256, 3), dtype=np.uint8)
        mock_tile[:, :, 0] = 50
        mock_tile[:, :, 1] = 140
        mock_tile[:, :, 2] = 60

        with patch.object(satellite_service, "_fetch_satellite_tile", return_value=mock_tile):
            res = satellite_service.analyze_field(13.0827, 77.5877, "North Field", "Tomato")
            for cell in res["grid_matrix"]:
                rec = cell["action_recommendation"]
                self.assertNotIn("Maintain standard field cultivation", rec)
                self.assertIn("optical green", rec.lower())

    def test_no_confirmed_crop_health_or_disease_claims_from_gli(self):
        """Verifies payload explicitly disclaims crop health or disease diagnoses from GLI."""
        mock_tile = np.zeros((256, 256, 3), dtype=np.uint8)
        mock_tile[:, :, 0] = 50
        mock_tile[:, :, 1] = 140
        mock_tile[:, :, 2] = 60

        with patch.object(satellite_service, "_fetch_satellite_tile", return_value=mock_tile):
            res = satellite_service.analyze_field(13.0827, 77.5877, "North Field", "Tomato")
            fa = res["field_analysis"]

            self.assertIn("Lower greenness is a reason for field inspection, not proof of disease or crop stress", fa["disclaimer"])
            self.assertIn("vegetation_detection_notice", res)
            self.assertIn("not an agronomic diagnosis", res["vegetation_detection_notice"])

    def test_network_failure_returns_unavailable_no_silent_fallback(self):
        """When ESRI tile cannot be fetched, service must return imagery_unavailable and not fake data."""
        with patch.object(satellite_service, "_fetch_satellite_tile", return_value=None):
            res = satellite_service.analyze_field(13.0827, 77.5877, allow_demo=False)

            self.assertFalse(res["imagery_available"])
            self.assertEqual(res["data_status"], "imagery_unavailable")
            self.assertFalse(res["has_vegetation"])
            self.assertEqual(len(res["grid_matrix"]), 0)
            self.assertIsNone(res["heatmap_image"])
            self.assertIn("unavailable", res["reason"].lower())

    def test_demo_mode_explicitly_labeled(self):
        """Demo mode must be explicitly flagged and distinct from real imagery."""
        with patch.object(satellite_service, "_fetch_satellite_tile", return_value=None):
            res = satellite_service.analyze_field(13.0827, 77.5877, allow_demo=True)

            self.assertTrue(res["is_demo"])
            self.assertEqual(res["data_status"], "demo_simulated")
            self.assertEqual(len(res["grid_matrix"]), 16)

    def test_gli_calculated_only_from_rgb_imagery(self):
        """Verifies GLI = (2G - R - B) / (2G + R + B) directly on known pixel values."""
        # Create a mock 256x256 BGR image with strong green foliage:
        # B = 40, G = 160, R = 50
        # Expected GLI: (2*160 - 50 - 40) / (2*160 + 50 + 40) = (320 - 90) / (320 + 90) = 230 / 410 ≈ 0.561
        mock_tile = np.zeros((256, 256, 3), dtype=np.uint8)
        mock_tile[:, :, 0] = 40   # Blue
        mock_tile[:, :, 1] = 160  # Green
        mock_tile[:, :, 2] = 50   # Red

        has_veg, mean_gli, reason = satellite_service._check_vegetation_presence(13.0827, 77.5877, tile_img=mock_tile)
        self.assertTrue(has_veg)
        self.assertAlmostEqual(mean_gli, 0.561, places=1)

        resized, gli_matrix, is_demo = satellite_service._generate_spectral_field(13.0827, 77.5877, tile_img=mock_tile)
        self.assertFalse(is_demo)
        self.assertAlmostEqual(float(np.mean(gli_matrix)), 0.561, places=1)

    def test_non_vegetated_tile_correctly_rejected(self):
        """Gray asphalt/pavement tile (equal RGB) should not show crop canopy."""
        # B = 90, G = 90, R = 90 -> GLI = (180 - 90 - 90) / (180 + 90 + 90) = 0.0
        mock_tile = np.full((256, 256, 3), 90, dtype=np.uint8)

        has_veg, mean_gli, reason = satellite_service._check_vegetation_presence(13.0827, 77.5877, tile_img=mock_tile)
        self.assertFalse(has_veg)
        self.assertLessEqual(mean_gli, 0.01)

    def test_rgb_greenness_score_formula_and_limitations(self):
        """Verifies rgb_greenness_score is present, documented with formula and non-agronomic limitations."""
        mock_tile = np.zeros((256, 256, 3), dtype=np.uint8)
        mock_tile[:, :, 0] = 50
        mock_tile[:, :, 1] = 140
        mock_tile[:, :, 2] = 60

        with patch.object(satellite_service, "_fetch_satellite_tile", return_value=mock_tile):
            res = satellite_service.analyze_field(13.0827, 77.5877, "North Field", "Tomato")
            fa = res["field_analysis"]

            self.assertIn("rgb_greenness_score", fa)
            self.assertGreaterEqual(fa["rgb_greenness_score"], 0.0)
            self.assertLessEqual(fa["rgb_greenness_score"], 100.0)

            # Check explanation and formula
            self.assertIn("rgb_greenness_score_formula", fa)
            self.assertIn("clip", fa["rgb_greenness_score_formula"])
            self.assertIn("Limitations", fa["rgb_greenness_score_formula"])
            self.assertIn("cannot establish crop health", fa["rgb_greenness_score_formula"])

    def test_heuristic_optical_greenness_classes(self):
        """Verifies categories are labeled as heuristic optical greenness classes, not confirmed health diagnoses."""
        mock_tile = np.zeros((256, 256, 3), dtype=np.uint8)
        mock_tile[:, :, 0] = 50
        mock_tile[:, :, 1] = 140
        mock_tile[:, :, 2] = 60

        with patch.object(satellite_service, "_fetch_satellite_tile", return_value=mock_tile):
            res = satellite_service.analyze_field(13.0827, 77.5877, "North Field", "Tomato")
            fa = res["field_analysis"]

            # Field analysis category type and disclaimers
            self.assertEqual(fa["category_type"], "heuristic_optical_greenness")
            self.assertIn("classification_disclaimer", fa)
            self.assertIn("heuristic optical greenness", fa["classification_disclaimer"])
            self.assertIn("not constitute agronomically validated", fa["classification_disclaimer"])

            # Grid cells
            grid = res["grid_matrix"]
            self.assertEqual(len(grid), 16)
            for cell in grid:
                self.assertIn(
                    cell["greenness_category"],
                    [
                        "Higher Greenness (RGB Heuristic)",
                        "Moderate Greenness (RGB Heuristic)",
                        "Lower Greenness / Non-Vegetative (RGB Heuristic)"
                    ]
                )
                self.assertIn("Heuristic", cell["status_badge"])

    def test_full_field_analysis_with_valid_optical_imagery(self):
        """Verifies that full 4x4 grid and heatmap work cleanly with valid optical imagery."""
        # Mock valid optical tile
        mock_tile = np.zeros((256, 256, 3), dtype=np.uint8)
        mock_tile[:, :, 0] = 50
        mock_tile[:, :, 1] = 140
        mock_tile[:, :, 2] = 60

        with patch.object(satellite_service, "_fetch_satellite_tile", return_value=mock_tile):
            res = satellite_service.analyze_field(13.0827, 77.5877, "North Field", "Tomato")

            self.assertTrue(res["imagery_available"])
            self.assertEqual(res["data_status"], "ok")
            self.assertFalse(res["is_demo"])

            # Verify honest terminology
            fa = res["field_analysis"]
            self.assertEqual(fa["vegetation_index"], "GLI (Green Leaf Index) / RGB Canopy Greenness")
            self.assertIn("mean_gli", fa)
            self.assertGreater(fa["mean_gli"], 0.0)
            self.assertIn("disclaimer", fa)
            self.assertIn("GLI is an RGB visual greenness indicator", fa["disclaimer"])

            # Verify 4x4 Grid Matrix
            grid = res["grid_matrix"]
            self.assertEqual(len(grid), 16)
            self.assertEqual(grid[0]["greenness_category"], "Higher Greenness (RGB Heuristic)")
            self.assertIn("status_badge", grid[0])
            self.assertIn("🟢", grid[0]["status_badge"])

            # Verify Heatmap
            self.assertTrue(res["heatmap_image"].startswith("data:image/png;base64,"))

    # =========================================================
    # STEP: SATELLITE FIELD ANALYSIS AUDIT SCENARIO TESTS (1 - 11)
    # =========================================================
    def test_scenario_01_esri_tile_retrieval(self):
        """Scenario 1: ESRI tile retrieval succeeds with valid tile and handles corrupt/empty response."""
        # 1. Successful tile retrieval
        np.random.seed(42)
        valid_img = np.random.randint(40, 200, (256, 256, 3), dtype=np.uint8)
        _, encoded_bytes = cv2.imencode(".png", valid_img)

        with patch("requests.get") as mock_get:
            mock_resp = MagicMock()
            mock_resp.status_code = 200
            mock_resp.content = encoded_bytes.tobytes()
            mock_get.return_value = mock_resp

            tile = satellite_service._fetch_satellite_tile(13.0827, 77.5877, zoom=17)
            self.assertIsNotNone(tile)
            self.assertEqual(tile.shape, (256, 256, 3))

        # 2. Corrupt or empty tile returns None safely
        with patch("requests.get") as mock_get:
            mock_resp = MagicMock()
            mock_resp.status_code = 200
            mock_resp.content = b"short"  # < 1000 bytes
            mock_get.return_value = mock_resp

            tile = satellite_service._fetch_satellite_tile(13.0827, 77.5877, zoom=17)
            self.assertIsNone(tile)

        # 3. HTTP error returns None safely
        with patch("requests.get") as mock_get:
            mock_resp = MagicMock()
            mock_resp.status_code = 404
            mock_resp.content = b""
            mock_get.return_value = mock_resp

            tile = satellite_service._fetch_satellite_tile(13.0827, 77.5877, zoom=17)
            self.assertIsNone(tile)

    def test_scenario_02_esri_image_processing(self):
        """Scenario 2: ESRI image processing resizes properly and applies foliage mask filtering."""
        test_tile = np.zeros((300, 300, 3), dtype=np.uint8)
        test_tile[:, :, 0] = 40   # Blue
        test_tile[:, :, 1] = 170  # Green
        test_tile[:, :, 2] = 50   # Red

        resized, gli, is_demo = satellite_service._generate_spectral_field(13.0827, 77.5877, tile_img=test_tile)
        self.assertEqual(resized.shape, (256, 256, 3))
        self.assertEqual(gli.shape, (256, 256))
        self.assertFalse(is_demo)

        has_veg, mean_gli, reason = satellite_service._check_vegetation_presence(13.0827, 77.5877, tile_img=test_tile)
        self.assertTrue(has_veg)
        self.assertGreater(mean_gli, 0.10)
        self.assertIn("Green canopy coverage detected", reason)

    def test_scenario_03_coordinate_validation(self):
        """Scenario 3: Coordinate validation checks latitude/longitude boundaries and types."""
        mock_tile = np.zeros((256, 256, 3), dtype=np.uint8)
        mock_tile[:, :, 1] = 150
        with patch.object(satellite_service, "_fetch_satellite_tile", return_value=mock_tile):
            resp = self.client.post("/api/satellite/analyze", json={"latitude": 13.0827, "longitude": 77.5877})
            self.assertEqual(resp.status_code, 200)
            self.assertTrue(resp.get_json()["success"])

        # Latitude out of bounds
        resp_bad_lat = self.client.post("/api/satellite/analyze", json={"latitude": 95.0, "longitude": 77.5877})
        self.assertEqual(resp_bad_lat.status_code, 400)
        self.assertIn("latitude", resp_bad_lat.get_json()["error"].lower())

        resp_bad_lat2 = self.client.post("/api/satellite/analyze", json={"latitude": -95.0, "longitude": 77.5877})
        self.assertEqual(resp_bad_lat2.status_code, 400)

        # Longitude out of bounds
        resp_bad_lon = self.client.post("/api/satellite/analyze", json={"latitude": 13.0827, "longitude": 185.0})
        self.assertEqual(resp_bad_lon.status_code, 400)
        self.assertIn("longitude", resp_bad_lon.get_json()["error"].lower())

        # Invalid non-numeric values
        resp_bad_type = self.client.post("/api/satellite/analyze", json={"latitude": "invalid_lat", "longitude": 77.5877})
        self.assertEqual(resp_bad_type.status_code, 400)

    def test_scenario_04_gli_calculation(self):
        """Scenario 4: GLI calculation adheres to (2G - R - B) / (2G + R + B) with zero denominator safeguards."""
        # Pure green
        green_tile = np.zeros((10, 10, 3), dtype=np.uint8)
        green_tile[:, :, 1] = 255
        _, gli_green, _ = satellite_service._generate_spectral_field(13.0827, 77.5877, tile_img=green_tile)
        self.assertAlmostEqual(float(np.mean(gli_green)), 1.0, places=2)

        # Pure neutral gray
        gray_tile = np.full((10, 10, 3), 128, dtype=np.uint8)
        _, gli_gray, _ = satellite_service._generate_spectral_field(13.0827, 77.5877, tile_img=gray_tile)
        self.assertAlmostEqual(float(np.mean(gli_gray)), 0.0, places=2)

        # Pure black (zero denominator safeguard)
        black_tile = np.zeros((10, 10, 3), dtype=np.uint8)
        _, gli_black, _ = satellite_service._generate_spectral_field(13.0827, 77.5877, tile_img=black_tile)
        self.assertFalse(np.isnan(gli_black).any())
        self.assertFalse(np.isinf(gli_black).any())

    def test_scenario_05_field_grid_generation(self):
        """Scenario 5: Generates exact 16-cell field grid (A1 to D4) with bounds and greenness categories."""
        mock_tile = np.zeros((256, 256, 3), dtype=np.uint8)
        mock_tile[:, :, 0] = 50
        mock_tile[:, :, 1] = 150
        mock_tile[:, :, 2] = 60

        with patch.object(satellite_service, "_fetch_satellite_tile", return_value=mock_tile):
            res = satellite_service.analyze_field(13.0827, 77.5877, "Farm Alpha", "Tomato")
            grid = res["grid_matrix"]
            self.assertEqual(len(grid), 16)

            expected_codes = [f"{col}{row}" for row in range(1, 5) for col in ["A", "B", "C", "D"]]
            actual_codes = [cell["grid_code"] for cell in grid]
            self.assertEqual(actual_codes, expected_codes)

            for cell in grid:
                self.assertIn("bounds", cell)
                self.assertEqual(len(cell["bounds"]), 2)
                self.assertIn("mean_gli", cell)
                self.assertIn("greenness_category", cell)
                self.assertIn("status_badge", cell)
                self.assertIn("action_recommendation", cell)

    def test_scenario_06_satellite_page_loads_without_cdse_credentials(self):
        """Scenario 6: Satellite page loads without CDSE credentials; no Copernicus alerts rendered."""
        with patch.dict("os.environ", {}, clear=True):
            resp = self.client.get("/")
            self.assertEqual(resp.status_code, 200)
            html = resp.get_data(as_text=True)
            self.assertIn("ESRI World Imagery", html)
            self.assertIn("satellite-leaflet-map", html)
            self.assertNotIn("Copernicus CDSE API Credentials Required", html)
            self.assertNotIn("COPERNICUS_CDSE_CLIENT_ID", html)

    def test_scenario_07_no_copernicus_credentials_required(self):
        """Scenario 7: No Copernicus credentials are required in environment or API status."""
        with patch.dict("os.environ", {}, clear=True):
            resp = self.client.get("/api/satellite/status")
            self.assertEqual(resp.status_code, 200)
            data = resp.get_json()
            self.assertTrue(data["success"])
            self.assertEqual(data["provider"], "ESRI World Imagery")
            self.assertEqual(data["vegetation_index"], "GLI")
            self.assertFalse(data["requires_credentials"])
            self.assertNotIn("sentinel2", data)

    def test_scenario_08_esri_imagery_selected_by_default(self):
        """Scenario 8: ESRI imagery is selected by default as the sole satellite provider."""
        resp = self.client.get("/api/satellite/status")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["default_mode"], "esri")
        self.assertTrue(data["esri_available"])

    def test_scenario_09_api_timeout_handling(self):
        """Scenario 9: API timeouts in ESRI tile retrieval handled safely without crash."""
        with patch("requests.get", side_effect=requests.Timeout("Tile request timed out")):
            tile = satellite_service._fetch_satellite_tile(13.0827, 77.5877)
            self.assertIsNone(tile)

            res = satellite_service.analyze_field(13.0827, 77.5877, "Timeout Field", "Tomato")
            self.assertFalse(res["imagery_available"])
            self.assertEqual(res["data_status"], "imagery_unavailable")

    def test_scenario_10_database_persistence(self):
        """Scenario 10: Field analysis results are persisted to satellite_images, field_analysis, and field_grid."""
        mock_tile = np.zeros((256, 256, 3), dtype=np.uint8)
        mock_tile[:, :, 1] = 160
        mock_tile[:, :, 0] = 50
        mock_tile[:, :, 2] = 50

        with patch.object(satellite_service, "_fetch_satellite_tile", return_value=mock_tile):
            res = satellite_service.analyze_field(13.0827, 77.5877, "Persistence Field", "Tomato")
            self.assertTrue(res["imagery_available"])

            sat_row = db.execute_query(
                "SELECT * FROM satellite_images WHERE provider = %s ORDER BY id DESC LIMIT 1",
                ("ESRI World Imagery",),
                fetch_one=True
            )
            self.assertIsNotNone(sat_row)
            self.assertEqual(sat_row["provider"], "ESRI World Imagery")

            analysis_row = db.execute_query(
                "SELECT * FROM field_analysis WHERE satellite_image_id = %s",
                (sat_row["id"],),
                fetch_one=True
            )
            self.assertIsNotNone(analysis_row)
            self.assertEqual(analysis_row["vegetation_index_type"], "GLI")

            grid_rows = db.execute_query(
                "SELECT * FROM field_grid WHERE field_analysis_id = %s",
                (analysis_row["id"],)
            )
            self.assertEqual(len(grid_rows), 16)

    def test_scenario_11_existing_satellite_functionality(self):
        """Scenario 11: Existing satellite functionality, synthetic demo labeling, and citation metadata preserved."""
        res_demo = satellite_service.analyze_field(13.0827, 77.5877, "Demo Field", "Tomato", allow_demo=True)
        self.assertTrue(res_demo["is_demo"])
        self.assertEqual(res_demo["data_status"], "demo_simulated")
        self.assertEqual(len(res_demo["grid_matrix"]), 16)

        meta = satellite_service._fetch_satellite_metadata(13.0827, 77.5877)
        self.assertEqual(meta["provider"], "ESRI World Imagery")
        self.assertIn("RGB", meta["spectral_bands"])
        self.assertIn("not a multispectral NDVI", meta["notice"])


if __name__ == "__main__":
    unittest.main()
