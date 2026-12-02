import os
import json
import math
import logging
import secrets
import hashlib
import time
import threading
from functools import wraps
from datetime import datetime, timedelta, timezone
from flask import Flask, render_template, request, jsonify, send_from_directory, session
from werkzeug.security import generate_password_hash, check_password_hash
from flask_cors import CORS
from dotenv import load_dotenv

logger = logging.getLogger("CropHealthApp")

# Initialize Database & Services
from database.db import db, init_database
from services.satellite_service import satellite_service
from services.ai_disease_service import ai_disease_service
from services.weather_risk_service import weather_risk_service
from services.treatment_service import treatment_service
from services.market_prediction_service import market_prediction_service
from services.store_service import store_service
from services.expert_service import expert_service

load_dotenv()

app = Flask(__name__, template_folder="templates", static_folder="static")

def configure_secret_key(app_instance):
    """Configures secret key with strict enforcement in production mode"""
    flask_env = os.getenv("FLASK_ENV", "development").lower()
    secret_key = os.getenv("SECRET_KEY") or os.getenv("FLASK_SECRET_KEY")
    if flask_env == "production":
        if not secret_key or secret_key.strip() in [
            "trcef-ai-smart-crop-health-secret-key-2026",
            "secret",
            "changeme",
            "default",
            ""
        ] or len(secret_key.strip()) < 16:
            raise RuntimeError(
                "Insecure production configuration: SECRET_KEY or FLASK_SECRET_KEY environment variable is missing, "
                "empty, too short, or set to an insecure default in production mode."
            )
        app_instance.config["SECRET_KEY"] = secret_key.strip()
    else:
        app_instance.config["SECRET_KEY"] = secret_key or "trcef-ai-smart-crop-health-secret-key-2026"

configure_secret_key(app)

app.config.update(
    MAX_CONTENT_LENGTH=25 * 1024 * 1024,  # 25 MB request limit
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=(os.getenv("FLASK_ENV") == "production" or os.getenv("SESSION_COOKIE_SECURE", "false").lower() == "true"),
    PERMANENT_SESSION_LIFETIME=timedelta(days=7),
    TEMPLATES_AUTO_RELOAD=True,
    SEND_FILE_MAX_AGE_DEFAULT=0,
)
CORS(app)

# Ensure database schema is ready
init_database()

# -------------------------------------------------------------
# Rate Limiting & Password Security Controls
# -------------------------------------------------------------
LOGIN_ATTEMPTS = {}
LOGIN_ATTEMPTS_LOCK = threading.Lock()
MAX_LOGIN_ATTEMPTS = 5
LOGIN_LOCKOUT_SECONDS = 300

def check_login_rate_limit(client_ip):
    now = time.time()
    with LOGIN_ATTEMPTS_LOCK:
        expired_ips = [ip for ip, data in LOGIN_ATTEMPTS.items() if now - data["last_attempt"] > LOGIN_LOCKOUT_SECONDS]
        for ip in expired_ips:
            del LOGIN_ATTEMPTS[ip]

        if client_ip in LOGIN_ATTEMPTS:
            data = LOGIN_ATTEMPTS[client_ip]
            if data["count"] >= MAX_LOGIN_ATTEMPTS and (now - data["last_attempt"]) < LOGIN_LOCKOUT_SECONDS:
                remaining = int(LOGIN_LOCKOUT_SECONDS - (now - data["last_attempt"]))
                return False, f"Too many failed login attempts. Please wait {remaining} seconds before retrying."
    return True, None

def record_failed_login(client_ip):
    now = time.time()
    with LOGIN_ATTEMPTS_LOCK:
        if client_ip not in LOGIN_ATTEMPTS:
            LOGIN_ATTEMPTS[client_ip] = {"count": 1, "last_attempt": now}
        else:
            LOGIN_ATTEMPTS[client_ip]["count"] += 1
            LOGIN_ATTEMPTS[client_ip]["last_attempt"] = now

def reset_login_rate_limit(client_ip):
    with LOGIN_ATTEMPTS_LOCK:
        LOGIN_ATTEMPTS.pop(client_ip, None)

def validate_password_strength(password):
    """Enforces minimum 8 characters, at least one letter, and at least one digit or special character"""
    if not password or len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not any(c.isalpha() for c in password):
        return False, "Password must contain at least one alphabetic letter."
    if not any(c.isdigit() or not c.isalnum() for c in password):
        return False, "Password must contain at least one digit or special character."
    return True, None

@app.after_request
def add_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(self), camera=(self), microphone=()"
    return response

@app.errorhandler(413)
def request_entity_too_large(error):
    return jsonify({
        "success": False,
        "error": "Request payload exceeds maximum allowed size limit of 25 MB."
    }), 413

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = session.get("user_id")
        if not user_id:
            return jsonify({"success": False, "error": "Authentication required. Please log in."}), 401

        # Check server-side session revocation / versioning
        user = db.execute_query("SELECT id, session_version FROM users WHERE id = %s", (user_id,), fetch_one=True)
        if not user or user.get("session_version", 1) != session.get("session_version", 1):
            session.clear()
            return jsonify({"success": False, "error": "Session has been revoked or expired. Please log in again."}), 401

        return f(*args, **kwargs)
    return decorated_function

@app.context_processor
def inject_csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)
    return {"csrf_token": session["csrf_token"]}

