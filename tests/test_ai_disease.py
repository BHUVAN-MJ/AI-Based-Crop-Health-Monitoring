import os
import unittest
from unittest.mock import patch, MagicMock
import numpy as np
import cv2
import base64
import tempfile
import concurrent.futures

os.environ["MPLCONFIGDIR"] = tempfile.gettempdir()
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

from services.ai_disease_service import AIDiseaseService


class MockTensor:
    """Mock tensor wrapper returning numpy ndarray."""
    def __init__(self, arr):
        self._arr = np.asarray(arr)

    def numpy(self):
        return self._arr

    @property
    def shape(self):
        return self._arr.shape

    @property
    def dtype(self):
        return self._arr.dtype


class MockKerasModel:
    """Deterministic mock model returning controllable output arrays or callable results."""
    def __init__(self, output_generator):
        self.output_generator = output_generator

    def __call__(self, inputs, training=False):
        if callable(self.output_generator):
            res = self.output_generator(inputs)
            if isinstance(res, (np.ndarray, list, tuple)):
                return MockTensor(res)
            return res
        return MockTensor(self.output_generator)


class TestAIDiseaseBackendPhase12(unittest.TestCase):
    def setUp(self):
        # Synthetic green leaf image with yellow/brown spots
        img = np.zeros((200, 200, 3), dtype=np.uint8)
        img[30:170, 30:170] = [45, 150, 40]  # Green leaf blade
        img[60:90, 60:90] = [20, 180, 210]   # Discolored spot
        img[110:140, 110:140] = [15, 140, 180]

        _, buffer = cv2.imencode('.jpg', img)
        self.sample_leaf_b64 = "data:image/jpeg;base64," + base64.b64encode(buffer).decode('utf-8')

        # Clean green leaf (< 3.5% damage)
        clean_img = np.zeros((200, 200, 3), dtype=np.uint8)
        clean_img[30:170, 30:170] = [45, 150, 40]
        _, clean_buf = cv2.imencode('.jpg', clean_img)
        self.clean_leaf_b64 = "data:image/jpeg;base64," + base64.b64encode(clean_buf).decode('utf-8')

    # =========================================================================
    # 1. STRICT MODEL OUTPUT VALIDATION TESTS (1 to 8)
    # =========================================================================
    def test_01_valid_output_shape_1_38(self):
        """1. Valid output shape (1, 38)."""
        vec = np.zeros((1, 38), dtype=np.float32)
        vec[0, 28] = 1.0  # Tomato Bacterial Spot
        is_valid, err, flat = AIDiseaseService.validate_model_output(vec)
        self.assertTrue(is_valid)
        self.assertEqual(err, "")
        self.assertEqual(flat.shape, (38,))
        self.assertEqual(flat[28], 1.0)

    def test_02_valid_output_shape_38(self):
        """2. Valid output shape (38,)."""
        vec = np.zeros(38, dtype=np.float32)
        vec[20] = 1.0  # Potato Early Blight
        is_valid, err, flat = AIDiseaseService.validate_model_output(vec)
        self.assertTrue(is_valid)
        self.assertEqual(err, "")
        self.assertEqual(flat.shape, (38,))
        self.assertEqual(flat[20], 1.0)

    def test_03_invalid_shape_2_19(self):
        """3. Invalid shape (2, 19) must be rejected without flattening."""
        vec = np.full((2, 19), 1.0 / 38, dtype=np.float32)
        is_valid, err, flat = AIDiseaseService.validate_model_output(vec)
        self.assertFalse(is_valid)
        self.assertIsNone(flat)
        self.assertIn("Unsupported output shape (2, 19)", err)

    def test_04_invalid_shape_1_1_38(self):
        """4. Invalid shape (1, 1, 38) must be rejected without flattening."""
        vec = np.zeros((1, 1, 38), dtype=np.float32)
        vec[0, 0, 0] = 1.0
        is_valid, err, flat = AIDiseaseService.validate_model_output(vec)
        self.assertFalse(is_valid)
        self.assertIsNone(flat)
        self.assertIn("Unsupported output shape (1, 1, 38)", err)

    def test_05_non_numeric_outputs(self):
        """5. Non-numeric outputs must be rejected."""
        str_arr = np.array(["0.1"] * 38)
        is_valid, err, flat = AIDiseaseService.validate_model_output(str_arr)
        self.assertFalse(is_valid)
        self.assertIn("non-numeric", err)

        obj_arr = np.array([{"prob": 0.1}] * 38, dtype=object)
        is_valid2, err2, flat2 = AIDiseaseService.validate_model_output(obj_arr)
        self.assertFalse(is_valid2)
        self.assertIn("non-numeric", err2)

    def test_06_nan_and_infinity(self):
        """6. NaN, positive infinity, and negative infinity must be rejected."""
        # NaN
        nan_vec = np.zeros(38, dtype=np.float32)
        nan_vec[0] = np.nan
        nan_vec[1] = 1.0
        is_valid, err, _ = AIDiseaseService.validate_model_output(nan_vec)
        self.assertFalse(is_valid)
        self.assertIn("NaN or infinite", err)

        # Pos Inf
        inf_vec = np.zeros(38, dtype=np.float32)
        inf_vec[0] = np.inf
        inf_vec[1] = 1.0
        is_valid2, err2, _ = AIDiseaseService.validate_model_output(inf_vec)
        self.assertFalse(is_valid2)
        self.assertIn("NaN or infinite", err2)

        # Neg Inf
        ninf_vec = np.zeros(38, dtype=np.float32)
        ninf_vec[0] = -np.inf
        ninf_vec[1] = 1.0
        is_valid3, err3, _ = AIDiseaseService.validate_model_output(ninf_vec)
        self.assertFalse(is_valid3)
        self.assertIn("NaN or infinite", err3)

    def test_07_out_of_range_probabilities(self):
        """7. Values outside [0.0, 1.0] must be rejected."""
        # Negative value
        neg_vec = np.zeros(38, dtype=np.float32)
        neg_vec[0] = -0.05
        neg_vec[1] = 1.05
        is_valid, err, _ = AIDiseaseService.validate_model_output(neg_vec)
        self.assertFalse(is_valid)
        self.assertIn("outside the valid probability range", err)

        # Greater than 1.0 + eps
        gt_vec = np.zeros(38, dtype=np.float32)
        gt_vec[0] = 1.05
        is_valid2, err2, _ = AIDiseaseService.validate_model_output(gt_vec)
        self.assertFalse(is_valid2)
        self.assertIn("outside the valid probability range", err2)

    def test_08_incorrect_probability_sums(self):
        """8. Incorrect probability sums beyond strict tolerance (0.02) must be rejected."""
        # Sum = 3.8
        unnorm_vec = np.full(38, 0.1, dtype=np.float32)
        is_valid, err, _ = AIDiseaseService.validate_model_output(unnorm_vec)
        self.assertFalse(is_valid)
        self.assertIn("do not sum to 1.0", err)

        # Sum = 0.95 (deviates by 0.05 > tolerance 0.02)
        dev_vec = np.zeros(38, dtype=np.float32)
        dev_vec[0] = 0.95
        is_valid2, err2, _ = AIDiseaseService.validate_model_output(dev_vec)
        self.assertFalse(is_valid2)
        self.assertIn("tolerance=0.02", err2)

        # Sum = 1.008 (deviates by 0.008 <= tolerance 0.02, all individual probabilities valid)
        ok_vec = np.full(38, 1.008 / 38, dtype=np.float32)
        is_valid3, err3, _ = AIDiseaseService.validate_model_output(ok_vec)
        self.assertTrue(is_valid3)
        self.assertEqual(err3, "")

    # =========================================================================
    # 2. INFERENCE EXCEPTION HANDLING & MODEL WARM-UP (9 to 12)
    # =========================================================================
    def test_09_inference_exceptions(self):
        """9. Preprocessing or invocation exceptions return inference_error and safe status."""
        service = AIDiseaseService()
        
        def exploding_inference(inputs):
            raise RuntimeError("Underlying CUDA device lost or memory corrupted!")

        service._model = MockKerasModel(exploding_inference)

        res = service.analyze_leaf_frame(self.sample_leaf_b64)
        self.assertEqual(res["status"], "inference_error")
        self.assertEqual(res["disease_name"], "Diagnostic Inference Failed")
        self.assertIsNone(res["is_healthy"])
        self.assertTrue(res["chemical_withheld"])
        self.assertTrue(res["treatment"]["chemical_withheld"])
        self.assertTrue(res["model_loaded"])
        self.assertIn("Diagnostic inference failed", res["error"])
        # Ensure raw internal hardware exception details are not exposed to the client
        self.assertNotIn("CUDA", res["error"])

    def test_10_invalid_warmup_output(self):
        """10. load_model() rejects and does not cache a model that fails warm-up validation."""
        service = AIDiseaseService()

        # Mock tf.keras.models.load_model returning a model with invalid warm-up output shape (2, 19)
        mock_model_obj = MockKerasModel(np.zeros((2, 19), dtype=np.float32))

        with patch("os.path.exists", return_value=True), \
             patch("tensorflow.keras.models.load_model", return_value=mock_model_obj):
            m = service.load_model()
            self.assertIsNone(m)
            self.assertFalse(service.is_model_loaded())
            self.assertTrue(service._model_load_attempted)
            self.assertIn("Model warm-up output validation failed", service._model_load_error)

    def test_11_failed_model_loading_and_caching(self):
        """11. Failed model loading is cached to avoid repeated disk hits."""
        service = AIDiseaseService(model_path="non_existent_model_file.keras")
        self.assertFalse(service._model_load_attempted)

        # First load fails
        m1 = service.load_model()
        self.assertIsNone(m1)
        self.assertTrue(service._model_load_attempted)
        first_err = service._model_load_error

        # Mutate path to verify disk is never checked on subsequent calls
        service.model_path = "completely_different_path.keras"
        m2 = service.load_model()
        self.assertIsNone(m2)
        self.assertEqual(service._model_load_error, first_err)

    def test_12_model_reset(self):
        """12. reset_model_state() clears cache and allows retry."""
        service = AIDiseaseService(model_path="fake_path.keras")
        service.load_model()
        self.assertTrue(service._model_load_attempted)

        service.reset_model_state()
        self.assertFalse(service._model_load_attempted)
        self.assertIsNone(service._model_load_error)
        self.assertIsNone(service._model)

    # =========================================================================
    # 3. HEALTH CLASSIFICATION & CROP GATING (13 to 15, 19)
    # =========================================================================
    def test_13_unsupported_crop_health_status(self):
        """13. Unsupported crop must return is_healthy=None, chemical_withheld=True."""
        service = AIDiseaseService()
        res = service.analyze_leaf_frame(self.sample_leaf_b64, manual_crop_selection="Rice (Paddy)")
        self.assertEqual(res["status"], "unsupported_crop")
        self.assertIsNone(res["is_healthy"])
        self.assertFalse(res["model_supported"])
        self.assertTrue(res["chemical_withheld"])
        self.assertTrue(res["treatment"]["chemical_withheld"])
        self.assertIsNone(res["crop_probability_mass"])

    def test_14_crop_mismatch_health_status(self):
        """14. Crop mismatch must return is_healthy=None and chemical_withheld=True."""
        service = AIDiseaseService()
        vec = np.zeros(38, dtype=np.float32)
        vec[0] = 0.95  # Apple Scab (Apple mass = 0.95)
        vec[1] = 0.05  # Apple Black Rot (Total Apple mass = 1.0, sum = 1.0)
        service._model = MockKerasModel(vec)

        res = service.analyze_leaf_frame(self.sample_leaf_b64, manual_crop_selection="Potato")
        self.assertEqual(res["status"], "crop_mismatch_warning")
        self.assertTrue(res["crop_mismatch"])
        self.assertIsNone(res["is_healthy"])
        self.assertTrue(res["chemical_withheld"])
        self.assertTrue(res["treatment"]["chemical_withheld"])

    def test_15_model_unavailable_health_status(self):
        """15. Model unavailable must return is_healthy=None and model_loaded=False."""
        service = AIDiseaseService(model_path="missing_path.keras")
        res = service.analyze_leaf_frame(self.sample_leaf_b64)
        self.assertEqual(res["status"], "model_unavailable")
        self.assertIsNone(res["is_healthy"])
        self.assertFalse(res["model_loaded"])
        self.assertFalse(res["model_available"])
        self.assertTrue(res["chemical_withheld"])
        self.assertTrue(res["treatment"]["chemical_withheld"])

    def test_19_autodetection_crop_probability_mass_reporting(self):
        """19. In auto-detection mode, crop_probability_mass must be reported as None."""
        service = AIDiseaseService()
        vec = np.zeros(38, dtype=np.float32)
        vec[28] = 0.90  # Tomato Bacterial Spot
        vec[0] = 0.10   # Apple Scab
        service._model = MockKerasModel(vec)

        # Auto-detect mode (None)
        res_auto = service.analyze_leaf_frame(self.sample_leaf_b64, manual_crop_selection=None)
        self.assertEqual(res_auto["status"], "success")
        self.assertIsNone(res_auto["crop_probability_mass"])

        # Manual crop selection mode ("Tomato")
        res_manual = service.analyze_leaf_frame(self.sample_leaf_b64, manual_crop_selection="Tomato")
        self.assertEqual(res_manual["status"], "success")
        self.assertEqual(res_manual["crop_probability_mass"], 0.90)

    # =========================================================================
    # 4. TREATMENT PROTOCOLS & CHEMICAL WITHHOLDING (16 to 18)
    # =========================================================================
    def test_16_treatment_service_exception(self):
        """16. Treatment service exception must withhold chemicals safely."""
        service = AIDiseaseService()
        vec = np.zeros(38, dtype=np.float32)
        vec[29] = 1.0  # Tomato Early Blight
        service._model = MockKerasModel(vec)

        with patch("services.expert_service.expert_service.get_stage_treatment", side_effect=RuntimeError("DB timeout")):
            res = service.analyze_leaf_frame(self.sample_leaf_b64, manual_crop_selection="Tomato")
            self.assertEqual(res["status"], "success")
            self.assertTrue(res["chemical_withheld"])
            self.assertTrue(res["treatment"]["chemical_withheld"])
            self.assertIn("WITHHELD", res["treatment"]["chemical"])

    def test_17_missing_chemical_treatment_record(self):
        """17. Unverified crop/pathogen record must withhold chemicals without inventing advice."""
        service = AIDiseaseService()
        # Blueberry Healthy (index 4) - Blueberry does not have verified chemical treatment record in STAGE_TREATMENTS
        vec = np.zeros(38, dtype=np.float32)
        vec[4] = 1.0
        service._model = MockKerasModel(vec)

        res = service.analyze_leaf_frame(self.sample_leaf_b64, manual_crop_selection="Blueberry")
        self.assertEqual(res["status"], "success")
        self.assertTrue(res["chemical_withheld"])
        self.assertTrue(res["treatment"]["chemical_withheld"])
        self.assertIn("WITHHELD", res["treatment"]["chemical"])
        # Must not default to Tomato chemicals like Mancozeb
        self.assertNotIn("Mancozeb", res["treatment"]["chemical"])

    def test_18_toplevel_and_nested_chemical_withholding_consistency(self):
        """18. Top-level chemical_withheld and nested treatment['chemical_withheld'] must always agree."""
        service = AIDiseaseService()

        # Scenario A: Diseased foliage with high confidence & margin (Both False)
        vec_clear = np.zeros(38, dtype=np.float32)
        vec_clear[29] = 0.95  # Tomato Early Blight (index 29, is_healthy=False)
        vec_clear[0] = 0.05
        service._model = MockKerasModel(vec_clear)
        res_clear = service.analyze_leaf_frame(self.sample_leaf_b64, manual_crop_selection="Tomato")
        self.assertFalse(res_clear["chemical_withheld"])
        self.assertFalse(res_clear["treatment"]["chemical_withheld"])
        self.assertEqual(res_clear["chemical_withheld"], res_clear["treatment"]["chemical_withheld"])

        # Scenario B: Healthy foliage (Both True)
        vec_healthy = np.zeros(38, dtype=np.float32)
        vec_healthy[37] = 0.95  # Tomato Healthy (index 37, is_healthy=True)
        vec_healthy[0] = 0.05
        service._model = MockKerasModel(vec_healthy)
        res_healthy = service.analyze_leaf_frame(self.clean_leaf_b64, manual_crop_selection="Tomato")
        self.assertTrue(res_healthy["chemical_withheld"])
        self.assertTrue(res_healthy["treatment"]["chemical_withheld"])
        self.assertEqual(res_healthy["chemical_withheld"], res_healthy["treatment"]["chemical_withheld"])

        # Scenario C: Low confidence (Both True)
        vec_low = np.zeros(38, dtype=np.float32)
        vec_low[29] = 0.30
        vec_low[1:] = 0.70 / 37
        service._model = MockKerasModel(vec_low)
        res_low = service.analyze_leaf_frame(self.sample_leaf_b64, manual_crop_selection="Tomato")
        self.assertTrue(res_low["chemical_withheld"])
        self.assertTrue(res_low["treatment"]["chemical_withheld"])
        self.assertEqual(res_low["chemical_withheld"], res_low["treatment"]["chemical_withheld"])

        # Scenario D: Ambiguous prediction (Both True)
        vec_ambig = np.zeros(38, dtype=np.float32)
        vec_ambig[28] = 0.45
        vec_ambig[29] = 0.42  # Margin 0.03 < 0.15
        vec_ambig[0] = 0.13
        service._model = MockKerasModel(vec_ambig)
        res_ambig = service.analyze_leaf_frame(self.sample_leaf_b64, manual_crop_selection="Tomato")
        self.assertTrue(res_ambig["chemical_withheld"])
        self.assertTrue(res_ambig["treatment"]["chemical_withheld"])
        self.assertEqual(res_ambig["chemical_withheld"], res_ambig["treatment"]["chemical_withheld"])

    # =========================================================================
    # 5. IMAGE INPUT SAFETY & BASE64 VALIDATION (20)
    # =========================================================================
    def test_20_image_input_size_and_base64_validation(self):
        """20. Strict Base64 validation, size limits, and malformed image handling."""
        service = AIDiseaseService()

        # Empty / whitespace
        self.assertIsNone(service.decode_image(None))
        self.assertIsNone(service.decode_image(""))
        self.assertIsNone(service.decode_image("   "))

        # Malformed base64 (invalid characters)
        self.assertIsNone(service.decode_image("data:image/jpeg;base64,???***InvalidBase64###"))

        # Oversized base64 string (> 20 MB)
        oversized = "data:image/jpeg;base64," + "A" * (21 * 1024 * 1024)
        self.assertIsNone(service.decode_image(oversized))

        # Valid base64 but corrupt/non-image bytes
        corrupt_b64 = "data:image/jpeg;base64," + base64.b64encode(b"Hello world not an image").decode('utf-8')
        self.assertIsNone(service.decode_image(corrupt_b64))

        # Tiny image below minimum dimension (e.g. 5x5 px)
        tiny_img = np.zeros((5, 5, 3), dtype=np.uint8)
        _, tiny_buf = cv2.imencode('.jpg', tiny_img)
        tiny_b64 = "data:image/jpeg;base64," + base64.b64encode(tiny_buf).decode('utf-8')
        self.assertIsNone(service.decode_image(tiny_b64))

        # Full analyze_leaf_frame error handling on bad image
        res_bad = service.analyze_leaf_frame(corrupt_b64)
        self.assertFalse(res_bad["plant_detected"])
        self.assertIsNone(res_bad["is_healthy"])
        self.assertIn("could not be decoded", res_bad["message"])

    # =========================================================================
    # 6. CONCURRENCY & THREAD-SAFETY TEST
    # =========================================================================
    def test_21_concurrency_and_thread_safety(self):
        """21. Concurrent requests must not deadlock or race on model loading."""
        service = AIDiseaseService()
        vec = np.zeros(38, dtype=np.float32)
        vec[28] = 1.0  # Tomato Bacterial Spot
        service._model = MockKerasModel(vec)

        def worker_task(i):
            return service.analyze_leaf_frame(self.sample_leaf_b64, manual_crop_selection="Tomato")

        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(worker_task, i) for i in range(20)]
            results = [f.result() for f in concurrent.futures.as_completed(futures)]

        self.assertEqual(len(results), 20)
        for r in results:
            self.assertEqual(r["status"], "success")
            self.assertEqual(r["disease_name"], "Tomato Bacterial Spot")
            self.assertFalse(r["chemical_withheld"])

    # =========================================================================
    # 7. PRESERVED BASELINE SAFETY CHECKS
    # =========================================================================
    def test_22_class_mappings_genuinely_immutable(self):
        """22. Class mappings remain strictly immutable at runtime."""
        service = AIDiseaseService()
        classes = service.PLANTVILLAGE_CLASSES
        self.assertEqual(len(classes), 38)

        with self.assertRaises(TypeError):
            classes[0]["crop"] = "MutatedCrop"

        with self.assertRaises(TypeError):
            classes[0] = {"crop": "Apple"}

        self.assertEqual(classes[0]["crop"], "Apple")

    def test_23_visual_severity_independent_of_health(self):
        """23. Visual damage level calculation is decoupled from model health classification."""
        service = AIDiseaseService()
        # Model classifies leaf as diseased (Potato Early Blight)
        vec = np.zeros(38, dtype=np.float32)
        vec[20] = 1.0
        service._model = MockKerasModel(vec)

        res_clean = service.analyze_leaf_frame(self.clean_leaf_b64)
        self.assertEqual(res_clean["disease_name"], "Potato Early Blight")
        self.assertFalse(res_clean["is_healthy"])  # Model determines disease
        self.assertEqual(res_clean["visual_damage_level"], "Minimal")  # Visual surface damage

    def test_24_blank_image_and_skin_rejection(self):
        """24. Blank images and human skin/hands are safely rejected."""
        service = AIDiseaseService()

        # Blank black image
        black_img = np.zeros((100, 100, 3), dtype=np.uint8)
        _, buffer = cv2.imencode('.jpg', black_img)
        black_b64 = "data:image/jpeg;base64," + base64.b64encode(buffer).decode('utf-8')
        res_black = service.analyze_leaf_frame(black_b64)
        self.assertFalse(res_black["plant_detected"])
        self.assertIsNone(res_black["is_healthy"])

        # Skin face image
        skin_img = np.full((200, 200, 3), [135, 160, 215], dtype=np.uint8)
        _, buffer_skin = cv2.imencode('.jpg', skin_img)
        skin_b64 = "data:image/jpeg;base64," + base64.b64encode(buffer_skin).decode('utf-8')
        res_skin = service.analyze_leaf_frame(skin_b64)
        self.assertFalse(res_skin["plant_detected"])
        self.assertIsNone(res_skin["is_healthy"])


if __name__ == "__main__":
    unittest.main()
