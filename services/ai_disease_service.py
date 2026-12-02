import os
import cv2
import numpy as np
import base64
import json
import time
import threading
from types import MappingProxyType
from PIL import Image
from database.db import db

# Suppress TensorFlow verbose logging
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
try:
    import tensorflow as tf
except ImportError:
    tf = None


class AIDiseaseService:
    """
    MobileNetV2 Deep Learning Crop & Foliar Disease Diagnostic Engine
    - 38-Class PlantVillage Deep Learning Classifier (MobileNetV2 160x160x3)
    - Validated Normalization: (x / 127.5) - 1.0 ([-1.0, 1.0])
    - Bipartite Hungarian-proven 38-Class Alphabetical Output Index Mapping (Genuinely Immutable)
    - Safe Singleton Model Loader with Warm-Up Validation, Failed-Load Caching, Controlled Reset, and Thread Locking
    - Strict Model Output Validation:
        * Supported shapes: exactly (1, 38) and (38,)
        * Rejection of arbitrary/multidimensional shapes, non-numeric dtypes, NaN, Inf
        * Strict probability bounds [0.0, 1.0] and sum tolerance (|sum - 1.0| <= 0.02)
    - Safe Inference Exception Handling:
        * Catches preprocessing and execution errors gracefully
        * Sets status='inference_error', disease_name='Diagnostic Inference Failed', is_healthy=None
        * Withholds chemical advice and protects sensitive internal details
    - Crop Gating with Total Probability Mass Evaluation (Anti-Renormalization Safeguard)
        * In auto-detection mode, reports crop_probability_mass as None (not evaluated)
    - Correct Health Classification:
        * Unsupported crops, crop mismatch, model unavailable, and errors set is_healthy=None
        * Valid bool (True/False) reported strictly after accepted successful MobileNetV2 prediction
    - Chemical Treatment Safety:
        * Strict withholding for uncertainty, unsupported crops, mismatches, or missing records
        * Guaranteed consistency between top-level and nested treatment['chemical_withheld']
        * Removal of unverified universal chemical fallbacks (e.g. Mancozeb/Metalaxyl)
    - Image Input Safety:
        * Strict Base64 validation (validate=True)
        * Payload size and image dimension bounds [16px, 6000px]
    """

    # Image payload & dimension bounds
    MAX_IMAGE_BASE64_LEN = 20 * 1024 * 1024  # 20 MB max base64 string
    MAX_IMAGE_DIMENSION = 6000               # 6000 px max width/height
    MIN_IMAGE_DIMENSION = 16                 # 16 px min width/height
    MAX_IMAGE_PIXELS = 25_000_000            # 25 MP max total pixels

    # Configurable experimental baseline thresholds (uncalibrated starting points)
    CONF_LOW_THRESHOLD = 0.40        # Model scores below this trigger low-certainty warnings
    AMBIGUITY_DELTA_THRESHOLD = 0.15  # Margin between Top-1 and Top-2 below this triggers ambiguity flags
    CROP_COMPAT_THRESHOLD = 0.35      # Minimum probability mass required for farmer-selected crop

    # Complete, genuinely immutable 38-class PlantVillage mapping (Indices 0..37)
    PLANTVILLAGE_CLASSES = tuple(
        MappingProxyType(entry) for entry in (
            {"index": 0, "crop": "Apple", "disease": "Apple Scab", "raw_label": "Apple___Apple_scab", "is_healthy": False, "pathogen": "Venturia inaequalis (Fungus)"},
            {"index": 1, "crop": "Apple", "disease": "Apple Black Rot", "raw_label": "Apple___Black_rot", "is_healthy": False, "pathogen": "Botryosphaeria obtusa (Fungus)"},
            {"index": 2, "crop": "Apple", "disease": "Cedar Apple Rust", "raw_label": "Apple___Cedar_apple_rust", "is_healthy": False, "pathogen": "Gymnosporangium juniperi-virginianae (Fungus)"},
            {"index": 3, "crop": "Apple", "disease": "Apple Healthy", "raw_label": "Apple___healthy", "is_healthy": True, "pathogen": "None (Healthy Foliage)"},
            {"index": 4, "crop": "Blueberry", "disease": "Blueberry Healthy", "raw_label": "Blueberry___healthy", "is_healthy": True, "pathogen": "None (Healthy Foliage)"},
            {"index": 5, "crop": "Cherry", "disease": "Cherry Powdery Mildew", "raw_label": "Cherry_(including_sour)___Powdery_mildew", "is_healthy": False, "pathogen": "Podosphaera clandestina (Fungus)"},
            {"index": 6, "crop": "Cherry", "disease": "Cherry Healthy", "raw_label": "Cherry_(including_sour)___healthy", "is_healthy": True, "pathogen": "None (Healthy Foliage)"},
            {"index": 7, "crop": "Corn (Maize)", "disease": "Corn Gray Leaf Spot", "raw_label": "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot", "is_healthy": False, "pathogen": "Cercospora zeae-maydis (Fungus)"},
            {"index": 8, "crop": "Corn (Maize)", "disease": "Corn Common Rust", "raw_label": "Corn_(maize)___Common_rust_", "is_healthy": False, "pathogen": "Puccinia sorghi (Fungus)"},
            {"index": 9, "crop": "Corn (Maize)", "disease": "Corn Northern Leaf Blight", "raw_label": "Corn_(maize)___Northern_Leaf_Blight", "is_healthy": False, "pathogen": "Exserohilum turcicum (Fungus)"},
            {"index": 10, "crop": "Corn (Maize)", "disease": "Corn Healthy", "raw_label": "Corn_(maize)___healthy", "is_healthy": True, "pathogen": "None (Healthy Foliage)"},
            {"index": 11, "crop": "Grape", "disease": "Grape Black Rot", "raw_label": "Grape___Black_rot", "is_healthy": False, "pathogen": "Guignardia bidwellii (Fungus)"},
            {"index": 12, "crop": "Grape", "disease": "Grape Esca (Black Measles)", "raw_label": "Grape___Esca_(Black_Measles)", "is_healthy": False, "pathogen": "Phaeomoniella chlamydospora (Fungus/Complex)"},
            {"index": 13, "crop": "Grape", "disease": "Grape Leaf Blight", "raw_label": "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)", "is_healthy": False, "pathogen": "Pseudocercospora cladosporioides (Fungus)"},
            {"index": 14, "crop": "Grape", "disease": "Grape Healthy", "raw_label": "Grape___healthy", "is_healthy": True, "pathogen": "None (Healthy Foliage)"},
            {"index": 15, "crop": "Orange", "disease": "Citrus Greening (Huanglongbing)", "raw_label": "Orange___Haunglongbing_(Citrus_greening)", "is_healthy": False, "pathogen": "Candidatus Liberibacter asiaticus (Bacteria)"},
            {"index": 16, "crop": "Peach", "disease": "Peach Bacterial Spot", "raw_label": "Peach___Bacterial_spot", "is_healthy": False, "pathogen": "Xanthomonas campestris pv. pruni (Bacteria)"},
            {"index": 17, "crop": "Peach", "disease": "Peach Healthy", "raw_label": "Peach___healthy", "is_healthy": True, "pathogen": "None (Healthy Foliage)"},
            {"index": 18, "crop": "Bell Pepper", "disease": "Pepper Bacterial Spot", "raw_label": "Pepper,_bell___Bacterial_spot", "is_healthy": False, "pathogen": "Xanthomonas campestris pv. vesicatoria (Bacteria)"},
            {"index": 19, "crop": "Bell Pepper", "disease": "Pepper Healthy", "raw_label": "Pepper,_bell___healthy", "is_healthy": True, "pathogen": "None (Healthy Foliage)"},
            {"index": 20, "crop": "Potato", "disease": "Potato Early Blight", "raw_label": "Potato___Early_blight", "is_healthy": False, "pathogen": "Alternaria solani (Fungus)"},
            {"index": 21, "crop": "Potato", "disease": "Potato Late Blight", "raw_label": "Potato___Late_blight", "is_healthy": False, "pathogen": "Phytophthora infestans (Oomycete)"},
            {"index": 22, "crop": "Potato", "disease": "Potato Healthy", "raw_label": "Potato___healthy", "is_healthy": True, "pathogen": "None (Healthy Foliage)"},
            {"index": 23, "crop": "Raspberry", "disease": "Raspberry Healthy", "raw_label": "Raspberry___healthy", "is_healthy": True, "pathogen": "None (Healthy Foliage)"},
            {"index": 24, "crop": "Soybean", "disease": "Soybean Healthy", "raw_label": "Soybean___healthy", "is_healthy": True, "pathogen": "None (Healthy Foliage)"},
            {"index": 25, "crop": "Squash", "disease": "Squash Powdery Mildew", "raw_label": "Squash___Powdery_mildew", "is_healthy": False, "pathogen": "Podosphaera xanthii (Fungus)"},
            {"index": 26, "crop": "Strawberry", "disease": "Strawberry Leaf Scorch", "raw_label": "Strawberry___Leaf_scorch", "is_healthy": False, "pathogen": "Diplocarpon earlianum (Fungus)"},
            {"index": 27, "crop": "Strawberry", "disease": "Strawberry Healthy", "raw_label": "Strawberry___healthy", "is_healthy": True, "pathogen": "None (Healthy Foliage)"},
            {"index": 28, "crop": "Tomato", "disease": "Tomato Bacterial Spot", "raw_label": "Tomato___Bacterial_spot", "is_healthy": False, "pathogen": "Xanthomonas campestris pv. vesicatoria (Bacteria)"},
            {"index": 29, "crop": "Tomato", "disease": "Tomato Early Blight", "raw_label": "Tomato___Early_blight", "is_healthy": False, "pathogen": "Alternaria solani (Fungus)"},
            {"index": 30, "crop": "Tomato", "disease": "Tomato Late Blight", "raw_label": "Tomato___Late_blight", "is_healthy": False, "pathogen": "Phytophthora infestans (Oomycete)"},
            {"index": 31, "crop": "Tomato", "disease": "Tomato Leaf Mold", "raw_label": "Tomato___Leaf_Mold", "is_healthy": False, "pathogen": "Passalora fulva (Fungus)"},
            {"index": 32, "crop": "Tomato", "disease": "Tomato Septoria Leaf Spot", "raw_label": "Tomato___Septoria_leaf_spot", "is_healthy": False, "pathogen": "Septoria lycopersici (Fungus)"},
            {"index": 33, "crop": "Tomato", "disease": "Tomato Spider Mites (Two-Spotted Spider Mite)", "raw_label": "Tomato___Spider_mites Two-spotted_spider_mite", "is_healthy": False, "pathogen": "Tetranychus urticae (Arachnid/Pest)"},
            {"index": 34, "crop": "Tomato", "disease": "Tomato Target Spot", "raw_label": "Tomato___Target_Spot", "is_healthy": False, "pathogen": "Corynespora cassiicola (Fungus)"},
            {"index": 35, "crop": "Tomato", "disease": "Tomato Yellow Leaf Curl Virus", "raw_label": "Tomato___Tomato_Yellow_Leaf_Curl_Virus", "is_healthy": False, "pathogen": "Tomato Yellow Leaf Curl Virus (Begomovirus)"},
            {"index": 36, "crop": "Tomato", "disease": "Tomato Mosaic Virus", "raw_label": "Tomato___Tomato_mosaic_virus", "is_healthy": False, "pathogen": "Tomato Mosaic Virus (Tobamovirus)"},
            {"index": 37, "crop": "Tomato", "disease": "Tomato Healthy", "raw_label": "Tomato___healthy", "is_healthy": True, "pathogen": "None (Healthy Foliage)"},
        )
    )

    # PlantVillage supported crop set (14 distinct crops)
    PLANTVILLAGE_SUPPORTED_CROPS = {
        "Apple", "Blueberry", "Cherry", "Corn (Maize)", "Grape", 
        "Orange", "Peach", "Bell Pepper", "Potato", "Raspberry", 
        "Soybean", "Squash", "Strawberry", "Tomato"
    }

    def __init__(self, model_path=None):
        self.conf_low_threshold = self.CONF_LOW_THRESHOLD
        self.ambiguity_delta_threshold = self.AMBIGUITY_DELTA_THRESHOLD
        self.crop_compat_threshold = self.CROP_COMPAT_THRESHOLD

        # Model caching state with thread locking
        self._model_lock = threading.Lock()
        self._model = None
        self._model_load_attempted = False
        self._model_load_error = None

        if model_path is None:
            project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
            self.model_path = os.path.join(project_root, "models", "best_mnv2_pv_original.keras")
        else:
            self.model_path = model_path

        # Supported crops exposed in the application UI
        self.supported_crops = [
            "Tomato", "Potato", "Corn (Maize)", "Rice (Paddy)", 
            "Wheat", "Bell Pepper", "Cotton", "Apple", "Grape"
        ]

    # =========================================================================
    # MODEL LOADING, WARM-UP VALIDATION & CACHING
    # =========================================================================
    def is_model_loaded(self):
        """Returns True if the model instance is currently active in memory."""
        return self._model is not None

    def load_model(self):
        """
        Thread-safe cached loader for MobileNetV2 model.
        Uses compile=False for inference.
        Validates warm-up prediction output before caching.
        Caches both successful loads and failed attempts so missing/corrupted
        models are not repeatedly queried from disk.
        Returns model instance or None on failure, updating internal error state.
        """
        if self._model is not None:
            return self._model

        with self._model_lock:
            if self._model is not None:
                return self._model

            # Failed-load caching: avoid re-attempting if already failed in this state
            if self._model_load_attempted:
                return None

            self._model_load_attempted = True

            if tf is None:
                self._model_load_error = "TensorFlow is not installed in the runtime environment."
                print(f"[AIDiseaseService ERROR] {self._model_load_error}")
                return None

            if not os.path.exists(self.model_path):
                self._model_load_error = f"Model file not found at: {self.model_path}"
                print(f"[AIDiseaseService ERROR] {self._model_load_error}")
                return None

            try:
                # Load with compile=False as required
                model = tf.keras.models.load_model(self.model_path, compile=False)
                
                # Warm-up inference
                warmup_input = np.zeros((1, 160, 160, 3), dtype=np.float32)
                warmup_output = model(warmup_input, training=False)

                # Validate warm-up inference output
                is_valid, val_err, _ = self.validate_model_output(warmup_output)
                if not is_valid:
                    self._model_load_error = f"Model warm-up output validation failed: {val_err}"
                    print(f"[AIDiseaseService ERROR] {self._model_load_error}")
                    self._model = None
                    return None

                self._model = model
                self._model_load_error = None
                print(f"[AIDiseaseService] MobileNetV2 model successfully loaded and warmed up from {self.model_path}")
                return self._model
            except Exception as e:
                self._model_load_error = f"Corrupted or unreadable model file: {str(e)}"
                print(f"[AIDiseaseService ERROR] {self._model_load_error}")
                self._model = None
                return None

    def reset_model_state(self):
        """
        Thread-safe reset of model-loading state to allow controlled reloads or retries.
        """
        with self._model_lock:
            self._model = None
            self._model_load_attempted = False
            self._model_load_error = None

    # =========================================================================
    # STRICT MODEL OUTPUT VALIDATION
    # =========================================================================
    @staticmethod
    def validate_model_output(raw_output):
        """
        Validates model prediction output before downstream classification:
        1. Must not be None and must be convertible to a numeric NumPy ndarray.
        2. Must have an explicitly supported output shape for single-image inference: (1, 38) or (38,).
           Arbitrary shapes (such as (2, 19), (1, 1, 38), etc.) are strictly rejected without flattening.
        3. Dtype must be numeric (floating point or integer); non-numeric/object dtypes are rejected.
        4. All 38 values must be finite (no NaN, no +Inf, no -Inf).
        5. All 38 values must be valid probabilities within [0.0, 1.0] (allowing small float precision epsilon 1e-4).
        6. Probabilities must approximately sum to 1.0 within a strict tolerance (|sum - 1.0| <= 0.02)
           to account for standard FP32/FP16 softmax floating-point arithmetic.
        
        Returns: (is_valid: bool, error_message: str, flat_probs: np.ndarray or None)
        """
        if raw_output is None:
            return False, "Model returned None instead of prediction tensor.", None

        if hasattr(raw_output, "numpy"):
            try:
                raw_output = raw_output.numpy()
            except Exception as e:
                return False, f"Failed to convert tensor to numpy array: {e}", None

        if not isinstance(raw_output, np.ndarray):
            try:
                raw_output = np.asarray(raw_output)
            except Exception as e:
                return False, f"Output cannot be converted to array: {e}", None

        # Check numeric dtype
        if not np.issubdtype(raw_output.dtype, np.number):
            return False, f"Model output is non-numeric (dtype={raw_output.dtype}).", None

        # Strict shape validation: do NOT silently flatten arbitrary structures
        shape = raw_output.shape
        if shape not in ((1, 38), (38,)):
            return False, f"Unsupported output shape {shape}. Expected exactly (1, 38) or (38,).", None

        flat = raw_output.reshape(38)

        if not np.isfinite(flat).all():
            return False, "Model output contains NaN or infinite values.", None

        # Check probability bounds [0.0, 1.0] with small float precision epsilon
        eps = 1e-4
        if (flat < -eps).any() or (flat > 1.0 + eps).any():
            return False, "Model output scores are outside the valid probability range [0.0, 1.0].", None

        # Check probability sum with strict tolerance of 0.02
        prob_sum = float(np.sum(flat))
        if abs(prob_sum - 1.0) > 0.02:
            return False, f"Model probabilities do not sum to 1.0 (sum={prob_sum:.4f}, tolerance=0.02).", None

        return True, "", flat

    # =========================================================================
    # PREPROCESSING (Exact Validated Pipeline A)
    # =========================================================================
    def preprocess_image(self, img):
        """
        Exact validated preprocessing for MobileNetV2:
        1. OpenCV BGR to RGB
        2. Resize to 160x160 using INTER_LINEAR
        3. Convert to float32
        4. Normalize using (image / 127.5) - 1.0
        5. Return batch shape (1, 160, 160, 3)
        No extra color/skin transformations are applied to model input.
        """
        if img is None or not isinstance(img, np.ndarray):
            raise ValueError("Input image must be a valid NumPy ndarray.")
        if img.size == 0 or len(img.shape) != 3 or img.shape[2] != 3:
            raise ValueError(f"Input image must be a 3-channel BGR image. Got shape: {getattr(img, 'shape', None)}")

        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        resized = cv2.resize(rgb, (160, 160), interpolation=cv2.INTER_LINEAR)
        normalized = (resized.astype(np.float32) / 127.5) - 1.0
        return np.expand_dims(normalized, axis=0)

    # =========================================================================
    # CROP NORMALIZATION & INDEX LOOKUP
    # =========================================================================
    @staticmethod
    def normalize_crop_name(name):
        """Maps user input or UI strings to standardized PlantVillage crop names."""
        if not name:
            return None
        cleaned = str(name).strip()
        lower = cleaned.lower()

        if lower in ["tomato"]:
            return "Tomato"
        if lower in ["potato"]:
            return "Potato"
        if lower in ["corn", "corn (maize)", "maize", "corn_(maize)"]:
            return "Corn (Maize)"
        if lower in ["bell pepper", "pepper", "pepper, bell", "pepper,_bell", "capsicum"]:
            return "Bell Pepper"
        if lower in ["apple"]:
            return "Apple"
        if lower in ["grape"]:
            return "Grape"
        if lower in ["blueberry"]:
            return "Blueberry"
        if lower in ["cherry", "cherry_(including_sour)", "cherry (including sour)"]:
            return "Cherry"
        if lower in ["orange"]:
            return "Orange"
        if lower in ["peach"]:
            return "Peach"
        if lower in ["raspberry"]:
            return "Raspberry"
        if lower in ["soybean"]:
            return "Soybean"
        if lower in ["squash"]:
            return "Squash"
        if lower in ["strawberry"]:
            return "Strawberry"
        if lower in ["rice", "rice (paddy)", "paddy"]:
            return "Rice (Paddy)"
        if lower in ["wheat"]:
            return "Wheat"
        if lower in ["cotton"]:
            return "Cotton"

        return cleaned

    def get_crop_indices(self, crop_name):
        """Returns the list of 38-class indices associated with a crop name."""
        norm = self.normalize_crop_name(crop_name)
        return [i for i, entry in enumerate(self.PLANTVILLAGE_CLASSES) if entry["crop"] == norm]

    # =========================================================================
    # INDEPENDENT VISUAL DAMAGE ESTIMATION (ExG + HSV)
    # =========================================================================
    def extract_leaf_features(self, img):
        """
        Extracts leaf bounding box, isolation mask, and lesion area percentage
        using Excess-Green (ExG) and HSV color spaces.
        Provides an independent, unvalidated visual surface estimate
        and DOES NOT alter deep learning classification probabilities.
        """
        h, w, _ = img.shape
        total_pixels = h * w

        # 1. Excess Green Index (ExG = 2G - R - B)
        b, g, r = cv2.split(img.astype(np.float32))
        exg = (2.0 * g) - r - b

        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        ycrcb = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)

        # Human Skin Rejection Filter (hands/fingers/face)
        skin_mask_ycrcb = cv2.inRange(ycrcb, np.array([0, 133, 77], dtype=np.uint8), np.array([255, 173, 127], dtype=np.uint8))
        skin_mask_hsv = cv2.inRange(hsv, np.array([0, 25, 40], dtype=np.uint8), np.array([25, 185, 255], dtype=np.uint8))
        skin_mask = cv2.bitwise_and(skin_mask_ycrcb, skin_mask_hsv)
        skin_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        skin_mask = cv2.dilate(skin_mask, skin_kernel, iterations=1)

        # Plant tissue mask (Green foliage)
        lower_plant = np.array([20, 25, 25])
        upper_plant = np.array([100, 255, 255])
        plant_mask = cv2.inRange(hsv, lower_plant, upper_plant)
        plant_mask = cv2.bitwise_or(plant_mask, (exg > 15.0).astype(np.uint8) * 255)
        plant_mask = cv2.bitwise_and(plant_mask, cv2.bitwise_not(skin_mask))

        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        plant_mask = cv2.morphologyEx(plant_mask, cv2.MORPH_CLOSE, kernel)

        plant_envelope = cv2.dilate(plant_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)), iterations=2)

        # Diseased / Necrotic / Chlorotic mask
        lower_yellow = np.array([14, 45, 50])
        upper_yellow = np.array([32, 255, 255])
        yellow_mask = cv2.inRange(hsv, lower_yellow, upper_yellow)

        lower_brown = np.array([4, 40, 20])
        upper_brown = np.array([20, 255, 180])
        brown_mask = cv2.inRange(hsv, lower_brown, upper_brown)

        dark_spots = cv2.inRange(gray, 25, 70)
        inner_plant = cv2.erode(plant_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)), iterations=1)
        dark_lesions = cv2.bitwise_and(dark_spots, dark_spots, mask=inner_plant)

        raw_lesion_mask = cv2.bitwise_or(yellow_mask, brown_mask)
        raw_lesion_mask = cv2.bitwise_or(raw_lesion_mask, dark_lesions)

        lesion_mask = cv2.bitwise_and(raw_lesion_mask, plant_envelope)
        lesion_mask = cv2.bitwise_and(lesion_mask, cv2.bitwise_not(skin_mask))

        full_leaf_mask = cv2.bitwise_or(plant_mask, lesion_mask)
        plant_pixel_count = cv2.countNonZero(full_leaf_mask)
        coverage_pct = (plant_pixel_count / total_pixels) * 100.0

        if coverage_pct < 3.5 or cv2.countNonZero(plant_mask) < 40:
            return None  # Insufficient foliage detected

        contours, _ = cv2.findContours(full_leaf_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            return None

        main_contour = max(contours, key=cv2.contourArea)
        x, y, cw, ch = cv2.boundingRect(main_contour)

        margin_x = max(10, int(cw * 0.08))
        margin_y = max(10, int(ch * 0.08))
        crop_x1 = max(0, x - margin_x)
        crop_y1 = max(0, y - margin_y)
        crop_x2 = min(w, x + cw + margin_x)
        crop_y2 = min(h, y + ch + margin_y)
        leaf_bbox = (crop_x1, crop_y1, crop_x2 - crop_x1, crop_y2 - crop_y1)

        lesion_pixels = cv2.countNonZero(cv2.bitwise_and(lesion_mask, lesion_mask, mask=full_leaf_mask))
        affected_area_pct = round(float(np.clip((lesion_pixels / max(plant_pixel_count, 1)) * 100.0, 0.0, 100.0)), 1)

        return {
            "img": img,
            "h": h,
            "w": w,
            "plant_mask": plant_mask,
            "lesion_mask": lesion_mask,
            "full_leaf_mask": full_leaf_mask,
            "leaf_bbox": leaf_bbox,
            "affected_area_pct": affected_area_pct,
            "coverage_pct": coverage_pct
        }

    # =========================================================================
    # CHEMICAL TREATMENT SAFETY & CLINICAL GUIDANCE
    # =========================================================================
    def _get_treatment_advice(self, crop_name, disease_name, visual_damage_level, withhold_chemicals=False, reason=""):
        """
        Retrieves clinical treatment protocols.
        Withholds chemical recommendations whenever:
        - withhold_chemicals is explicitly requested (low score, ambiguity, crop mismatch, healthy foliage, unsupported crop, or inference error)
        - no verified crop-specific treatment record exists in the expert system
        - the treatment record has missing or unverified chemical data
        - an exception occurs during treatment resolution
        
        Ensures treatment['chemical_withheld'] is ALWAYS True whenever chemical advice is withheld.
        Never defaults to generic unverified chemicals like Mancozeb/Metalaxyl for arbitrary crops.
        """
        try:
            from services.expert_service import expert_service
            from services.treatment_knowledge_base import normalize_crop_name

            # Determine whether this crop has a genuinely verified entry in the clinical protocol dictionary
            matched_crop_key = normalize_crop_name(crop_name)
            has_verified_crop_record = bool(matched_crop_key and matched_crop_key in expert_service.STAGE_TREATMENTS)

            if not has_verified_crop_record:
                # Crop is not in verified clinical protocols; withhold chemicals and do not invent advice
                return {
                    "stage_title": f"{visual_damage_level} Stage Protocol",
                    "organic": f"No verified organic treatment protocol available for {crop_name or 'unknown crop'}. Consult an authorized agricultural university extension (KVK).",
                    "chemical": (
                        f"Chemical fungicide/bactericide recommendations are WITHHELD. "
                        f"No verified crop-specific treatment record exists for {crop_name or 'unknown crop'}. "
                        "Do not apply synthetic chemicals without physical foliar diagnosis by a certified plant pathologist."
                    ),
                    "dosage": "Withheld for crop safety",
                    "preventive": "Ensure clean field sanitation, balanced irrigation, and scout plants weekly.",
                    "safety": "Avoid chemical application without laboratory confirmation of the pathogen.",
                    "schedule": "Scout canopy weekly.",
                    "expected_recovery": "Observe symptom development.",
                    "application_instructions": "Consult local agricultural university extension before applying treatments.",
                    "corroborated_expert": "Agricultural University Extension",
                    "expert_name": "Agricultural Specialist",
                    "expert_avatar": "👨‍🔬",
                    "chemical_withheld": True
                }

            # Retrieve guidance from expert service for verified crop
            guidance = expert_service.get_stage_treatment(matched_crop_key, disease_name, visual_damage_level)
            t = guidance.get("treatment", {})
            expert = guidance.get("expert", {})

            # Check if verified chemical guidance actually exists in the record
            raw_chemical = t.get("chemical")
            has_verified_chemical = bool(raw_chemical and raw_chemical.strip() and "none" not in raw_chemical.lower() and "withheld" not in raw_chemical.lower())

            effective_withhold = withhold_chemicals or (not has_verified_chemical)
            effective_reason = reason
            if not effective_reason and not has_verified_chemical:
                effective_reason = f"No verified chemical treatment record available for {crop_name} - {disease_name}"

            if effective_withhold:
                chemical = (
                    "Chemical fungicide/bactericide recommendations are WITHHELD due to diagnostic uncertainty or safety protocol "
                    f"({effective_reason or 'low model score, ambiguity, crop mismatch, or unverified record'}). "
                    "Do not apply synthetic chemicals without visual corroboration by a local university extension specialist (UAS / KVK)."
                )
                dosage = "Withheld for crop safety"
                safety = "Avoid chemical application until physical foliar inspection confirms the pathogen."
            else:
                chemical = raw_chemical
                dosage = t.get("dosage_summary", "Follow product label for recommended dilution and acreage volume.")
                safety = "Wear PPE mask & gloves. Spray in early morning (6:30-8:30 AM) with sticking agent."

            organic = t.get("organic")
            if not organic or not organic.strip():
                organic = f"Consult local extension specialists (KVK) for non-chemical control methods suitable for {crop_name}."

            preventive = t.get("cultural")
            if not preventive or not preventive.strip():
                preventive = "Ensure adequate plant spacing, avoid leaf wetness, and practice clean field sanitation."

            return {
                "stage_title": t.get("stage_title", f"{visual_damage_level} Stage Protocol"),
                "organic": organic,
                "chemical": chemical,
                "dosage": dosage,
                "preventive": preventive,
                "safety": safety,
                "schedule": t.get("spray_schedule", "Monitor field every 5-7 days."),
                "expected_recovery": t.get("expected_recovery", "Lesions stabilize upon proper management."),
                "application_instructions": t.get("application_instructions", "Dilute recommended agent in clean water, apply early morning."),
                "corroborated_expert": f"{expert.get('name', 'Agricultural Specialist')} ({expert.get('institution', 'UAS')})",
                "expert_name": expert.get("name", "Agricultural Specialist"),
                "expert_avatar": expert.get("avatar", "👨‍🔬"),
                "chemical_withheld": bool(effective_withhold)
            }
        except Exception as e:
            print(f"[AIDiseaseService Treatment Warning]: {e}")
            return {
                "stage_title": f"{visual_damage_level} Stage Protocol",
                "organic": "Consult local agricultural university extension (KVK) for verified non-chemical control practices.",
                "chemical": "Chemical recommendations are WITHHELD for crop safety (treatment service unavailable).",
                "dosage": "Withheld for crop safety",
                "preventive": "Inspect plants regularly and practice clean field sanitation.",
                "safety": "Confirm pathogen identity before spraying any chemicals.",
                "schedule": "Scout canopy weekly.",
                "expected_recovery": "Monitor symptom progression.",
                "corroborated_expert": "Agricultural University Extension",
                "expert_name": "Plant Pathologist",
                "expert_avatar": "👨‍🔬",
                "chemical_withheld": True
            }

    # =========================================================================
    # CORE DIAGNOSTIC INFERENCE METHOD
    # =========================================================================
    def _build_visual_previews(self, feat, is_healthy=False):
        """Extracts isolated leaf bounding box and lesion segmentation overlay."""
        x1, y1, bw, bh = feat.get("leaf_bbox", (0, 0, feat["w"], feat["h"]))
        cropped_leaf = feat["img"][y1:y1+bh, x1:x1+bw]
        cropped_plant_mask = feat["plant_mask"][y1:y1+bh, x1:x1+bw]
        cropped_lesion_mask = feat["lesion_mask"][y1:y1+bh, x1:x1+bw]
        isolated_leaf_b64 = self._encode_image(cropped_leaf)
        mask_overlay_b64 = self._generate_segmentation_overlay(
            cropped_leaf, cropped_plant_mask, cropped_lesion_mask, is_healthy
        )
        return isolated_leaf_b64, mask_overlay_b64

    def analyze_leaf_frame(self, image_data, manual_crop_selection=None):
        """
        Executes end-to-end foliar diagnosis:
        1. Leaf presence verification & background isolation
        2. Exact MobileNetV2 preprocessing & forward pass
        3. Strict output tensor validation
        4. Crop gating & probability mass evaluation
        5. Uncertainty & ambiguity detection
        6. Independent severity estimation (Minimal/Low/Moderate/Severe)
        7. Safe treatment recommendation with chemical withholding
        """
        start_time = time.time()

        # 1. Decode Image with strict bounds & validation
        img = self.decode_image(image_data)
        if img is None:
            return {
                "plant_detected": False,
                "error": "Invalid image format, malformed encoding, or unreadable stream.",
                "message": "The provided image could not be decoded or exceeded size limits. Please capture or upload a valid JPEG/PNG image.",
                "crop_uncertain": True,
                "confidence": 0.0,
                "model_score": 0.0,
                "disease_confidence": 0.0,
                "is_healthy": None
            }

        # 2. Leaf Envelope Verification
        feat = self.extract_leaf_features(img)
        if feat is None:
            return {
                "plant_detected": False,
                "message": "No leaf or vegetation detected in the frame. Please center a crop leaf inside the frame.",
                "crop_uncertain": True,
                "confidence": 0.0,
                "model_score": 0.0,
                "disease_confidence": 0.0,
                "is_healthy": None
            }

        # 3. Independent Visual Surface Damage Estimation (Does NOT alter disease class)
        affected_area_pct = feat["affected_area_pct"]
        if affected_area_pct < 3.5:
            visual_damage_level = "Minimal"
        elif affected_area_pct <= 15.0:
            visual_damage_level = "Low"
        elif affected_area_pct <= 35.0:
            visual_damage_level = "Moderate"
        else:
            visual_damage_level = "Severe"

        # Check Farmer Crop Selection
        farmer_selected_crop = manual_crop_selection if manual_crop_selection and manual_crop_selection != "auto" else None
        normalized_farmer_crop = self.normalize_crop_name(farmer_selected_crop) if farmer_selected_crop else None

        # Check for Unsupported Crops (Rice, Wheat, Cotton, etc.)
        if normalized_farmer_crop and normalized_farmer_crop not in self.PLANTVILLAGE_SUPPORTED_CROPS:
            treatment_info = self._get_treatment_advice(
                normalized_farmer_crop, "Foliar Stress", visual_damage_level, 
                withhold_chemicals=True, reason=f"Deep learning foliar scan unsupported for {normalized_farmer_crop}"
            )
            isolated_leaf_b64, mask_overlay_b64 = self._build_visual_previews(feat, is_healthy=False)
            return {
                "plant_detected": True,
                "model_loaded": self.is_model_loaded(),
                "model_available": self.is_model_loaded(),
                "model_supported": False,
                "status": "unsupported_crop",
                "farmer_selected_crop": normalized_farmer_crop,
                "crop_name": normalized_farmer_crop,
                "crop_confidence": None,
                "crop_uncertain": True,
                "crop_probability_mass": None,
                "disease_name": f"Foliar Model Unavailable for {normalized_farmer_crop}",
                "pathogen": "N/A",
                "disease_pattern": f"MobileNetV2 PlantVillage model does not cover {normalized_farmer_crop}. Covered crops: Apple, Bell Pepper, Blueberry, Cherry, Corn (Maize), Grape, Orange, Peach, Potato, Raspberry, Soybean, Squash, Strawberry, Tomato.",
                "model_score": 0.0,
                "disease_confidence": 0.0,
                "is_healthy": None,
                "visual_damage_level": visual_damage_level,
                "severity_level": visual_damage_level,
                "affected_area_percent": affected_area_pct,
                "estimated_affected_area_pct": affected_area_pct,
                "severity_note": "Unvalidated visual surface estimate based on color segmentation; independent of disease classification.",
                "top_candidates": [],
                "chemical_withheld": True,
                "treatment": treatment_info,
                "isolated_leaf": isolated_leaf_b64,
                "segmentation_mask": mask_overlay_b64,
                "diagnostic_engine": "MobileNetV2 (PlantVillage 38-Class)",
                "status_message": f"{normalized_farmer_crop} is not in the 14 PlantVillage deep learning crop species. Please use expert consultation."
            }

        # 4. Model Loading (Thread-safe Cached Singleton)
        model = self.load_model()
        if model is None:
            # Model-unavailable state — never use old arbitrary classifier
            treatment_info = self._get_treatment_advice(
                normalized_farmer_crop or "General Crop", "General Disease", visual_damage_level,
                withhold_chemicals=True, reason="Model unavailable"
            )
            return {
                "plant_detected": True,
                "model_loaded": False,
                "model_available": False,
                "model_supported": True if (not normalized_farmer_crop or normalized_farmer_crop in self.PLANTVILLAGE_SUPPORTED_CROPS) else False,
                "status": "model_unavailable",
                "error": self._model_load_error or "MobileNetV2 model file could not be loaded.",
                "message": "Foliar disease diagnostic model is temporarily unavailable. Please verify model weights.",
                "farmer_selected_crop": normalized_farmer_crop,
                "crop_name": normalized_farmer_crop or "Unknown",
                "crop_confidence": None,
                "crop_uncertain": True,
                "crop_probability_mass": None,
                "disease_name": "Diagnostic Model Unavailable",
                "pathogen": "Unknown",
                "model_score": 0.0,
                "disease_confidence": 0.0,
                "is_healthy": None,
                "visual_damage_level": visual_damage_level,
                "severity_level": visual_damage_level,
                "affected_area_percent": affected_area_pct,
                "estimated_affected_area_pct": affected_area_pct,
                "severity_note": "Unvalidated visual surface estimate based on color segmentation; independent of disease classification.",
                "top_candidates": [],
                "chemical_withheld": True,
                "treatment": treatment_info,
                "diagnostic_engine": "MobileNetV2 (Unavailable)"
            }

        # 5. Preprocessing & Safe Model Invocation
        try:
            input_tensor = self.preprocess_image(img)
            raw_output = model(input_tensor, training=False)
        except Exception as e:
            print(f"[AIDiseaseService Inference Invocation Exception]: {e}")
            treatment_info = self._get_treatment_advice(
                normalized_farmer_crop or "General Crop", "General Disease", visual_damage_level,
                withhold_chemicals=True, reason="Inference execution failure"
            )
            return {
                "plant_detected": True,
                "model_loaded": self.is_model_loaded(),
                "model_available": self.is_model_loaded(),
                "model_supported": True if (not normalized_farmer_crop or normalized_farmer_crop in self.PLANTVILLAGE_SUPPORTED_CROPS) else False,
                "status": "inference_error",
                "error": "Diagnostic inference failed during processing.",
                "message": "An error occurred while evaluating the foliar image. Please try again or consult an agronomist.",
                "farmer_selected_crop": farmer_selected_crop,
                "crop_name": normalized_farmer_crop or "Unknown",
                "crop_confidence": None,
                "crop_uncertain": True,
                "crop_probability_mass": None,
                "disease_name": "Diagnostic Inference Failed",
                "pathogen": "N/A",
                "model_score": 0.0,
                "disease_confidence": 0.0,
                "is_healthy": None,
                "visual_damage_level": visual_damage_level,
                "severity_level": visual_damage_level,
                "affected_area_percent": affected_area_pct,
                "estimated_affected_area_pct": affected_area_pct,
                "severity_note": "Unvalidated visual surface estimate based on color segmentation; independent of disease classification.",
                "top_candidates": [],
                "chemical_withheld": True,
                "treatment": treatment_info,
                "diagnostic_engine": "MobileNetV2 (PlantVillage 38-Class)"
            }

        # 6. Model Output Validation (Task 1)
        is_valid, val_err, raw_probs = self.validate_model_output(raw_output)
        if not is_valid:
            treatment_info = self._get_treatment_advice(
                normalized_farmer_crop or "General Crop", "General Disease", visual_damage_level,
                withhold_chemicals=True, reason=f"Inference error: {val_err}"
            )
            return {
                "plant_detected": True,
                "model_loaded": self.is_model_loaded(),
                "model_available": self.is_model_loaded(),
                "model_supported": True if (not normalized_farmer_crop or normalized_farmer_crop in self.PLANTVILLAGE_SUPPORTED_CROPS) else False,
                "status": "inference_error",
                "error": f"Invalid model prediction output: {val_err}",
                "message": "Diagnostic inference failed due to invalid model prediction tensor.",
                "farmer_selected_crop": farmer_selected_crop,
                "crop_name": normalized_farmer_crop or "Unknown",
                "crop_confidence": None,
                "crop_uncertain": True,
                "crop_probability_mass": None,
                "disease_name": "Diagnostic Inference Failed",
                "pathogen": "N/A",
                "model_score": 0.0,
                "disease_confidence": 0.0,
                "is_healthy": None,
                "visual_damage_level": visual_damage_level,
                "severity_level": visual_damage_level,
                "affected_area_percent": affected_area_pct,
                "estimated_affected_area_pct": affected_area_pct,
                "severity_note": "Unvalidated visual surface estimate based on color segmentation; independent of disease classification.",
                "top_candidates": [],
                "chemical_withheld": True,
                "treatment": treatment_info,
                "diagnostic_engine": "MobileNetV2 (PlantVillage 38-Class)"
            }

        # 7. Crop Gating & Compatibility Evaluation (Anti-Renormalization Safeguard)
        crop_mismatch = False
        crop_mass = None

        if normalized_farmer_crop:
            crop_indices = self.get_crop_indices(normalized_farmer_crop)
            if not crop_indices:
                crop_mass = 0.0
            else:
                crop_mass = float(np.sum(raw_probs[crop_indices]))

            # Check if crop compatibility evidence is sufficient
            if crop_mass < self.crop_compat_threshold:
                crop_mismatch = True
                global_best_idx = int(np.argmax(raw_probs))
                detected_class = self.PLANTVILLAGE_CLASSES[global_best_idx]
                
                ranked_all = sorted(range(38), key=lambda i: raw_probs[i], reverse=True)
                top_candidates = [
                    {
                        "index": i,
                        "crop": self.PLANTVILLAGE_CLASSES[i]["crop"],
                        "disease_name": self.PLANTVILLAGE_CLASSES[i]["disease"],
                        "raw_label": self.PLANTVILLAGE_CLASSES[i]["raw_label"],
                        "model_score": round(float(raw_probs[i]), 4),
                        "is_healthy": self.PLANTVILLAGE_CLASSES[i]["is_healthy"]
                    }
                    for i in ranked_all[:3]
                ]

                isolated_leaf_b64, mask_overlay_b64 = self._build_visual_previews(feat, is_healthy=False)
                selected_crop_candidate = None
                selected_disease_for_treatment = "Foliar Stress"
                selected_pathogen = "Ambiguous / Incompatible"
                if crop_indices:
                    best_sel_idx = max(crop_indices, key=lambda i: raw_probs[i])
                    best_sel_class = self.PLANTVILLAGE_CLASSES[best_sel_idx]
                    selected_disease_for_treatment = best_sel_class["disease"]
                    selected_pathogen = best_sel_class["pathogen"]
                    selected_crop_candidate = {
                        "index": best_sel_idx,
                        "crop": best_sel_class["crop"],
                        "disease_name": best_sel_class["disease"],
                        "raw_label": best_sel_class["raw_label"],
                        "pathogen": best_sel_class["pathogen"],
                        "model_score": round(float(raw_probs[best_sel_idx]), 4),
                        "is_healthy": best_sel_class["is_healthy"]
                    }

                treatment_info = self._get_treatment_advice(
                    normalized_farmer_crop, selected_disease_for_treatment, visual_damage_level,
                    withhold_chemicals=True, reason=f"Crop mismatch: leaf features exhibit only {crop_mass*100:.1f}% compatibility with {normalized_farmer_crop}"
                )

                return {
                    "plant_detected": True,
                    "model_loaded": True,
                    "model_available": True,
                    "model_supported": True,
                    "status": "crop_mismatch_warning",
                    "crop_mismatch": True,
                    "farmer_selected_crop": normalized_farmer_crop,
                    "crop_name": normalized_farmer_crop,
                    "crop_confidence": None,
                    "crop_uncertain": True,
                    "crop_probability_mass": round(crop_mass, 4),
                    "disease_name": "Crop Incompatibility / Low Evidence Warning",
                    "pathogen": selected_pathogen,
                    "disease_pattern": (
                        f"The visual features of this leaf exhibit low compatibility ({crop_mass*100:.1f}%) with selected crop '{normalized_farmer_crop}'. "
                        f"Top detected pattern corresponds to {detected_class['crop']} - {detected_class['disease']}. "
                        "Please verify the crop type or switch to Auto-Detect."
                    ),
                    "model_score": round(float(raw_probs[global_best_idx]), 4),
                    "disease_confidence": round(float(raw_probs[global_best_idx]) * 100.0, 1),
                    "is_healthy": None,
                    "visual_damage_level": visual_damage_level,
                    "severity_level": visual_damage_level,
                    "affected_area_percent": affected_area_pct,
                    "estimated_affected_area_pct": affected_area_pct,
                    "severity_note": "Unvalidated visual surface estimate based on color segmentation; independent of disease classification.",
                    "top_candidates": top_candidates,
                    "selected_crop_candidate": selected_crop_candidate,
                    "chemical_withheld": True,
                    "treatment": treatment_info,
                    "isolated_leaf": isolated_leaf_b64,
                    "segmentation_mask": mask_overlay_b64,
                    "diagnostic_engine": "MobileNetV2 (PlantVillage 38-Class)",
                    "status_message": f"Crop mismatch: evidence for {normalized_farmer_crop} is only {crop_mass*100:.1f}%."
                }
            else:
                ranked_crop_indices = sorted(crop_indices, key=lambda i: raw_probs[i], reverse=True)
                primary_idx = ranked_crop_indices[0]
                top_candidates = [
                    {
                        "index": i,
                        "crop": self.PLANTVILLAGE_CLASSES[i]["crop"],
                        "disease_name": self.PLANTVILLAGE_CLASSES[i]["disease"],
                        "raw_label": self.PLANTVILLAGE_CLASSES[i]["raw_label"],
                        "model_score": round(float(raw_probs[i]), 4),
                        "is_healthy": self.PLANTVILLAGE_CLASSES[i]["is_healthy"]
                    }
                    for i in ranked_crop_indices[:3]
                ]
        else:
            # Auto-Detect Mode: rank globally across all 38 classes; crop mass is not evaluated
            crop_mass = None
            ranked_all = sorted(range(38), key=lambda i: raw_probs[i], reverse=True)
            primary_idx = ranked_all[0]
            top_candidates = [
                {
                    "index": i,
                    "crop": self.PLANTVILLAGE_CLASSES[i]["crop"],
                    "disease_name": self.PLANTVILLAGE_CLASSES[i]["disease"],
                    "raw_label": self.PLANTVILLAGE_CLASSES[i]["raw_label"],
                    "model_score": round(float(raw_probs[i]), 4),
                    "is_healthy": self.PLANTVILLAGE_CLASSES[i]["is_healthy"]
                }
                for i in ranked_all[:3]
            ]

        primary_class = self.PLANTVILLAGE_CLASSES[primary_idx]
        primary_score = float(raw_probs[primary_idx])

        # 8. Uncertainty & Ambiguity Checks
        is_low_score = (primary_score < self.conf_low_threshold)
        is_ambiguous = False
        ambiguity_reason = None

        if len(top_candidates) >= 2:
            score_margin = top_candidates[0]["model_score"] - top_candidates[1]["model_score"]
            if score_margin < self.ambiguity_delta_threshold:
                is_ambiguous = True
                ambiguity_reason = (
                    f"Differential diagnosis margin is narrow ({score_margin:.3f}) between "
                    f"'{top_candidates[0]['disease_name']}' and '{top_candidates[1]['disease_name']}'."
                )

        # 9. Agronomic Treatment Safety Gate
        should_withhold_chemicals = (
            is_low_score or 
            is_ambiguous or 
            crop_mismatch or 
            primary_class["is_healthy"]
        )

        withhold_reason = ""
        if is_low_score:
            withhold_reason = f"Low model score ({primary_score:.2f} < {self.conf_low_threshold})"
        elif is_ambiguous:
            withhold_reason = ambiguity_reason or "Ambiguous differential diagnosis"
        elif primary_class["is_healthy"]:
            withhold_reason = "Foliage classified as healthy; synthetic chemical sprays not indicated"

        treatment_info = self._get_treatment_advice(
            primary_class["crop"],
            primary_class["disease"],
            visual_damage_level,
            withhold_chemicals=should_withhold_chemicals,
            reason=withhold_reason
        )

        # Guarantee consistency between top-level and nested chemical withholding
        effective_chemical_withheld = bool(should_withhold_chemicals or treatment_info.get("chemical_withheld", False))
        treatment_info["chemical_withheld"] = effective_chemical_withheld

        # 10. Visual Previews (Isolated Bounding Box & Highlighted Lesion Mask)
        isolated_leaf_b64, mask_overlay_b64 = self._build_visual_previews(
            feat, primary_class["is_healthy"]
        )

        elapsed_ms = round((time.time() - start_time) * 1000.0, 1)

        return {
            "plant_detected": True,
            "model_loaded": True,
            "model_available": True,
            "model_supported": True,
            "status": "success",
            "farmer_selected_crop": farmer_selected_crop,
            "crop_name": primary_class["crop"],
            "crop_confidence": None,  # No artificial percentage; model does not classify botany
            "crop_mismatch": crop_mismatch,
            "crop_uncertain": bool(is_low_score or is_ambiguous or crop_mismatch),
            "crop_probability_mass": round(crop_mass, 4) if crop_mass is not None else None,
            "disease_name": primary_class["disease"],
            "raw_class_label": primary_class["raw_label"],
            "pathogen": primary_class["pathogen"],
            "disease_pattern": f"MobileNetV2 PlantVillage class #{primary_idx}: {primary_class['raw_label']}",
            "model_score": round(primary_score, 4),
            "disease_confidence": round(primary_score * 100.0, 1),
            "is_healthy": primary_class["is_healthy"],  # Strictly determined by MobileNetV2 after successful accepted prediction
            "is_low_score": is_low_score,
            "is_ambiguous": is_ambiguous,
            "ambiguity_reason": ambiguity_reason,
            "visual_damage_level": visual_damage_level,
            "severity_level": visual_damage_level,
            "affected_area_percent": affected_area_pct,
            "estimated_affected_area_pct": affected_area_pct,
            "severity_note": "Unvalidated visual surface estimate based on color segmentation; independent of disease classification.",
            "top_candidates": top_candidates,
            "chemical_withheld": effective_chemical_withheld,
            "treatment": treatment_info,
            "isolated_leaf": isolated_leaf_b64,
            "segmentation_mask": mask_overlay_b64,
            "inference_time_ms": elapsed_ms,
            "diagnostic_engine": "MobileNetV2 (PlantVillage 38-Class)",
            "benchmark_note": "Trained on PlantVillage dataset (lab conditions, detached leaves). Field performance under wild agricultural conditions requires physical validation.",
            "status_message": f"{primary_class['crop']} - {primary_class['disease']} (Model score: {primary_score:.2f}, Visual damage: {visual_damage_level})"
        }

    # =========================================================================
    # SAFE ENCODING & DECODING UTILITIES
    # =========================================================================
    def decode_image(self, base64_image_data):
        """
        Safely decodes base64 string to OpenCV BGR image with strict validation:
        1. Checks input type and non-empty string.
        2. Enforces maximum base64 length limit (MAX_IMAGE_BASE64_LEN) to prevent DoS.
        3. Strips optional data URI scheme prefix (e.g. data:image/jpeg;base64,).
        4. Validates base64 characters strictly (validate=True).
        5. Enforces decoded image dimension limits [16, 6000] and pixel count limit.
        Returns OpenCV BGR image ndarray or None if invalid/malformed.
        """
        try:
            if not base64_image_data or not isinstance(base64_image_data, str):
                return None

            stripped = base64_image_data.strip()
            if not stripped or len(stripped) > self.MAX_IMAGE_BASE64_LEN:
                return None

            if "," in stripped:
                header, encoded_part = stripped.split(",", 1)
                # Ensure it looks like a valid data URI if header is present
                if not header.startswith("data:"):
                    return None
            else:
                encoded_part = stripped

            if not encoded_part:
                return None

            # Strict Base64 validation (validate=True raises binascii.Error on invalid chars)
            img_bytes = base64.b64decode(encoded_part, validate=True)
            if len(img_bytes) == 0:
                return None

            np_arr = np.frombuffer(img_bytes, np.uint8)
            img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
            if img is None or img.size == 0:
                return None

            h, w = img.shape[:2]
            if h < self.MIN_IMAGE_DIMENSION or w < self.MIN_IMAGE_DIMENSION:
                return None
            if h > self.MAX_IMAGE_DIMENSION or w > self.MAX_IMAGE_DIMENSION or (h * w) > self.MAX_IMAGE_PIXELS:
                return None

            return img
        except Exception as e:
            # Safely handle decoding or binascii validation errors without blowing up
            return None

    def _encode_image(self, img, target_size=(420, 315)):
        """Encodes an image to base64 JPEG format."""
        try:
            resized = cv2.resize(img, target_size, interpolation=cv2.INTER_AREA)
            _, buffer = cv2.imencode('.jpg', resized, [int(cv2.IMWRITE_JPEG_QUALITY), 92])
            b64_str = base64.b64encode(buffer).decode('utf-8')
            return f"data:image/jpeg;base64,{b64_str}"
        except Exception as e:
            print(f"[AIDiseaseService] Encode error: {e}")
            return None

    def _generate_segmentation_overlay(self, img, plant_mask, lesion_mask, is_healthy):
        """Creates highlighted segmentation contours and false-color lesion heatmaps on isolated leaf."""
        try:
            overlay = img.copy()
            if not is_healthy:
                contours, _ = cv2.findContours(lesion_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                for cnt in contours:
                    if cv2.contourArea(cnt) > 8:
                        cv2.drawContours(overlay, [cnt], -1, (0, 0, 255), 2)
                tint = np.zeros_like(img)
                tint[lesion_mask > 0] = [0, 80, 255]
                overlay = cv2.addWeighted(overlay, 0.80, tint, 0.40, 0)
            else:
                contours, _ = cv2.findContours(plant_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                for cnt in contours:
                    if cv2.contourArea(cnt) > 40:
                        cv2.drawContours(overlay, [cnt], -1, (0, 255, 0), 2)

            overlay_resized = cv2.resize(overlay, (420, 315), interpolation=cv2.INTER_AREA)
            _, buffer = cv2.imencode('.png', overlay_resized)
            b64_str = base64.b64encode(buffer).decode('utf-8')
            return f"data:image/png;base64,{b64_str}"
        except Exception as e:
            print(f"[AIDiseaseService] Overlay error: {e}")
            return None


ai_disease_service = AIDiseaseService()