@app.before_request
def csrf_protect():
    max_len = app.config.get("MAX_CONTENT_LENGTH", 25 * 1024 * 1024)
    if request.content_length and request.content_length > max_len:
        return jsonify({
            "success": False,
            "error": f"Payload exceeds maximum allowed size ({max_len // (1024 * 1024)}MB limit)."
        }), 413

    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)

    if request.method in ["POST", "PUT", "DELETE", "PATCH"]:
        csrf_protected_endpoints = [
            "/api/user/login",
            "/api/user/logout",
            "/api/user/register",
            "/api/user/init-password",
            "/api/user/profile/update",
            "/api/expert/request",
            "/api/expert/reply",
            "/api/scan/save",
        ]
        if request.path in csrf_protected_endpoints:
            token = request.headers.get("X-CSRFToken") or request.headers.get("X-CSRF-Token")
            if not token and request.is_json:
                data = request.get_json(silent=True) or {}
                token = data.get("csrf_token")

            session_token = session.get("csrf_token")
            if not token or not session_token or not secrets.compare_digest(str(token), str(session_token)):
                return jsonify({
                    "success": False,
                    "error": "CSRF verification failed. Invalid or missing CSRF token."
                }), 403

@app.route("/api/csrf-token", methods=["GET"])
def get_csrf_token():
    """Returns the active CSRF token for the session"""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)
    return jsonify({"success": True, "csrf_token": session["csrf_token"]})

# -------------------------------------------------------------
# Frontend Routes
# -------------------------------------------------------------
@app.route("/")
def index():
    """Renders the main single-page application"""
    return render_template("index.html")

# -------------------------------------------------------------
# 1. Satellite Remote Sensing API
# -------------------------------------------------------------
@app.route("/api/satellite/status", methods=["GET"])
def get_satellite_status():
    """
    Returns active satellite remote sensing status.
    ESRI World Imagery is the dedicated optical imagery provider (RGB canopy greenness • GLI).
    """
    try:
        return jsonify({
            "success": True,
            "provider": "ESRI World Imagery",
            "vegetation_index": "GLI",
            "default_mode": "esri",
            "esri_available": True,
            "requires_credentials": False
        })
    except Exception as e:
        logger.error(f"[SatelliteStatusAPI] Error checking status: {e}", exc_info=True)
        return jsonify({"success": False, "error": "Unable to check satellite service status."}), 500

@app.route("/api/satellite/analyze", methods=["POST"])
def analyze_satellite():
    """
    Satellite Field Analysis Endpoint
    Accepts: { latitude: float, longitude: float, field_name: str, crop_type: str, allow_demo: bool }
    """
    try:
        data = request.get_json() or {}

        # Validate latitude
        raw_lat = data.get("latitude", data.get("lat", 13.0827))
        if raw_lat is None:
            return jsonify({"success": False, "error": "Missing required parameter 'latitude'"}), 400
        try:
            lat = float(raw_lat)
            if not (-90.0 <= lat <= 90.0):
                return jsonify({"success": False, "error": "Latitude must be between -90 and 90"}), 400
        except (ValueError, TypeError):
            return jsonify({"success": False, "error": "Invalid numerical value for latitude"}), 400

        # Validate longitude
        raw_lon = data.get("longitude", data.get("lon", data.get("lng", 77.5877)))
        if raw_lon is None:
            return jsonify({"success": False, "error": "Missing required parameter 'longitude'"}), 400
        try:
            lon = float(raw_lon)
            if not (-180.0 <= lon <= 180.0):
                return jsonify({"success": False, "error": "Longitude must be between -180 and 180"}), 400
        except (ValueError, TypeError):
            return jsonify({"success": False, "error": "Invalid numerical value for longitude"}), 400

        field_name = str(data.get("field_name", "Farmer Main Field")).strip() or "Farmer Main Field"
        crop_type = str(data.get("crop_type", "Tomato")).strip() or "Tomato"
        allow_demo = bool(data.get("allow_demo", False))

        result = satellite_service.analyze_field(lat, lon, field_name, crop_type, allow_demo=allow_demo)
        return jsonify({"success": True, "data": result})
    except Exception as e:
        logger.error(f"[SatelliteAnalyzeAPI] Internal error: {e}", exc_info=True)
        return jsonify({"success": False, "error": "An internal error occurred during satellite field analysis."}), 500

# -------------------------------------------------------------
# 2. Live Camera Leaf Scanner & AI Disease Diagnostic API
# -------------------------------------------------------------
@app.route("/api/camera/detect", methods=["POST"])
def detect_leaf_disease():
    """
    Real-Time Leaf Diagnostic Endpoint
    Accepts: { image: base64_string, manual_crop: str (optional) }
    """
    try:
        data = request.get_json() or {}
        image_b64 = data.get("image")
        manual_crop = data.get("manual_crop")

        if not image_b64:
            return jsonify({"success": False, "error": "No image data received"}), 400

        result = ai_disease_service.analyze_leaf_frame(image_b64, manual_crop)
        return jsonify({"success": True, "data": result})
    except Exception as e:
        logger.error(f"[CameraDetectAPI] Internal error: {e}", exc_info=True)
        return jsonify({"success": False, "error": "An internal error occurred during leaf disease diagnosis."}), 500

