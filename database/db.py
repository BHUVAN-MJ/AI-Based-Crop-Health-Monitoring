import os
import sqlite3
import pymysql
import json
import secrets
import hashlib
from datetime import datetime, date, timedelta, timezone
from dotenv import load_dotenv

load_dotenv()

DB_TYPE = os.getenv("DB_TYPE", "sqlite").lower()
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", 3306))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "crop_health_db")
DEFAULT_SQLITE_DB_PATH = os.path.join(os.path.dirname(__file__), "crop_health.db")
SQLITE_DB_PATH = os.getenv("SQLITE_DB_PATH", DEFAULT_SQLITE_DB_PATH)

def get_active_sqlite_path():
    """Returns the active SQLite database path, supporting dynamic test overrides and environment variables."""
    if SQLITE_DB_PATH != DEFAULT_SQLITE_DB_PATH:
        return SQLITE_DB_PATH
    return os.getenv("SQLITE_DB_PATH", DEFAULT_SQLITE_DB_PATH)

class Database:
    def __init__(self):
        self.use_mysql = False
        if DB_TYPE == "mysql":
            try:
                # Test MySQL connection
                conn = pymysql.connect(
                    host=DB_HOST,
                    port=DB_PORT,
                    user=DB_USER,
                    password=DB_PASSWORD,
                    charset='utf8mb4',
                    cursorclass=pymysql.cursors.DictCursor
                )
                with conn.cursor() as cursor:
                    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME} CHARACTER SET utf8mb4;")
                conn.close()
                self.use_mysql = True
                print(f"[Database] Connected to MySQL database '{DB_NAME}' successfully.")
            except Exception as e:
                print(f"[Database] MySQL connection failed ({e}). Falling back to SQLite.")
                self.use_mysql = False
        else:
            print("[Database] Using local SQLite database engine.")

    def get_connection(self):
        if self.use_mysql:
            return pymysql.connect(
                host=DB_HOST,
                port=DB_PORT,
                user=DB_USER,
                password=DB_PASSWORD,
                database=DB_NAME,
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor,
                autocommit=True
            )
        else:
            conn = sqlite3.connect(get_active_sqlite_path())
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            return conn

    def execute_query(self, query, params=None, fetch_all=True, fetch_one=False, commit=False):
        conn = self.get_connection()
        try:
            if self.use_mysql:
                with conn.cursor() as cursor:
                    cursor.execute(query, params or ())
                    if commit:
                        conn.commit()
                        return cursor.lastrowid
                    if fetch_one:
                        return cursor.fetchone()
                    if fetch_all:
                        return cursor.fetchall()
            else:
                # SQLite parameter placeholder adaptation (%s -> ?)
                sqlite_query = query.replace("%s", "?")
                cursor = conn.cursor()
                cursor.execute(sqlite_query, params or ())
                if commit:
                    conn.commit()
                    last_id = cursor.lastrowid
                    return last_id
                if fetch_one:
                    row = cursor.fetchone()
                    return dict(row) if row else None
                if fetch_all:
                    rows = cursor.fetchall()
                    return [dict(r) for r in rows]
        finally:
            conn.close()

db = Database()

