-- =========================================================
-- TRCEF: AI-Based Crop Health Monitoring System Database Schema
-- Database: MySQL 8.0+
-- =========================================================

CREATE DATABASE IF NOT EXISTS crop_health_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE crop_health_db;

-- 1. Users table (Farmers, Admins, Agricultural Experts)
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    email VARCHAR(120) UNIQUE,
    phone VARCHAR(20) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('farmer', 'expert', 'admin') DEFAULT 'farmer',
    preferred_language VARCHAR(10) DEFAULT 'en', -- en, kn, hi
    location_name VARCHAR(255),
    latitude DECIMAL(10, 7),
    longitude DECIMAL(10, 7),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- 2. Crops Table
CREATE TABLE IF NOT EXISTS crops (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    scientific_name VARCHAR(150),
    category VARCHAR(50),
    kannada_name VARCHAR(100),
    hindi_name VARCHAR(100),
    optimal_temp_min FLOAT,
    optimal_temp_max FLOAT,
    optimal_humidity_min FLOAT,
    optimal_humidity_max FLOAT,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Farmer Fields
CREATE TABLE IF NOT EXISTS fields (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    field_name VARCHAR(150) NOT NULL,
    crop_id INT,
    area_acres FLOAT DEFAULT 1.0,
    latitude DECIMAL(10, 7) NOT NULL,
    longitude DECIMAL(10, 7) NOT NULL,
    boundary_geojson JSON,
    soil_type VARCHAR(50),
    sowing_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (crop_id) REFERENCES crops(id) ON DELETE SET NULL
);

-- 4. Satellite Images Metadata
CREATE TABLE IF NOT EXISTS satellite_images (
    id INT AUTO_INCREMENT PRIMARY KEY,
    field_id INT,
    provider VARCHAR(100) NOT NULL DEFAULT 'Sentinel-2 L2A',
    acquisition_date DATE NOT NULL,
    latitude DECIMAL(10, 7) NOT NULL,
    longitude DECIMAL(10, 7) NOT NULL,
    cloud_coverage_percent FLOAT DEFAULT 0.0,
    image_url TEXT,
    thumbnail_url TEXT,
    resolution_meters FLOAT DEFAULT 10.0,
    spectral_bands VARCHAR(100) DEFAULT 'B04 (Red), B08 (NIR), B03 (Green), B02 (Blue)',
    status VARCHAR(50) DEFAULT 'Suitable for analysis', -- Suitable, Cloudy, Fallback
    source_reference VARCHAR(255) DEFAULT 'Copernicus Open Access Hub / Sentinel-2',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (field_id) REFERENCES fields(id) ON DELETE SET NULL
);

-- 5. Field Analysis (Vegetation / Stress / NDVI)
CREATE TABLE IF NOT EXISTS field_analysis (
    id INT AUTO_INCREMENT PRIMARY KEY,
    satellite_image_id INT,
    field_id INT,
    mean_ndvi FLOAT,
    min_ndvi FLOAT,
    max_ndvi FLOAT,
    vegetation_index_type VARCHAR(30) DEFAULT 'NDVI',
    overall_health_score FLOAT, -- 0 to 100
    healthy_area_percent FLOAT,
    moderate_stress_percent FLOAT,
    high_stress_percent FLOAT,
    status_summary VARCHAR(255),
    analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (satellite_image_id) REFERENCES satellite_images(id) ON DELETE SET NULL,
    FOREIGN KEY (field_id) REFERENCES fields(id) ON DELETE CASCADE
);

-- 6. Field Grid Cells (e.g., A1 to D4)
CREATE TABLE IF NOT EXISTS field_grid (
    id INT AUTO_INCREMENT PRIMARY KEY,
    field_analysis_id INT NOT NULL,
    grid_code VARCHAR(10) NOT NULL, -- e.g. A1, B2, C3
    row_idx INT NOT NULL,
    col_idx INT NOT NULL,
    latitude DECIMAL(10, 7),
    longitude DECIMAL(10, 7),
    mean_ndvi FLOAT,
    stress_level ENUM('Healthy', 'Moderate Stress', 'High Stress') DEFAULT 'Healthy',
    action_recommendation VARCHAR(255),
    inspected BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (field_analysis_id) REFERENCES field_analysis(id) ON DELETE CASCADE
);

-- 7. Real-Time Disease Scans (Leaf Scans via Camera)
CREATE TABLE IF NOT EXISTS disease_scans (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    field_id INT,
    grid_id INT,
    crop_name VARCHAR(100) NOT NULL,
    crop_identified_confidence FLOAT,
    disease_name VARCHAR(150) NOT NULL,
    disease_confidence FLOAT NOT NULL,
    severity_level ENUM('Healthy', 'Early', 'Moderate', 'Severe') DEFAULT 'Healthy',
    affected_area_percent FLOAT DEFAULT 0.0,
    leaf_image_path TEXT,
    segmentation_mask_path TEXT,
    scan_source ENUM('live_camera', 'webcam', 'uploaded_image') DEFAULT 'live_camera',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (field_id) REFERENCES fields(id) ON DELETE SET NULL,
    FOREIGN KEY (grid_id) REFERENCES field_grid(id) ON DELETE SET NULL
);

-- 8. Disease Scan History & Tracking
CREATE TABLE IF NOT EXISTS disease_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    disease_scan_id INT NOT NULL,
    treatment_applied TEXT,
    followup_notes TEXT,
    recovery_status ENUM('Pending', 'Improving', 'Recovered', 'Deteriorated') DEFAULT 'Pending',
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (disease_scan_id) REFERENCES disease_scans(id) ON DELETE CASCADE
);