# -------------------------------------------------------------
# 3. Weather & Pathogen Disease Risk API
# -------------------------------------------------------------
@app.route("/api/weather/current", methods=["GET"])
def get_weather():
    """
    Real-Time Weather & Disease Risk Endpoint
    Params: lat (float, -90 to 90), lon (float, -180 to 180), crop (string)
    """
    raw_lat = request.args.get("lat")
    raw_lon = request.args.get("lon")
    crop = request.args.get("crop", "Tomato")

    # Validate required coordinate parameters
    if raw_lat is None or raw_lon is None:
        return jsonify({
            "success": False,
            "error": "Missing required query parameters 'lat' and 'lon'."
        }), 400

    # Validate numeric coordinate format
    try:
        lat = float(raw_lat)
        lon = float(raw_lon)
    except (ValueError, TypeError):
        return jsonify({
            "success": False,
            "error": f"Invalid coordinates: lat='{raw_lat}', lon='{raw_lon}'. Latitude and longitude must be valid numeric values."
        }), 400

    # Validate geographic bounds
    if not (-90.0 <= lat <= 90.0):
        return jsonify({
            "success": False,
            "error": f"Latitude '{lat}' is out of bounds. Must be between -90.0 and 90.0 degrees."
        }), 400

    if not (-180.0 <= lon <= 180.0):
        return jsonify({
            "success": False,
            "error": f"Longitude '{lon}' is out of bounds. Must be between -180.0 and 180.0 degrees."
        }), 400

    # Validate crop against supported commodities
    supported_crops_lookup = {
        "tomato", "potato", "corn (maize)", "corn", "maize",
        "rice (paddy)", "rice", "paddy", "wheat",
        "bell pepper", "capsicum", "chilly capsicum",
        "cotton", "apple", "grape", "grapes"
    }
    cleaned_crop = (crop or "").strip().lower()
    if not cleaned_crop or cleaned_crop not in supported_crops_lookup:
        return jsonify({
            "success": False,
            "error": f"Unsupported crop '{crop}'. Supported crops: Tomato, Potato, Corn (Maize), Rice (Paddy), Wheat, Bell Pepper, Cotton, Apple, Grape.",
            "supported_crops": ["Tomato", "Potato", "Corn (Maize)", "Rice (Paddy)", "Wheat", "Bell Pepper", "Cotton", "Apple", "Grape"]
        }), 400

    try:
        result = weather_risk_service.get_weather_and_risk(lat, lon, crop)
        return jsonify({"success": True, "data": result})
    except Exception as e:
        logger.error(f"[WeatherAPI] Internal error: {e}", exc_info=True)
        return jsonify({"success": False, "error": "An internal error occurred while retrieving weather records."}), 500

# -------------------------------------------------------------
# 4. Treatment Knowledge Base API
# -------------------------------------------------------------
@app.route("/api/treatment/recommend", methods=["GET"])
def get_treatment():
    """
    Treatment Guidelines Endpoint
    Params: crop (required), disease (required), severity (optional), lang (optional)
    """
    try:
        raw_crop = request.args.get("crop")
        raw_disease = request.args.get("disease")

        if not raw_crop or not str(raw_crop).strip():
            return jsonify({
                "success": False,
                "error": "Missing required query parameter: 'crop'."
            }), 400

        if not raw_disease or not str(raw_disease).strip():
            return jsonify({
                "success": False,
                "error": "Missing required query parameter: 'disease'."
            }), 400

        crop = str(raw_crop).strip()
        disease = str(raw_disease).strip()
        severity = request.args.get("severity", "Moderate")
        lang = request.args.get("lang", "en")

        result = treatment_service.get_full_recommendation(crop, disease, severity, lang)
        return jsonify({"success": True, "data": result})
    except Exception as e:
        logger.error(f"[TreatmentAPI] Internal error: {e}", exc_info=True)
        return jsonify({"success": False, "error": "An internal error occurred while retrieving treatment guidelines."}), 500

# -------------------------------------------------------------
# 5. Market Price Prediction & Sell/Wait Advisory API
# -------------------------------------------------------------
@app.route("/api/market/predict", methods=["GET"])
@app.route("/price", methods=["GET"])
@app.route("/predict_price", methods=["GET"])
def predict_market():
    """
    Market Price Prediction Endpoint (3-day, 7-day, 10-day)
    Params: crop, market, state, district
    """
    try:
        crop = request.args.get("crop", "Tomato")
        market = request.args.get("market", None)
        state = request.args.get("state", None)
        district = request.args.get("district", None)

        # Input sanitization
        if crop:
            crop = crop.strip()[:100]
        if market:
            market = market.strip()[:100]
        if state:
            state = state.strip()[:100]
        if district:
            district = district.strip()[:100]

        result = market_prediction_service.get_market_prediction(
            crop_name=crop, 
            custom_market=market, 
            state_name=state, 
            district_name=district
        )
        return jsonify({"success": True, "data": result})
    except Exception as e:
        logger.error(f"[MarketAPI] Internal error during prediction: {e}", exc_info=True)
        return jsonify({"success": False, "error": "An error occurred while retrieving market prediction."}), 500


@app.route("/api/market/filter-options", methods=["GET"])
def get_market_filter_options():
    """
    Returns available States, Districts, and Mandis for market filtering.
    Params: crop (optional), state (optional), district (optional)
    """
    try:
        crop = request.args.get("crop", None)
        state = request.args.get("state", None)
        district = request.args.get("district", None)

        if crop:
            crop = crop.strip()[:100]
        if state:
            state = state.strip()[:100]
        if district:
            district = district.strip()[:100]

        options = market_prediction_service.get_market_filter_options(
            crop_name=crop, 
            state_name=state, 
            district_name=district
        )
        return jsonify({"success": True, "data": options})
    except Exception as e:
        logger.error(f"[MarketAPI] Internal error retrieving filter options: {e}", exc_info=True)
        return jsonify({"success": False, "error": "An error occurred while retrieving market filter options."}), 500