def init_database():
    """Initializes schema and seeds standard knowledge base data"""
    conn = db.get_connection()
    try:
        if db.use_mysql:
            cursor = conn.cursor()
            schema_file = os.path.join(os.path.dirname(__file__), "schema.sql")
            with open(schema_file, 'r', encoding='utf-8') as f:
                statements = f.read().split(';')
                for stmt in statements:
                    stmt = stmt.strip()
                    if stmt and not stmt.startswith("CREATE DATABASE") and not stmt.startswith("USE"):
                        try:
                            cursor.execute(stmt)
                        except Exception as err:
                            pass
            conn.commit()

            # Safe, non-destructive migration for session revocation column
            try:
                cursor.execute("ALTER TABLE users ADD COLUMN session_version INTEGER DEFAULT 1;")
                conn.commit()
            except Exception:
                pass
        else:
            cursor = conn.cursor()
            # SQLite Table definitions
            cursor.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE,
                phone TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT DEFAULT 'farmer',
                preferred_language TEXT DEFAULT 'en',
                location_name TEXT,
                latitude REAL,
                longitude REAL,
                session_version INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS crops (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                scientific_name TEXT,
                category TEXT,
                kannada_name TEXT,
                hindi_name TEXT,
                optimal_temp_min REAL,
                optimal_temp_max REAL,
                optimal_humidity_min REAL,
                optimal_humidity_max REAL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS fields (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                field_name TEXT NOT NULL,
                crop_id INTEGER,
                area_acres REAL DEFAULT 1.0,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                boundary_geojson TEXT,
                soil_type TEXT,
                sowing_date TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS satellite_images (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                field_id INTEGER,
                provider TEXT NOT NULL DEFAULT 'Sentinel-2 L2A',
                acquisition_date TEXT NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                cloud_coverage_percent REAL DEFAULT 0.0,
                image_url TEXT,
                thumbnail_url TEXT,
                resolution_meters REAL DEFAULT 10.0,
                spectral_bands TEXT DEFAULT 'B04 (Red), B08 (NIR), B03 (Green), B02 (Blue)',
                status TEXT DEFAULT 'Suitable for analysis',
                source_reference TEXT DEFAULT 'Copernicus Open Access Hub / Sentinel-2',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS field_analysis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                satellite_image_id INTEGER,
                field_id INTEGER,
                mean_ndvi REAL,
                min_ndvi REAL,
                max_ndvi REAL,
                vegetation_index_type TEXT DEFAULT 'NDVI',
                overall_health_score REAL,
                healthy_area_percent REAL,
                moderate_stress_percent REAL,
                high_stress_percent REAL,
                status_summary TEXT,
                analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS field_grid (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                field_analysis_id INTEGER NOT NULL,
                grid_code TEXT NOT NULL,
                row_idx INTEGER NOT NULL,
                col_idx INTEGER NOT NULL,
                latitude REAL,
                longitude REAL,
                mean_ndvi REAL,
                stress_level TEXT DEFAULT 'Healthy',
                action_recommendation TEXT,
                inspected INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS disease_scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                field_id INTEGER,
                grid_id INTEGER,
                crop_name TEXT NOT NULL,
                crop_identified_confidence REAL,
                disease_name TEXT NOT NULL,
                disease_confidence REAL NOT NULL,
                severity_level TEXT DEFAULT 'Healthy',
                affected_area_percent REAL DEFAULT 0.0,
                leaf_image_path TEXT,
                segmentation_mask_path TEXT,
                scan_source TEXT DEFAULT 'live_camera',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS disease_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                disease_scan_id INTEGER NOT NULL,
                treatment_applied TEXT,
                followup_notes TEXT,
                recovery_status TEXT DEFAULT 'Pending',
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS weather_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                temperature REAL,
                humidity REAL,
                rainfall REAL,
                wind_speed REAL,
                condition_text TEXT,
                forecast_data TEXT,
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS disease_risk (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                crop_name TEXT NOT NULL,
                disease_name TEXT NOT NULL,
                risk_level TEXT NOT NULL,
                risk_score REAL NOT NULL,
                factors TEXT,
                prevention_advice TEXT,
                valid_from TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                valid_until TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS treatment_recommendations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                crop_name TEXT NOT NULL,
                disease_name TEXT NOT NULL,
                severity_level TEXT DEFAULT 'All',
                organic_treatment TEXT,
                chemical_treatment TEXT,
                preventive_measures TEXT,
                safety_precautions TEXT,
                application_schedule TEXT,
                kannada_treatment TEXT,
                hindi_treatment TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS market_prices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                crop_name TEXT NOT NULL,
                market_name TEXT NOT NULL,
                state_name TEXT NOT NULL,
                min_price REAL NOT NULL,
                max_price REAL NOT NULL,
                modal_price REAL NOT NULL,
                price_date TEXT NOT NULL,
                unit TEXT DEFAULT 'Rs/Quintal',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS market_predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                crop_name TEXT NOT NULL,
                market_name TEXT NOT NULL,
                prediction_date TEXT NOT NULL,
                current_price REAL NOT NULL,
                day_3_predicted_price REAL NOT NULL,
                day_7_predicted_price REAL NOT NULL,
                day_10_predicted_price REAL NOT NULL,
                recommendation TEXT NOT NULL,
                confidence_score REAL DEFAULT 85.0,
                factors_summary TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS agriculture_stores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                store_type TEXT DEFAULT 'Fertilizers & Pesticides',
                address TEXT NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                phone TEXT,
                distance_km REAL DEFAULT 0.0,
                verified INTEGER DEFAULT 1,
                rating REAL DEFAULT 4.5,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS expert_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                disease_scan_id INTEGER,
                field_analysis_id INTEGER,
                crop_name TEXT NOT NULL,
                issue_title TEXT NOT NULL,
                description TEXT NOT NULL,
                status TEXT DEFAULT 'Pending',
                assigned_expert_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS expert_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                request_id INTEGER NOT NULL,
                sender_id INTEGER,
                sender_type TEXT NOT NULL,
                message TEXT NOT NULL,
                sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                alert_type TEXT NOT NULL,
                title TEXT NOT NULL,
                message TEXT NOT NULL,
                is_read INTEGER DEFAULT 0,
                severity TEXT DEFAULT 'info',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS account_init_tokens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                token_hash TEXT NOT NULL UNIQUE,
                expires_at TIMESTAMP NOT NULL,
                used INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );
            """)
            conn.commit()

            # Safe, non-destructive migration for session revocation column
            try:
                cursor.execute("ALTER TABLE users ADD COLUMN session_version INTEGER DEFAULT 1;")
                conn.commit()
            except Exception:
                pass

        # Seed standard initial data
        seed_initial_data()
        print("[Database] Schema initialized and seeded successfully.")
    except Exception as e:
        print(f"[Database Error during initialization]: {e}")
    finally:
        conn.close()

def seed_initial_data():
    """Seeds crops, treatments, sample markets, stores, and sample alerts"""
    # 1. Crops
    crops_data = [
        ("Tomato", "Solanum lycopersicum", "Vegetable", "ಟೊಮೆಟೊ", "टमाटर", 18.0, 27.0, 60.0, 85.0, "Major commercial nightshade vegetable crop highly susceptible to foliar fungal and viral blights."),
        ("Potato", "Solanum tuberosum", "Tuber", "ಆಲೂಗಡ್ಡೆ", "आलू", 15.0, 22.0, 65.0, 90.0, "Staple tuber crop susceptible to Early and Late Blight under high humidity."),
        ("Corn (Maize)", "Zea mays", "Cereal", "ಮೆಕ್ಕೆಜೋಳ", "मक्का", 21.0, 32.0, 50.0, 75.0, "Cereal grain prone to Common Rust, Northern Leaf Blight, and Gray Leaf Spot."),
        ("Rice (Paddy)", "Oryza sativa", "Cereal", "ಭತ್ತ", "धान", 20.0, 35.0, 70.0, 95.0, "Primary food grain subject to Rice Blast, Bacterial Leaf Blight, and Sheath Blight."),
        ("Wheat", "Triticum aestivum", "Cereal", "ಗೋಧಿ", "गेहूं", 12.0, 25.0, 40.0, 70.0, "Rabi season cereal prone to Yellow Rust, Brown Rust, and Powdery Mildew."),
        ("Bell Pepper", "Capsicum annuum", "Vegetable", "ದಪ್ಪ ಮೆಣಸಿನಕಾಯಿ", "शिमला मिर्च", 18.0, 28.0, 55.0, 80.0, "Susceptible to Bacterial Spot and Phytophthora Blight."),
        ("Cotton", "Gossypium hirsutum", "Fiber", "ಹತ್ತಿ", "कपास", 22.0, 35.0, 50.0, 75.0, "Cash crop affected by Bacterial Blight and Alternaria Leaf Spot."),
        ("Apple", "Malus domestica", "Fruit", "ಸೇಬು", "सेब", 10.0, 24.0, 50.0, 75.0, "Horticultural fruit prone to Apple Scab and Cedar Apple Rust."),
        ("Grape", "Vitis vinifera", "Fruit", "ದ್ರಾಕ್ಷಿ", "अंगूर", 15.0, 30.0, 45.0, 70.0, "Vineyard crop susceptible to Black Rot, Downy Mildew, and Powdery Mildew.")
    ]

    for crop in crops_data:
        try:
            db.execute_query(
                "INSERT OR IGNORE INTO crops (name, scientific_name, category, kannada_name, hindi_name, optimal_temp_min, optimal_temp_max, optimal_humidity_min, optimal_humidity_max, description) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                crop, commit=True
            ) if not db.use_mysql else db.execute_query(
                "INSERT IGNORE INTO crops (name, scientific_name, category, kannada_name, hindi_name, optimal_temp_min, optimal_temp_max, optimal_humidity_min, optimal_humidity_max, description) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                crop, commit=True
            )
        except Exception:
            pass

    # 2. Treatments Knowledge Base
    treatments = [
        (
            "Tomato", "Tomato Early Blight", "All",
            "Apply Neem seed kernel extract (NSKE 5%) or Trichoderma harzianum @ 10g/L. Remove lower infected leaves and avoid overhead irrigation.",
            "Spray Mancozeb 75 WP @ 2.5 g/L or Azoxystrobin 23 SC @ 1 ml/L or Chlorothalonil @ 2 g/L at 10-12 day intervals.",
            "Ensure proper crop rotation (avoid solanaceous crops for 2 years), maintain 60cm plant spacing for air circulation, use drip irrigation.",
            "Wear gloves and mask during spray. Avoid spraying in direct sunlight or windy conditions. Do not harvest within 7 days of chemical spray.",
            "Spray early morning or late afternoon when wind speed is under 8 km/h. Repeat after heavy rainfall.",
            "ಬೇವಿನ ಕಷಾಯ ೫% ಅಥವಾ ಟ್ರೈಕೋಡರ್ಮಾ ಸಿಂಪಡಿಸಿ. ಕೆಳಭಾಗದ ಸೋಂಕಿತ ಎಲೆಗಳನ್ನು ತೆಗೆದುಹಾಕಿ. ಮ್ಯಾಂಕೋಜೆಬ್ ೨.೫ ಗ್ರಾಂ/ಲೀಟರ್ ಸಿಂಪಡಿಸಿ.",
            "नीम का अर्क 5% या ट्राइकोडर्मा 10 ग्राम/लीटर का छिड़काव करें। निचली संक्रमित पत्तियों को हटा दें। मैंकोजेब 2.5 ग्राम/लीटर का प्रयोग करें।"
        ),
        (
            "Tomato", "Tomato Late Blight", "All",
            "Spray Copper Hydroxide (Kocide 2000) or Bacillus subtilis. Prune lower canopy foliage.",
            "Spray Metalaxyl + Mancozeb (Ridomil MZ 72 WP) @ 2.5 g/L or Cymoxanil + Mancozeb (Curzate) @ 2 g/L immediately upon detection.",
            "Destroy volunteer potato/tomato plants, provide well-drained soil ridges, use resistant hybrids.",
            "High chemical toxicity: avoid contact with eyes and skin. Keep children and livestock away from treated area for 48 hours.",
            "Immediate spray required within 24-48 hours of humid/foggy weather alerts.",
            "ತಾಮ್ರದ ಹೈಡ್ರಾಕ್ಸೈಡ್ ಅಥವಾ ರಿಡೋಮಿಲ್ ಗೋಲ್ಡ್ ೨.೫ ಗ್ರಾಂ/ಲೀಟರ್ ಸಿಂಪಡಿಸಿ. ಸೋಂಕಿತ ಗಿಡಗಳನ್ನು ತಕ್ಷಣ ನಾಶಮಾಡಿ.",
            "रिडोमिल 2.5 ग्राम/लीटर या कॉपर ऑक्सीक्लोराइड का तुरंत छिड़काव करें। खेत में जलभराव न होने दें।"
        ),
        (
            "Potato", "Potato Early Blight", "All",
            "Neem oil spray (3000 ppm) @ 3 ml/L or compost tea spray to boost beneficial leaf phyllosphere microbes.",
            "Spray Chlorothalonil 75 WP @ 2g/L or Difenoconazole 25 EC @ 0.5 ml/L.",
            "Use certified disease-free seed tubers, hill up properly, avoid sprinkler irrigation late in the evening.",
            "Follow safety goggles protocol and wash spray equipment thoroughly away from water sources.",
            "Spray every 10 days starting when lower leaves show concentric target-like spots.",
            "ಕ್ಲೋರೋಥಲೋನಿಲ್ ೨ ಗ್ರಾಂ/ಲೀಟರ್ ಅಥವಾ ಡೈಫೆನೊಕೊನಜೋಲ್ ಸಿಂಪಡಿಸಿ. ಪ್ರಮಾಣೀಕೃತ ಬೀಜ ಆಲೂಗಡ್ಡೆಯನ್ನು ಬಳಸಿ.",
            "क्लोरोथालोनिल 2 ग्राम/लीटर या डाइफेनोकोनाजोल का छिड़काव करें। प्रमाणित बीज कंद का ही उपयोग करें।"
        ),
        (
            "Potato", "Potato Late Blight", "All",
            "Copper oxychloride 50 WP @ 3 g/L or Bio-fungicide Pseudomonas fluorescens @ 5 g/L.",
            "Dimethomorph 50 WP @ 1 g/L + Mancozeb 75 WP @ 2 g/L or Fenamidone + Mancozeb (Sectin) @ 1.5 g/L.",
            "Harvest only in dry weather, destroy infected haulms 10 days prior to harvest.",
            "Do not graze animals in treated fields. Observe 14-day pre-harvest interval (PHI).",
            "Emergency intervention: Repeat spray at 5-7 day intervals if continuous rain occurs.",
            "ಡೈಮೆಥೋಮಾರ್ಫ್ ೧ ಗ್ರಾಂ + ಮ್ಯಾಂಕೋಜೆಬ್ ೨ ಗ್ರಾಂ/ಲೀಟರ್ ಸಿಂಪಡಿಸಿ. ತೇವಭರಿತ ವಾತಾವರಣದಲ್ಲಿ ಜಾಗರೂಕರಾಗಿರಿ.",
            "डाइमेथोमॉर्फ 1 ग्राम + मैंकोजेब 2 ग्राम/लीटर का घोल बनाकर छिड़कें। बादल वाले मौसम में तुरंत ध्यान दें।"
        ),
        (
            "Corn (Maize)", "Common Rust", "All",
            "Foliar application of sulfur dust or bio-formulation Ampelomyces quisqualis.",
            "Spray Propiconazole 25 EC (Tilt) @ 1 ml/L or Tebuconazole @ 1 ml/L.",
            "Plant resistant maize hybrids, ensure balanced nitrogen fertilization (excess nitrogen aggravates rust).",
            "Ensure personal protective gear; avoid inhaling chemical spray drift.",
            "Apply at first appearance of pustules on leaves, particularly before tasseling.",
            "ಪ್ರೊಪಿಕೊನಜೋಲ್ (ಟಿಲ್ಟ್) ೧ ಮಿಲಿ/ಲೀಟರ್ ಸಿಂಪಡಿಸಿ. ಸಾರಜನಕ ಗೊಬ್ಬರವನ್ನು ಮಿತವಾಗಿ ಬಳಸಿ.",
            "प्रोपिकोनाजोल 1 मिली/लीटर का छिड़काव करें। प्रतिरोधी किस्मों का चयन करें।"
        ),
        (
            "Rice (Paddy)", "Rice Blast", "All",
            "Seed treatment with Pseudomonas fluorescens @ 10g/kg seed. Spray fermented curd + buttermilk extract.",
            "Spray Tricyclazole 75 WP (Beam) @ 0.6 g/L or Isoprothiolane 40 EC (Fujione) @ 1.5 ml/L.",
            "Avoid excessive urea/nitrogen application; maintain 2-3 cm shallow water level in fields.",
            "Ensure proper mask and boots when wading through paddy water during spray application.",
            "Spray at tillering and panicle emergence stage.",
            "ಟ್ರೈಸೈಕ್ಲೋಜೋಲ್ (ಬೀಮ್) ೦.೬ ಗ್ರಾಂ/ಲೀಟರ್ ಸಿಂಪಡಿಸಿ. ಅತಿಯಾದ ಯೂರಿಯಾ ಬಳಕೆಯನ್ನು ತಪ್ಪಿಸಿ.",
            "ट्राइसाइक्लाजोल 0.6 ग्राम/लीटर का छिड़काव करें। अधिक यूरिया के प्रयोग से बचें।"
        ),
        (
            "Rice (Paddy)", "Bacterial Leaf Blight", "All",
            "Spray fresh cow dung slurry supernatant (20%) or Bleaching powder @ 5 kg/ha in irrigation water.",
            "Spray Streptocycline @ 0.1 g/L + Copper Oxychloride @ 2.5 g/L.",
            "Avoid clipping seedling tips at transplanting; provide balanced NPK (apply potassium in two splits).",
            "Wash hands thoroughly after handling antibiotic formulations.",
            "Apply immediately on appearance of water-soaked lesions with wavy margins.",
            "ಸ್ಟ್ರೆಪ್ಟೊಸೈಕ್ಲಿನ್ ೦.೧ ಗ್ರಾಂ + ಕಾಪರ್ ಆಕ್ಸಿಕ್ಲೋರೈಡ್ ೨.೫ ಗ್ರಾಂ/ಲೀಟರ್ ಸಿಂಪಡಿಸಿ.",
            "स्ट्रेप्टोसाइक्लिन 0.1 ग्राम + कॉपर ऑक्सीक्लोराइड 2.5 ग्राम/लीटर का छिड़काव करें।"
        ),
        (
            "Tomato", "Tomato Healthy", "All",
            "Continue organic mulching, compost tea foliar nourishment, and regular scouting.",
            "No chemical intervention required. Apply protective bio-stimulants or seaweed extract @ 2 ml/L.",
            "Maintain regular weeding, balanced drip fertigation, and monitor weather for humidity spikes.",
            "Standard farm hygiene.",
            "Weekly routine field inspection.",
            "ಗಿಡವು ಆರೋಗ್ಯಕರವಾಗಿದೆ! ನಿಯಮಿತ ಪೋಷಕಾಂಶ ಮತ್ತು ನೀರು ನಿರ್ವಹಣೆಯನ್ನು ಮುಂದುವರಿಸಿ.",
            "पौधा स्वस्थ है! जैविक खाद और नियमित सिंचाई जारी रखें।"
        )
    ]

    for t in treatments:
        try:
            db.execute_query(
                "INSERT INTO treatment_recommendations (crop_name, disease_name, severity_level, organic_treatment, chemical_treatment, preventive_measures, safety_precautions, application_schedule, kannada_treatment, hindi_treatment) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                t, commit=True
            )
        except Exception:
            pass

    # 3. Agriculture Stores Seed Data
    stores = [
        ("Krishi Vigyan Kendra & Agri Inputs", "Certified Government Seed & Fertilizer Hub", "Bellary Road, Hebbal, Bengaluru, Karnataka", 13.0358, 77.5970, "+91 80 2341 5678", 2.4, 1, 4.8),
        ("Raitha Seva Kendra Agri Store", "Pesticides, Micro-nutrients & Seeds", "Kanakapura Main Road, Bengaluru, Karnataka", 12.8912, 77.5623, "+91 98450 12345", 4.1, 1, 4.6),
        ("Kisan Agri Supermarket", "Bio-fungicides, Drip Equipment & Tools", "NH 48, Nelamangala, Bengaluru Rural, Karnataka", 13.0982, 77.3912, "+91 99801 67890", 7.5, 1, 4.7),
        ("Annapurna Agro Chemicals & Seeds", "Authorized Bayer & Syngenta Dealer", "APMC Yard, Yashwantpur, Bengaluru, Karnataka", 13.0234, 77.5489, "+91 80 2839 4455", 3.8, 1, 4.9),
        ("Green Agrotech Fertilizer & Pesticide Center", "Organic Manure, Biopesticides & Spray Pumps", "Doddaballapur Road, Yelahanka, Bengaluru", 13.1145, 77.5812, "+91 94480 33221", 5.2, 1, 4.5)
    ]

    for store in stores:
        try:
            existing = db.execute_query(
                "SELECT id FROM agriculture_stores WHERE name = %s AND address = %s",
                (store[0], store[2])
            )
            if not existing:
                db.execute_query(
                    "INSERT INTO agriculture_stores (name, store_type, address, latitude, longitude, phone, distance_km, verified, rating) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                    store, commit=True
                )
        except Exception:
            pass

    # 4. Verified Actual APMC Mandi Market Prices Seed Data (Agmarknet)
    apmc_json_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "actual_apmc_mandi_prices.json")
    if os.path.exists(apmc_json_path):
        try:
            with open(apmc_json_path, "r", encoding="utf-8") as f:
                actual_records = json.load(f)
            for r in actual_records:
                existing = db.execute_query(
                    "SELECT 1 FROM market_prices WHERE crop_name = %s AND market_name = %s AND price_date = %s",
                    (r["crop_name"], r["market_name"], r["price_date"]),
                    fetch_one=True
                )
                if not existing:
                    db.execute_query(
                        "INSERT INTO market_prices (crop_name, market_name, state_name, min_price, max_price, modal_price, price_date, unit) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                        (r["crop_name"], r["market_name"], r["state_name"], r["min_price"], r["max_price"], r["modal_price"], r["price_date"], r.get("unit", "Rs/Quintal")),
                        commit=True
                    )
        except Exception as e:
            print(f"[DB] Seed actual APMC market data warning: {e}")

    # 5. Market Predictions Seed Data
    today = date.today()
    predictions = [
        ("Tomato", "Kolar APMC Mandi", today.strftime("%Y-%m-%d"), 2100.00, 2250.00, 2480.00, 2650.00, "Wait and Sell", 88.5, "Strong festive demand + supply decline from southern districts indicates steady upward price trajectory (+26% over 10 days)."),
        ("Potato", "Agra Mandi", today.strftime("%Y-%m-%d"), 1420.00, 1400.00, 1360.00, 1310.00, "Sell Now", 84.0, "Substantial cold storage arrivals expected this weekend; modal price forecast to drop by 7-8%."),
        ("Corn (Maize)", "Davangere APMC", today.strftime("%Y-%m-%d"), 2150.00, 2180.00, 2220.00, 2260.00, "Wait and Sell", 91.0, "Poultry feed mill procurement demand steady; prices expected to appreciate steadily."),
        ("Rice (Paddy)", "Shimoga APMC", today.strftime("%Y-%m-%d"), 2550.00, 2560.00, 2580.00, 2600.00, "Monitor Closely", 82.0, "Stable government MSP procurement buffer with minimal volatility (+2% across 10 days)."),
        ("Wheat", "Khanna Mandi", today.strftime("%Y-%m-%d"), 2400.00, 2430.00, 2490.00, 2540.00, "Wait and Sell", 89.0, "Flour mill institutional buying increasing with tight opening stocks.")
    ]

    for p in predictions:
        try:
            existing = db.execute_query(
                "SELECT id FROM market_predictions WHERE crop_name = %s AND market_name = %s AND prediction_date = %s",
                (p[0], p[1], p[2]), fetch_one=True
            )
            if not existing:
                db.execute_query(
                    "INSERT INTO market_predictions (crop_name, market_name, prediction_date, current_price, day_3_predicted_price, day_7_predicted_price, day_10_predicted_price, recommendation, confidence_score, factors_summary) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                    p, commit=True
                )
        except Exception:
            pass

    # 6. Sample Default Farmer User
    try:
        db.execute_query(
            "INSERT INTO users (name, email, phone, password_hash, role, preferred_language, location_name, latitude, longitude) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
            ("Ramesh Patel", "ramesh.farmer@example.com", "9876543210", "pbkdf2_sha256$test$hashedpassword", "farmer", "en", "Bengaluru Rural, Karnataka", 13.0827, 77.5877),
            commit=True
        )
    except Exception:
        pass

    # 7. Sample Alerts
    alerts = [
        (1, "Weather Warning", "High Humidity Alert (>85%) - Increased Fungal Blight Risk", "Persistent morning fog and 87% relative humidity observed in your zone. Monitor tomato/potato fields for Early/Late Blight lesions.", "warning"),
        (1, "Satellite Stress", "High Vegetation Stress in Grid B2 & C3", "Sentinel-2 field analysis detected low NDVI (0.28) in north-eastern quadrant of Field 1. Recommended action: In-person leaf inspection.", "danger"),
        (1, "Market Price", "Tomato Mandi Price Surging (+18%)", "Kolar APMC modal price jumped to Rs 2,100/Qtl. Forecast suggests holding for 7 days for peak profit.", "success")
    ]
    for a in alerts:
        try:
            existing = db.execute_query(
                "SELECT id FROM alerts WHERE user_id = %s AND title = %s",
                (a[0], a[2]), fetch_one=True
            )
            if not existing:
                db.execute_query(
                    "INSERT INTO alerts (user_id, alert_type, title, message, severity) VALUES (%s, %s, %s, %s, %s)",
                    a, commit=True
                )
        except Exception:
            pass

def create_account_init_token(user_id, lifetime_minutes=30):
    """
    Generates a cryptographically secure, time-limited, single-use initialization token
    for an administrator to authorize initial password setup for a legacy account.
    """
    token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    expires_at = (datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(minutes=lifetime_minutes)).strftime("%Y-%m-%d %H:%M:%S")
    db.execute_query(
        "INSERT INTO account_init_tokens (user_id, token_hash, expires_at, used) VALUES (%s, %s, %s, 0)",
        (user_id, token_hash, expires_at),
        commit=True
    )
    return token

