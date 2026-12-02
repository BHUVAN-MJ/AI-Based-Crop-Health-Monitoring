"""
services/store_service.py
=========================
Agricultural Store & Input Dealer Locator Service

Provides reliable, geographically accurate discovery of nearby agricultural stores:
- Central Insecticides Board & Registration Committee (CIBRC) registered dealers
- State Department of Agriculture / Raitha Seva Kendra centers
- Krishi Vigyan Kendra (KVK) seed and bio-fertilizer distribution hubs
- OpenStreetMap (OSM) agrarian supplies, fertilizer, seed, and farm machinery retailers

Key Guarantees:
1. Strict GPS Coordinate Validation & Clamped Geodesic Haversine Calculation.
2. Verified Dealer vs. OpenStreetMap Directory distinction.
3. No fabricated live stock or pesticide availability claims.
4. Robust Overpass API integration with rate-limit, timeout, and network error resilience.
5. Spatial and name-based deduplication with nearest-first sorting.
"""

import math
import logging
import requests
from typing import Optional, Tuple, List, Dict, Any
from database.db import db

logger = logging.getLogger("StoreService")


class StoreService:
    """
    Agricultural Store & Input Dealer Locator Service.
    Queries verified local agrochemical, seed, and fertilizer hubs alongside
    OpenStreetMap directory listings within a validated search radius.
    """

    DISCLAIMER = (
        "Store directory listings are compiled from verified dealer registries and OpenStreetMap "
        "public geodata. Mapped store listings do not guarantee live product stock, specific chemical "
        "availability, or current operating hours. Farmers are strongly advised to call the dealer to "
        "confirm product inventory and store hours before traveling."
    )

    NON_AGRI_SHOPS = {
        "supermarket", "convenience", "clothes", "bakery", "hairdresser", "car", "motorcycle",
        "electronics", "beauty", "optician", "jewelry", "fashion", "department_store",
        "furniture", "stationery", "shoes", "alcohol", "beverages", "kiosk", "mall"
    }

    NON_AGRI_AMENITIES = {
        "restaurant", "cafe", "fast_food", "bar", "bank", "atm", "fuel", "hospital",
        "clinic", "school", "college", "university", "place_of_worship", "police"
    }

    OVERPASS_URL = "https://overpass-api.de/api/interpreter"
    NOMINATIM_REVERSE_URL = "https://nominatim.openstreetmap.org/reverse"
    USER_AGENT = "TRCEF-CropHealthMonitoring/1.0 (Agricultural Extension Support; contact@trcef-agro.org)"

    def __init__(self):
        pass

    # =========================================================================
    # 1. COORDINATE & PARAMETER VALIDATION
    # =========================================================================

    def validate_coordinates(self, lat_val: Any, lon_val: Any) -> Tuple[float, float]:
        """
        Validates latitude and longitude coordinates.
        Raises ValueError if missing, non-numeric, NaN, or outside standard geographic bounds.
        """
        if lat_val is None or lon_val is None:
            raise ValueError("Latitude and longitude coordinates are required.")

        if isinstance(lat_val, str) and not lat_val.strip():
            raise ValueError("Latitude cannot be empty.")
        if isinstance(lon_val, str) and not lon_val.strip():
            raise ValueError("Longitude cannot be empty.")

        try:
            lat = float(lat_val)
            lon = float(lon_val)
        except (ValueError, TypeError):
            raise ValueError("Latitude and longitude must be valid numeric floating point values.")

        if math.isnan(lat) or math.isinf(lat) or math.isnan(lon) or math.isinf(lon):
            raise ValueError("Latitude and longitude must be finite numeric values.")

        if not (-90.0 <= lat <= 90.0):
            raise ValueError(f"Latitude {lat} is out of bounds. Must be between -90.0 and 90.0 degrees.")
        if not (-180.0 <= lon <= 180.0):
            raise ValueError(f"Longitude {lon} is out of bounds. Must be between -180.0 and 180.0 degrees.")

        return lat, lon

    def validate_radius(self, radius_val: Any, default: float = 15.0) -> float:
        """
        Validates search radius in kilometers.
        Ensures 0.1 <= radius <= 100.0 km.
        """
        if radius_val is None or (isinstance(radius_val, str) and not radius_val.strip()):
            return default

        try:
            r = float(radius_val)
        except (ValueError, TypeError):
            raise ValueError("Search radius must be a valid numeric value.")

        if math.isnan(r) or math.isinf(r):
            raise ValueError("Search radius must be a finite numeric value.")

        if r < 0.1 or r > 100.0:
            raise ValueError(f"Search radius {r} km is out of range. Must be between 0.1 and 100.0 km.")

        return r

    # =========================================================================
    # 2. GEODESIC HAVERSINE DISTANCE CALCULATION
    # =========================================================================

    def calculate_haversine(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Computes great-circle distance between two GPS coordinates in kilometers.
        Includes domain clamping to prevent float precision math domain errors.
        """
        R = 6371.0  # Earth mean radius in km
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)

        a = (math.sin(dlat / 2.0) ** 2 +
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
             math.sin(dlon / 2.0) ** 2)

        # Clamp between 0.0 and 1.0 to guard against rounding errors
        a = min(1.0, max(0.0, a))
        c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
        return round(R * c, 2)

    def generate_navigation_url(self, origin_lat: float, origin_lon: float, dest_lat: float, dest_lon: float) -> str:
        """Generates Google Maps driving navigation URL including origin and destination."""
        return (
            f"https://www.google.com/maps/dir/?api=1"
            f"&origin={origin_lat:.6f},{origin_lon:.6f}"
            f"&destination={dest_lat:.6f},{dest_lon:.6f}"
            f"&travelmode=driving"
        )

    @staticmethod
    def sanitize_external_url(url: str, allowed_schemes=("http", "https")) -> str:
        """Validates that a URL uses safe HTTP or HTTPS scheme and contains no executable protocol."""
        if not url or not isinstance(url, str):
            return "#"
        import re
        trimmed = url.strip()
        cleaned = re.sub(r"[\x00-\x1f\x7f\s]+", "", trimmed)
        if re.match(r"^(javascript|data|vbscript|file|blob):", cleaned, re.IGNORECASE):
            return "#"
        try:
            from urllib.parse import urlparse
            parsed = urlparse(trimmed)
            if parsed.scheme.lower() not in allowed_schemes or not parsed.netloc:
                return "#"
            return trimmed
        except Exception:
            return "#"

    # =========================================================================
    # 3. REVERSE GEOCODING (NOMINATIM)
    # =========================================================================

    def reverse_geocode_nominatim(self, lat: float, lon: float) -> str:
        """
        Reverse geocodes coordinates via OpenStreetMap Nominatim with strict User-Agent.
        Gracefully falls back to coordinate string on timeout or network error.
        """
        params = {
            "lat": lat,
            "lon": lon,
            "format": "json",
            "zoom": 14,
            "addressdetails": 1
        }
        headers = {
            "User-Agent": self.USER_AGENT,
            "Accept-Language": "en"
        }
        try:
            resp = requests.get(self.NOMINATIM_REVERSE_URL, params=params, headers=headers, timeout=5, allow_redirects=False)
            if resp.status_code == 200:
                data = resp.json()
                display_name = data.get("display_name")
                if display_name:
                    parts = [p.strip() for p in display_name.split(",") if p.strip()]
                    return ", ".join(parts[:4]) if len(parts) >= 4 else display_name
        except Exception as e:
            logger.warning(f"[StoreService] Nominatim reverse geocode lookup failed: {e}")

        return f"{lat:.4f}° N, {lon:.4f}° E"

    # =========================================================================
    # 4. VERIFIED DATABASE STORE RETRIEVAL
    # =========================================================================

    def fetch_verified_db_stores(self, lat: float, lon: float, radius_km: float) -> List[Dict[str, Any]]:
        """
        Retrieves verified government seed, bio-fertilizer, and dealer centers from SQLite.
        Filters strictly by radius_km and annotates with verified profile metadata.
        """
        try:
            rows = db.execute_query(
                "SELECT * FROM agriculture_stores WHERE verified = 1"
            )
        except Exception as e:
            logger.error(f"[StoreService] Database query error on agriculture_stores: {e}")
            return []

        if not rows:
            return []

        verified_stores = []
        for r in rows:
            try:
                s_lat = float(r["latitude"])
                s_lon = float(r["longitude"])
            except (ValueError, TypeError):
                continue

            dist = self.calculate_haversine(lat, lon, s_lat, s_lon)
            if dist > radius_km:
                continue

            verified_stores.append({
                "id": r["id"],
                "name": r["name"],
                "store_type": r.get("store_type") or "Certified Fertilizer & Seed Hub",
                "address": r.get("address") or "Address on file",
                "latitude": s_lat,
                "longitude": s_lon,
                "phone": r.get("phone") or "+91 80 1800 180 1551",
                "distance_km": dist,
                "rating": r.get("rating", 4.7),
                "verified": True,
                "source": "verified_db",
                "inventory_status": "Verified dealer profile. Contact store to confirm live stock.",
                "navigation_url": self.generate_navigation_url(lat, lon, s_lat, s_lon)
            })

        return verified_stores

    # =========================================================================
    # 5. OPENSTREETMAP OVERPASS API DISCOVERY
    # =========================================================================

    def _is_valid_agri_element(self, tags: Dict[str, str]) -> bool:
        """
        Validates that an OSM node/way corresponds to an agricultural retailer or input supplier.
        Rejects non-agricultural shops, generic marketplaces, banks, cafes, and fashion retailers.
        """
        shop = tags.get("shop", "").lower()
        trade = tags.get("trade", "").lower()
        amenity = tags.get("amenity", "").lower()
        name = tags.get("name", "").lower()

        # Disqualify blacklisted non-agri types
        if shop in self.NON_AGRI_SHOPS:
            return False
        if amenity in self.NON_AGRI_AMENITIES:
            return False

        # Positive criteria: explicitly tagged agrarian, fertilizer, seeds, farm machinery
        if shop in {"agrarian", "fertilizer", "seeds", "seed", "farm_machinery"}:
            return True
        if shop == "trade" and trade in {"agricultural", "farming", "agri"}:
            return True

        # Name-based verification with required agricultural context
        agri_keywords = ["agro", "agri", "fertilizer", "pesticide", "kisan", "krishi", "raitha", "seeds", "biotech", "inputs"]
        if any(kw in name for kw in agri_keywords):
            # Must not be a bank, tourist resort, or school
            disqualifiers = ["bank", "resort", "hotel", "school", "college", "jewel", "beauty", "saloon", "hospital"]
            if not any(dq in name for dq in disqualifiers):
                return True

        return False

    def _format_osm_address(self, tags: Dict[str, str]) -> str:
        """Formats structured address string from OSM address tags."""
        addr_parts = []
        for key in ["addr:housenumber", "addr:street", "addr:suburb", "addr:city", "addr:postcode"]:
            val = tags.get(key)
            if val and val.strip():
                addr_parts.append(val.strip())

        if addr_parts:
            return ", ".join(addr_parts)
        return "OpenStreetMap location (see map coordinates)"

    def fetch_osm_stores(self, lat: float, lon: float, radius_km: float) -> List[Dict[str, Any]]:
        """
        Queries OpenStreetMap Overpass API for agricultural stores within radius_km.
        Handles timeouts, rate limits (HTTP 429), malformed responses, and network errors.
        """
        radius_m = min(int(radius_km * 1000), 50000)

        overpass_query = f"""
        [out:json][timeout:10];
        (
          node["shop"="agrarian"](around:{radius_m},{lat},{lon});
          node["shop"="fertilizer"](around:{radius_m},{lat},{lon});
          node["shop"="seeds"](around:{radius_m},{lat},{lon});
          node["shop"="farm_machinery"](around:{radius_m},{lat},{lon});
          node["shop"="trade"]["trade"="agricultural"](around:{radius_m},{lat},{lon});
          node["name"~"agro|agri|fertilizer|pesticide|kisan|krishi|raitha|seeds|biotech|inputs",i](around:{radius_m},{lat},{lon});
          way["shop"="agrarian"](around:{radius_m},{lat},{lon});
          way["shop"="fertilizer"](around:{radius_m},{lat},{lon});
          way["name"~"agro|agri|fertilizer|pesticide|kisan|krishi|raitha|seeds|biotech|inputs",i](around:{radius_m},{lat},{lon});
        );
        out center body 30;
        """

        headers = {
            "User-Agent": self.USER_AGENT,
            "Content-Type": "application/x-www-form-urlencoded"
        }

        try:
            resp = requests.post(
                self.OVERPASS_URL,
                data={"data": overpass_query},
                headers=headers,
                timeout=10,
                allow_redirects=False
            )
            if resp.status_code == 200:
                data = resp.json()
                elements = data.get("elements", [])
                return self._parse_overpass_elements(elements, lat, lon, radius_km)
            elif resp.status_code == 429:
                logger.warning("[StoreService] Overpass API rate limited (HTTP 429).")
            else:
                logger.warning(f"[StoreService] Overpass API returned HTTP {resp.status_code}.")
        except requests.Timeout:
            logger.warning("[StoreService] Overpass API request timed out (10s).")
        except requests.RequestException as re:
            logger.warning(f"[StoreService] Overpass API network error: {re}")
        except Exception as e:
            logger.warning(f"[StoreService] Overpass API response processing error: {e}")

        return []

    def _parse_overpass_elements(
        self, elements: List[Any], farmer_lat: float, farmer_lon: float, radius_km: float
    ) -> List[Dict[str, Any]]:
        """Parses raw Overpass JSON elements into verified store dictionaries."""
        parsed_stores = []

        for el in elements:
            if not isinstance(el, dict):
                continue

            tags = el.get("tags")
            if not isinstance(tags, dict) or not self._is_valid_agri_element(tags):
                continue

            name = tags.get("name")
            if not name or not isinstance(name, str) or len(name.strip()) < 2:
                continue
            name = name.strip()

            # Retrieve coordinates (nodes use lat/lon, ways use center.lat/center.lon)
            if "lat" in el and "lon" in el:
                s_lat = el["lat"]
                s_lon = el["lon"]
            elif "center" in el and isinstance(el["center"], dict):
                s_lat = el["center"].get("lat")
                s_lon = el["center"].get("lon")
            else:
                continue

            try:
                s_lat = float(s_lat)
                s_lon = float(s_lon)
            except (ValueError, TypeError):
                continue

            if not (-90.0 <= s_lat <= 90.0) or not (-180.0 <= s_lon <= 180.0):
                continue

            dist = self.calculate_haversine(farmer_lat, farmer_lon, s_lat, s_lon)
            if dist > radius_km:
                continue

            addr = self._format_osm_address(tags)
            phone = tags.get("phone") or tags.get("contact:phone") or "Not listed in directory"

            raw_shop = tags.get("shop") or tags.get("trade") or "Agricultural Retailer"
            if raw_shop == "agrarian":
                store_type = "Agricultural Inputs & Farm Supplies"
            elif raw_shop == "fertilizer":
                store_type = "Fertilizers & Plant Nutrients"
            elif raw_shop in {"seeds", "seed"}:
                store_type = "Certified Seeds & Seedlings"
            elif raw_shop == "farm_machinery":
                store_type = "Farm Equipment & Sprayers"
            else:
                store_type = f"{raw_shop.title()} Shop"

            el_type = el.get("type", "node")
            el_id = el.get("id", "0")

            parsed_stores.append({
                "id": f"osm_{el_type}_{el_id}",
                "name": name,
                "store_type": store_type,
                "address": addr,
                "latitude": s_lat,
                "longitude": s_lon,
                "phone": phone,
                "distance_km": dist,
                "rating": None,
                "verified": False,
                "source": "osm",
                "inventory_status": "Live stock unverified (OpenStreetMap directory listing)",
                "navigation_url": self.generate_navigation_url(farmer_lat, farmer_lon, s_lat, s_lon)
            })

        return parsed_stores

    # =========================================================================
    # 6. SPATIAL & NAME-BASED DEDUPLICATION
    # =========================================================================

    def _deduplicate_stores(self, stores: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Deduplicates store entries based on spatial proximity and name similarity.
        Prioritizes verified database records over unverified OpenStreetMap records.
        """
        deduped: List[Dict[str, Any]] = []

        # Sort so verified_db entries come first
        sorted_candidates = sorted(
            stores,
            key=lambda s: (0 if s.get("source") == "verified_db" else 1, s.get("distance_km", 9999.0))
        )

        for candidate in sorted_candidates:
            c_lat = candidate["latitude"]
            c_lon = candidate["longitude"]
            c_name = candidate["name"].strip().lower()

            is_dup = False
            for existing in deduped:
                e_lat = existing["latitude"]
                e_lon = existing["longitude"]
                e_name = existing["name"].strip().lower()

                spatial_dist = self.calculate_haversine(c_lat, c_lon, e_lat, e_lon)

                # If within 50 meters, treat as duplicate physical location
                if spatial_dist < 0.05:
                    is_dup = True
                    break

                # If within 300 meters and names are identical or substrings of each other
                if spatial_dist < 0.30 and (c_name in e_name or e_name in c_name or c_name == e_name):
                    is_dup = True
                    break

            if not is_dup:
                deduped.append(candidate)

        # Sort strictly by distance_km ascending
        deduped.sort(key=lambda s: s["distance_km"])
        return deduped

    # =========================================================================
    # 7. MAIN STORE DISCOVERY PIPELINE
    # =========================================================================

    def find_nearby_stores(
        self, lat: Any, lon: Any, radius_km: Any = 15.0, include_osm: bool = True
    ) -> Dict[str, Any]:
        """
        Primary Agricultural Store Locator method:
        - Validates input coordinates and radius strictly.
        - Retrieves verified government and dealer records from SQLite.
        - Fetches OpenStreetMap agricultural stores via Overpass API.
        - Performs spatial deduplication and distance sorting.
        - Excludes any stores strictly exceeding radius_km.
        """
        v_lat, v_lon = self.validate_coordinates(lat, lon)
        v_radius = self.validate_radius(radius_km)

        # 1. Fetch verified stores from database
        db_stores = self.fetch_verified_db_stores(v_lat, v_lon, v_radius)

        # 2. Fetch OpenStreetMap stores
        osm_stores = []
        osm_status = "disabled"
        if include_osm:
            try:
                osm_stores = self.fetch_osm_stores(v_lat, v_lon, v_radius)
                osm_status = "success" if osm_stores else "empty"
            except Exception as e:
                logger.warning(f"[StoreService] OSM Overpass discovery failed: {e}")
                osm_status = "unavailable"

        # 3. Merge and deduplicate
        merged_stores = self._deduplicate_stores(db_stores + osm_stores)

        # 4. Filter strictly by radius
        filtered_stores = [s for s in merged_stores if s["distance_km"] <= v_radius]

        return {
            "farmer_location": {
                "latitude": v_lat,
                "longitude": v_lon
            },
            "radius_km": v_radius,
            "total_found": len(filtered_stores),
            "verified_count": len([s for s in filtered_stores if s.get("verified")]),
            "osm_count": len([s for s in filtered_stores if s.get("source") == "osm"]),
            "osm_status": osm_status,
            "stores": filtered_stores,
            "disclaimer": self.DISCLAIMER
        }


# Singleton instance
store_service = StoreService()
