"""
Unit and Integration Tests for Treatment Recommendation and Agricultural Knowledge Module
========================================================================================
Covers all 12 audit requirements:
1. Valid crop and disease combinations (9 focus crops).
2. Unsupported crop handling (safe withholding, substring safety).
3. Unsupported disease handling.
4. Missing crop or disease inputs (HTTP 400 validation).
5. Correct recommendation retrieval across stages (Early, Moderate, Severe, Healthy).
6. Incorrect crop-disease cross-combinations (mismatch protection).
7. Supporting treatment references integrity (ICAR, CPRI, IIHR, PAU, CIBRC citations).
8. Chemical withholding on viral diseases (TYLCV, ToMV), trunk diseases (Esca), and Healthy foliage.
9. Missing severity information handling (safe Moderate default).
10. Invalid severity values handling (graceful normalization).
11. Complete API response structure and schema consistency.
12. Expert stage-treatment API endpoint verification.
"""

import unittest
from services.treatment_service import treatment_service, TreatmentService
from services.treatment_knowledge_base import (
    TREATMENT_DATABASE,
    CANONICAL_CROP_ALIASES,
    normalize_crop_name,
    normalize_disease_name,
    normalize_severity_stage,
)
from services.expert_service import expert_service
from app import app


class TestTreatmentModule(unittest.TestCase):
    """Comprehensive test suite for the IPM Treatment Recommendation engine."""

    def setUp(self):
        app.testing = True
        self.client = app.test_client()
        self.service = treatment_service

    # -------------------------------------------------------------------------
    # 1. Valid crop and disease combinations
    # -------------------------------------------------------------------------
    def test_01_valid_crop_and_disease_combinations(self):
        """1. Verifies that all 9 focus crops have verified treatments with authoritative references."""
        test_pairs = [
            ("Tomato", "Tomato Early Blight", "IIHR"),
            ("Potato", "Potato Late Blight", "CPRI"),
            ("Corn (Maize)", "Corn Common Rust", "IIMR"),
            ("Rice (Paddy)", "Rice Blast", "NRRI"),
            ("Wheat", "Wheat Stripe Rust", "IIWBR"),
            ("Bell Pepper", "Pepper Bacterial Spot", "IIHR"),
            ("Cotton", "Cotton Bacterial Blight", "CICR"),
            ("Apple", "Apple Scab", "UHF"),
            ("Grape", "Grape Downy Mildew", "NRCG"),
        ]

        for crop, disease, expected_inst_sub in test_pairs:
            res = self.service.get_full_recommendation(crop, disease, "Moderate")
            self.assertTrue(res["success"], f"Failed for {crop} - {disease}")
            self.assertTrue(res["is_verified"], f"{crop} - {disease} should be verified")
            self.assertFalse(res["chemical_withheld"], f"{crop} - {disease} chemical should not be withheld")
            
            # Check sections
            sections = res["treatment_sections"]
            self.assertIn("organic_biocontrol", sections)
            self.assertIn("chemical_intervention", sections)
            self.assertIn("preventive_cultural", sections)
            self.assertIn("safety_precautions", sections)
            self.assertIn("application_guide", sections)

            # Check references
            refs = res["supporting_references"]
            self.assertGreater(len(refs), 0, f"No references for {crop} - {disease}")
            ref_texts = " ".join([r.get("institution", "") for r in refs])
            self.assertIn(expected_inst_sub, ref_texts, f"Expected {expected_inst_sub} in {refs}")

    # -------------------------------------------------------------------------
    # 2. Unsupported crop handling
    # -------------------------------------------------------------------------
    def test_02_unsupported_crop_handling(self):
        """2. Unsupported crops must withhold chemicals safely and NOT substring-match known crops."""
        # "Pineapple" must NOT substring match "Apple"
        res_pineapple = self.service.get_full_recommendation("Pineapple", "Apple Scab", "Moderate")
        self.assertFalse(res_pineapple["is_verified"])
        self.assertTrue(res_pineapple["chemical_withheld"])
        self.assertIn("WITHHELD", res_pineapple["treatment_sections"]["chemical_intervention"]["description"])
        self.assertNotIn("Captan", res_pineapple["treatment_sections"]["chemical_intervention"]["description"])
        self.assertIn("Pineapple", res_pineapple["treatment_sections"]["organic_biocontrol"]["description"])

        # Arbitrary unsupported crop "Dragonfruit"
        res_dragon = self.service.get_full_recommendation("Dragonfruit", "Stem Rot", "Early")
        self.assertFalse(res_dragon["is_verified"])
        self.assertTrue(res_dragon["chemical_withheld"])
        self.assertIn("WITHHELD", res_dragon["treatment_sections"]["chemical_intervention"]["description"])
        self.assertNotIn("Mancozeb", res_dragon["treatment_sections"]["chemical_intervention"]["description"])

    # -------------------------------------------------------------------------
    # 3. Unsupported disease handling
    # -------------------------------------------------------------------------
    def test_03_unsupported_disease_handling(self):
        """3. Unsupported disease on a valid crop must withhold chemicals without defaulting to other treatments."""
        res = self.service.get_full_recommendation("Tomato", "Tomato Unknown Alien Blight", "Moderate")
        self.assertFalse(res["is_verified"])
        self.assertTrue(res["chemical_withheld"])
        self.assertIn("WITHHELD", res["treatment_sections"]["chemical_intervention"]["description"])
        self.assertNotIn("Mancozeb", res["treatment_sections"]["chemical_intervention"]["description"])
        self.assertIn("No verified treatment recommendation available", res["expert_notice"])

    # -------------------------------------------------------------------------
    # 4. Missing crop or disease inputs (HTTP 400 validation)
    # -------------------------------------------------------------------------
    def test_04_missing_crop_or_disease_inputs_api(self):
        """4. Missing required query parameters in Flask endpoints must return HTTP 400 Bad Request."""
        # Missing crop
        res_no_crop = self.client.get("/api/treatment/recommend?disease=Tomato+Early+Blight")
        self.assertEqual(res_no_crop.status_code, 400)
        self.assertFalse(res_no_crop.get_json()["success"])
        self.assertIn("Missing required query parameter: 'crop'", res_no_crop.get_json()["error"])

        # Missing disease
        res_no_dis = self.client.get("/api/treatment/recommend?crop=Tomato")
        self.assertEqual(res_no_dis.status_code, 400)
        self.assertFalse(res_no_dis.get_json()["success"])
        self.assertIn("Missing required query parameter: 'disease'", res_no_dis.get_json()["error"])

        # Empty crop string
        res_empty = self.client.get("/api/treatment/recommend?crop=++&disease=Early+Blight")
        self.assertEqual(res_empty.status_code, 400)

        # Expert stage-treatment missing crop
        res_exp_no_crop = self.client.get("/api/expert/stage-treatment")
        self.assertEqual(res_exp_no_crop.status_code, 400)

    # -------------------------------------------------------------------------
    # 5. Correct recommendation retrieval across stages
    # -------------------------------------------------------------------------
    def test_05_correct_recommendation_retrieval_across_stages(self):
        """5. Retrieves stage-appropriate treatments and parses numeric damage percentages."""
        # Early stage Tomato Early Blight
        res_early = self.service.get_full_recommendation("Tomato", "Tomato Early Blight", "Early")
        self.assertEqual(res_early["severity_level"], "Early")
        self.assertIn("Mancozeb", res_early["treatment_sections"]["chemical_intervention"]["description"])

        # Severe stage Tomato Early Blight
        res_severe = self.service.get_full_recommendation("Tomato", "Tomato Early Blight", "Severe")
        self.assertEqual(res_severe["severity_level"], "Severe")
        self.assertIn("Azoxystrobin", res_severe["treatment_sections"]["chemical_intervention"]["description"])

        # Numeric damage percentage 8.5% -> Early
        res_num_early = self.service.get_full_recommendation("Tomato", "Tomato Early Blight", 8.5)
        self.assertEqual(res_num_early["severity_level"], "Early")

        # Numeric damage percentage 42.0% -> Severe
        res_num_sev = self.service.get_full_recommendation("Tomato", "Tomato Early Blight", 42.0)
        self.assertEqual(res_num_sev["severity_level"], "Severe")

    # -------------------------------------------------------------------------
    # 6. Incorrect crop-disease cross-combinations
    # -------------------------------------------------------------------------
    def test_06_incorrect_crop_disease_cross_combinations(self):
        """6. Applying an incompatible disease to a crop must be rejected without cross-contamination."""
        # Apple Scab on Tomato
        res_cross = self.service.get_full_recommendation("Tomato", "Apple Scab", "Moderate")
        self.assertFalse(res_cross["is_verified"])
        self.assertTrue(res_cross["chemical_withheld"])
        self.assertNotIn("Captan", res_cross["treatment_sections"]["chemical_intervention"]["description"])

        # Rice Blast on Potato
        res_blast_potato = self.service.get_full_recommendation("Potato", "Rice Blast", "Moderate")
        self.assertFalse(res_blast_potato["is_verified"])
        self.assertTrue(res_blast_potato["chemical_withheld"])
        self.assertNotIn("Tricyclazole", res_blast_potato["treatment_sections"]["chemical_intervention"]["description"])

    # -------------------------------------------------------------------------
    # 7. Supporting treatment references integrity
    # -------------------------------------------------------------------------
    def test_07_treatment_references_integrity(self):
        """7. Verifies that supporting references contain institution, publication title, and URL."""
        res = self.service.get_full_recommendation("Tomato", "Tomato Early Blight", "Moderate")
        refs = res["supporting_references"]
        self.assertIsInstance(refs, list)
        self.assertGreater(len(refs), 0)
        for r in refs:
            self.assertIn("institution", r)
            self.assertIn("publication", r)
            self.assertIn("url", r)
            self.assertTrue(r["url"].startswith("http"))

    # -------------------------------------------------------------------------
    # 8. Chemical withholding on viral and vascular diseases
    # -------------------------------------------------------------------------
    def test_08_chemical_withholding_on_viral_and_vascular_diseases(self):
        """8. Chemical curative sprays must be explicitly withheld on viruses, trunk decay, and healthy foliage."""
        # Tomato Yellow Leaf Curl Virus (TYLCV)
        res_tylcv = self.service.get_full_recommendation("Tomato", "Tomato Yellow Leaf Curl Virus", "Moderate")
        self.assertTrue(res_tylcv["is_verified"])
        self.assertTrue(res_tylcv["chemical_withheld"])
        self.assertIn("WITHHELD", res_tylcv["treatment_sections"]["chemical_intervention"]["description"])
        self.assertTrue("viral" in res_tylcv["chemical_withhold_reason"].lower() or "virus" in res_tylcv["chemical_withhold_reason"].lower())

        # Tomato Mosaic Virus (ToMV)
        res_tomv = self.service.get_full_recommendation("Tomato", "Tomato Mosaic Virus", "Early")
        self.assertTrue(res_tomv["is_verified"])
        self.assertTrue(res_tomv["chemical_withheld"])

        # Grape Esca (Black Measles)
        res_esca = self.service.get_full_recommendation("Grape", "Grape Esca (Black Measles)", "Early")
        self.assertTrue(res_esca["is_verified"])
        self.assertTrue(res_esca["chemical_withheld"])
        self.assertIn("trunk", res_esca["chemical_withhold_reason"].lower())

        # Tomato Healthy foliage
        res_healthy = self.service.get_full_recommendation("Tomato", "Tomato Healthy", "Healthy")
        self.assertTrue(res_healthy["is_verified"])
        self.assertTrue(res_healthy["chemical_withheld"])
        self.assertIn("healthy", res_healthy["chemical_withhold_reason"].lower())

    # -------------------------------------------------------------------------
    # 9. Missing severity information
    # -------------------------------------------------------------------------
    def test_09_missing_severity_information(self):
        """9. Missing severity input must default safely to Moderate stage without error."""
        res_none = self.service.get_full_recommendation("Potato", "Potato Early Blight", severity=None)
        self.assertTrue(res_none["is_verified"])
        self.assertEqual(res_none["severity_level"], "Moderate")

        res_empty = self.service.get_full_recommendation("Potato", "Potato Early Blight", severity="")
        self.assertTrue(res_empty["is_verified"])
        self.assertEqual(res_empty["severity_level"], "Moderate")

    # -------------------------------------------------------------------------
    # 10. Invalid severity values
    # -------------------------------------------------------------------------
    def test_10_invalid_severity_values(self):
        """10. Unrecognized severity strings must gracefully normalize to Moderate stage."""
        res_invalid = self.service.get_full_recommendation("Wheat", "Wheat Stripe Rust", severity="extreme_critical_123")
        self.assertTrue(res_invalid["is_verified"])
        self.assertEqual(res_invalid["severity_level"], "Moderate")

    # -------------------------------------------------------------------------
    # 11. Complete API response structure and schema
    # -------------------------------------------------------------------------
    def test_11_api_response_structure(self):
        """11. Complete JSON API response schema validation for GET /api/treatment/recommend."""
        resp = self.client.get("/api/treatment/recommend?crop=Tomato&disease=Tomato+Early+Blight&severity=Moderate")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()

        self.assertTrue(data["success"])
        d = data["data"]

        # Required top-level keys
        self.assertEqual(d["crop_name"], "Tomato")
        self.assertEqual(d["disease_name"], "Tomato Early Blight")
        self.assertIn("pathogen", d)
        self.assertIn("severity_level", d)
        self.assertIn("stage_title", d)
        self.assertIn("is_verified", d)
        self.assertIn("chemical_withheld", d)
        self.assertIn("corroborated_expert", d)
        self.assertIn("expert_institution", d)
        self.assertIn("expert_notice", d)
        self.assertIn("disclaimer", d)
        self.assertIn("supporting_references", d)
        self.assertIn("expert_consultation_guidance", d)

        # Treatment sections
        t_sec = d["treatment_sections"]
        self.assertIn("organic_biocontrol", t_sec)
        self.assertIn("chemical_intervention", t_sec)
        self.assertIn("preventive_cultural", t_sec)
        self.assertIn("safety_precautions", t_sec)
        self.assertIn("application_guide", t_sec)

    # -------------------------------------------------------------------------
    # 12. Expert stage-treatment API endpoint verification
    # -------------------------------------------------------------------------
    def test_12_expert_stage_treatment_api(self):
        """12. Verifies GET /api/expert/stage-treatment endpoint integration and safety."""
        # Valid crop and disease
        resp_valid = self.client.get("/api/expert/stage-treatment?crop=Grape&stage=Early&disease=Grape+Downy+Mildew")
        self.assertEqual(resp_valid.status_code, 200)
        data_valid = resp_valid.get_json()
        self.assertTrue(data_valid["success"])
        t = data_valid["data"]["treatment"]
        self.assertEqual(data_valid["data"]["crop"], "Grape")
        self.assertIn("Potassium Phosphite", t["organic"])
        self.assertIn("Mancozeb", t["chemical"])
        self.assertFalse(t["chemical_withheld"])

        # Unsupported crop (e.g. Pineapple) must withhold chemicals
        resp_unsupp = self.client.get("/api/expert/stage-treatment?crop=Pineapple&stage=Early")
        self.assertEqual(resp_unsupp.status_code, 200)
        data_unsupp = resp_unsupp.get_json()
        self.assertTrue(data_unsupp["data"]["treatment"]["chemical_withheld"])
        self.assertIn("WITHHELD", data_unsupp["data"]["treatment"]["chemical"])


if __name__ == "__main__":
    unittest.main()
