"""
Unit Tests for AGMARKNET CSV Header Normalization and Ingestion Compatibility
=============================================================================
Tests:
  1. Official AGMARKNET headers mapping
  2. Existing snake_case headers preservation
  3. Uppercase and lowercase header variations
  4. Extra whitespace and repeated space handling
  5. UTF-8 BOM character stripping
  6. Price headers containing units (e.g. 'Modal Price (Rs./Quintal)')
  7. Missing required column rejection
  8. Duplicate and conflicting header detection
  9. Invalid date format rejection
  10. Invalid price bound rejection (min <= 0, modal < min, max < modal)
  11. Correct canonical normalization output
"""

import os
import sys
import unittest
import io
import csv

# Add project root to sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from scripts.ingest_official_market_data import (
    normalize_header_key, map_header, build_header_mapping,
    normalize_record_dict, validate_price_record
)


class TestAGMARKNETHeaderNormalization(unittest.TestCase):
    """Verifies that official AGMARKNET CSV column headers are accurately normalized."""

    def test_1_official_agmarknet_headers(self):
        """Official AGMARKNET headers must map to internal canonical fields."""
        raw_headers = [
            "Commodity", "State", "District", "Market", "Variety",
            "Arrival Date", "Min Price", "Max Price", "Modal Price"
        ]
        mapping, conflicts = build_header_mapping(raw_headers)
        self.assertEqual(conflicts, [])
        self.assertEqual(mapping["Commodity"], "crop_name")
        self.assertEqual(mapping["State"], "state_name")
        self.assertEqual(mapping["District"], "district_name")
        self.assertEqual(mapping["Market"], "market_name")
        self.assertEqual(mapping["Variety"], "variety")
        self.assertEqual(mapping["Arrival Date"], "price_date")
        self.assertEqual(mapping["Min Price"], "min_price")
        self.assertEqual(mapping["Max Price"], "max_price")
        self.assertEqual(mapping["Modal Price"], "modal_price")

    def test_2_existing_snake_case_headers(self):
        """Existing internal snake_case column names must be preserved."""
        snake_headers = [
            "crop_name", "state_name", "district_name", "market_name",
            "variety", "price_date", "min_price", "max_price", "modal_price",
            "unit", "source_url", "resource_id", "retrieval_timestamp", "data_provenance"
        ]
        mapping, conflicts = build_header_mapping(snake_headers)
        self.assertEqual(conflicts, [])
        for h in snake_headers:
            self.assertEqual(mapping[h], h)

    def test_3_casing_variations(self):
        """Headers in ALL CAPS, all lower, or mixed case must map correctly."""
        headers = ["COMMODITY", "state", "Market Name", "MODAL PRICE"]
        mapping, conflicts = build_header_mapping(headers)
        self.assertEqual(conflicts, [])
        self.assertEqual(mapping["COMMODITY"], "crop_name")
        self.assertEqual(mapping["state"], "state_name")
        self.assertEqual(mapping["Market Name"], "market_name")
        self.assertEqual(mapping["MODAL PRICE"], "modal_price")

    def test_4_headers_with_extra_spaces(self):
        """Leading, trailing, and repeated interior spaces must be normalized."""
        headers = ["  Commodity  ", "State   Name", "\tMarket Name\t", " Modal   Price "]
        mapping, conflicts = build_header_mapping(headers)
        self.assertEqual(conflicts, [])
        self.assertEqual(mapping["  Commodity  "], "crop_name")
        self.assertEqual(mapping["State   Name"], "state_name")
        self.assertEqual(mapping["\tMarket Name\t"], "market_name")
        self.assertEqual(mapping[" Modal   Price "], "modal_price")

    def test_5_utf8_bom_stripping(self):
        """UTF-8 BOM (\\ufeff) at the beginning of headers must be stripped."""
        header_with_bom = "\ufeffCommodity"
        cleaned = normalize_header_key(header_with_bom)
        self.assertEqual(cleaned, "Commodity")
        self.assertEqual(map_header(cleaned), "crop_name")

        mapping, conflicts = build_header_mapping([header_with_bom, "State", "Market"])
        self.assertEqual(conflicts, [])
        self.assertEqual(mapping[header_with_bom], "crop_name")

    def test_6_price_headers_containing_units(self):
        """Official Agmarknet headers containing '(Rs./Quintal)' or variants must map cleanly."""
        unit_headers = [
            "Min Price (Rs./Quintal)",
            "Max Price (Rs./Quintal)",
            "Modal Price (Rs./Quintal)",
            "Modal Price(Rs./Quintal)",
            "Min Price (Rs/Quintal)",
            "Modal Price (Rs. / Quintal)"
        ]
        mapping, conflicts = build_header_mapping(unit_headers)
        self.assertIn("min_price", mapping.values())
        self.assertIn("max_price", mapping.values())
        self.assertIn("modal_price", mapping.values())

    def test_7_missing_required_columns(self):
        """Missing required crop, market, or state must be rejected with clear message."""
        incomplete_row = {
            "Commodity": "Tomato",
            "State": "Karnataka",
            # Market is missing
            "Arrival Date": "2026-10-15",
            "Min Price": "1500",
            "Max Price": "2000",
            "Modal Price": "1800"
        }
        is_valid, cleaned, err = validate_price_record(incomplete_row)
        self.assertFalse(is_valid)
        self.assertIsNone(cleaned)
        self.assertIn("Missing required crop/market/state name", err)

    def test_8_duplicate_or_conflicting_headers(self):
        """Conflicting columns mapping to the same canonical field must be detected."""
        conflicting_headers = ["Commodity", "crop_name", "State", "Market", "Modal Price"]
        mapping, conflicts = build_header_mapping(conflicting_headers)
        self.assertTrue(len(conflicts) > 0)
        self.assertIn("Conflicting columns for 'crop_name'", conflicts[0])

        # Conflicting dict with differing values passed to validate_price_record
        conflicting_dict = {
            "Commodity": "Tomato",
            "crop_name": "Potato",
            "State": "Karnataka",
            "Market": "Kolar",
            "Arrival Date": "2026-10-15",
            "Min Price": "1500",
            "Max Price": "2000",
            "Modal Price": "1800"
        }
        is_valid, cleaned, err = validate_price_record(conflicting_dict)
        self.assertFalse(is_valid)
        self.assertIn("Conflicting columns", err)

    def test_9_invalid_date_format_rejection(self):
        """Invalid date strings must be rejected."""
        row = {
            "Commodity": "Tomato",
            "State": "Karnataka",
            "Market": "Kolar",
            "Arrival Date": "32-13-2026",
            "Min Price": "1500",
            "Max Price": "2000",
            "Modal Price": "1800"
        }
        is_valid, cleaned, err = validate_price_record(row)
        self.assertFalse(is_valid)
        self.assertIn("Invalid date format", err)

    def test_10_invalid_price_bounds_rejection(self):
        """Violations of 0 < min <= modal <= max must be rejected."""
        # Case 1: Non-positive min
        row_min_zero = {
            "Commodity": "Tomato", "State": "Karnataka", "Market": "Kolar",
            "Arrival Date": "2026-10-15", "Min Price": "0", "Max Price": "2000", "Modal Price": "1800"
        }
        is_valid, _, err = validate_price_record(row_min_zero)
        self.assertFalse(is_valid)
        self.assertIn("Non-positive min_price", err)

        # Case 2: Modal < Min
        row_modal_lt_min = {
            "Commodity": "Tomato", "State": "Karnataka", "Market": "Kolar",
            "Arrival Date": "2026-10-15", "Min Price": "1900", "Max Price": "2000", "Modal Price": "1800"
        }
        is_valid, _, err = validate_price_record(row_modal_lt_min)
        self.assertFalse(is_valid)
        self.assertIn("modal (1800.0) < min (1900.0)", err)

        # Case 3: Max < Modal
        row_max_lt_modal = {
            "Commodity": "Tomato", "State": "Karnataka", "Market": "Kolar",
            "Arrival Date": "2026-10-15", "Min Price": "1500", "Max Price": "1700", "Modal Price": "1800"
        }
        is_valid, _, err = validate_price_record(row_max_lt_modal)
        self.assertFalse(is_valid)
        self.assertIn("max (1700.0) < modal (1800.0)", err)

    def test_11_valid_agmarknet_record_normalized(self):
        """A full official AGMARKNET record must normalize to canonical internal representation."""
        official_row = {
            "State": "Karnataka",
            "District": "Kolar",
            "Market": "Kolar APMC Mandi",
            "Commodity": "Tomato",
            "Variety": "Hybrid",
            "Arrival Date": "15/10/2026",
            "Min Price (Rs./Quintal)": "1450.50",
            "Max Price (Rs./Quintal)": "1950.00",
            "Modal Price (Rs./Quintal)": "1750.00"
        }
        is_valid, cleaned, err = validate_price_record(official_row)
        self.assertTrue(is_valid)
        self.assertIsNone(err)
        self.assertEqual(cleaned["crop_name"], "Tomato")
        self.assertEqual(cleaned["state_name"], "Karnataka")
        self.assertEqual(cleaned["district_name"], "Kolar")
        self.assertEqual(cleaned["market_name"], "Kolar APMC Mandi")
        self.assertEqual(cleaned["variety"], "Hybrid")
        self.assertEqual(cleaned["price_date"], "2026-10-15")
        self.assertEqual(cleaned["min_price"], 1450.50)
        self.assertEqual(cleaned["max_price"], 1950.00)
        self.assertEqual(cleaned["modal_price"], 1750.00)
        self.assertEqual(cleaned["unit"], "Rs/Quintal")
        self.assertEqual(cleaned["data_provenance"], "official_agmarknet")


if __name__ == "__main__":
    unittest.main()