@app.route("/api/market/all-crops", methods=["GET"])
def get_all_crops_market_summary():
    """
    Returns unified market intelligence and 3d, 7d, 10d forecasts for all crops.
    Supports filtering by specific state or retrieving all states via query parameter: ?state=<state_name|all>
    """
    try:
        state = request.args.get("state", None)
        if state:
            state = state.strip()[:100]
        data = market_prediction_service.get_all_crops_market_summary(state_name=state)
        return jsonify({"success": True, "data": data})
    except Exception as e:
        logger.error(f"[MarketAPI] Internal error retrieving all crops market summary: {e}", exc_info=True)
        return jsonify({"success": False, "error": "An error occurred while retrieving all crops market summary."}), 500

# -------------------------------------------------------------
# 6. Nearby Agriculture Store Locator API
# -------------------------------------------------------------
@app.route("/api/stores/nearby", methods=["GET"])
def get_nearby_stores():
    """
    Nearby Agricultural Store & Input Dealer Locator Endpoint.
    Params:
      - lat: float (-90 to 90) [Required]
      - lon: float (-180 to 180) [Required]
      - radius: float (0.1 to 100 km) [Optional, default 15.0]
    """
    try:
        lat_raw = request.args.get("lat")
        lon_raw = request.args.get("lon")
        radius_raw = request.args.get("radius")

        if lat_raw is None or lon_raw is None or not str(lat_raw).strip() or not str(lon_raw).strip():
            return jsonify({
                "success": False,
                "error": "Missing required GPS coordinates: 'lat' and 'lon' query parameters are required."
            }), 400

        try:
            lat = float(lat_raw)
            lon = float(lon_raw)
        except (ValueError, TypeError):
            return jsonify({
                "success": False,
                "error": "Invalid numeric coordinates: 'lat' and 'lon' must be valid floating point numbers."
            }), 400

        if math.isnan(lat) or math.isinf(lat) or math.isnan(lon) or math.isinf(lon):
            return jsonify({
                "success": False,
                "error": "Coordinates must be finite numeric values."
            }), 400

        if not (-90.0 <= lat <= 90.0) or not (-180.0 <= lon <= 180.0):
            return jsonify({
                "success": False,
                "error": "Coordinates out of bounds: latitude must be between -90 and 90, longitude between -180 and 180 degrees."
            }), 400

        radius = 15.0
        if radius_raw is not None and str(radius_raw).strip():
            try:
                radius = float(radius_raw)
            except (ValueError, TypeError):
                return jsonify({
                    "success": False,
                    "error": "Invalid search radius: 'radius' must be a valid numeric value in kilometers."
                }), 400
            if math.isnan(radius) or math.isinf(radius) or radius < 0.1 or radius > 100.0:
                return jsonify({
                    "success": False,
                    "error": "Search radius out of bounds: 'radius' must be between 0.1 and 100.0 kilometers."
                }), 400

        result = store_service.find_nearby_stores(lat, lon, radius)
        return jsonify({"success": True, "data": result}), 200
    except ValueError as ve:
        return jsonify({"success": False, "error": str(ve)}), 400
    except Exception as e:
        logger.error(f"[NearbyStoresAPI] Unhandled error: {e}", exc_info=True)
        return jsonify({"success": False, "error": "An internal error occurred while retrieving nearby agricultural stores."}), 500

# -------------------------------------------------------------
# 7. Agricultural Expert Consultation API
# -------------------------------------------------------------
@app.route("/api/expert/list", methods=["GET"])
def get_all_experts():
    """Returns directory of all plant-specific agricultural experts"""
    try:
        experts = expert_service.get_experts_list()
        return jsonify({"success": True, "data": experts})
    except Exception as e:
        logger.error(f"[ExpertListAPI] Internal error: {e}", exc_info=True)
        return jsonify({"success": False, "error": "An internal error occurred while retrieving experts list."}), 500

@app.route("/api/expert/by-crop", methods=["GET"])
def get_expert_for_crop():
    """Returns dedicated expert for specified crop"""
    try:
        crop = request.args.get("crop", "Tomato")
        expert = expert_service.get_expert_for_crop(crop)
        return jsonify({"success": True, "data": expert})
    except Exception as e:
        logger.error(f"[ExpertByCropAPI] Internal error: {e}", exc_info=True)
        return jsonify({"success": False, "error": "An internal error occurred while retrieving crop expert."}), 500

@app.route("/api/expert/stage-treatment", methods=["GET"])
def get_expert_stage_treatment():
    """Returns stage-tailored clinical treatment (Early, Moderate, Severe, Healthy) for a crop and disease"""
    try:
        raw_crop = request.args.get("crop")
        if not raw_crop or not str(raw_crop).strip():
            return jsonify({
                "success": False,
                "error": "Missing required query parameter: 'crop'."
            }), 400

        crop = str(raw_crop).strip()
        disease = request.args.get("disease", "General Disease")
        stage = request.args.get("stage", "Moderate")
        treatment_data = expert_service.get_stage_treatment(crop, disease, stage)
        return jsonify({"success": True, "data": treatment_data})
    except Exception as e:
        logger.error(f"[ExpertStageTreatmentAPI] Internal error: {e}", exc_info=True)
        return jsonify({"success": False, "error": "An internal error occurred while retrieving stage treatment."}), 500

