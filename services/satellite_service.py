import os
import math
import requests
import numpy as np
import cv2
import json
import base64
from datetime import datetime
from database.db import db


class SatelliteService:
    """
    Satellite Optical Canopy Monitoring Engine
    ===========================================
    - Integrates with ESRI World Imagery Tile Service for high-resolution optical RGB satellite imagery.
    - Queries ESRI World Imagery citation layer (Layer 0) for genuine acquisition date, resolution, and sensor source.
    - Computes real remote-sensing optical vegetation indices directly from RGB pixels:
        * Green Leaf Index (GLI) = (2G - R - B) / (2G + R + B)
        * Active green foliage canopy ratio
    - Partitions an approximate 4x4 sampling grid (~200m x 200m) around coordinates when green canopy is detected.
    - Categorizes cells into heuristic optical greenness classes:
        * Higher Greenness (RGB Heuristic) (🟢)
        * Moderate Greenness (RGB Heuristic) (🟡)
        * Lower Greenness / Non-Vegetative (RGB Heuristic) (🔴)
    - Provides honest, transparent metadata:
        * Actual provider: ESRI World Imagery
        * Imagery type: Historical optical RGB composite (no false Sentinel-2 attribution)
        * Spectral bands: RGB optical channels only (no NIR band; genuine NDVI is NOT claimed)
        * Acquisition date & sensor: Verified from ESRI citation layer when reachable, otherwise 'Not available'
        * Cloud coverage: 'Not available' (unless genuine metadata exists)
    """

    def __init__(self):
        self.default_provider = "ESRI World Imagery"
        self.citation_layer_id = 4
        self.citation_layer_name = "Citations"
        self.citation_layer_url = "https://server.arcgisonline.com/arcgis/rest/services/World_Imagery/MapServer/4/query"
        self.resolution_description = "~1.2m / pixel (approximate ground sampling distance at zoom 17)"

    def _fetch_satellite_tile(self, lat, lon, zoom=17):
        """
        Retrieves real optical high-resolution satellite imagery tile
        from ESRI World Imagery WMTS for optical pixel analysis.
        Returns BGR numpy image array, or None if unavailable.
        """
        try:
            lat_rad = math.radians(lat)
            n = 2.0 ** zoom
            xtile = int((lon + 180.0) / 360.0 * n)
            ytile = int((1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n)

            url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{zoom}/{ytile}/{xtile}"
            resp = requests.get(url, headers={"User-Agent": "TRCEF-CropHealth-App"}, timeout=3.5, allow_redirects=False)
            if resp.status_code == 200 and len(resp.content) > 1000:
                img_bgr = cv2.imdecode(np.frombuffer(resp.content, np.uint8), cv2.IMREAD_COLOR)
                if img_bgr is not None and img_bgr.shape[0] >= 128:
                    return img_bgr
        except Exception as e:
            print(f"[SatelliteService] ESRI tile fetch error: {e}")
        return None

    def _select_citation_footprint(self, features, target_zoom=17):
        """
        Inspects available zoom-range attributes (MinMapLevel, MaxMapLevel) in returned
        imagery footprints and selects the footprint corresponding to the actual tile zoom
        used by the application.
        - If multiple footprints cover the target zoom, selects the one with the highest DrawOrder
          (active rendering hierarchy in ArcGIS MapServer).
        - If the correct footprint cannot be identified (e.g. no feature matches target_zoom,
          or zoom metadata is missing), returns None rather than choosing an arbitrary record.
        """
        if not features:
            return None

        matching_candidates = []
        for feat in features:
            attrs = feat.get("attributes", {})
            min_lvl = attrs.get("MinMapLevel")
            max_lvl = attrs.get("MaxMapLevel")

            if min_lvl is not None and max_lvl is not None:
                try:
                    min_lvl_int = int(min_lvl)
                    max_lvl_int = int(max_lvl)
                    if min_lvl_int <= target_zoom <= max_lvl_int:
                        draw_order = attrs.get("DrawOrder")
                        draw_order_int = int(draw_order) if draw_order is not None else 0
                        matching_candidates.append((draw_order_int, attrs))
                except (ValueError, TypeError):
                    continue

        if not matching_candidates:
            # Cannot identify footprint matching target_zoom; do not choose an arbitrary record
            return None

        # Sort by DrawOrder descending (highest rendered layer on top)
        matching_candidates.sort(key=lambda x: x[0], reverse=True)
        return matching_candidates[0][1]

    def _fetch_esri_citation_metadata(self, lat, lon, zoom=17):
        """
        Queries ESRI World Imagery Layer 4 ('Citations' layer) for genuine metadata:
        capture date (SRC_DATE), native source resolution (SRC_RES), and sensor/source (SRC_DESC, NICE_NAME, NICE_DESC).
        Layer 4 is the verified ArcGIS Citations layer (Layer 0 is the root 'World Imagery' service).
        Selects footprint corresponding to the actual tile zoom used by the application (zoom=17).
        Distinguishes native source resolution (SRC_RES) from served/displayed tile resolution.
        Returns dict with actual metadata if available, or None if unavailable.
        Never estimates or invents metadata values.
        """
        displayed_res_val = round((156543.03392 * math.cos(math.radians(lat))) / (2.0 ** zoom), 2)
        displayed_res_str = f"~{displayed_res_val}m / pixel (served Web Mercator tile at zoom {zoom})"

        try:
            # Query the verified Citations layer (Layer 4)
            url = (
                f"{self.citation_layer_url}?"
                f"geometry={lon},{lat}&geometryType=esriGeometryPoint&inSR=4326&"
                f"spatialRel=esriSpatialRelIntersects&outFields=*&returnGeometry=false&f=json"
            )
            resp = requests.get(url, headers={"User-Agent": "TRCEF-CropHealth-App"}, timeout=3.5, allow_redirects=False)
            if resp.status_code == 200:
                data = resp.json()
                features = data.get("features", [])
                selected_attrs = self._select_citation_footprint(features, target_zoom=zoom)
                if selected_attrs:
                    raw_date = selected_attrs.get("SRC_DATE")
                    date_str = "Not available"
                    if raw_date:
                        s = str(raw_date).strip()
                        if len(s) == 8 and s.isdigit():
                            date_str = f"{s[0:4]}-{s[4:6]}-{s[6:8]}"
                        else:
                            date_str = s

                    raw_native_res = selected_attrs.get("SRC_RES")
                    native_res_str = f"{raw_native_res}m / pixel (native sensor GSD)" if raw_native_res is not None else "Not available"

                    src_desc = selected_attrs.get("SRC_DESC") or ""
                    nice_name = selected_attrs.get("NICE_NAME") or ""
                    nice_desc = selected_attrs.get("NICE_DESC") or ""
                    sensor_parts = [p for p in [src_desc, nice_name, nice_desc] if p]
                    sensor_str = " / ".join(sensor_parts) if sensor_parts else "Not available"

                    return {
                        "acquisition_date": date_str,
                        "acquisition_date_raw": date_str,
                        "native_resolution": native_res_str,
                        "displayed_tile_resolution": displayed_res_str,
                        "resolution": f"Native: {native_res_str} | Displayed Tile: {displayed_res_str}" if native_res_str != "Not available" else displayed_res_str,
                        "sensor": sensor_str,
                        "citation_layer": f"Layer {self.citation_layer_id} ({self.citation_layer_name})",
                        "attributes": selected_attrs
                    }
        except Exception as e:
            # Network blocked, timeout, or DNS failure: safely return None
            pass
        return None

    def _fetch_satellite_metadata(self, lat, lon, zoom=17):
        """
        Returns verified metadata for the ESRI World Imagery tile integration.
        Uses genuine ESRI Layer 4 ('Citations') citation attributes if reachable and matching tile zoom.
        Defaults to 'Not available' when metadata is unavailable; never fabricates dates or cloud values.
        Distinguishes native source resolution from displayed tile resolution.
        """
        displayed_res_val = round((156543.03392 * math.cos(math.radians(lat))) / (2.0 ** zoom), 2)
        displayed_res_str = f"~{displayed_res_val}m / pixel (served Web Mercator tile at zoom {zoom})"

        citation = self._fetch_esri_citation_metadata(lat, lon, zoom=zoom)
        if citation:
            acq_date = citation["acquisition_date"]
            acq_date_raw = citation["acquisition_date_raw"]
            native_resolution = citation["native_resolution"]
            displayed_resolution = citation["displayed_tile_resolution"]
            resolution = citation["resolution"]
            sensor = citation["sensor"]
            status = f"Optical RGB composite; capture date: {acq_date} ({sensor})"
        else:
            acq_date = "Not available"
            acq_date_raw = "Not available"
            native_resolution = "Not available"
            displayed_resolution = displayed_res_str
            resolution = "Not available"
            sensor = "Not available"
            status = "Historical optical RGB imagery; capture date not available"

        return {
            "provider": "ESRI World Imagery",
            "imagery_type": "High-Resolution Optical RGB Composite Tile",
            "acquisition_date": acq_date,
            "acquisition_date_raw": acq_date_raw,
            "cloud_coverage": "Not available",
            "spectral_bands": "RGB (Red, Green, Blue optical bands only; no NIR band)",
            "sensor": sensor,
            "citation_layer": f"Layer {self.citation_layer_id} ({self.citation_layer_name})" if citation else "Not available",
            "native_resolution": native_resolution,
            "displayed_tile_resolution": displayed_resolution,
            "resolution": resolution,
            "status": status,
            "source_reference": f"ESRI World Imagery WMTS (lat: {lat:.4f}, lon: {lon:.4f})",
            "notice": (
                "Analysis is conducted on an optical RGB satellite composite. "
                "The Green Leaf Index (GLI) reflects visual greenness and is influenced by shadows, "
                "soil exposure, weeds, and imagery age. It is not a multispectral NDVI measurement "
                "and cannot substitute for in-person crop leaf inspection."
            )
        }

    def _check_vegetation_presence(self, lat, lon, tile_img=None):
        """
        Determines whether green crop canopy exists under the specified coordinates
        using optical RGB spectral ratios.
        Returns (has_vegetation: bool, mean_gli: float, reason: str).
        """
        if tile_img is None:
            return False, 0.0, "Optical satellite imagery tile could not be loaded from ESRI World Imagery for these coordinates."

        try:
            b = tile_img[:, :, 0].astype(np.float32)
            g = tile_img[:, :, 1].astype(np.float32)
            r = tile_img[:, :, 2].astype(np.float32)

            # Photosynthetic green foliage has higher green reflectance than red or blue
            foliage_mask = (g > r * 1.05) & (g > b * 1.05) & (g > 35) & (r < 195)
            veg_ratio = float(np.sum(foliage_mask) / foliage_mask.size)

            # Green Leaf Index (GLI): (2G - R - B) / (2G + R + B)
            gli = (2.0 * g - r - b) / (2.0 * g + r + b + 1e-5)
            mean_gli = float(np.mean(gli))

            if veg_ratio < 0.12 or mean_gli <= 0.01:
                pct = round(veg_ratio * 100, 1)
                return False, round(mean_gli, 3), (
                    f"No significant green crop canopy detected in optical RGB tile ({pct}% green foliage ratio; Mean GLI: {round(mean_gli, 3)}). "
                    "Location appears to be built-up surface, bare earth, pavement, or non-vegetated terrain."
                )

            pct = round(veg_ratio * 100, 1)
            return True, round(mean_gli, 3), (
                f"Green canopy coverage detected from optical RGB imagery ({pct}% active green foliage; Mean GLI: {round(mean_gli, 3)})."
            )
        except Exception as e:
            print(f"[SatelliteService] Pixel spectral analysis error: {e}")
            return False, 0.0, f"Error processing optical tile pixels: {e}"

    def _generate_spectral_field(self, lat, lon, tile_img=None, allow_demo=False):
        """
        Computes genuine Green Leaf Index (GLI) matrix from optical satellite pixels.
        Returns (resized_rgb, gli_matrix, is_demo).
        Never generates fake NIR or Red spectral arrays.
        """
        if tile_img is not None:
            try:
                resized = cv2.resize(tile_img, (256, 256), interpolation=cv2.INTER_AREA)
                b = resized[:, :, 0].astype(np.float32)
                g = resized[:, :, 1].astype(np.float32)
                r = resized[:, :, 2].astype(np.float32)

                # Genuine Green Leaf Index (GLI) formula
                gli = (2.0 * g - r - b) / (2.0 * g + r + b + 1e-5)
                gli_smoothed = cv2.GaussianBlur(gli, (3, 3), 0)
                return resized, gli_smoothed, False
            except Exception as e:
                print(f"[SatelliteService] GLI derivation from tile error: {e}")

        # Controlled demo mode if explicitly requested (never used as silent fallback)
        if allow_demo:
            size = 120
            np.random.seed(int((abs(lat) * 1000 + abs(lon) * 1000)) % 100000)
            base_vigor = np.random.normal(loc=0.18, scale=0.06, size=(size, size))
            y, x = np.ogrid[:size, :size]
            center_y, center_x = int(size * 0.45), int(size * 0.65)
            dist_from_center = np.sqrt((x - center_x) ** 2 + (y - center_y) ** 2)
            stress_falloff = np.exp(-(dist_from_center ** 2) / (2 * (size * 0.22) ** 2))
            simulated_gli = np.clip(base_vigor - (stress_falloff * 0.15), -0.10, 0.45)

            # Simple RGB color for preview only
            rgb_preview = np.zeros((size, size, 3), dtype=np.uint8)
            rgb_preview[:, :, 1] = np.clip((simulated_gli + 0.10) / 0.50 * 200 + 40, 0, 255).astype(np.uint8)
            rgb_preview[:, :, 2] = 120
            rgb_preview[:, :, 0] = 70
            return rgb_preview, simulated_gli, True

        return None, None, False

    def _render_gli_heatmap(self, gli_matrix):
        """
        Renders a color-mapped visual greenness heatmap (Green -> Amber -> Red)
        based on optical Green Leaf Index (GLI).
        Returns base64 encoded PNG.
        """
        # Normalize typical GLI range (-0.05 to +0.35) to 0-255 uint8
        norm_gli = np.clip((gli_matrix - (-0.05)) / 0.40 * 255.0, 0, 255).astype(np.uint8)

        # Agronomic Optical Greenness Color Lookup Table (BGR):
        # 0 (Low Greenness / Non-Vegetative) -> Red (30, 30, 220)
        # 128 (Moderate Greenness) -> Amber (30, 210, 240)
        # 255 (Dense Green Canopy) -> Deep Green (30, 180, 40)
        lut = np.zeros((256, 1, 3), dtype=np.uint8)
        for i in range(256):
            if i < 128:
                t = i / 128.0
                r = 220
                g = int(30 + t * (210 - 30))
                b = 30
            else:
                t = (i - 128) / 127.0
                r = int(220 * (1.0 - t) + 30 * t)
                g = int(210 * (1.0 - t) + 180 * t)
                b = int(30 * (1.0 - t) + 40 * t)
            lut[i, 0] = [b, g, r]

        heatmap = cv2.applyColorMap(norm_gli, lut)
        heatmap_resized = cv2.resize(heatmap, (360, 360), interpolation=cv2.INTER_CUBIC)

        # Draw 4x4 grid lines
        for i in range(1, 4):
            y = i * 90
            x = i * 90
            cv2.line(heatmap_resized, (0, y), (360, y), (255, 255, 255), 1)
            cv2.line(heatmap_resized, (x, 0), (x, 360), (255, 255, 255), 1)

        _, buffer = cv2.imencode('.png', heatmap_resized)
        b64_str = base64.b64encode(buffer).decode('utf-8')
        return f"data:image/png;base64,{b64_str}"

    def analyze_field(self, lat, lon, field_name="Selected Field", crop_type="Tomato", allow_demo=False):
        """
        Executes optical canopy greenness analysis on real ESRI World Imagery tiles.
        Does not substitute synthetic data for real imagery unless explicitly requested in demo mode.
        """
        lat = float(lat)
        lon = float(lon)

        metadata = self._fetch_satellite_metadata(lat, lon)
        tile_img = self._fetch_satellite_tile(lat, lon)

        # Handle imagery unavailable state safely
        if tile_img is None and not allow_demo:
            return {
                "has_vegetation": False,
                "vegetation_detected": False,
                "optical_canopy_detected": False,
                "imagery_available": False,
                "data_status": "imagery_unavailable",
                "error": "External ESRI World Imagery tile could not be loaded for the requested coordinates. Verify network connectivity or try nearby coordinates.",
                "reason": "Satellite imagery tile is unavailable from provider (ESRI World Imagery).",
                "satellite_info": metadata,
                "field_analysis": {
                    "field_name": field_name,
                    "crop_type": crop_type,
                    "vegetation_index": "GLI (Green Leaf Index) / RGB Canopy Greenness",
                    "rgb_greenness_score": 0.0,
                    "overall_health_score": 0.0,
                    "rgb_greenness_score_formula": "clip((mean_gli + 0.10) / 0.50 * 100, 0, 100)",
                    "category_type": "heuristic_optical_greenness",
                    "mean_gli": 0.0,
                    "min_gli": 0.0,
                    "max_gli": 0.0,
                    "higher_greenness_percent": 0.0,
                    "moderate_greenness_percent": 0.0,
                    "lower_greenness_percent": 0.0,
                    "high_green_percent": 0.0,
                    "moderate_green_percent": 0.0,
                    "low_green_percent": 0.0,
                    "status_summary": "Satellite optical tile unavailable. Analysis halted safely.",
                    "disclaimer": "Live optical tile retrieval failed. No simulated data is shown."
                },
                "grid_matrix": [],
                "heatmap_image": None
            }

        # Check vegetation presence from actual tile pixels
        has_veg, veg_gli, reason = self._check_vegetation_presence(lat, lon, tile_img=tile_img)
        if not has_veg and not allow_demo:
            return {
                "has_vegetation": False,
                "vegetation_detected": False,
                "optical_canopy_detected": False,
                "imagery_available": True,
                "data_status": "non_vegetated",
                "reason": reason,
                "satellite_info": metadata,
                "field_analysis": {
                    "field_name": field_name,
                    "crop_type": crop_type,
                    "vegetation_index": "GLI (Green Leaf Index) / RGB Canopy Greenness",
                    "rgb_greenness_score": 0.0,
                    "overall_health_score": 0.0,
                    "rgb_greenness_score_formula": "clip((mean_gli + 0.10) / 0.50 * 100, 0, 100)",
                    "category_type": "heuristic_optical_greenness",
                    "mean_gli": round(veg_gli, 3),
                    "min_gli": 0.0,
                    "max_gli": round(veg_gli, 3),
                    "higher_greenness_percent": 0.0,
                    "moderate_greenness_percent": 0.0,
                    "lower_greenness_percent": 0.0,
                    "high_green_percent": 0.0,
                    "moderate_green_percent": 0.0,
                    "low_green_percent": 0.0,
                    "status_summary": f"No green crop canopy detected under marker ({reason}). Sampling grid creation skipped.",
                    "disclaimer": "Grid sampling is only activated when green vegetation is identified in the optical imagery."
                },
                "grid_matrix": [],
                "heatmap_image": None
            }

        # Derive optical GLI field
        img_rgb, gli_matrix, is_demo = self._generate_spectral_field(lat, lon, tile_img=tile_img, allow_demo=allow_demo)
        if gli_matrix is None:
            return {
                "has_vegetation": False,
                "vegetation_detected": False,
                "optical_canopy_detected": False,
                "imagery_available": False,
                "data_status": "processing_error",
                "reason": "Failed to process optical satellite pixels.",
                "satellite_info": metadata,
                "field_analysis": {},
                "grid_matrix": [],
                "heatmap_image": None
            }

        # Partition into approximate 4x4 sampling grid (A1 to D4)
        rows, cols = 4, 4
        grid_data = []
        col_letters = ["A", "B", "C", "D"]

        h, w = gli_matrix.shape
        cell_h, cell_w = h // rows, w // cols

        high_count = 0
        moderate_count = 0
        low_count = 0

        # Offsets in degrees (~100m radius grid around point)
        lat_step = 0.0005
        lon_step = 0.0005

        for r in range(rows):
            for c in range(cols):
                cell_gli = gli_matrix[r * cell_h:(r + 1) * cell_h, c * cell_w:(c + 1) * cell_w]
                mean_cell_gli = float(np.mean(cell_gli))
                grid_code = f"{col_letters[c]}{r + 1}"

                cell_lat = round(lat + (1.5 - r) * lat_step, 6)
                cell_lon = round(lon + (c - 1.5) * lon_step, 6)

                cell_bounds = [
                    [round(cell_lat - 0.00025, 6), round(cell_lon - 0.00025, 6)],
                    [round(cell_lat + 0.00025, 6), round(cell_lon + 0.00025, 6)]
                ]

                # Neutral heuristic RGB greenness categorization
                if mean_cell_gli >= 0.12:
                    category = "Higher Greenness (RGB Heuristic)"
                    stress_level = "Higher Greenness (RGB Heuristic)"
                    action = f"Higher optical green reflectance observed in cell {grid_code}. Routine ground scouting may be conducted; visual greenness alone does not confirm biological crop health."
                    status_badge = "🟢 Higher Greenness (RGB Heuristic)"
                    high_count += 1
                elif mean_cell_gli >= 0.04:
                    category = "Moderate Greenness (RGB Heuristic)"
                    stress_level = "Moderate Greenness (RGB Heuristic)"
                    action = f"Moderate optical green reflectance observed in cell {grid_code}. May indicate natural canopy variation, lighter foliage, or partial soil exposure; in-person observation advised."
                    status_badge = "🟡 Moderate Greenness (RGB Heuristic)"
                    moderate_count += 1
                else:
                    category = "Lower Greenness / Non-Vegetative (RGB Heuristic)"
                    stress_level = "Lower Greenness / Non-Vegetative (RGB Heuristic)"
                    action = f"Lower optical green reflectance observed in cell {grid_code}. This optical variation warrants in-person field inspection, but is not proof of crop disease or biological stress (may indicate bare soil, farm path, or shadows)."
                    status_badge = "🔴 Lower Greenness / Non-Vegetative (RGB Heuristic)"
                    low_count += 1

                grid_data.append({
                    "grid_code": grid_code,
                    "row": r,
                    "col": c,
                    "latitude": cell_lat,
                    "longitude": cell_lon,
                    "bounds": cell_bounds,
                    "mean_gli": round(mean_cell_gli, 3),
                    "mean_ndvi": round(mean_cell_gli, 3),  # DEPRECATED alias
                    "greenness_level": category,            # Neutral primary field
                    "greenness_category": category,
                    "stress_level": stress_level,          # DEPRECATED optical classification alias
                    "status_badge": status_badge,
                    "action_recommendation": action,
                    "observation_note": action
                })

        total_cells = rows * cols
        mean_field_gli = float(np.mean(gli_matrix))
        min_field_gli = float(np.min(gli_matrix))
        max_field_gli = float(np.max(gli_matrix))

        overall_greenness_score = round(float(np.clip((mean_field_gli + 0.10) / 0.50 * 100, 0, 100)), 1)
        high_pct = round((high_count / total_cells) * 100, 1)
        moderate_pct = round((moderate_count / total_cells) * 100, 1)
        low_pct = round((low_count / total_cells) * 100, 1)

        heatmap_img = self._render_gli_heatmap(gli_matrix)

        data_status = "demo_simulated" if is_demo else "ok"

        result = {
            "has_vegetation": True,               # DEPRECATED alias: indicates optical green reflection presence
            "vegetation_detected": True,          # DEPRECATED alias
            "optical_canopy_detected": True,      # Neutral primary field
            "imagery_available": True,
            "data_status": data_status,
            "is_demo": is_demo,
            "vegetation_detection_notice": "Reflects optical detection of green reflectance in visible RGB channels. It is not an agronomic diagnosis of crop viability, health, or disease.",
            "deprecated_fields": {
                "overall_health_score": "Deprecated. Migrate to 'rgb_greenness_score'. GLI alone does not measure crop health.",
                "stress_level": "Deprecated. Migrate to 'greenness_level'.",
                "has_vegetation": "Deprecated. Migrate to 'optical_canopy_detected'."
            },
            "satellite_info": metadata,
            "field_analysis": {
                "field_name": field_name,
                "crop_type": crop_type,
                "vegetation_index": "GLI (Green Leaf Index) / RGB Canopy Greenness",
                "rgb_greenness_score": overall_greenness_score,
                "overall_health_score": overall_greenness_score,  # DEPRECATED: Retained for backwards compatibility only. Use 'rgb_greenness_score'.
                "rgb_greenness_score_formula": (
                    "Optical greenness score scaled from mean GLI: clip((mean_gli + 0.10) / 0.50 * 100, 0, 100). "
                    "Limitations: GLI reflects optical surface greenness from visible RGB bands. "
                    "It does not measure NIR reflectance, chlorophyll fluorescence, or sub-visual stress, "
                    "and cannot establish crop health or replace in-person leaf inspection."
                ),
                "category_type": "heuristic_optical_greenness",
                "classification_disclaimer": (
                    "Grid classes are heuristic optical greenness categories derived from uncalibrated "
                    "visible RGB satellite pixels. They do not constitute agronomically validated or confirmed "
                    "healthy, stressed, or diseased crop classifications."
                ),
                "stress_level_disclaimer": (
                    "The 'stress_level' field is a legacy optical greenness category alias. "
                    "Lower greenness indicates optical reflectance variation warranting ground leaf scouting, not confirmed disease or crop stress."
                ),
                "mean_gli": round(mean_field_gli, 3),
                "min_gli": round(min_field_gli, 3),
                "max_gli": round(max_field_gli, 3),
                "mean_ndvi": round(mean_field_gli, 3),  # DEPRECATED alias
                "higher_greenness_percent": high_pct,
                "moderate_greenness_percent": moderate_pct,
                "lower_greenness_percent": low_pct,
                "high_green_percent": high_pct,
                "moderate_green_percent": moderate_pct,
                "low_green_percent": low_pct,
                "healthy_area_percent": high_pct,  # DEPRECATED alias
                "high_stress_percent": low_pct,   # DEPRECATED alias
                "status_summary": f"Sampling area shows {high_pct}% higher greenness with {low_pct}% lower-green / non-vegetative patches. Lower greenness warrants ground leaf scouting, not proof of disease.",
                "disclaimer": (
                    "GLI is an RGB visual greenness indicator, not a multispectral NDVI measurement. "
                    "Soil, weeds, shadows, and historical image age affect values. "
                    "Lower greenness is a reason for field inspection, not proof of disease or crop stress. "
                    "Ground-truth leaf inspection is required."
                )
            },
            "grid_matrix": grid_data,
            "heatmap_image": heatmap_img
        }

        # Store in database
        try:
            sat_img_id = db.execute_query(
                "INSERT INTO satellite_images (provider, acquisition_date, latitude, longitude, cloud_coverage_percent, resolution_meters, status, source_reference) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                (metadata["provider"], metadata.get("acquisition_date_raw") or "Not available", lat, lon, None, 1.2, metadata["status"], metadata["source_reference"]),
                commit=True
            )
            analysis_id = db.execute_query(
                "INSERT INTO field_analysis (satellite_image_id, mean_ndvi, min_ndvi, max_ndvi, vegetation_index_type, overall_health_score, healthy_area_percent, moderate_stress_percent, high_stress_percent, status_summary) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (sat_img_id, mean_field_gli, min_field_gli, max_field_gli, "GLI", overall_greenness_score, high_pct, moderate_pct, low_pct, result["field_analysis"]["status_summary"]),
                commit=True
            )
            for g in grid_data:
                db.execute_query(
                    "INSERT INTO field_grid (field_analysis_id, grid_code, row_idx, col_idx, latitude, longitude, mean_ndvi, stress_level, action_recommendation) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                    (analysis_id, g["grid_code"], g["row"], g["col"], g["latitude"], g["longitude"], g["mean_gli"], g["stress_level"], g["action_recommendation"]),
                    commit=True
                )
        except Exception as e:
            print(f"[SatelliteService] DB log warning: {e}")

        return result


satellite_service = SatelliteService()