-- 9. Weather Records
CREATE TABLE IF NOT EXISTS weather_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    latitude DECIMAL(10, 7) NOT NULL,
    longitude DECIMAL(10, 7) NOT NULL,
    temperature FLOAT,
    humidity FLOAT,
    rainfall FLOAT,
    wind_speed FLOAT,
    condition_text VARCHAR(100),
    forecast_data JSON,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 10. Disease Risk Modeling (Weather + Crop)
CREATE TABLE IF NOT EXISTS disease_risk (
    id INT AUTO_INCREMENT PRIMARY KEY,
    crop_name VARCHAR(100) NOT NULL,
    disease_name VARCHAR(150) NOT NULL,
    risk_level ENUM('Low', 'Moderate', 'High', 'Critical') NOT NULL,
    risk_score FLOAT NOT NULL, -- 0 to 100
    factors JSON, -- triggers like humidity > 80, temp between 20-28C
    prevention_advice TEXT,
    valid_from TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    valid_until TIMESTAMP
);

-- 11. Treatment Recommendations Knowledge Base
CREATE TABLE IF NOT EXISTS treatment_recommendations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    crop_name VARCHAR(100) NOT NULL,
    disease_name VARCHAR(150) NOT NULL,
    severity_level VARCHAR(50) DEFAULT 'All',
    organic_treatment TEXT,
    chemical_treatment TEXT,
    preventive_measures TEXT,
    safety_precautions TEXT,
    application_schedule VARCHAR(255),
    kannada_treatment TEXT,
    hindi_treatment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 12. Market Prices (APMC Mandi Daily Prices)
CREATE TABLE IF NOT EXISTS market_prices (
    id INT AUTO_INCREMENT PRIMARY KEY,
    crop_name VARCHAR(100) NOT NULL,
    market_name VARCHAR(150) NOT NULL,
    state_name VARCHAR(100) NOT NULL,
    min_price DECIMAL(10, 2) NOT NULL,
    max_price DECIMAL(10, 2) NOT NULL,
    modal_price DECIMAL(10, 2) NOT NULL,
    price_date DATE NOT NULL,
    unit VARCHAR(30) DEFAULT 'Rs/Quintal',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 13. Market Price Predictions (3-day, 7-day, 10-day)
CREATE TABLE IF NOT EXISTS market_predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    crop_name VARCHAR(100) NOT NULL,
    market_name VARCHAR(150) NOT NULL,
    prediction_date DATE NOT NULL,
    current_price DECIMAL(10, 2) NOT NULL,
    day_3_predicted_price DECIMAL(10, 2) NOT NULL,
    day_7_predicted_price DECIMAL(10, 2) NOT NULL,
    day_10_predicted_price DECIMAL(10, 2) NOT NULL,
    recommendation ENUM('Sell Now', 'Wait and Sell', 'Monitor Closely') NOT NULL,
    confidence_score FLOAT DEFAULT 85.0,
    factors_summary TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 14. Agriculture Stores (Local Input Retailers)
CREATE TABLE IF NOT EXISTS agriculture_stores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    store_type VARCHAR(100) DEFAULT 'Fertilizers & Pesticides',
    address TEXT NOT NULL,
    latitude DECIMAL(10, 7) NOT NULL,
    longitude DECIMAL(10, 7) NOT NULL,
    phone VARCHAR(50),
    distance_km FLOAT DEFAULT 0.0,
    verified BOOLEAN DEFAULT TRUE,
    rating FLOAT DEFAULT 4.5,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 15. Expert Consultation Requests
CREATE TABLE IF NOT EXISTS expert_requests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    disease_scan_id INT,
    field_analysis_id INT,
    crop_name VARCHAR(100) NOT NULL,
    issue_title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    status ENUM('Pending', 'Assigned', 'In Review', 'Resolved') DEFAULT 'Pending',
    assigned_expert_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (disease_scan_id) REFERENCES disease_scans(id) ON DELETE SET NULL,
    FOREIGN KEY (assigned_expert_id) REFERENCES users(id) ON DELETE SET NULL
);

-- 16. Expert Chat Messages
CREATE TABLE IF NOT EXISTS expert_messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    request_id INT NOT NULL,
    sender_id INT,
    sender_type ENUM('farmer', 'expert', 'system') NOT NULL,
    message TEXT NOT NULL,
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (request_id) REFERENCES expert_requests(id) ON DELETE CASCADE
);

-- 17. Alerts & System Notifications
CREATE TABLE IF NOT EXISTS alerts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    alert_type ENUM('Disease Risk', 'Satellite Stress', 'Market Price', 'Weather Warning', 'System') NOT NULL,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    is_read BOOLEAN DEFAULT FALSE,
    severity ENUM('info', 'warning', 'danger', 'success') DEFAULT 'info',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