@app.route("/api/expert/request", methods=["POST"])
@login_required
def submit_expert_request():
    """
    Creates an Expert Consultation Request with attached diagnostic dossier and stage-specific clinical reply.
    Strictly bound to the authenticated farmer session.
    """
    try:
        data = request.get_json() or {}
        crop_name = (data.get("crop_name") or "").strip()
        issue_title = (data.get("issue_title") or "").strip()
        description = (data.get("description") or "").strip()

        if not crop_name or not issue_title or not description:
            return jsonify({
                "success": False,
                "error": "crop_name, issue_title, and description are required fields."
            }), 400

        # Authoritative identity from session
        user_id = session["user_id"]
        scan_data = data.get("disease_scan_data")
        satellite_data = data.get("satellite_data")
        weather_data = data.get("weather_data")
        selected_stage = data.get("selected_stage")

        result = expert_service.create_request(user_id, crop_name, issue_title, description, scan_data, satellite_data, weather_data, selected_stage)
        return jsonify({"success": True, "data": result})
    except Exception as e:
        logger.error(f"[ExpertRequestAPI] Internal error: {e}", exc_info=True)
        return jsonify({"success": False, "error": "An internal error occurred while submitting consultation request."}), 500

@app.route("/api/expert/messages/<int:request_id>", methods=["GET"])
@login_required
def get_expert_messages(request_id):
    """Retrieves all chat messages for a consultation request owned by the authenticated user"""
    try:
        ticket = db.execute_query(
            "SELECT id, user_id FROM expert_requests WHERE id = %s",
            (request_id,),
            fetch_one=True
        )
        if not ticket:
            return jsonify({"success": False, "error": f"Consultation ticket #{request_id} not found."}), 404

        # Ownership authorization check
        if ticket["user_id"] != session["user_id"] and session.get("user_role") not in ["expert", "admin"]:
            return jsonify({"success": False, "error": "Access denied. You do not own this consultation ticket."}), 403

        messages = expert_service.get_messages(request_id)
        return jsonify({"success": True, "data": messages})
    except Exception as e:
        logger.error(f"[ExpertMessagesAPI] Internal error: {e}", exc_info=True)
        return jsonify({"success": False, "error": "An internal error occurred while retrieving consultation messages."}), 500

@app.route("/api/expert/reply", methods=["POST"])
@login_required
def send_expert_reply():
    """Sends a message in the consultation thread. Enforces ticket ownership and verified sender role."""
    try:
        data = request.get_json() or {}
        req_id = data.get("request_id")
        msg = data.get("message")

        if not req_id:
            return jsonify({"success": False, "error": "request_id is required."}), 400
        if not msg or not str(msg).strip():
            return jsonify({"success": False, "error": "message is required and cannot be empty."}), 400
        if len(str(msg)) > 2000:
            return jsonify({"success": False, "error": "message exceeds maximum length of 2000 characters."}), 400

        ticket = db.execute_query(
            "SELECT id, user_id FROM expert_requests WHERE id = %s",
            (req_id,),
            fetch_one=True
        )
        if not ticket:
            return jsonify({"success": False, "error": f"Consultation ticket #{req_id} not found."}), 404

        # Verify authorization to reply
        user_role = session.get("user_role", "farmer")
        if ticket["user_id"] != session["user_id"] and user_role not in ["expert", "admin"]:
            return jsonify({"success": False, "error": "Access denied. You cannot reply to another farmer's consultation."}), 403

        # Reject attempts by farmer to spoof expert sender_type
        if data.get("sender_type") == "expert" and user_role != "expert":
            return jsonify({
                "success": False,
                "error": "Access denied: Farmer accounts are not authorized to post messages as an expert."
            }), 403

        # Derive authoritative sender identity
        actual_sender_type = "expert" if user_role == "expert" else "farmer"
        actual_sender_id = session["user_id"]

        result = expert_service.send_message(req_id, actual_sender_type, str(msg).strip(), sender_id=actual_sender_id)
        return jsonify({"success": True, "data": result})
    except ValueError as ve:
        return jsonify({"success": False, "error": str(ve)}), 404
    except Exception as e:
        logger.error(f"[ExpertReplyAPI] Internal error: {e}", exc_info=True)
        return jsonify({"success": False, "error": "An internal error occurred while sending message."}), 500


# -------------------------------------------------------------
# 9. Farmer History & Alerts API
# -------------------------------------------------------------
@app.route("/api/history", methods=["GET"])
@login_required
def get_farmer_history():
    """Retrieves scan history and active field alerts strictly scoped to the authenticated farmer"""
    try:
        # Prevent URL tampering / cross-farmer data retrieval
        requested_user_id = request.args.get("user_id", type=int)
        if requested_user_id and requested_user_id != session["user_id"] and session.get("user_role") not in ["admin"]:
            return jsonify({"success": False, "error": "Access denied. Cannot access another farmer's records."}), 403

        user_id = session["user_id"]
        scans = db.execute_query(
            "SELECT * FROM disease_scans WHERE user_id = %s ORDER BY created_at DESC LIMIT 15",
            (user_id,)
        )
        alerts = db.execute_query(
            "SELECT * FROM alerts WHERE user_id = %s ORDER BY created_at DESC LIMIT 10",
            (user_id,)
        )
        crops = db.execute_query(
            "SELECT * FROM crops ORDER BY name ASC"
        )
        return jsonify({"success": True, "data": {"scans": scans, "alerts": alerts, "crops": crops}})
    except Exception as e:
        logger.error(f"[HistoryAPI] Internal error: {e}", exc_info=True)
        return jsonify({"success": False, "error": "An internal error occurred while retrieving farmer history."}), 500

@app.route("/api/scan/save", methods=["POST"])
@login_required
def save_scan_record():
    """Explicitly saves a leaf scan to farmer's permanent history"""
    try:
        from services.treatment_knowledge_base import normalize_severity_stage

        user_id = session["user_id"]
        data = request.get_json() or {}
        crop_name = (data.get("crop_name") or "Tomato").strip()
        crop_conf = data.get("crop_confidence", 90.0)
        disease_name = (data.get("disease_name") or "Tomato Early Blight").strip()
        disease_conf = data.get("disease_confidence", 92.0)
        raw_severity = data.get("severity_level", "Moderate")
        severity = normalize_severity_stage(raw_severity)
        affected_area = data.get("affected_area_percent", 12.5)

        scan_id = db.execute_query(
            "INSERT INTO disease_scans (user_id, crop_name, crop_identified_confidence, disease_name, disease_confidence, severity_level, affected_area_percent, scan_source) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            (user_id, crop_name, crop_conf, disease_name, disease_conf, severity, affected_area, "live_camera"),
            commit=True
        )
        return jsonify({
            "success": True,
            "data": {
                "scan_id": scan_id,
                "severity_level": severity,
                "message": "Scan recorded in history."
            }
        })
    except Exception as e:
        app.logger.error(f"[Scan Save Internal Error]: {e}", exc_info=True)
        return jsonify({
            "success": False,
            "error": "An internal server error occurred while saving the scan record."
        }), 500

# -------------------------------------------------------------
# 10. User Profile & Authentication API
# -------------------------------------------------------------
@app.route("/api/user/profile", methods=["GET"])
@login_required
def get_user_profile():
    """Fetches user profile data for the authenticated session"""
    try:
        requested_user_id = request.args.get("user_id", type=int)
        if requested_user_id and requested_user_id != session["user_id"] and session.get("user_role") not in ["admin"]:
            return jsonify({"success": False, "error": "Access denied. Cannot access another user's profile."}), 403

        user_id = session["user_id"]
        user = db.execute_query("SELECT id, name, email, phone, role, preferred_language, location_name, latitude, longitude FROM users WHERE id = %s", (user_id,), fetch_one=True)
        if not user:
            return jsonify({"success": False, "error": f"User profile with id {user_id} not found."}), 404
        safe_user = dict(user)
        return jsonify({"success": True, "data": safe_user, "csrf_token": session.get("csrf_token")})
    except Exception as e:
        logger.error(f"[UserProfileAPI] Internal error: {e}", exc_info=True)
        return jsonify({"success": False, "error": "An internal error occurred while retrieving user profile."}), 500

@app.route("/api/user/profile/update", methods=["POST"])
@login_required
def update_user_profile():
    """Updates farmer profile details strictly for the authenticated session"""
    try:
        data = request.get_json() or {}
        user_id = session["user_id"]

        name = str(data.get("name", "")).strip()
        phone = str(data.get("phone", "")).strip()
        email = str(data.get("email", "")).strip() or None
        location = str(data.get("location_name", "")).strip()
        lang = str(data.get("preferred_language", "en")).strip()

        if not name or len(name) < 2 or len(name) > 120:
            return jsonify({"success": False, "error": "Full name must be between 2 and 120 characters."}), 400
        if not phone or len(phone) < 7 or len(phone) > 20:
            return jsonify({"success": False, "error": "Phone number must be between 7 and 20 digits/characters."}), 400

        # Reject attempts to modify user role
        if "role" in data and str(data.get("role")).strip().lower() != session.get("user_role"):
            return jsonify({
                "success": False,
                "error": "Access denied: Account role cannot be modified via profile update. Contact an administrator."
            }), 403

        # Check for duplicate phone or email in another account
        duplicate = db.execute_query(
            "SELECT id FROM users WHERE (phone = %s OR (email IS NOT NULL AND email != '' AND email = %s)) AND id != %s",
            (phone, email, user_id),
            fetch_one=True
        )
        if duplicate:
            return jsonify({"success": False, "error": "Phone number or email is already registered to another account."}), 409

        db.execute_query(
            "UPDATE users SET name = %s, phone = %s, email = %s, location_name = %s, preferred_language = %s WHERE id = %s",
            (name, phone, email, location, lang, user_id),
            commit=True
        )
        session["user_name"] = name
        return jsonify({"success": True, "data": {"message": "Profile updated successfully", "name": name, "location": location, "language": lang}})
    except Exception as e:
        logger.error(f"[ProfileUpdateAPI] Internal error: {e}", exc_info=True)
        return jsonify({"success": False, "error": "An internal error occurred while updating profile."}), 500

@app.route("/api/user/login", methods=["POST"])
def user_login():
    """Logs in an existing user with verified password and establishes an authenticated session"""
    try:
        data = request.get_json() or {}
        identifier = str(data.get("identifier", "")).strip()
        password = str(data.get("password", "")).strip()

        client_ip = request.remote_addr or "127.0.0.1"
        allowed, limit_msg = check_login_rate_limit(client_ip)
        if not allowed:
            return jsonify({"success": False, "error": limit_msg}), 429

        if not identifier:
            return jsonify({"success": False, "error": "Phone number or email is required."}), 400
        if not password:
            return jsonify({"success": False, "error": "Password is required."}), 400

        user = db.execute_query("SELECT * FROM users WHERE phone = %s OR email = %s", (identifier, identifier), fetch_one=True)
        if not user:
            record_failed_login(client_ip)
            return jsonify({"success": False, "error": "Invalid phone/email or password."}), 401

        stored_hash = user.get("password_hash", "")
        # Check if legacy account needs password initialization
        if stored_hash in ["hashed_dummy_pw", "pbkdf2_sha256$test$hashedpassword"] or not (stored_hash.startswith("pbkdf2:sha256:") or stored_hash.startswith("scrypt:")):
            return jsonify({
                "success": False,
                "error": "Account password has not been initialized. Please use the password initialization endpoint to set your secure password.",
                "needs_password_init": True
            }), 403

        if not check_password_hash(stored_hash, password):
            record_failed_login(client_ip)
            return jsonify({"success": False, "error": "Invalid phone/email or password."}), 401

        # Reset rate limit tracker on successful authentication
        reset_login_rate_limit(client_ip)

        # Establish authenticated session with server-tracked session version
        session.clear()
        session["user_id"] = user["id"]
        session["user_role"] = user.get("role", "farmer")
        session["user_name"] = user.get("name", "Farmer")
        session["session_version"] = user.get("session_version", 1)
        session["csrf_token"] = secrets.token_hex(32)
        session.permanent = True

        safe_user = {k: v for k, v in user.items() if k != "password_hash"}
        return jsonify({"success": True, "data": safe_user, "csrf_token": session["csrf_token"]})
    except Exception as e:
        logger.error(f"[LoginAPI] Internal error: {e}", exc_info=True)
        return jsonify({"success": False, "error": "An internal error occurred during authentication."}), 500

@app.route("/api/user/init-password", methods=["POST"])
def init_user_password():
    """
    Authorized migration endpoint: Allows legacy accounts with uninitialized/dummy password hashes
    to set a secure password ONLY when presented with a valid, single-use administrator-issued init_token.
    """
    try:
        data = request.get_json() or {}
        identifier = str(data.get("identifier", "")).strip()
        init_token = str(data.get("init_token", "")).strip()
        new_password = str(data.get("new_password", "")).strip()

        if not identifier:
            return jsonify({"success": False, "error": "Phone number or email is required."}), 400
        if not new_password:
            return jsonify({"success": False, "error": "New password is required."}), 400

        is_strong, strength_err = validate_password_strength(new_password)
        if not is_strong:
            return jsonify({"success": False, "error": strength_err}), 400

        if not init_token:
            return jsonify({
                "success": False,
                "error": "Authorization required: A valid, single-use initialization token issued by an administrator is required."
            }), 403

        user = db.execute_query("SELECT * FROM users WHERE phone = %s OR email = %s", (identifier, identifier), fetch_one=True)
        if not user:
            return jsonify({"success": False, "error": "User account not found."}), 404

        # Verify initialization token FIRST
        token_hash = hashlib.sha256(init_token.encode("utf-8")).hexdigest()
        token_row = db.execute_query(
            "SELECT * FROM account_init_tokens WHERE token_hash = %s AND user_id = %s",
            (token_hash, user["id"]),
            fetch_one=True
        )
        if not token_row:
            return jsonify({"success": False, "error": "Invalid initialization token for this account."}), 403

        if token_row.get("used"):
            return jsonify({"success": False, "error": "This initialization token has already been used. Tokens are strictly single-use."}), 403

        # Expiration check
        exp = token_row.get("expires_at")
        if isinstance(exp, str):
            try:
                expires_at = datetime.fromisoformat(exp)
            except Exception:
                expires_at = datetime.strptime(exp, "%Y-%m-%d %H:%M:%S")
        else:
            expires_at = exp

        now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
        check_exp = expires_at.replace(tzinfo=None) if hasattr(expires_at, "tzinfo") and expires_at.tzinfo else expires_at
        if now_utc > check_exp:
            return jsonify({"success": False, "error": "This initialization token has expired. Please request a new token from your administrator."}), 403

        stored_hash = user.get("password_hash", "")
        # Only allow initialization for accounts that have dummy or uninitialized hashes
        if stored_hash.startswith("pbkdf2:sha256:") or stored_hash.startswith("scrypt:"):
            return jsonify({"success": False, "error": "Password has already been initialized. Please use standard login or password reset."}), 400

        # Consume token immediately (single-use)
        db.execute_query(
            "UPDATE account_init_tokens SET used = 1 WHERE id = %s",
            (token_row["id"],),
            commit=True
        )

        hashed_pw = generate_password_hash(new_password)
        db.execute_query(
            "UPDATE users SET password_hash = %s WHERE id = %s",
            (hashed_pw, user["id"]),
            commit=True
        )

        session.clear()
        session["user_id"] = user["id"]
        session["user_role"] = user.get("role", "farmer")
        session["user_name"] = user.get("name", "Farmer")
        session["session_version"] = user.get("session_version", 1)
        session["csrf_token"] = secrets.token_hex(32)
        session.permanent = True

        safe_user = {k: v for k, v in user.items() if k != "password_hash"}
        return jsonify({
            "success": True,
            "message": "Password initialized successfully. You are now logged in.",
            "data": safe_user,
            "csrf_token": session["csrf_token"]
        })
    except Exception as e:
        logger.error(f"[InitPasswordAPI] Internal error: {e}", exc_info=True)
        return jsonify({"success": False, "error": "An internal error occurred during password initialization."}), 500

@app.route("/api/user/register", methods=["POST"])
def register_user():
    """Explicitly registers a new farmer account with a hashed password (no auto-registration on login)"""
    try:
        data = request.get_json() or {}
        name = str(data.get("name", "")).strip()
        phone = str(data.get("phone", "")).strip()
        password = str(data.get("password", "")).strip()
        email = str(data.get("email", "")).strip() or None
        location = str(data.get("location_name", "Karnataka, India")).strip()
        lang = str(data.get("preferred_language", "en")).strip()

        # Reject public registration attempts to claim expert or admin roles
        requested_role = data.get("role")
        if requested_role and str(requested_role).lower() != "farmer":
            return jsonify({
                "success": False,
                "error": "Access denied: Public registration cannot create elevated accounts (expert or admin). Only administrators can authorize elevated roles."
            }), 403

        if not name or len(name) < 2:
            return jsonify({"success": False, "error": "Full name must be at least 2 characters."}), 400
        if not phone or len(phone) < 7:
            return jsonify({"success": False, "error": "Valid phone number is required."}), 400
        if not password:
            return jsonify({"success": False, "error": "Password is required."}), 400

        is_strong, strength_err = validate_password_strength(password)
        if not is_strong:
            return jsonify({"success": False, "error": strength_err}), 400

        # Check existing account
        existing = db.execute_query(
            "SELECT id FROM users WHERE phone = %s OR (email IS NOT NULL AND email != '' AND email = %s)",
            (phone, email),
            fetch_one=True
        )
        if existing:
            return jsonify({"success": False, "error": "Phone number or email is already registered."}), 409

        hashed_pw = generate_password_hash(password)
        new_id = db.execute_query(
            "INSERT INTO users (name, phone, email, password_hash, role, preferred_language, location_name, latitude, longitude, session_version) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 1)",
            (name, phone, email, hashed_pw, "farmer", lang, location, 13.0827, 77.5877),
            commit=True
        )

        session.clear()
        session["user_id"] = new_id
        session["user_role"] = "farmer"
        session["user_name"] = name
        session["session_version"] = 1
        session["csrf_token"] = secrets.token_hex(32)
        session.permanent = True

        new_user = db.execute_query("SELECT id, name, email, phone, role, preferred_language, location_name FROM users WHERE id = %s", (new_id,), fetch_one=True)
        return jsonify({"success": True, "data": new_user, "csrf_token": session["csrf_token"]}), 201
    except Exception as e:
        logger.error(f"[RegisterAPI] Internal error: {e}", exc_info=True)
        return jsonify({"success": False, "error": "An internal error occurred during account registration."}), 500

@app.route("/api/user/logout", methods=["POST"])
@login_required
def user_logout():
    """Logs out user and invalidates any copied session cookies by bumping session_version"""
    user_id = session.get("user_id")
    if user_id:
        try:
            db.execute_query(
                "UPDATE users SET session_version = COALESCE(session_version, 1) + 1 WHERE id = %s",
                (user_id,),
                commit=True
            )
        except Exception:
            pass
    session.clear()
    session["csrf_token"] = secrets.token_hex(32)
    return jsonify({"success": True, "message": "Logged out successfully.", "csrf_token": session["csrf_token"]})

@app.route("/api/user/demo-profiles", methods=["GET"])
def get_demo_profiles():
    """Returns sample pre-configured farmer profiles for easy 1-click switching"""
    demo_profiles = [
        {"id": 1, "name": "Ramesh Patel", "phone": "+91 98765 43210", "location_name": "Bengaluru Rural, Karnataka", "primary_crop": "Tomato", "preferred_language": "en"},
        {"id": 2, "name": "Suresh Gowda", "phone": "+91 94481 23456", "location_name": "Kolar & Chikkaballapur, Karnataka", "primary_crop": "Potato", "preferred_language": "kn"},
        {"id": 3, "name": "Vikram Singh", "phone": "+91 98123 45678", "location_name": "Ludhiana, Punjab", "primary_crop": "Wheat", "preferred_language": "hi"},
        {"id": 4, "name": "Dr. K. Rao (Agronomist)", "phone": "+91 80 2345 6789", "location_name": "UAS Hebbal, Bengaluru", "primary_crop": "All Crops", "preferred_language": "en", "role": "expert"}
    ]
    return jsonify({"success": True, "data": demo_profiles})

def get_local_ip():
    try:
        import socket
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

if __name__ == "__main__":
    local_ip = get_local_ip()
    print("\n" + "=" * 68)
    print("  TRCEF SMART CROP HEALTH - SERVER RUNNING")
    print("=" * 68)
    print(f"  * Laptop/PC Browser : http://127.0.0.1:5000")
    print(f"  * Mobile Phone (LAN): http://{local_ip}:5000  (Same Wi-Fi)")
    print("  * Mobile Camera/GPS : Run 'run_mobile.bat' for secure HTTPS link")
    print("=" * 68 + "\n")
    flask_env = os.getenv("FLASK_ENV", "development").lower()
    debug_mode = (flask_env != "production" and os.getenv("FLASK_DEBUG", "false").lower() == "true")
    app.run(host="0.0.0.0", port=5000, debug=debug_mode)

