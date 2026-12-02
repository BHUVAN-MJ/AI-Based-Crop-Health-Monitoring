/**
 * TRCEF Universal Multilingual Internationalization (i18n) Engine
 * Supported Languages:
 *   - English (en)
 *   - ಕನ್ನಡ / Kannada (kn)
 *   - हिंदी / Hindi (hi)
 * Covers the entire website: Navigation, Dashboard, Live GPS, Weather,
 * Mandi Snapshot, Satellite Remote Sensing, Leaf AI Camera & HUD,
 * Market Price Predictor, Agri Stores, Expert Consultation, Field History,
 * Profile Management, and all Modals.
 */

const TRANSLATIONS = {
  en: {
    app_title: "TRCEF – AI Smart Crop Health & Market Intelligence",
    brand_sub: "AI AGRICULTURE",
    nav_dashboard: "Dashboard",
    nav_satellite: "Satellite Field Analysis",
    nav_camera: "Live Leaf Scanner",
    nav_market: "Market Price Predictor",
    nav_stores: "Agri Stores",
    nav_expert: "Expert Consultation",
    nav_history: "Field History",

    // Banner
    banner_desc: "Unified Satellite Field Health Monitoring, Real-Time Leaf Disease Scanning, Biological Risk Modeling & Mandi Price Forecasting.",
    btn_scan_leaf: "Scan Leaf",
    btn_view_field: "View Field",

    // Weather & GPS
    weather_title: "Weather Intelligence & Pathogen Risk",
    weather_temp: "Temperature",
    weather_humidity: "Humidity",
    weather_condition: "Condition",
    weather_wind: "Wind Speed",
    weather_risk_level: "Disease Risk Level",
    btn_accurate_gps: "Accurate GPS",
    btn_pin_exact: "Pin Exact Spot",
    weather_pathogen_title: "Biological Pathogen Vulnerability",
    weather_preventive_action: "Preventive Action:",

    // Dashboard Workflows
    wf_sat_title: "Satellite Field Grid",
    wf_sat_desc: "Map optical crop canopy greenness and variations with ESRI World Imagery (GLI).",
    wf_cam_title: "Live Leaf AI Camera",
    wf_cam_desc: "Scan leaves in real-time without mandatory saving. Two-stage crop & disease AI.",
    wf_mkt_title: "Sell / Wait Advisory",
    wf_mkt_desc: "3, 7, and 10-day market price predictions to optimize harvest returns.",

    // Dashboard Market & Right Column
    dash_mkt_title: "Market Price Snapshot",
    dash_mkt_live: "Reported Rates",
    dash_mkt_action: "AI Harvest Action:",
    dash_mkt_btn: "Open Crop Price Predictor & 10-Day Chart",
    dash_alerts_title: "Active Farm Alerts",
    dash_alerts_history: "View Full Farm History",
    dash_recent_title: "Latest Plant Health Scan",
    dash_helpline_title: "Kisan Call Center (Toll-Free)",

    // Satellite Pane
    sat_title: "Satellite-Based Field Health Monitoring",
    sat_subtitle: "High-resolution optical RGB canopy greenness mapping (ESRI World Imagery • GLI)",
    sat_location_btn: "Use My GPS Location",
    sat_analyze_btn: "Fetch Satellite Analysis",
    sat_step1: "1. Select Field Location on Map",
    sat_lat: "Latitude",
    sat_lon: "Longitude",
    sat_update_map: "Update Location on Map",
    sat_field_name: "Field Name",
    sat_target_crop: "Target Crop",
    sat_scan_btn: "Scan Satellite & Check Crop Canopy",
    sat_no_veg_title: "No Crop Canopy Detected Under Marker",
    sat_no_veg_reason: "The selected coordinates show absence of photosynthetic crop vegetation.",
    sat_grid_rule_title: "Grid Rule:",
    sat_grid_rule: "A 4x4 sampling grid is only created when active green crop canopy exists under the map marker.",
    sat_reset_farm: "Reset to Farm Plot",
    sat_meta_title: "🛰️ Satellite Imagery Metadata",
    sat_suitable: "Historical RGB Composite",
    sat_provider_label: "Provider:",
    sat_date_label: "Acquisition Date:",
    sat_sensor_label: "Sensor / Source:",
    sat_resolution_label: "Ground Resolution:",
    sat_cloud_label: "Cloud Coverage:",
    sat_coords_label: "Coordinates:",
    sat_source_label: "Source Ref:",
    sat_heatmap_title: "GLI Canopy Greenness Heatmap",
    sat_healthy: "Higher Greenness (Heuristic)",
    sat_moderate: "Moderate Greenness (Heuristic)",
    sat_high_stress: "Lower Green / Non-Veg (Heuristic)",
    sat_metrics_title: "Canopy Greenness Metrics",
    sat_score_label: "Overall Canopy Greenness Score (RGB Heuristic):",
    sat_mean_label: "Mean Field GLI (Green Leaf Index):",
    sat_healthy_area_label: "Higher Greenness Area (RGB Heuristic):",
    sat_anomaly_label: "Lower Greenness / Non-Vegetative (RGB Heuristic):",
    sat_grid_instruction: "Approximate 4×4 sampling area (~200m × 200m) around selected coordinate (not a surveyed field boundary). Visual greenness variation from optical imagery; in-person leaf scouting is required for diagnosis:",
    sat_matrix_title: "Approximate 4x4 Sampling Grid (~200m x 200m)",
    sat_proceed_cam: "Proceed to Live Leaf Scanner for this Grid",

    // Camera Pane
    cam_title: "Real-Time Leaf Disease Camera Scanner",
    cam_subtitle: "AI leaf detection, crop identification, disease classification & severity grading",
    cam_crop_mode: "Crop Mode (for accurate diagnosis):",
    cam_upload_banner: "No webcam? Upload a leaf photo instead:",
    cam_upload_sub: "Select any image from your phone or computer — works the same as a live scan.",
    cam_upload_btn: "Upload Leaf Photo",
    cam_hud_instruction: "Align crop leaf inside green frame",
    cam_start_btn: "Start Webcam / Camera",
    cam_switch_btn: "Switch Camera",
    cam_stop_btn: "Stop Camera",
    cam_scan_btn: "Scan Current Leaf",
    cam_identifying: "Extracting botanical morphology & analyzing lesion pathology...",
    cam_report_title: "🌿 AI Diagnostic Report",
    cam_crop_label: "Identified Plant",
    cam_disease_label: "Detected Disease",
    cam_confidence_label: "AI Confidence",
    cam_severity_label: "Estimated Severity",
    cam_area_label: "Affected Surface Area",
    cam_treat_title: "🌱 Recommended IPM Treatment Plan",
    cam_organic: "Organic / Bio-Control:",
    cam_chemical: "Chemical Intervention & Dosage:",
    cam_dosage_guide: "How to Mix & Apply Recommended Pesticide / Chemical:",
    cam_cultural: "Cultural Prevention:",
    cam_safety: "Spray Schedule & Safety:",
    cam_save_scan_btn: "Save Scan to History",
    cam_consult_expert_btn: "Consult Expert with this Report",

    // Market Pane
    market_title: "Market Price Forecasting & Economic Advisory",
    market_subtitle: "3-Day, 7-Day & 10-Day ML Price Predictions with Sell/Wait signals",
    market_crop_select: "Select Crop:",
    market_advisory_badge: "AI Economic Advisory",
    market_verified_badge: "Verified AGMARKNET Data (Actual)",
    market_current_price: "Today's Market Price",
    market_forecast_3d: "3-Day Forecast",
    market_forecast_7d: "7-Day Forecast",
    market_forecast_10d: "10-Day Forecast",
    market_chart_title: "Price Trajectory (14-Day History & 10-Day Projection)",
    market_chart_suffix: "Price Trajectory (14-Day History & 10-Day Projection)",

    // Stores Pane
    stores_title: "Nearby Agriculture Input Stores & Dealers",
    stores_subtitle: "Locate verified fertilizers, bio-fungicides & seed retailers near your live location",
    stores_find_btn: "Find Stores Near Me",

    // Expert Consultation Pane
    expert_title: "Agricultural Extension Specialist Consultation",
    expert_subtitle: "Dedicated crop pathologists & agronomists for each plant with stage-specific clinical prescriptions",
    expert_view_all: "View All 9 Plant Specialists",
    expert_dir_title: "Dedicated Plant Specialists Directory:",
    expert_submit_box_title: "Submit Case to Dedicated Specialist",
    expert_plant_label: "1. Select Plant / Crop",
    expert_stage_label: "2. Disease Severity Stage",
    expert_title_label: "Issue Title",
    expert_desc_label: "Farmer Description & Symptoms",
    expert_submit_btn: "Send Dossier to Plant Specialist",
    expert_protocol_title: "Specialist Stage-Specific Protocol",
    expert_chat_title: "Specialist Consultation",
    expert_chat_sub: "Direct line to Plant Pathology Extension Department",
    expert_live_thread: "Live Case Thread",
    expert_quick_q: "Quick Specialist Follow-ups:",
    expert_send_btn: "Send",

    // History Pane
    history_title: "Farmer Disease Scan & Field Health Archive",
    history_subtitle: "Chronological history of leaf scans, severity tracking, and treatments applied",
    history_col_crop: "Crop",
    history_col_disease: "Detected Disease",
    history_col_severity: "Severity",
    history_col_conf: "Confidence",
    history_col_area: "Affected Area",
    history_col_date: "Date & Time",

    // Modals
    modal_exact_title: "Set Exact Farm Location",
    modal_exact_desc: "Search your village, town, or PIN code, or drag the pin marker directly onto your exact field on the satellite map to get 100% accurate weather and crop risk metrics.",
    modal_exact_search_btn: "Search",
    modal_exact_live_btn: "Live GPS",
    modal_exact_drag_tip: "💡 Drag the marker or click the map to pinpoint your exact farm",
    modal_exact_spot_label: "Selected Spot:",
    modal_exact_accuracy: "High-Precision Coordinates",
    modal_exact_cancel: "Cancel",
    modal_exact_apply: "Apply & Set Live Location",

    modal_prof_title: "Farmer Profile & Account Management",
    modal_prof_tab_edit: "Edit Profile Details",
    modal_prof_tab_switch: "Switch / Login Account",
    modal_prof_name: "Farmer / User Name",
    modal_prof_phone: "Phone Number",
    modal_prof_email: "Email Address",
    modal_prof_location: "Farm Location / District",
    modal_prof_crop: "Primary Cultivated Crop",
    modal_prof_lang: "Default Language",
    modal_prof_cancel: "Cancel",
    modal_prof_save: "Save Profile Changes",
    modal_login_heading: "Login or Register with Phone / Email",
    modal_login_id_label: "Mobile Number / Email",
    modal_login_name_label: "Full Name (for new registration)",
    modal_login_btn: "Login / Access Account",
    modal_demo_heading: "Quick Switch Profiles (1-Click Demo)",
    modal_demo_sub: "Click any profile below to instantly switch session, language, and farm location:",

    // Camera Guide & Controls
    cam_guide_title: "How to Start Your Webcam / Camera",
    cam_guide_step1: "Click the Start Webcam / Camera button below.",
    cam_guide_step2: "Your browser will show a popup at the top of the page: \"localhost wants to use your camera\"",
    cam_guide_step3: "Click Allow — the webcam will turn on immediately.",
    cam_guide_step4: "Then hold a leaf in front of the camera and press Scan Leaf.",
    cam_guide_privacy: "Camera is used locally only. No video or photos are recorded unless you click \"Save to History\".",
    cam_err_title: "Camera Access Blocked — How to Fix:",
    cam_err_chrome: "Chrome / Edge: Click the lock icon (🔒) in the address bar → Camera → Allow → Reload page.",
    cam_err_firefox: "Firefox: Click the camera icon in address bar → Remove Block → Reload page.",
    cam_err_busy: "Camera busy? Close Zoom, Teams, or any other app using the camera, then try again.",
    cam_err_nowebcam: "No webcam? Use the Upload Leaf Photo button above instead.",
    cam_err_retry: "Try Camera Again",
    cam_hud_align: "Align crop leaf inside green frame",
    cam_switch_btn: "Switch Camera",
    cam_reticle_on: "Leaf Focus: ON",
    cam_reticle_off: "Leaf Focus: OFF",
    cam_autoscan_on: "Auto-Scan: ON (2.5s)",
    cam_autoscan_off: "Auto-Scan: OFF",
    cam_mixing_guide: "1. DILUTION & MIXING: Measure exact prescribed chemical dosage per Litre into a bucket with 5L clean water. Stir to form a uniform slurry before pouring into main spray tank.\n2. STICKING AGENT: Add 0.5 ml/L non-ionic sticker (APSA-80 / Triton) for rain-fastness and leaf coverage.\n3. NOZZLE & SPRAY METHOD: Use a Hollow Cone Nozzle at 30-40 PSI. Spray undersides of foliage thoroughly where spores hide.\n4. OPTIMAL SPRAY TIMING: Spray during early morning (6:00 - 8:30 AM) or late evening (4:30 - 6:30 PM). Avoid midday sun (>32°C).\n5. SAFETY GEAR & PHI: Wear PPE face mask, rubber gloves, and safety goggles. Observe 7-10 day Pre-Harvest Interval (PHI).",

    // Market Advisory
    market_decision_default: "Wait and Sell (Hold)",
    market_decision_reason_default: "Price trajectory indicates strong upward momentum over the next 10 days. Holding stock will maximize revenue.",
    market_chart_suffix: "Price Trajectory (14-Day History & 10-Day Projection)",
    market_chart_sub: "Data points represent daily modal mandi price benchmarks with upper & lower 95% confidence intervals.",

    // Crops
    crop_tomato: "Tomato",
    crop_potato: "Potato",
    crop_corn: "Maize",
    crop_rice: "Rice",
    crop_wheat: "Wheat",
    crop_pepper: "Bell Pepper",
    crop_cotton: "Cotton",
    crop_apple: "Apple",
    crop_grape: "Grape",

    // Specialists
    spec_uas_sol: "UAS Bengaluru • Solanaceous Blight Specialist",
    spec_cpri_tuber: "CPRI Shimla • Tuber & Late Blight Lead",
    spec_uas_cereal: "UAS Dharwad • Cereal Rust & Blight Specialist",
    spec_nrri_blast: "NRRI & Mandya VC Farm • Rice Blast Lead",
    spec_pau_stripe: "PAU Ludhiana • Stripe Rust & Cereal Pathologist",
    spec_iihr_capsicum: "IIHR Bengaluru • Capsicum Bacterial Spot Lead",
    spec_cicr_foliar: "CICR Nagpur • Cotton Foliar & Boll Rot Lead",
    spec_uhf_scab: "UHF Nauni-Solan • Apple Scab Specialist",
    spec_nrcg_mildew: "NRCG Pune • Grape Downy Mildew Specialist",
    spec_all_crops: "Extension Specialist • All Crops",

    // Expert Spotlight & Protocols
    expert_rating_badge: "⭐ 4.9 Verified Specialist",
    expert_title_sol: "Senior Solanaceous Crop Pathologist",
    expert_inst_uas: "University of Agricultural Sciences (UAS), Bengaluru",
    expert_focus_lbl: "Focus:",
    expert_focus_desc: "Early/Late Blight, Bacterial Wilt & Fungicide Programs",
    expert_stage_mod: "Moderate Stage",
    expert_stage_obj_default: "Halt active fungal mycelial penetration and arrest lesion expansion.",
    expert_stage_bio_lbl: "Stage Bio-Control:",
    loading_protocol: "Loading protocol...",
    expert_stage_chem_lbl: "Stage Chemical & Exact Dosage:",
    loading_chemical: "Loading chemical...",
    expert_stage_cult_lbl: "Cultural Sanitation & Timing:",
    loading_timing: "Loading timing...",
    expert_chat_empty_prompt: "Select your plant and submit a case to receive a comprehensive, stage-tailored clinical treatment recommendation directly from our verified university crop specialist.",
    expert_q_rain: "🌧️ Rain after spray?",
    expert_q_dosage: "🧪 Exact dosage per liter?",
    expert_q_organic: "🌿 Organic alternative?",
    expert_q_mix: "🌾 Mix with fertilizers?",

    // Common
    modal_loading_addr: "Loading address...",
    switch_btn: "Switch",
    expert_badge: "Expert",

    dash_alerts_loading: "Loading active alerts...",
    confidence_label: "Confidence:",
    sat_loading_text: "Acquiring optical satellite tile from ESRI World Imagery & calculating Green Leaf Index (GLI)...",
    pathogen_label: "Pathogen:",
    affected_area_label: "Affected Leaf Area:",
    isolated_leaf_label: "Isolated Leaf (Only)",
    lesion_segmentation_label: "Lesion Segmentation",
    mkt_decision_default: "Wait and Sell (Hold)",
    mkt_decision_reason_default: "Price trajectory indicates strong upward momentum over the next 10 days. Holding stock will maximize revenue.",
    stores_location_detecting: "Detecting your location…",
    history_loading: "Loading history..."
  },

  kn: {
    app_title: "TRCEF – ಕೃಷಿ AI ಬೆಳೆ ಆರೋಗ್ಯ ಮತ್ತು ಮಾರುಕಟ್ಟೆ ಮುನ್ಸೂಚನೆ",
    brand_sub: "ಕೃಷಿ AI ತಂತ್ರಜ್ಞಾನ",
    nav_dashboard: "ಮುಖಪುಟ",
    nav_satellite: "ಉಪಗ್ರಹ ಕ್ಷೇತ್ರ ವಿಶ್ಲೇಷಣೆ",
    nav_camera: "ಲೈವ್ ಎಲೆ ಸ್ಕ್ಯಾನರ್",
    nav_market: "ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಮುನ್ಸೂಚನೆ",
    nav_stores: "ಕೃಷಿ ಮಳಿಗೆಗಳು",
    nav_expert: "ತಜ್ಞರ ಸಲಹೆ",
    nav_history: "ಕ್ಷೇತ್ರ ಇತಿಹಾಸ",

    // Banner
    banner_desc: "ಉಪಗ್ರಹ ಆಧಾರಿತ ಬೆಳೆ ಆರೋಗ್ಯ ಪರಿಶೀಲನೆ, ನೈಜ ಸಮಯದ ಎಲೆ ರೋಗ ಪತ್ತೆ, ಜೈವಿಕ ಅಪಾಯ ಮಾದರಿ ಮತ್ತು ಮಂಡಿ ಬೆಲೆ ಮುನ್ಸೂಚನೆ.",
    btn_scan_leaf: "ಎಲೆ ಸ್ಕ್ಯಾನ್ ಮಾಡಿ",
    btn_view_field: "ಕ್ಷೇತ್ರ ವೀಕ್ಷಿಸಿ",

    // Weather & GPS
    weather_title: "ಹವಾಮಾನ ಮಾಹಿತಿ ಮತ್ತು ರೋಗದ ಅಪಾಯ",
    weather_temp: "ತಾಪಮಾನ",
    weather_humidity: "ತೇವಾಂಶ",
    weather_condition: "ಹವಾಮಾನ ಸ್ಥಿತಿ",
    weather_wind: "ಗಾಳಿಯ ವೇಗ",
    weather_risk_level: "ರೋಗದ ಅಪಾಯದ ಮಟ್ಟ",
    btn_accurate_gps: "ನಿಖರವಾದ ಜಿಪಿಎಸ್",
    btn_pin_exact: "ನಿಖರ ಸ್ಥಳ ಗುರುತಿಸಿ",
    weather_pathogen_title: "ಜೈವಿಕ ರೋಗಾಣು ಸೂಕ್ಷ್ಮತೆ",
    weather_preventive_action: "ಮುನ್ನೆಚ್ಚರಿಕೆ ಕ್ರಮ:",

    // Dashboard Workflows
    wf_sat_title: "ಉಪಗ್ರಹ ಕ್ಷೇತ್ರ ಗ್ರಿಡ್",
    wf_sat_desc: "ಇಎಸ್‌ಆರ್‌ಐ ವರ್ಲ್ಡ್ ಇಮೇಜರಿ (ಜಿಎಲ್‌ಐ) ಆಪ್ಟಿಕಲ್ ಹಸಿರು ಮ್ಯಾಪಿಂಗ್ ಮೂಲಕ ಬೆಳೆ ಮೇಲ್ಛಾವಣಿ ವಿಶ್ಲೇಷಿಸಿ.",
    wf_cam_title: "ಲೈವ್ ಎಲೆ ಎಐ ಕ್ಯಾಮೆರಾ",
    wf_cam_desc: "ಎರಡು ಹಂತದ ಎಐ ಮೂಲಕ ನೈಜ ಸಮಯದಲ್ಲಿ ಎಲೆ ರೋಗಗಳನ್ನು ತಕ್ಷಣ ಪತ್ತೆಹಚ್ಚಿ.",
    wf_mkt_title: "ಮಾರಾಟ / ಕಾಯುವಿಕೆ ಸಲಹೆ",
    wf_mkt_desc: "೩, ೭ ಮತ್ತು ೧೦ ದಿನಗಳ ಮಾರುಕಟ್ಟೆ ದರ ಮುನ್ಸೂಚನೆಯೊಂದಿಗೆ ಆದಾಯ ಹೆಚ್ಚಿಸಿಕೊಳ್ಳಿ.",

    // Dashboard Market & Right Column
    dash_mkt_title: "ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಕ್ಷಣಚಿತ್ರ",
    dash_mkt_live: "ವರದಿಯಾದ ದರಗಳು",
    dash_mkt_action: "ಎಐ ಸುಗ್ಗಿಯ ನಿರ್ಧಾರ:",
    dash_mkt_btn: "ಬೆಳೆ ಮುನ್ಸೂಚನೆ ಮತ್ತು ೧೦ ದಿನಗಳ ಚಾರ್ಟ್ ವೀಕ್ಷಿಸಿ",
    dash_alerts_title: "ಸಕ್ರಿಯ ಕೃಷಿ ಎಚ್ಚರಿಕೆಗಳು",
    dash_alerts_history: "ಪೂರ್ಣ ಕೃಷಿ ಇತಿಹಾಸ ವೀಕ್ಷಿಸಿ",
    dash_recent_title: "ಇತ್ತೀಚಿನ ಸಸ್ಯ ಆರೋಗ್ಯ ಸ್ಕ್ಯಾನ್",
    dash_helpline_title: "ಕಿಸಾನ್ ಕಾಲ್ ಸೆಂಟರ್ (ಶುಲ್ಕರಹಿತ)",

    // Satellite Pane
    sat_title: "ಉಪಗ್ರಹ ಆಧಾರಿತ ಬೆಳೆ ಹಸಿರು ಪರಿಶೀಲನೆ",
    sat_subtitle: "ಇಎಸ್‌ಆರ್‌ಐ ವರ್ಲ್ಡ್ ಇಮೇಜರಿ ಮೂಲಕ ಆಪ್ಟಿಕಲ್ ಹಸಿರು ಮ್ಯಾಪಿಂಗ್ (ಜಿಎಲ್‌ಐ)",
    sat_location_btn: "ನನ್ನ ಜಿಪಿಎಸ್ ಸ್ಥಳ ಬಳಸಿ",
    sat_analyze_btn: "ಉಪಗ್ರಹ ಮಾಹಿತಿ ಪಡೆಯಿರಿ",
    sat_step1: "೧. ನಕ್ಷೆಯಲ್ಲಿ ಕ್ಷೇತ್ರದ ಸ್ಥಳ ಆಯ್ಕೆಮಾಡಿ",
    sat_lat: "ಅಕ್ಷಾಂಶ",
    sat_lon: "ರೇಖಾಂಶ",
    sat_update_map: "ನಕ್ಷೆಯಲ್ಲಿ ಸ್ಥಳ ನವೀಕರಿಸಿ",
    sat_field_name: "ಕ್ಷೇತ್ರದ ಹೆಸರು",
    sat_target_crop: "ಉದ್ದೇಶಿತ ಬೆಳೆ",
    sat_scan_btn: "ಉಪಗ್ರಹ ಸ್ಕ್ಯಾನ್ ಮತ್ತು ಬೆಳೆ ಪರಿಶೀಲನೆ",
    sat_no_veg_title: "ಗುರುತಿಸಿದ ಸ್ಥಳದಲ್ಲಿ ಯಾವುದೇ ಬೆಳೆ ಕಂಡುಬಂದಿಲ್ಲ",
    sat_no_veg_reason: "ಆಯ್ಕೆಮಾಡಿದ ನಿರ್ದೇಶಾಂಕಗಳಲ್ಲಿ ಯಾವುದೇ ಸಸ್ಯವರ್ಗ ಅಥವಾ ಕೃಷಿ ಬೆಳೆ ಕಂಡುಬಂದಿಲ್ಲ.",
    sat_grid_rule_title: "ಗ್ರಿಡ್ ನಿಯಮ:",
    sat_grid_rule: "ಗ್ರಿಡ್ ನಿಯಮ: ನಕ್ಷೆಯ ಗುರುತಿನ ಕೆಳಗೆ ನೈಜ ಕೃಷಿ ಬೆಳೆ ಇದ್ದಾಗ ಮಾತ್ರ ೪x೪ ಗ್ರಿಡ್ ನಕ್ಷೆಯನ್ನು ರಚಿಸಲಾಗುತ್ತದೆ.",
    sat_reset_farm: "ಕೃಷಿ ಜಮೀನಿಗೆ ಮರುಹೊಂದಿಸಿ",
    sat_meta_title: "🛰️ ಉಪಗ್ರಹ ಚಿತ್ರದ ಮೆಟಾಡೇಟಾ",
    sat_suitable: "ಐತಿಹಾಸಿಕ ಆರ್‌ಜಿಬಿ ಸಂಯೋಜನೆ",
    sat_provider_label: "ಒದಗಿಸುವವರು:",
    sat_date_label: "ಚಿತ್ರ ತೆಗೆದ ದಿನಾಂಕ:",
    sat_sensor_label: "ಸಂವೇದಕ / ಮೂಲ:",
    sat_resolution_label: "ನೆಲದ ರೆಸಲ್ಯೂಶನ್:",
    sat_cloud_label: "ಮೋಡದ ಪ್ರಮಾಣ:",
    sat_coords_label: "ನಿರ್ದೇಶಾಂಕಗಳು:",
    sat_source_label: "ಮೂಲ ಉಲ್ಲೇಖ:",
    sat_heatmap_title: "ಜಿಎಲ್‌ಐ ಬೆಳೆ ಹಸಿರು ಶಾಖ ನಕ್ಷೆ",
    sat_healthy: "ಹೆಚ್ಚಿನ ಹಸಿರು (ಹ್ಯೂರಿಸ್ಟಿಕ್)",
    sat_moderate: "ಮಧ್ಯಮ ಹಸಿರು (ಹ್ಯೂರಿಸ್ಟಿಕ್)",
    sat_high_stress: "ಕಡಿಮೆ ಹಸಿರು / ಸಸ್ಯರಹಿತ (ಹ್ಯೂರಿಸ್ಟಿಕ್)",
    sat_metrics_title: "ಬೆಳೆ ಮೇಲ್ಛಾವಣಿ ಹಸಿರು ಅಂಕಿಅಂಶಗಳು",
    sat_score_label: "ಒಟ್ಟಾರೆ ಬೆಳೆ ಹಸಿರು ಅಂಕ (ಆರ್‌ಜಿಬಿ ಹ್ಯೂರಿಸ್ಟಿಕ್):",
    sat_mean_label: "ಸರಾಸರಿ ಜಿಎಲ್‌ಐ (ಗ್ರೀನ್ ಲೀಫ್ ಇಂಡೆಕ್ಸ್):",
    sat_healthy_area_label: "ಹೆಚ್ಚಿನ ಹಸಿರು ಪ್ರದೇಶ (ಆರ್‌ಜಿಬಿ ಹ್ಯೂರಿಸ್ಟಿಕ್):",
    sat_anomaly_label: "ಕಡಿಮೆ ಹಸಿರು / ಸಸ್ಯರಹಿತ ಪ್ರದೇಶ (ಆರ್‌ಜಿಬಿ ಹ್ಯೂರಿಸ್ಟಿಕ್):",
    sat_grid_instruction: "ನಿರ್ದೇಶಾಂಕದ ಸುತ್ತಲಿನ ಅಂದಾಜು ೪x೪ ಮಾದರಿ ಪ್ರದೇಶ (ಸರ್ವೆ ಮಾಡಿದ ಗಡಿಯಲ್ಲ). ವಾಸ್ತವಿಕ ರೋಗನಿರ್ಣಯಕ್ಕಾಗಿ ಎಲೆಗಳನ್ನು ನೇರವಾಗಿ ಪರಿಶೀಲಿಸಿ:",
    sat_matrix_title: "ಕ್ಷೇತ್ರ ಗ್ರಿಡ್ ಮ್ಯಾಟ್ರಿಕ್ಸ್ (A1 - D4)",
    sat_proceed_cam: "ಈ ಗ್ರಿಡ್‌ಗಾಗಿ ಲೈವ್ ಎಲೆ ಸ್ಕ್ಯಾನರ್‌ಗೆ ಮುಂದುವರಿಯಿರಿ",

    // Camera Pane
    cam_title: "ನೈಜ-ಸಮಯದ ಎಲೆ ರೋಗ ಪತ್ತೆ ಕ್ಯಾಮೆರಾ",
    cam_subtitle: "ಎಐ ಮೂಲಕ ಬೆಳೆ ಗುರುತಿಸುವಿಕೆ, ರೋಗ ಪತ್ತೆ ಮತ್ತು ತೀವ್ರತೆಯ ಅಂದಾಜು",
    cam_crop_mode: "ಬೆಳೆ ವಿಧಾನ (ನಿಖರ ರೋಗನಿರ್ಣಯಕ್ಕಾಗಿ):",
    cam_upload_banner: "ವೆಬ್‌ಕ್ಯಾಮ್ ಇಲ್ಲವೇ? ಬದಲಿಗೆ ಎಲೆಯ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ:",
    cam_upload_sub: "ನಿಮ್ಮ ಫೋನ್ ಅಥವಾ ಕಂಪ್ಯೂಟರ್‌ನಿಂದ ಫೋಟೋ ಆಯ್ಕೆಮಾಡಿ — ಲೈವ್ ಸ್ಕ್ಯಾನ್‌ನಂತೆಯೇ ಕಾರ್ಯನಿರ್ವಹಿಸುತ್ತದೆ.",
    cam_upload_btn: "ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ",
    cam_hud_instruction: "ಹಸಿರು ಚೌಕಟ್ಟಿನೊಳಗೆ ಎಲೆಯನ್ನು ಇರಿಸಿ",
    cam_start_btn: "ಕ್ಯಾಮೆರಾ ಪ್ರಾರಂಭಿಸಿ",
    cam_switch_btn: "ಕ್ಯಾಮೆರಾ ಬದಲಿಸಿ",
    cam_stop_btn: "ಕ್ಯಾಮೆರಾ ನಿಲ್ಲಿಸಿ",
    cam_scan_btn: "ಎಲೆಯನ್ನು ಸ್ಕ್ಯಾನ್ ಮಾಡಿ",
    cam_identifying: "ಎಲೆಯ ಚಿತ್ರವನ್ನು ವಿಶ್ಲೇಷಿಸಿ ರೋಗ ಪತ್ತೆಹಚ್ಚಲಾಗುತ್ತಿದೆ...",
    cam_report_title: "🌿 ಎಐ ರೋಗನಿರ್ಣಯ ವರದಿ",
    cam_crop_label: "ಗುರುತಿಸಲಾದ ಬೆಳೆ",
    cam_disease_label: "ಪತ್ತೆಯಾದ ರೋಗ",
    cam_confidence_label: "ಎಐ ಖಚಿತತೆ",
    cam_severity_label: "ರೋಗದ ತೀವ್ರತೆ",
    cam_area_label: "ಬಾಧಿತ ಎಲೆಯ ಭಾಗ",
    cam_treat_title: "🌱 ಸಂಯೋಜಿತ ಕೀಟ ನಿರ್ವಹಣಾ ವಿಧಾನ (IPM)",
    cam_organic: "ಸಾವಯವ / ಜೈವಿಕ ನಿಯಂತ್ರಣ:",
    cam_chemical: "ರಾಸಾಯನಿಕ ಚಿಕಿತ್ಸೆ ಮತ್ತು ಪ್ರಮಾಣ:",
    cam_dosage_guide: "ಶಿಫಾರಸು ಮಾಡಿದ ಕೀಟನಾಶಕ ಬೆರೆಸುವುದು ಮತ್ತು ಸಿಂಪಡಿಸುವ ವಿಧಾನ:",
    cam_cultural: "ಪೂರ್ವಭಾವಿ ಕೃಷಿ ಮುನ್ನೆಚ್ಚರಿಕೆ:",
    cam_safety: "ಸಿಂಪಡಣೆ ವೇಳಾಪಟ್ಟಿ ಮತ್ತು ಸುರಕ್ಷತೆ:",
    cam_save_scan_btn: "ದಾಖಲೆಯನ್ನು ಉಳಿಸಿ",
    cam_consult_expert_btn: "ತಜ್ಞರೊಂದಿಗೆ ವರದಿ ಹಂಚಿಕೊಳ್ಳಿ",

    // Market Pane
    market_title: "ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಮುನ್ಸೂಚನೆ ಮತ್ತು ಮಾರಾಟ ಸಲಹೆ",
    market_subtitle: "೩, ೭ ಮತ್ತು ೧೦ ದಿನಗಳ ಭವಿಷ್ಯದ ಬೆಲೆ ಮತ್ತು ಮಾರಾಟ/ಕಾಯುವಿಕೆ ಸಲಹೆ",
    market_crop_select: "ಬೆಳೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ:",
    market_advisory_badge: "ಎಐ ಆರ್ಥಿಕ ಸಲಹೆ",
    market_verified_badge: "ಪರಿಶೀಲಿಸಿದ AGMARKNET ಡೇಟಾ (ನೈಜ)",
    market_current_price: "ಇಂದಿನ ಮಾರುಕಟ್ಟೆ ಬೆಲೆ",
    market_forecast_3d: "೩-ದಿನಗಳ ಮುನ್ಸೂಚನೆ",
    market_forecast_7d: "೭-ದಿನಗಳ ಮುನ್ಸೂಚನೆ",
    market_forecast_10d: "೧೦-ದಿನಗಳ ಮುನ್ಸೂಚನೆ",
    market_chart_title: "ಬೆಲೆ ಪ್ರವೃತ್ತಿ (೧೪ ದಿನಗಳ ಇತಿಹಾಸ ಮತ್ತು ೧೦ ದಿನಗಳ ಮುನ್ಸೂಚನೆ)",
    market_chart_suffix: "ಬೆಲೆ ಪ್ರವೃತ್ತಿ (೧೪ ದಿನಗಳ ಇತಿಹಾಸ ಮತ್ತು ೧೦ ದಿನಗಳ ಮುನ್ಸೂಚನೆ)",

    // Stores Pane
    stores_title: "ಹತ್ತಿರದ ಕೃಷಿ ಸೇವಾ ಕೇಂದ್ರಗಳು ಮತ್ತು ಅಂಗಡಿಗಳು",
    stores_subtitle: "ನಿಮ್ಮ ಸ್ಥಳದ ಹತ್ತಿರವಿರುವ ಪ್ರಮಾಣೀಕೃತ ರಸಗೊಬ್ಬರ ಮತ್ತು ಕೀಟನಾಶಕ ಮಳಿಗೆಗಳು",
    stores_find_btn: "ನನ್ನ ಹತ್ತಿರದ ಮಳಿಗೆಗಳನ್ನು ಹುಡುಕಿ",

    // Expert Consultation Pane
    expert_title: "ಕೃಷಿ ತಜ್ಞರ ನೇರ ಸಮಾಲೋಚನೆ",
    expert_subtitle: "ಪ್ರತಿ ಬೆಳೆಗೆ ಮೀಸಲಾದ ರೋಗಶಾಸ್ತ್ರಜ್ಞರು ಮತ್ತು ಹಂತವಾರು ಪರಿಹಾರಗಳು",
    expert_view_all: "ಎಲ್ಲಾ ೯ ಸಸ್ಯ ತಜ್ಞರನ್ನು ವೀಕ್ಷಿಸಿ",
    expert_dir_title: "ಮೀಸಲಾದ ಸಸ್ಯ ತಜ್ಞರ ಪಟ್ಟಿ:",
    expert_submit_box_title: "ಮೀಸಲಾದ ತಜ್ಞರಿಗೆ ಕೇಸ್ ಸಲ್ಲಿಸಿ",
    expert_plant_label: "೧. ಸಸ್ಯ / ಬೆಳೆ ಆಯ್ಕೆಮಾಡಿ",
    expert_stage_label: "೨. ರೋಗದ ತೀವ್ರತೆಯ ಹಂತ",
    expert_title_label: "ಸಮಸ್ಯೆಯ ಶೀರ್ಷಿಕೆ",
    expert_desc_label: "ರೈತರ ವಿವರಣೆ ಮತ್ತು ಲಕ್ಷಣಗಳು",
    expert_submit_btn: "ವರದಿಯನ್ನು ತಜ್ಞರಿಗೆ ಕಳುಹಿಸಿ",
    expert_protocol_title: "ತಜ್ಞರ ಹಂತವಾರು ಚಿಕಿತ್ಸಾ ಪ್ರೋಟೋಕಾಲ್",
    expert_chat_title: "ತಜ್ಞರ ಸಮಾಲೋಚನೆ",
    expert_chat_sub: "ಕೃಷಿ ವಿಸ್ತರಣಾ ಇಲಾಖೆಯೊಂದಿಗೆ ನೇರ ಸಂಪರ್ಕ",
    expert_live_thread: "ಲೈವ್ ಸಮಾಲೋಚನಾ ಸಂವಾದ",
    expert_quick_q: "ತಜ್ಞರನ್ನು ಕೇಳಲು ತ್ವರಿತ ಪ್ರಶ್ನೆಗಳು:",
    expert_send_btn: "ಕಳುಹಿಸಿ",

    // History Pane
    history_title: "ರೈತರ ರೋಗ ಸ್ಕ್ಯಾನ್ ಮತ್ತು ಕ್ಷೇತ್ರ ಇತಿಹಾಸ",
    history_subtitle: "ಎಲೆ ಸ್ಕ್ಯಾನ್‌ಗಳು, ತೀವ್ರತೆ ಮತ್ತು ಕೈಗೊಂಡ ಕ್ರಮಗಳ ದಿನಚರಿ",
    history_col_crop: "ಬೆಳೆ",
    history_col_disease: "ಪತ್ತೆಯಾದ ರೋಗ",
    history_col_severity: "ತೀವ್ರತೆ",
    history_col_conf: "ಖಚಿತತೆ",
    history_col_area: "ಬಾಧಿತ ಪ್ರದೇಶ",
    history_col_date: "ದಿನಾಂಕ ಮತ್ತು ಸಮಯ",

    // Modals
    modal_exact_title: "ನಿಖರವಾದ ಕೃಷಿ ಸ್ಥಳವನ್ನು ನಿಗದಿಪಡಿಸಿ",
    modal_exact_desc: "ನಿಖರವಾದ ಹವಾಮಾನ ಮತ್ತು ಬೆಳೆ ಅಪಾಯದ ವಿವರ ಪಡೆಯಲು ನಿಮ್ಮ ಗ್ರಾಮ, ತಾಲೂಕು ಹುಡುಕಿ ಅಥವಾ ನಕ್ಷೆಯ ಮೇಲೆ ಮಾರ್ಕರ್ ಇರಿಸಿ.",
    modal_exact_search_btn: "ಹುಡುಕಿ",
    modal_exact_live_btn: "ಲೈವ್ ಜಿಪಿಎಸ್",
    modal_exact_drag_tip: "💡 ನಿಮ್ಮ ನಿಖರವಾದ ಜಮೀನನ್ನು ಗುರುತಿಸಲು ಮಾರ್ಕರ್ ಎಳೆಯಿರಿ ಅಥವಾ ನಕ್ಷೆಯ ಮೇಲೆ ಕ್ಲಿಕ್ ಮಾಡಿ",
    modal_exact_spot_label: "ಆಯ್ಕೆಮಾಡಿದ ಸ್ಥಳ:",
    modal_exact_accuracy: "ಅತ್ಯಂತ ನಿಖರ ನಿರ್ದೇಶಾಂಕಗಳು",
    modal_exact_cancel: "ರದ್ದುಮಾಡಿ",
    modal_exact_apply: "ಅನ್ವಯಿಸಿ ಮತ್ತು ಸ್ಥಳ ಹೊಂದಿಸಿ",

    modal_prof_title: "ರೈತರ ಪ್ರೊಫೈಲ್ ಮತ್ತು ಖಾತೆ ನಿರ್ವಹಣೆ",
    modal_prof_tab_edit: "ಪ್ರೊಫೈಲ್ ವಿವರಗಳನ್ನು ತಿದ್ದಿ",
    modal_prof_tab_switch: "ಖಾತೆ ಬದಲಿಸಿ / ಲಾಗಿನ್",
    modal_prof_name: "ರೈತರ ಹೆಸರು",
    modal_prof_phone: "ಮೊಬೈಲ್ ಸಂಖ್ಯೆ",
    modal_prof_email: "ಇಮೇಲ್ ವಿಳಾಸ",
    modal_prof_location: "ಕೃಷಿ ಸ್ಥಳ / ಜಿಲ್ಲೆ",
    modal_prof_crop: "ಪ್ರಮುಖ ಬೆಳೆ",
    modal_prof_lang: "ಆದ್ಯತೆಯ ಭಾಷೆ",
    modal_prof_cancel: "ರದ್ದುಮಾಡಿ",
    modal_prof_save: "ಬದಲಾವಣೆಗಳನ್ನು ಉಳಿಸಿ",
    modal_login_heading: "ಮೊಬೈಲ್ / ಇಮೇಲ್ ಮೂಲಕ ಲಾಗಿನ್ ಅಥವಾ ನೋಂದಣಿ",
    modal_login_id_label: "ಮೊಬೈಲ್ ಸಂಖ್ಯೆ / ಇಮೇಲ್",
    modal_login_name_label: "ಪೂರ್ಣ ಹೆಸರು (ಹೊಸ ನೋಂದಣಿಗೆ)",
    modal_login_btn: "ಲಾಗಿನ್ / ಖಾತೆಗೆ ಪ್ರವೇಶಿಸಿ",
    modal_demo_heading: "ತ್ವರಿತ ಪ್ರೊಫೈಲ್ ಬದಲಾವಣೆ (ಡೆಮೊ)",
    modal_demo_sub: "ತಕ್ಷಣವೇ ಭಾಷೆ, ಸ್ಥಳ ಮತ್ತು ಖಾತೆ ಬದಲಾಯಿಸಲು ಕೆಳಗಿನ ಪ್ರೊಫೈಲ್ ಮೇಲೆ ಕ್ಲಿಕ್ ಮಾಡಿ:",

    // Camera Guide & Controls
    cam_guide_title: "ವೆಬ್‌ಕ್ಯಾಮ್ / ಕ್ಯಾಮೆರಾ ಪ್ರಾರಂಭಿಸುವುದು ಹೇಗೆ",
    cam_guide_step1: "ಕೆಳಗಿನ ವೆಬ್‌ಕ್ಯಾಮ್ / ಕ್ಯಾಮೆರಾ ಪ್ರಾರಂಭಿಸಿ ಬಟನ್ ಕ್ಲಿಕ್ ಮಾಡಿ.",
    cam_guide_step2: "ನಿಮ್ಮ ಬ್ರೌಸರ್ ಮೇಲ್ಭಾಗದಲ್ಲಿ ಪಾಪ್-ಅಪ್ ಸಂದೇಶವನ್ನು ತೋರಿಸುತ್ತದೆ: \"localhost wants to use your camera\"",
    cam_guide_step3: "ಅನುಮತಿಸಿ (Allow) ಕ್ಲಿಕ್ ಮಾಡಿ — ಕ್ಯಾಮೆರಾ ತಕ್ಷಣವೇ ಆನ್ ಆಗುತ್ತದೆ.",
    cam_guide_step4: "ನಂತರ ಕ್ಯಾಮೆರಾದ ಮುಂದೆ ಎಲೆಯನ್ನು ಹಿಡಿದು ಎಲೆ ಸ್ಕ್ಯಾನ್ ಮಾಡಿ ಒತ್ತಿರಿ.",
    cam_guide_privacy: "ಕ್ಯಾಮೆರಾವನ್ನು ಸ್ಥಳೀಯವಾಗಿ ಮಾತ್ರ ಬಳಸಲಾಗುತ್ತದೆ. ನೀವು ಇತಿಹಾಸಕ್ಕೆ ಉಳಿಸುವವರೆಗೆ ಯಾವುದೇ ವೀಡಿಯೊ ಅಥವಾ ಫೋಟೋ ಉಳಿಯುವುದಿಲ್ಲ.",
    cam_err_title: "ಕ್ಯಾಮೆರಾ ಪ್ರವೇಶ ನಿರ್ಬಂಧಿಸಲಾಗಿದೆ — ಪರಿಹರಿಸುವುದು ಹೇಗೆ:",
    cam_err_chrome: "Chrome / Edge: ವಿಳಾಸ ಪಟ್ಟಿಯಲ್ಲಿ ಲಾಕ್ ಐಕಾನ್ (🔒) ಕ್ಲಿಕ್ ಮಾಡಿ → Camera → Allow → ಪುಟವನ್ನು ಮರುಲೋಡ್ ಮಾಡಿ.",
    cam_err_firefox: "Firefox: ವಿಳಾಸ ಪಟ್ಟಿಯಲ್ಲಿ ಕ್ಯಾಮೆರಾ ಐಕಾನ್ ಕ್ಲಿಕ್ ಮಾಡಿ → Remove Block → ಪುಟವನ್ನು ಮರುಲೋಡ್ ಮಾಡಿ.",
    cam_err_busy: "ಕ್ಯಾಮೆರಾ ಕಾರ್ಯನಿರತವಾಗಿದೆಯೇ? Zoom, Teams ಮುಚ್ಚಿ ನಂತರ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
    cam_err_nowebcam: "ವೆಬ್‌ಕ್ಯಾಮ್ ಇಲ್ಲವೇ? ಮೇಲಿನ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಬಟನ್ ಬಳಸಿ.",
    cam_err_retry: "ಕ್ಯಾಮೆರಾವನ್ನು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ",
    cam_hud_align: "ಹಸಿರು ಚೌಕಟ್ಟಿನೊಳಗೆ ಬೆಳೆಯ ಎಲೆಯನ್ನು ಜೋಡಿಸಿ",
    cam_switch_btn: "ಕ್ಯಾಮೆರಾ ಬದಲಾಯಿಸಿ",
    cam_reticle_on: "ಎಲೆ ಫೋಕಸ್: ಆನ್",
    cam_reticle_off: "ಎಲೆ ಫೋಕಸ್: ಆಫ್",
    cam_autoscan_on: "ಸ್ವಯಂಚಾಲಿತ ಸ್ಕ್ಯಾನ್: ಆನ್ (2.5ಸೆ)",
    cam_autoscan_off: "ಸ್ವಯಂಚಾಲಿತ ಸ್ಕ್ಯಾನ್: ಆಫ್",
    cam_mixing_guide: "1. ದುರ್ಬಲೀಕರಣ ಮತ್ತು ಮಿಶ್ರಣ: ಶಿಫಾರಸು ಮಾಡಲಾದ ನಿಖರ ಕೀಟನಾಶಕದ ಪ್ರಮಾಣವನ್ನು 5 ಲೀಟರ್ ಶುದ್ಧ ನೀರಿನ ಬಕೆಟ್‌ನಲ್ಲಿ ಬೆರೆಸಿ ದ್ರಾವಣ ತಯಾರಿಸಿ, ನಂತರ ಮುಖ್ಯ ಸಿಂಪಡಣೆ ಟ್ಯಾಂಕ್‌ಗೆ ಸುರಿಯಿರಿ.\n2. ಅಂಟು ದ್ರಾವಣ: ಮಳೆಗೆ ತೊಳೆದು ಹೋಗುವುದನ್ನು ತಡೆಯಲು 0.5 ಮಿಲಿ/ಲೀಟರ್ ಅಂಟು (APSA-80 / Triton) ಬೆರೆಸಿ.\n3. ಸಿಂಪರಣೆ ವಿಧಾನ: 30-40 PSI ಒತ್ತಡದಲ್ಲಿ ಹಾಲೊ ಕೋನ್ ನಳಿಕೆ (Hollow Cone Nozzle) ಬಳಸಿ. ಎಲೆಗಳ ಹಿಂಭಾಗದಲ್ಲಿ ಬೀಜಕಗಳು ಅಡಗಿರುವ ಸ್ಥಳಗಳಿಗೆ ಸಮಗ್ರವಾಗಿ ಸಿಂಪಡಿಸಿ.\n4. ಸೂಕ್ತ ಸಮಯ: ಮುಂಜಾನೆ (ಬೆಳಿಗ್ಗೆ 6:00 - 8:30) ಅಥವಾ ಸಂಜೆ (4:30 - 6:30) ಸಿಂಪಡಿಸಿ. ಮಧ್ಯಾಹ್ನದ ಬಿಸಿಲಿನಲ್ಲಿ (>32°C) ಸಿಂಪಡಿಸಬೇಡಿ.\n5. ಸುರಕ್ಷತಾ ಕ್ರಮ: ಮಾಸ್ಕ್, ಕೈಗವಸು ಮತ್ತು ರಕ್ಷಣಾತ್ಮಕ ಕನ್ನಡಕ ಧರಿಸಿ. ಕೊಯ್ಲಿಗೆ ಮುಂಚಿನ 7-10 ದಿನಗಳ ಅವಧಿಯನ್ನು (PHI) ಪಾಲಿಸಿ.",

    // Market Advisory
    market_decision_default: "ಕಾಯಿರಿ ಮತ್ತು ನಂತರ ಮಾರಿ (ಹೋಲ್ಡ್)",
    market_decision_reason_default: "ಮುಂದಿನ 10 ದಿನಗಳಲ್ಲಿ ಬೆಲೆಗಳು ಗಣನೀಯವಾಗಿ ಏರಿಕೆಯಾಗುವ ಪ್ರವೃತ್ತಿ ಇದೆ. ದಾಸ್ತಾನು ಇಟ್ಟುಕೊಳ್ಳುವುದರಿಂದ ಹೆಚ್ಚಿನ ಆದಾಯ ದೊರೆಯುತ್ತದೆ.",
    market_chart_suffix: "ಬೆಲೆ ಪಥ (14-ದಿನಗಳ ಇತಿಹಾಸ ಮತ್ತು 10-ದಿನಗಳ ಮುನ್ಸೂಚನೆ)",
    market_chart_sub: "ದೈನಂದಿನ ಎಪಿಎಂಸಿ ಮಂಡಿ ಮಾದರಿ ಬೆಲೆಗಳು ಮತ್ತು 95% ವಿಶ್ವಾಸಾರ್ಹತೆಯ ಮಧ್ಯಂತರಗಳನ್ನು ಪ್ರತಿನಿಧಿಸುತ್ತದೆ.",

    // Crops
    crop_tomato: "ಟೊಮೆಟೊ",
    crop_potato: "ಆಲೂಗಡ್ಡೆ",
    crop_corn: "ಜೋಳ (ಮೆಕ್ಕೆಜೋಳ)",
    crop_rice: "ಭತ್ತ",
    crop_wheat: "ಗೋಧಿ",
    crop_pepper: "ದಪ್ಪ ಮೆಣಸಿನಕಾಯಿ",
    crop_cotton: "ಹತ್ತಿ",
    crop_apple: "ಸೇಬು",
    crop_grape: "ದ್ರಾಕ್ಷಿ",

    // Specialists
    spec_uas_sol: "ಯುಎಎಸ್ ಬೆಂಗಳೂರು • ಸೋಲನೇಸಿಯಸ್ ಅಂಗಮಾರಿ ತಜ್ಞರು",
    spec_cpri_tuber: "ಸಿಪಿಆರ್‌ಐ ಶಿಮ್ಲಾ • ಗೆಡ್ಡೆ ಮತ್ತು ತಡವಾದ ಅಂಗಮಾರಿ ತಜ್ಞರು",
    spec_uas_cereal: "ಯುಎಎಸ್ ಧಾರವಾಡ • ಧಾನ್ಯಗಳ ತುಕ್ಕು ಮತ್ತು ಅಂಗಮಾರಿ ತಜ್ಞರು",
    spec_nrri_blast: "ಎನ್‌ಆರ್‌ಆರ್‌ಐ ಮತ್ತು ಮಂಡ್ಯ ವಿಸಿ ಫಾರ್ಮ್ • ಭತ್ತದ ಬೆಂಕಿ ರೋಗ ತಜ್ಞರು",
    spec_pau_stripe: "ಪಿಎಯು ಲುಧಿಯಾನ • ಪಟ್ಟೆ ತುಕ್ಕು ಮತ್ತು ಧಾನ್ಯ ರೋಗಶಾಸ್ತ್ರಜ್ಞರು",
    spec_iihr_capsicum: "ಐಐಎಚ್‌ಆರ್ ಬೆಂಗಳೂರು • ಕ್ಯಾಪ್ಸಿಕಂ ಬ್ಯಾಕ್ಟೀರಿಯಾ ಕಲೆ ರೋಗ ತಜ್ಞರು",
    spec_cicr_foliar: "ಸಿಐಸಿಆರ್ ನಾಗ್ಪುರ • ಹತ್ತಿ ಎಲೆ ಮತ್ತು ಕಾಯಿ ಕೊಳೆ ರೋಗ ತಜ್ಞರು",
    spec_uhf_scab: "ಯುಎಚ್‌ಎಫ್ ನೌನಿ-ಸೋಲನ್ • ಸೇಬಿನ ಸ್ಕ್ಯಾಬ್ ತಜ್ಞರು",
    spec_nrcg_mildew: "ಎನ್‌ಆರ್‌ಸಿಜಿ ಪುಣೆ • ದ್ರಾಕ್ಷಿ ಬೂದಿ ರೋಗ ತಜ್ಞರು",
    spec_all_crops: "ವಿಸ್ತರಣಾ ತಜ್ಞರು • ಎಲ್ಲಾ ಬೆಳೆಗಳು",

    // Expert Spotlight & Protocols
    expert_rating_badge: "⭐ 4.9 ಪರಿಶೀಲಿತ ತಜ್ಞರು",
    expert_title_sol: "ಹಿರಿಯ ಸೋಲನೇಸಿಯಸ್ ಬೆಳೆ ರೋಗಶಾಸ್ತ್ರಜ್ಞರು",
    expert_inst_uas: "ಕೃಷಿ ವಿಜ್ಞಾನಗಳ ವಿಶ್ವವಿದ್ಯಾಲಯ (UAS), ಬೆಂಗಳೂರು",
    expert_focus_lbl: "ವಿಶೇಷತೆ:",
    expert_focus_desc: "ಆರಂಭಿಕ/ತಡವಾದ ಅಂಗಮಾರಿ, ಬ್ಯಾಕ್ಟೀರಿಯಾ ಸೊರಗು ರೋಗ ಮತ್ತು ಶಿಲೀಂಧ್ರನಾಶಕ ಕಾರ್ಯಕ್ರಮಗಳು",
    expert_stage_mod: "ಮಧ್ಯಮ ಹಂತ",
    expert_stage_obj_default: "ಶಿಲೀಂಧ್ರದ ಬೆಳವಣಿಗೆಯನ್ನು ತಡೆಯಿರಿ ಮತ್ತು ರೋಗ ಹರಡುವಿಕೆಯನ್ನು ನಿಯಂತ್ರಿಸಿ.",
    expert_stage_bio_lbl: "ಹಂತವಾರು ಜೈವಿಕ ನಿಯಂತ್ರಣ:",
    loading_protocol: "ಶಿಷ್ಟಾಚಾರ ಲೋಡ್ ಆಗುತ್ತಿದೆ...",
    expert_stage_chem_lbl: "ಹಂತವಾರು ರಾಸಾಯನಿಕ ಮತ್ತು ನಿಖರ ಪ್ರಮಾಣ:",
    loading_chemical: "ಔಷಧಿ ವಿವರ ಲೋಡ್ ಆಗುತ್ತಿದೆ...",
    expert_stage_cult_lbl: "ಕೃಷಿ ನೈರ್ಮಲ್ಯ ಮತ್ತು ಸಿಂಪಡಣೆ ಸಮಯ:",
    loading_timing: "ಸಮಯ ಲೋಡ್ ಆಗುತ್ತಿದೆ...",
    expert_chat_empty_prompt: "ನಮ್ಮ ಪರಿಶೀಲಿತ ಕೃಷಿ ವಿಶ್ವವಿದ್ಯಾಲಯದ ತಜ್ಞರಿಂದ ಸಮಗ್ರ ಹಂತವಾರು ಚಿಕಿತ್ಸಾ ಶಿಫಾರಸು ಪಡೆಯಲು ನಿಮ್ಮ ಬೆಳೆ ಆಯ್ಕೆಮಾಡಿ ಮತ್ತು ಕೇಸ್ ಸಲ್ಲಿಸಿ.",
    expert_q_rain: "🌧️ ಸಿಂಪಡಿಸಿದ ನಂತರ ಮಳೆ ಬಂದರೆ?",
    expert_q_dosage: "🧪 ಪ್ರತಿ ಲೀಟರ್‌ಗೆ ನಿಖರ ಪ್ರಮಾಣ ಎಷ್ಟು?",
    expert_q_organic: "🌿 ಸಾವಯವ ಪರ್ಯಾಯ ಔಷಧವಿದೆಯೇ?",
    expert_q_mix: "🌾 ರಸಗೊಬ್ಬರಗಳ ಜೊತೆ ಬೆರೆಸಬಹುದೇ?",

    // Common
    modal_loading_addr: "ವಿಳಾಸವನ್ನು ಲೋಡ್ ಮಾಡಲಾಗುತ್ತಿದೆ...",
    switch_btn: "ಬದಲಾಯಿಸಿ",
    expert_badge: "ತಜ್ಞ",

    dash_alerts_loading: "ಸಕ್ರಿಯ ಎಚ್ಚರಿಕೆಗಳನ್ನು ಲೋಡ್ ಮಾಡಲಾಗುತ್ತಿದೆ...",
    confidence_label: "ಖಚಿತತೆ:",
    sat_loading_text: "ಸೆಂಟಿನೆಲ್-೨ ಎಲ್೨ಎ ಉಪಗ್ರಹ ಸಂಪರ್ಕಿಸಲಾಗುತ್ತಿದೆ...",
    pathogen_label: "ರೋಗಕಾರಕ ಜೀವಿ:",
    affected_area_label: "ಬಾಧಿತ ಎಲೆ ಪ್ರದೇಶ:",
    isolated_leaf_label: "ಪ್ರತ್ಯೇಕಿಸಿದ ಎಲೆ (ಮಾತ್ರ)",
    lesion_segmentation_label: "ರೋಗದ ಕಲೆಗಳ ವಿಭಜನೆ",
    mkt_decision_default: "ಕಾಯಿರಿ ಮತ್ತು ನಂತರ ಮಾರಿ (ಹೋಲ್ಡ್)",
    mkt_decision_reason_default: "ಮುಂದಿನ ೧೦ ದಿನಗಳಲ್ಲಿ ಬೆಲೆಗಳು ಗಣನೀಯವಾಗಿ ಏರಿಕೆಯಾಗುವ ಪ್ರವೃತ್ತಿ ಇದೆ. ದಾಸ್ತಾನು ಇಟ್ಟುಕೊಳ್ಳುವುದರಿಂದ ಹೆಚ್ಚಿನ ಆದಾಯ ದೊರೆಯುತ್ತದೆ.",
    stores_location_detecting: "ನಿಮ್ಮ ಸ್ಥಳವನ್ನು ಪತ್ತೆಮಾಡಲಾಗುತ್ತಿದೆ…",
    history_loading: "ಇತಿಹಾಸವನ್ನು ಲೋಡ್ ಮಾಡಲಾಗುತ್ತಿದೆ..."
  },

  hi: {
    app_title: "TRCEF – एआई स्मार्ट फसल स्वास्थ्य और बाजार पूर्वानुमान",
    brand_sub: "कृषि एआई तकनीक",
    nav_dashboard: "डैशबोर्ड",
    nav_satellite: "उपग्रह खेत विश्लेषण",
    nav_camera: "लाइव पत्ती स्कैनर",
    nav_market: "मंडी भाव पूर्वानुमान",
    nav_stores: "कृषि केंद्र एवं दुकानें",
    nav_expert: "विशेषज्ञ सलाह",
    nav_history: "खेत का इतिहास",

    // Banner
    banner_desc: "एकीकृत उपग्रह खेत निगरानी, रीयल-टाइम पत्ती रोग स्कैनिंग, जैविक रोग जोखिम और मंडी मूल्य पूर्वानुमान।",
    btn_scan_leaf: "पत्ती स्कैन करें",
    btn_view_field: "खेत देखें",

    // Weather & GPS
    weather_title: "मौसम जानकारी एवं रोग जोखिम",
    weather_temp: "तापमान",
    weather_humidity: "नमी / आर्द्रता",
    weather_condition: "मौसम की स्थिति",
    weather_wind: "हवा की गति",
    weather_risk_level: "रोग जोखिम स्तर",
    btn_accurate_gps: "सटीक जीपीएस",
    btn_pin_exact: "सटीक स्थान चुनें",
    weather_pathogen_title: "जैविक रोगजनक संवेदनशीलता",
    weather_preventive_action: "निवारक उपाय:",

    // Dashboard Workflows
    wf_sat_title: "उपग्रह खेत ग्रिड",
    wf_sat_desc: "ईएसआरआई वर्ल्ड इमेजरी (जीएलआई) ऑप्टिकल कैनोपी मैपिंग से फसल की दृश्य हरियाली जांचें।",
    wf_cam_title: "लाइव पत्ती एआई कैमरा",
    wf_cam_desc: "दो-चरणीय एआई के साथ रीयल-टाइम में पत्तियों को स्कैन करें और रोग पहचानें।",
    wf_mkt_title: "बिक्री / प्रतीक्षा सलाह",
    wf_mkt_desc: "3, 7 और 10 दिनों के बाजार मूल्य पूर्वानुमान से मुनाफा बढ़ाएँ।",

    // Dashboard Market & Right Column
    dash_mkt_title: "बाजार भाव झलक",
    dash_mkt_live: "दर्ज भाव",
    dash_mkt_action: "एआई फसल कटाई निर्णय:",
    dash_mkt_btn: "फसल पूर्वानुमान और 10-दिवसीय चार्ट खोलें",
    dash_alerts_title: "सक्रिय खेत चेतावनियाँ",
    dash_alerts_history: "पूरा खेत इतिहास देखें",
    dash_recent_title: "नवीनतम पौध स्वास्थ्य स्कैन",
    dash_helpline_title: "किसान कॉल सेंटर (टोल-फ्री)",

    // Satellite Pane
    sat_title: "उपग्रह आधारित फसल हरियाली निगरानी",
    sat_subtitle: "ईएसआरआई वर्ल्ड इमेजरी ऑप्टिकल आरजीबी कैनोपी मैपिंग (जीएलआई)",
    sat_location_btn: "मेरा जीपीएस स्थान उपयोग करें",
    sat_analyze_btn: "उपग्रह विश्लेषण प्राप्त करें",
    sat_step1: "1. नक्शे पर खेत का स्थान चुनें",
    sat_lat: "अक्षांश",
    sat_lon: "देशांतर",
    sat_update_map: "नक्शे पर स्थान अपडेट करें",
    sat_field_name: "खेत का नाम",
    sat_target_crop: "लक्षित फसल",
    sat_scan_btn: "उपग्रह स्कैन और फसल परीक्षण",
    sat_no_veg_title: "चिह्नित स्थान पर कोई फसल नहीं मिली",
    sat_no_veg_reason: "चयनित निर्देशांकों पर कोई प्रकाश-संश्लेषण वनस्पति या फसल नहीं पाई गई।",
    sat_grid_rule_title: "ग्रिड नियम:",
    sat_grid_rule: "ग्रिड नियम: 4x4 ग्रिड नक्शा केवल तभी बनता है जब मार्कर के नीचे वास्तविक फसल मौजूद हो।",
    sat_reset_farm: "खेत के स्थान पर रीसेट करें",
    sat_meta_title: "🛰️ उपग्रह इमेजरी मेटाडेटा",
    sat_suitable: "ऐतिहासिक आरजीबी सम्मिश्रण",
    sat_provider_label: "उपग्रह प्रदाता:",
    sat_date_label: "छवि अधिग्रहण तिथि:",
    sat_sensor_label: "सेंसर / स्रोत:",
    sat_resolution_label: "जमीनी रिज़ॉल्यूशन:",
    sat_cloud_label: "बादल आवरण:",
    sat_coords_label: "निर्देशांक:",
    sat_source_label: "स्रोत संदर्भ:",
    sat_heatmap_title: "जीएलआई कैनोपी हरियाली हीटमैप",
    sat_healthy: "अधिक हरियाली (ह्यूरिस्टिक)",
    sat_moderate: "मध्यम हरियाली (ह्यूरिस्टिक)",
    sat_high_stress: "कम हरियाली / वनस्पति-रहित (ह्यूरिस्टिक)",
    sat_metrics_title: "कैनोपी हरियाली आँकड़े",
    sat_score_label: "कुल कैनोपी हरियाली स्कोर (आरजीबी ह्यूरिस्टिक):",
    sat_mean_label: "औसत जीएलआई (ग्रीन लीफ इंडेक्स):",
    sat_healthy_area_label: "अधिक हरियाली क्षेत्र (आरजीबी ह्यूरिस्टिक):",
    sat_anomaly_label: "कम हरियाली / वनस्पति-रहित क्षेत्र (आरजीबी ह्यूरिस्टिक):",
    sat_grid_instruction: "निर्देशांक के चारों ओर अनुमानित 4×4 नमूना क्षेत्र (सर्वेक्षित खेत की सीमा नहीं)। वास्तविक निदान के लिए पत्तियों का व्यक्तिगत निरीक्षण आवश्यक है:",
    sat_matrix_title: "खेत ग्रिड मैट्रिक्स (A1 - D4)",
    sat_proceed_cam: "इस ग्रिड के लिए लाइव पत्ती स्कैनर पर जाएँ",

    // Camera Pane
    cam_title: "रीयल-टाइम पत्ती रोग स्कैनर",
    cam_subtitle: "एआई द्वारा फसल पहचान, रोग निदान और गंभीरता का आकलन",
    cam_crop_mode: "फसल मोड (सटीक निदान के लिए):",
    cam_upload_banner: "वेबकैम नहीं है? पत्ती का फोटो अपलोड करें:",
    cam_upload_sub: "अपने फोन या कंप्यूटर से फोटो चुनें — लाइव स्कैन की तरह काम करता है।",
    cam_upload_btn: "फोटो अपलोड करें",
    cam_hud_instruction: "पत्ती को हरे फ्रेम के अंदर रखें",
    cam_start_btn: "कैमरा शुरू करें",
    cam_switch_btn: "कैमरा बदलें",
    cam_stop_btn: "कैमरा बंद करें",
    cam_scan_btn: "पत्ती स्कैन करें",
    cam_identifying: "पत्ती की आकृति विज्ञान और घाव रोग विज्ञान का विश्लेषण किया जा रहा है...",
    cam_report_title: "🌿 एआई निदान रिपोर्ट",
    cam_crop_label: "पहचाना गया पौधा",
    cam_disease_label: "पाया गया रोग",
    cam_confidence_label: "एआई सटीकता",
    cam_severity_label: "रोग की गंभीरता",
    cam_area_label: "प्रभावित पत्ती क्षेत्र",
    cam_treat_title: "🌱 अनुशंसित एकीकृत कीट प्रबंधन (IPM)",
    cam_organic: "जैविक / बायो-कंट्रोल उपचार:",
    cam_chemical: "रासायनिक उपचार और सटीक मात्रा:",
    cam_dosage_guide: "दवा घोलने और छिड़काव करने की विधि:",
    cam_cultural: "पारंपरिक कृषि सावधानियाँ:",
    cam_safety: "छिड़काव समय और सुरक्षा:",
    cam_save_scan_btn: "स्कैन सहेजें",
    cam_consult_expert_btn: "विशेषज्ञ से परामर्श करें",

    // Market Pane
    market_title: "बाजार भाव पूर्वानुमान एवं बिक्री सलाह",
    market_subtitle: "3, 7 और 10 दिनों का मूल्य पूर्वानुमान एवं बेचें/रुकें सलाह",
    market_crop_select: "फसल चुनें:",
    market_advisory_badge: "एआई आर्थिक सलाह",
    market_verified_badge: "सत्यापित AGMARKNET डेटा (वास्तविक)",
    market_current_price: "आज का बाजार भाव",
    market_forecast_3d: "3-दिवसीय पूर्वानुमान",
    market_forecast_7d: "7-दिवसीय पूर्वानुमान",
    market_forecast_10d: "10-दिवसीय पूर्वानुमान",
    market_chart_title: "मूल्य प्रक्षेपवक्र (14-दिन का इतिहास और 10-दिन का पूर्वानुमान)",
    market_chart_suffix: "मूल्य प्रक्षेपवक्र (14-दिन का इतिहास और 10-दिन का पूर्वानुमान)",

    // Stores Pane
    stores_title: "नजदीकी कृषि सेवा केंद्र एवं खाद-बीज भंडार",
    stores_subtitle: "अपने स्थान के पास सत्यापित उर्वरक, कीटनाशक एवं बीज विक्रेता खोजें",
    stores_find_btn: "मेरे नज़दीकी दुकानें खोजें",

    // Expert Consultation Pane
    expert_title: "कृषि वैज्ञानिक / विशेषज्ञ परामर्श",
    expert_subtitle: "प्रत्येक पौधे के लिए समर्पित रोग विशेषज्ञ और अवस्था-वार नुस्खे",
    expert_view_all: "सभी 9 पौधा विशेषज्ञों को देखें",
    expert_dir_title: "समर्पित पौध विशेषज्ञों की सूची:",
    expert_submit_box_title: "समर्पित विशेषज्ञ को केस भेजें",
    expert_plant_label: "1. पौधा / फसल चुनें",
    expert_stage_label: "2. रोग गंभीरता की अवस्था",
    expert_title_label: "समस्या का शीर्षक",
    expert_desc_label: "किसान का विवरण एवं लक्षण",
    expert_submit_btn: "केस रिपोर्ट विशेषज्ञ को भेजें",
    expert_protocol_title: "विशेषज्ञ का अवस्था-वार प्रोटोकॉल",
    expert_chat_title: "विशेषज्ञ परामर्श",
    expert_chat_sub: "कृषि विस्तार विभाग से सीधा संपर्क",
    expert_live_thread: "लाइव केस संवाद",
    expert_quick_q: "त्वरित विशेषज्ञ प्रश्न:",
    expert_send_btn: "भेजें",

    // History Pane
    history_title: "रोग स्कैन और खेत स्वास्थ्य इतिहास",
    history_subtitle: "पत्ती स्कैन, गंभीरता और किए गए उपायों का कालानुक्रमिक इतिहास",
    history_col_crop: "फसल",
    history_col_disease: "पाया गया रोग",
    history_col_severity: "गंभीरता",
    history_col_conf: "सटीकता",
    history_col_area: "प्रभावित क्षेत्र",
    history_col_date: "दिनांक एवं समय",

    // Modals
    modal_exact_title: "सटीक खेत स्थान चुनें",
    modal_exact_desc: "सटीक मौसम और फसल जोखिम आँकड़े प्राप्त करने के लिए अपना गाँव, शहर या पिन कोड खोजें या नक्शे पर पिन रखें।",
    modal_exact_search_btn: "खोजें",
    modal_exact_live_btn: "लाइव जीपीएस",
    modal_exact_drag_tip: "💡 अपने सटीक खेत को चिह्नित करने के लिए मार्कर खींचें या नक्शे पर क्लिक करें",
    modal_exact_spot_label: "चयनित स्थान:",
    modal_exact_accuracy: "उच्च-सटीक निर्देशांक",
    modal_exact_cancel: "रद्द करें",
    modal_exact_apply: "लागू करें और स्थान सेट करें",

    modal_prof_title: "किसान प्रोफाइल और खाता प्रबंधन",
    modal_prof_tab_edit: "प्रोफाइल विवरण संपादित करें",
    modal_prof_tab_switch: "खाता बदलें / लॉगिन करें",
    modal_prof_name: "किसान का नाम",
    modal_prof_phone: "फोन नंबर",
    modal_prof_email: "ईमेल पता",
    modal_prof_location: "खेत का स्थान / ज़िला",
    modal_prof_crop: "मुख्य फसल",
    modal_prof_lang: "पसंदीदा भाषा",
    modal_prof_cancel: "रद्द करें",
    modal_prof_save: "बदलाव सहेजें",
    modal_login_heading: "फोन / ईमेल द्वारा लॉगिन या पंजीकरण",
    modal_login_id_label: "मोबाइल नंबर / ईमेल",
    modal_login_name_label: "पूरा नाम (नए पंजीकरण के लिए)",
    modal_login_btn: "लॉगिन करें / खाता खोलें",
    modal_demo_heading: "त्वरित प्रोफाइल स्विच (डेमो)",
    modal_demo_sub: "भाषा, स्थान और खाता तुरंत बदलने के लिए नीचे किसी भी प्रोफाइल पर क्लिक करें:",

    // Camera Guide & Controls
    cam_guide_title: "वेबकैम / कैमरा कैसे शुरू करें",
    cam_guide_step1: "नीचे वेबकैम / कैमरा शुरू करें बटन पर क्लिक करें।",
    cam_guide_step2: "आपका ब्राउज़र शीर्ष पर एक पॉपअप दिखाएगा: \"localhost wants to use your camera\"",
    cam_guide_step3: "अनुमति दें (Allow) पर क्लिक करें — कैमरा तुरंत चालू हो जाएगा।",
    cam_guide_step4: "फिर कैमरे के सामने एक पत्ती रखें और पत्ती स्कैन करें दबाएं।",
    cam_guide_privacy: "कैमरा केवल स्थानीय रूप से उपयोग किया जाता है। जब तक आप इतिहास में सहेजते नहीं, कोई वीडियो या फोटो रिकॉर्ड नहीं किया जाता।",
    cam_err_title: "कैमरा पहुंच अवरुद्ध — इसे कैसे ठीक करें:",
    cam_err_chrome: "Chrome / Edge: एड्रेस बार में लॉक आइकन (🔒) पर क्लिक करें → Camera → Allow → पेज रीलोड करें।",
    cam_err_firefox: "Firefox: एड्रेस बार में कैमरा आइकन पर क्लिक करें → Remove Block → पेज रीलोड करें।",
    cam_err_busy: "कैमरा व्यस्त है? ज़ूम, टीम्स बंद करें और पुनः प्रयास करें।",
    cam_err_nowebcam: "वेबकैम नहीं है? ऊपर दिए गए फोटो अपलोड बटन का उपयोग करें।",
    cam_err_retry: "पुनः कैमरा आज़माएं",
    cam_hud_align: "हरे फ्रेम के अंदर फसल की पत्ती को संरेखित करें",
    cam_switch_btn: "कैमरा बदलें",
    cam_reticle_on: "पत्ती फोकस: चालू",
    cam_reticle_off: "पत्ती फोकस: बंद",
    cam_autoscan_on: "ऑटो-स्कैन: चालू (2.5s)",
    cam_autoscan_off: "ऑटो-स्कैन: बंद",
    cam_mixing_guide: "1. मिश्रण एवं घोल: प्रति लीटर निर्धारित कीटनाशक की मात्रा को 5 लीटर साफ पानी में मिलाकर घोल तैयार करें, फिर मुख्य स्प्रे टैंक में डालें।\n2. स्टिकर एजेंट: बारिश से बचाव और पत्तों पर बेहतर फैलाव के लिए 0.5 मिली/लीटर स्टिकर (APSA-80 / Triton) मिलाएं।\n3. छिड़काव विधि: 30-40 PSI पर हॉलो कोन नोजल का उपयोग करें। पत्तों के निचले हिस्से पर अच्छी तरह छिड़कें जहां फफूंद के बीजाणु छिपते हैं।\n4. अनुकूल समय: सुबह (6:00 - 8:30 बजे) या शाम (4:30 - 6:30 बजे) छिड़काव करें। दोपहर की धूप (>32°C) में छिड़काव न करें।\n5. सुरक्षा एवं अंतराल: मास्क, रबर के दस्ताने और सुरक्षा चश्मा पहनें। कटाई से 7-10 दिन पहले छिड़काव बंद रखें (PHI)।",

    // Market Advisory
    market_decision_default: "प्रतीक्षा करें और बेचें (होल्ड)",
    market_decision_reason_default: "अगले 10 दिनों में कीमतों में मजबूत वृद्धि का रुझान है। फसल रोककर रखने से अधिकतम लाभ मिलेगा।",
    market_chart_suffix: "मूल्य प्रक्षेपवक्र (14-दिन का इतिहास और 10-दिन का पूर्वानुमान)",
    market_chart_sub: "दैनिक मॉडल मंडी मूल्य बेंचमार्क और 95% विश्वास अंतराल का प्रतिनिधित्व करता है।",

    // Crops
    crop_tomato: "टमाटर",
    crop_potato: "आलू",
    crop_corn: "मक्का",
    crop_rice: "धान",
    crop_wheat: "गेहूँ",
    crop_pepper: "शिमला मिर्च",
    crop_cotton: "कपास",
    crop_apple: "सेब",
    crop_grape: "अंगूर",

    // Specialists
    spec_uas_sol: "यूएएस बेंगलुरु • सोलेनेसी झुलसा रोग विशेषज्ञ",
    spec_cpri_tuber: "सीपीआरआई शिमला • कंद एवं पछेती झुलसा प्रमुख",
    spec_uas_cereal: "यूएएस धारवाड़ • अनाज रतुआ एवं झुलसा विशेषज्ञ",
    spec_nrri_blast: "एनआरआरआई एवं मांड्या वीसी फार्म • धान ब्लास्ट प्रमुख",
    spec_pau_stripe: "पीएयू लुधियाना • धारीदार रतुआ एवं अनाज रोग विशेषज्ञ",
    spec_iihr_capsicum: "आईआईएचआर बेंगलुरु • शिमला मिर्च जीवाणु धब्बा प्रमुख",
    spec_cicr_foliar: "सीआईसीआर नागपुर • कपास पत्ती एवं टिंडा सड़न प्रमुख",
    spec_uhf_scab: "यूएचएफ नौणी-सोलन • सेब स्कैब विशेषज्ञ",
    spec_nrcg_mildew: "एनआरसीजी पुणे • अंगूर डाउनी मिल्ड्यू विशेषज्ञ",
    spec_all_crops: "विस्तार विशेषज्ञ • सभी फसलें",

    // Expert Spotlight & Protocols
    expert_rating_badge: "⭐ 4.9 सत्यापित विशेषज्ञ",
    expert_title_sol: "वरिष्ठ सोलेनेसी फसल रोगविज्ञानी",
    expert_inst_uas: "कृषि विज्ञान विश्वविद्यालय (UAS), बेंगलुरु",
    expert_focus_lbl: "फोकस:",
    expert_focus_desc: "अगेती/पछेती झुलसा, जीवाणु उकठा और फफूंदनाशक प्रबंधन",
    expert_stage_mod: "मध्यम अवस्था",
    expert_stage_obj_default: "सक्रिय कवक के प्रसार को रोकें और घावों के फैलाव को नियंत्रित करें।",
    expert_stage_bio_lbl: "स्टेज जैविक नियंत्रण:",
    loading_protocol: "प्रोटोकॉल लोड हो रहा है...",
    expert_stage_chem_lbl: "स्टेज रासायनिक दवा एवं सटीक मात्रा:",
    loading_chemical: "दवा लोड हो रही है...",
    expert_stage_cult_lbl: "स्वच्छता प्रबंधन और छिड़काव का समय:",
    loading_timing: "समय लोड हो रहा है...",
    expert_chat_empty_prompt: "विश्वविद्यालय के सत्यापित कृषि विशेषज्ञ से व्यापक और अवस्था-आधारित उपचार सलाह प्राप्त करने के लिए अपनी फसल चुनें और केस दर्ज करें।",
    expert_q_rain: "🌧️ छिड़काव के बाद बारिश हो तो?",
    expert_q_dosage: "🧪 प्रति लीटर सटीक खुराक कितनी?",
    expert_q_organic: "🌿 जैविक विकल्प क्या है?",
    expert_q_mix: "🌾 उर्वरकों के साथ मिला सकते हैं?",

    // Common
    modal_loading_addr: "पता लोड हो रहा है...",
    switch_btn: "बदलें",
    expert_badge: "विशेषज्ञ",

    dash_alerts_loading: "सक्रिय चेतावनियाँ लोड हो रही हैं...",
    confidence_label: "सटीकता:",
    sat_loading_text: "सेंटिनल-2 L2A मल्टीस्पेक्ट्रल पाइपलाइन से कनेक्ट हो रहा है...",
    pathogen_label: "रोगजनक:",
    affected_area_label: "प्रभावित पत्ती क्षेत्र:",
    isolated_leaf_label: "पृथक पत्ती (केवल)",
    lesion_segmentation_label: "रोग धब्बों का विभाजन",
    mkt_decision_default: "प्रतीक्षा करें और बेचें (होल्ड)",
    mkt_decision_reason_default: "अगले 10 दिनों में कीमतों में मजबूत वृद्धि का रुझान है। फसल रोककर रखने से अधिकतम लाभ मिलेगा।",
    stores_location_detecting: "आपके स्थान का पता लगाया जा रहा है…",
    history_loading: "इतिहास लोड हो रहा है..."
  }
};

/**
 * Universal phrase dictionary for text nodes across the entire application
 */
const PHRASE_DICTIONARY = {
  // Navigation & Branding
  "TRCEF – AI Smart Crop Health & Market Intelligence": {
    kn: "TRCEF – ಕೃಷಿ AI ಬೆಳೆ ಆರೋಗ್ಯ ಮತ್ತು ಮಾರುಕಟ್ಟೆ ಮುನ್ಸೂಚನೆ",
    hi: "TRCEF – एआई स्मार्ट फसल स्वास्थ्य और बाजार पूर्वानुमान"
  },
  "TRCEF": { kn: "TRCEF", hi: "TRCEF" },
  "AI AGRICULTURE": { kn: "ಕೃಷಿ AI", hi: "कृषि एआई" },
  "Dashboard": { kn: "ಮುಖಪುಟ", hi: "डैशबोर्ड" },
  "Satellite Field Analysis": { kn: "ಉಪಗ್ರಹ ಕ್ಷೇತ್ರ ವಿಶ್ಲೇಷಣೆ", hi: "उपग्रह खेत विश्लेषण" },
  "Live Leaf Scanner": { kn: "ಲೈವ್ ಎಲೆ ಸ್ಕ್ಯಾನರ್", hi: "लाइव पत्ती स्कैनर" },
  "Market Price Predictor": { kn: "ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಮುನ್ಸೂಚನೆ", hi: "मंडी भाव पूर्वानुमान" },
  "Agri Stores": { kn: "ಕೃಷಿ ಮಳಿಗೆಗಳು", hi: "कृषि केंद्र एवं दुकानें" },
  "Expert Consultation": { kn: "ತಜ್ಞರ ಸಲಹೆ", hi: "विशेषज्ञ सलाह" },
  "Field History": { kn: "ಕ್ಷೇತ್ರ ಇತಿಹಾಸ", hi: "खेत का इतिहास" },

  // Banner & Actions
  "Scan Leaf": { kn: "ಎಲೆ ಸ್ಕ್ಯಾನ್ ಮಾಡಿ", hi: "पत्ती स्कैन करें" },
  "View Field": { kn: "ಕ್ಷೇತ್ರ ವೀಕ್ಷಿಸಿ", hi: "खेत देखें" },
  "Accurate GPS": { kn: "ನಿಖರವಾದ ಜಿಪಿಎಸ್", hi: "सटीक जीपीएस" },
  "Pin Exact Spot": { kn: "ನಿಖರ ಸ್ಥಳ ಗುರುತಿಸಿ", hi: "सटीक स्थान चुनें" },
  "Detecting your location…": { kn: "ನಿಮ್ಮ ಸ್ಥಳವನ್ನು ಪತ್ತೆಹಚ್ಚಲಾಗುತ್ತಿದೆ…", hi: "आपका स्थान खोजा जा रहा है…" },
  "Acquiring live high-accuracy GPS fix…": { kn: "ನಿಖರವಾದ ಜಿಪಿಎಸ್ ಪಡೆಯಲಾಗುತ್ತಿದೆ…", hi: "सटीक जीपीएस प्राप्त किया जा रहा है…" },
  "Connecting to device location sensors (maximum precision)…": { kn: "ಸಾಧನದ ಸ್ಥಳ ಸಂವೇದಕಗಳೊಂದಿಗೆ ಸಂಪರ್ಕಿಸಲಾಗುತ್ತಿದೆ…", hi: "डिवाइस स्थान सेंसर से कनेक्ट हो रहा है…" },
  "High-Accuracy Fix": { kn: "ಹೆಚ್ಚಿನ ನಿಖರತೆಯ ಫಿಕ್ಸ್", hi: "उच्च सटीकता फिक्स" },
  "User-Pinned Farm Location": { kn: "ಬಳಕೆದಾರರು ಗುರುತಿಸಿದ ಕೃಷಿ ಸ್ಥಳ", hi: "उपयोगकर्ता द्वारा चिह्नित खेत स्थान" },
  "Exact Spot": { kn: "ನಿಖರ ಸ್ಥಳ", hi: "सटीक स्थान" },

  // Weather Metrics
  "Weather Intelligence & Pathogen Risk": { kn: "ಹವಾಮಾನ ಮಾಹಿತಿ ಮತ್ತು ರೋಗದ ಅಪಾಯ", hi: "मौसम जानकारी एवं रोग जोखिम" },
  "Temperature": { kn: "ತಾಪಮಾನ", hi: "तापमान" },
  "Humidity": { kn: "ತೇವಾಂಶ", hi: "नमी / आर्द्रता" },
  "Condition": { kn: "ಹವಾಮಾನ ಸ್ಥಿತಿ", hi: "मौसम की स्थिति" },
  "Wind Speed": { kn: "ಗಾಳಿಯ ವೇಗ", hi: "हवा की गति" },
  "Evaluating...": { kn: "ಪರಿಶೀಲಿಸಲಾಗುತ್ತಿದೆ...", hi: "जांच जारी है..." },
  "Biological Pathogen Vulnerability": { kn: "ಜೈವಿಕ ರೋಗಾಣು ಸೂಕ್ಷ್ಮತೆ", hi: "जैविक रोगजनक संवेदनशीलता" },
  "Preventive Action:": { kn: "ಮುನ್ನೆಚ್ಚರಿಕೆ ಕ್ರಮ:", hi: "निवारक उपाय:" },
  "Assessing relative humidity and temperature suitability for fungal spores...": {
    kn: "ಶಿಲೀಂಧ್ರಗಳ ಬೆಳವಣಿಗೆಗೆ ತೇವಾಂಶ ಮತ್ತು ತಾಪಮಾನದ ಸೂಕ್ತತೆಯನ್ನು ಅಳೆಯಲಾಗುತ್ತಿದೆ...",
    hi: "फफूंद बीजाणुओं के लिए आर्द्रता और तापमान की अनुकूलता का आकलन किया जा रहा है..."
  },
  "Loading agronomic advisory...": { kn: "ಕೃಷಿ ಸಲಹೆಯನ್ನು ಲೋಡ್ ಮಾಡಲಾಗುತ್ತಿದೆ...", hi: "कृषि सलाह लोड हो रही है..." },
  "Sunny": { kn: "ಬಿಸಿಲಿನ ವಾತಾವರಣ", hi: "धूप / साफ मौसम" },
  "Clear": { kn: "ಸ್ವಚ್ಛ ಆಕಾಶ", hi: "साफ मौसम" },
  "Clear Sky": { kn: "ಸ್ವಚ್ಛ ಆಕಾಶ", hi: "साफ आसमान" },
  "Partly Cloudy": { kn: "ಭಾಗಶಃ ಮೋಡ ಕವಿದ ವಾತಾವರಣ", hi: "आंशिक रूप से बादल" },
  "Scattered Clouds": { kn: "ಚದುರಿದ ಮೋಡಗಳು", hi: "बिखरे हुए बादल" },
  "Cloudy": { kn: "ಮೋಡ ಕವಿದಿದೆ", hi: "बादल छाए हैं" },
  "Overcast": { kn: "ಮೋಡ ಮುಚ್ಚಿದ ವಾತಾವರಣ", hi: "घने बादल" },
  "Light Rain": { kn: "ಹಗುರ ಮಳೆ", hi: "हल्की बारिश" },
  "Moderate Rain": { kn: "ಮಧ್ಯಮ ಮಳೆ", hi: "मध्यम बारिश" },
  "Heavy Rain": { kn: "ಭಾರಿ ಮಳೆ", hi: "भारी बारिश" },
  "Rainy": { kn: "ಮಳೆಯ ವಾತಾವರಣ", hi: "बरसात" },
  "Thunderstorm": { kn: "ಗುಡುಗು ಸಹಿತ ಮಳೆ", hi: "गरज के साथ बारिश" },
  "Haze": { kn: "ಮಬ್ಬು", hi: "धुंध" },
  "Mist": { kn: "ಇಬ್ಬನಿ", hi: "कोहरा" },
  "Fog": { kn: "ದಟ್ಟ ಇಬ್ಬನಿ", hi: "घना कोहरा" },
  "Low Risk": { kn: "ಕಡಿಮೆ ಅಪಾಯ", hi: "कम जोखिम" },
  "Moderate Risk": { kn: "ಮಧ್ಯಮ ಅಪಾಯ", hi: "मध्यम जोखिम" },
  "High Risk": { kn: "ಹೆಚ್ಚಿನ ಅಪಾಯ", hi: "उच्च जोखिम" },
  "Very High Risk": { kn: "ಅತ್ಯಧಿಕ ಅಪಾಯ", hi: "अत्यधिक जोखिम" },
  "Low": { kn: "ಕಡಿಮೆ", hi: "कम" },
  "Moderate": { kn: "ಮಧ್ಯಮ", hi: "मध्यम" },
  "High": { kn: "ಹೆಚ್ಚಿನ", hi: "उच्च" },
  "Severe": { kn: "ತೀವ್ರ", hi: "गंभीर" },

  // Workflows
  "Satellite Field Grid": { kn: "ಉಪಗ್ರಹ ಕ್ಷೇತ್ರ ಗ್ರಿಡ್", hi: "उपग्रह खेत ग्रिड" },
  "Map optical crop canopy greenness and variations with ESRI World Imagery (GLI).": {
    kn: "ಇಎಸ್‌ಆರ್‌ಐ ಉಪಗ್ರಹ ಚಿತ್ರಗಳ (ಜಿಎಲ್‌ಐ) ಮೂಲಕ ಬೆಳೆಯ ಹಸಿರುತನ ಮತ್ತು ವ್ಯತ್ಯಾಸಗಳನ್ನು ನಕ್ಷೆ ಮಾಡಿ.",
    hi: "ईएसआरआई उपग्रह इमेजरी (जीएलआई) के माध्यम से फसल की हरियाली और बदलावों को मैप करें।"
  },
  "Identify high-stress canopy pockets with ESRI GLI mapping.": {
    kn: "ಇಎಸ್‌ಆರ್‌ಐ ಉಪಗ್ರಹ ಚಿತ್ರಗಳ ಮೂಲಕ ಬೆಳೆಯ ಹಸಿರುತನವನ್ನು ನಕ್ಷೆ ಮಾಡಿ.",
    hi: "ईएसआरआई उपग्रह इमेजरी के माध्यम से फसल की हरियाली को मैप करें।"
  },
  "Map optical crop canopy greenness and variations with ESRI World Imagery (GLI).": {
    kn: "ಇಎಸ್‌ಆರ್‌ಐ ವರ್ಲ್ಡ್ ಇಮೇಜರಿ (ಜಿಎಲ್‌ಐ) ಆಪ್ಟಿಕಲ್ ಹಸಿರು ಮ್ಯಾಪಿಂಗ್ ಮೂಲಕ ಬೆಳೆ ಮೇಲ್ಛಾವಣಿ ವಿಶ್ಲೇಷಿಸಿ.",
    hi: "ईएसआरआई वर्ल्ड इमेजरी (जीएलआई) ऑप्टिकल कैनोपी मैपिंग से फसल की दृश्य हरियाली जांचें।"
  },
  "Live Leaf AI Camera": { kn: "ಲೈವ್ ಎಲೆ ಎಐ ಕ್ಯಾಮೆರಾ", hi: "लाइव पत्ती एआई कैमरा" },
  "Scan leaves in real-time without mandatory saving. Two-stage crop & disease AI.": {
    kn: "ಎರಡು ಹಂತದ ಎಐ ಮೂಲಕ ನೈಜ ಸಮಯದಲ್ಲಿ ಎಲೆ ರೋಗಗಳನ್ನು ತಕ್ಷಣ ಪತ್ತೆಹಚ್ಚಿ.",
    hi: "बिना अनिवार्य बचत के पत्तियों को तुरंत स्कैन करें। दो-चरणीय एआई।"
  },
  "Sell / Wait Advisory": { kn: "ಮಾರಾಟ / ಕಾಯುವಿಕೆ ಸಲಹೆ", hi: "बिक्री / प्रतीक्षा सलाह" },
  "3, 7, and 10-day market price predictions to optimize harvest returns.": {
    kn: "೩, ೭ ಮತ್ತು ೧೦ ದಿನಗಳ ಮಾರುಕಟ್ಟೆ ದರ ಮುನ್ಸೂಚನೆಯೊಂದಿಗೆ ಆದಾಯ ಹೆಚ್ಚಿಸಿಕೊಳ್ಳಿ.",
    hi: "3, 7 और 10 दिनों के बाजार मूल्य पूर्वानुमान से मुनाफा बढ़ाएँ।"
  },
  "3, 7, and 10-day Mandi price predictions to optimize harvest returns.": {
    kn: "೩, ೭ ಮತ್ತು ೧೦ ದಿನಗಳ ಮಾರುಕಟ್ಟೆ ದರ ಮುನ್ಸೂಚನೆಯೊಂದಿಗೆ ಆದಾಯ ಹೆಚ್ಚಿಸಿಕೊಳ್ಳಿ.",
    hi: "3, 7 और 10 दिनों के बाजार मूल्य पूर्वानुमान से मुनाफा बढ़ाएँ।"
  },

  // Market Snapshot
  "Market Price Snapshot": { kn: "ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಕ್ಷಣಚಿತ್ರ", hi: "बाजार भाव झलक" },
  "Mandi Market Snapshot": { kn: "ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಕ್ಷಣಚಿತ್ರ", hi: "बाजार भाव झलक" },
  "Live Rates": { kn: "ನೇರ ದರಗಳು", hi: "ताज़ा भाव" },
  "AI Harvest Action:": { kn: "ಎಐ ಸುಗ್ಗಿಯ ನಿರ್ಧಾರ:", hi: "एआई फसल कटाई निर्णय:" },
  "WAIT & SELL": { kn: "ಕಾಯಿರಿ ಮತ್ತು ಮಾರಿ", hi: "रुकें और बेचें" },
  "SELL NOW": { kn: "ಈಗಲೇ ಮಾರಿ", hi: "अभी बेचें" },
  "HOLD STOCK": { kn: "ದಾಸ್ತಾನು ಇಟ್ಟುಕೊಳ್ಳಿ", hi: "स्टॉक रोकें" },
  "Wait and Sell (Hold)": { kn: "ಕಾಯಿರಿ ಮತ್ತು ಮಾರಿ (ಹೋಲ್ಡ್)", hi: "रुकें और बेचें (होल्ड)" },
  "Sell Immediately (Sell Now)": { kn: "ತಕ್ಷಣವೇ ಮಾರಿ (ಮಾರಾಟ)", hi: "तुरंत बेचें (सेल नाउ)" },
  "Open Market Predictor & 10-Day Chart": { kn: "ಬೆಳೆ ಮುನ್ಸೂಚನೆ ಮತ್ತು ೧೦ ದಿನಗಳ ಚಾರ್ಟ್ ವೀಕ್ಷಿಸಿ", hi: "फसल पूर्वानुमान और 10-दिवसीय चार्ट खोलें" },
  "Open Mandi Predictor & 10-Day Chart": { kn: "ಬೆಳೆ ಮುನ್ಸೂಚನೆ ಮತ್ತು ೧೦ ದಿನಗಳ ಚಾರ್ಟ್ ವೀಕ್ಷಿಸಿ", hi: "फसल पूर्वानुमान और 10-दिवसीय चार्ट खोलें" },
  "Active Farm Alerts": { kn: "ಸಕ್ರಿಯ ಕೃಷಿ ಎಚ್ಚರಿಕೆಗಳು", hi: "सक्रिय खेत चेतावनियाँ" },
  "Real-Time": { kn: "ನೈಜ ಸಮಯ", hi: "रीयल-टाइम" },
  "All Clear": { kn: "ಎಲ್ಲವೂ ಸುರಕ್ಷಿತ", hi: "सब ठीक है" },
  "Loading live field advisories...": { kn: "ಕೃಷಿ ಸಲಹೆಗಳನ್ನು ಲೋಡ್ ಮಾಡಲಾಗುತ್ತಿದೆ...", hi: "खेत चेतावनियाँ लोड हो रही हैं..." },
  "No active pathogen hazard alerts.": { kn: "ಯಾವುದೇ ಸಕ್ರಿಯ ರೋಗಾಣು ಅಪಾಯದ ಎಚ್ಚರಿಕೆಗಳಿಲ್ಲ.", hi: "कोई सक्रिय रोगजनक खतरा चेतावनी नहीं है।" },
  "View Full Farm History": { kn: "ಪೂರ್ಣ ಕೃಷಿ ಇತಿಹಾಸ ವೀಕ್ಷಿಸಿ", hi: "पूरा खेत इतिहास देखें" },
  "Latest Plant Health Scan": { kn: "ಇತ್ತೀಚಿನ ಸಸ್ಯ ಆರೋಗ್ಯ ಸ್ಕ್ಯಾನ್", hi: "नवीनतम पौध स्वास्थ्य स्कैन" },
  "AI Scan": { kn: "ಎಐ ಸ್ಕ್ಯಾನ್", hi: "एआई स्कैन" },
  "Loading scan...": { kn: "ಸ್ಕ್ಯಾನ್ ಲೋಡ್ ಮಾಡಲಾಗುತ್ತಿದೆ...", hi: "स्कैन लोड हो रहा है..." },
  "No scans saved yet. Use your camera or upload a leaf photo to diagnose plant health.": {
    kn: "ಇನ್ನೂ ಯಾವುದೇ ಸ್ಕ್ಯಾನ್ ಉಳಿಸಲಾಗಿಲ್ಲ. ಸಸ್ಯ ರೋಗ ಪತ್ತೆಹಚ್ಚಲು ಕ್ಯಾಮೆರಾ ಬಳಸಿ ಅಥವಾ ಎಲೆಯ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.",
    hi: "अभी तक कोई स्कैन सहेजा नहीं गया है। पौधे के स्वास्थ्य की जांच के लिए कैमरे का उपयोग करें या पत्ती का फोटो अपलोड करें।"
  },
  "Confidence:": { kn: "ಖಚಿತತೆ:", hi: "सटीकता:" },
  "AI Confidence:": { kn: "ಎಐ ಖಚಿತತೆ:", hi: "एआई सटीकता:" },
  "Scan Leaf Now": { kn: "ಈಗಲೇ ಎಲೆ ಸ್ಕ್ಯಾನ್ ಮಾಡಿ", hi: "अभी पत्ती स्कैन करें" },
  "New Scan": { kn: "ಹೊಸ ಸ್ಕ್ಯಾನ್", hi: "नया स्कैन" },
  "Kisan Call Center (Toll-Free)": { kn: "ಕಿಸಾನ್ ಕಾಲ್ ಸೆಂಟರ್ (ಶುಲ್ಕರಹಿತ)", hi: "किसान कॉल सेंटर (टोल-फ्री)" },
  "Stores": { kn: "ಮಳಿಗೆಗಳು", hi: "दुकानें" },
  "Expert": { kn: "ತಜ್ಞರು", hi: "विशेषज्ञ" },

  // Satellite Controls & Alerts
  "1. Select Field Location on Map": { kn: "೧. ನಕ್ಷೆಯಲ್ಲಿ ಕ್ಷೇತ್ರದ ಸ್ಥಳ ಆಯ್ಕೆಮಾಡಿ", hi: "1. नक्शे पर खेत का स्थान चुनें" },
  "Latitude": { kn: "ಅಕ್ಷಾಂಶ", hi: "अक्षांश" },
  "Longitude": { kn: "ರೇಖಾಂಶ", hi: "देशांतर" },
  "Update Location on Map": { kn: "ನಕ್ಷೆಯಲ್ಲಿ ಸ್ಥಳ ನವೀಕರಿಸಿ", hi: "नक्शे पर स्थान अपडेट करें" },
  "Field Name": { kn: "ಕ್ಷೇತ್ರದ ಹೆಸರು", hi: "खेत का नाम" },
  "Target Crop": { kn: "ಉದ್ದೇಶಿತ ಬೆಳೆ", hi: "लक्षित फसल" },
  "Scan Satellite & Check Crop Canopy": { kn: "ಉಪಗ್ರಹ ಸ್ಕ್ಯಾನ್ ಮತ್ತು ಬೆಳೆ ಪರಿಶೀಲನೆ", hi: "उपग्रह स्कैन और फसल परीक्षण" },
  "Acquiring optical satellite tile from ESRI World Imagery and calculating Green Leaf Index (GLI)...": {
    kn: "ಇಎಸ್‌ಆರ್‌ಐ ವರ್ಲ್ಡ್ ಇಮೇಜರಿ ಉಪಗ್ರಹ ಚಿತ್ರ ಪಡೆದು ಜಿಎಲ್‌ಐ ಲೆಕ್ಕಹಾಕಲಾಗುತ್ತಿದೆ...",
    hi: "ईएसआरआई वर्ल्ड इमेजरी से ऑप्टिकल टाइल प्राप्त कर जीएलआई की गणना की जा रही है..."
  },
  "Acquiring optical satellite tile from ESRI World Imagery & calculating Green Leaf Index (GLI)...": {
    kn: "ಇಎಸ್‌ಆರ್‌ಐ ವರ್ಲ್ಡ್ ಇಮೇಜರಿ ಉಪಗ್ರಹ ಚಿತ್ರ ಪಡೆದು ಜಿಎಲ್‌ಐ ಲೆಕ್ಕಹಾಕಲಾಗುತ್ತಿದೆ...",
    hi: "ईएसआरआई वर्ल्ड इमेजरी से ऑप्टिकल टाइल प्राप्त कर जीएलआई की गणना की जा रही है..."
  },
  "No Crop Canopy Detected Under Marker": { kn: "ಗುರುತಿಸಿದ ಸ್ಥಳದಲ್ಲಿ ಯಾವುದೇ ಬೆಳೆ ಕಂಡುಬಂದಿಲ್ಲ", hi: "चिह्नित स्थान पर कोई फसल नहीं मिली" },
  "The selected coordinates show absence of photosynthetic crop vegetation.": {
    kn: "ಆಯ್ಕೆಮಾಡಿದ ನಿರ್ದೇಶಾಂಕಗಳಲ್ಲಿ ಯಾವುದೇ ಸಸ್ಯವರ್ಗ ಅಥವಾ ಕೃಷಿ ಬೆಳೆ ಕಂಡುಬಂದಿಲ್ಲ.",
    hi: "चयनित निर्देशांकों पर कोई प्रकाश-संश्लेषण वनस्पति या फसल नहीं पाई गई।"
  },
  "Grid Rule:": { kn: "ಗ್ರಿಡ್ ನಿಯಮ:", hi: "ग्रिड नियम:" },
  "Grid Rule: A 4x4 field grid map is only created when active crop canopy / agricultural vegetation exists directly under the map marker.": {
    kn: "ಗ್ರಿಡ್ ನಿಯಮ: ನಕ್ಷೆಯ ಗುರುತಿನ ಕೆಳಗೆ ನೈಜ ಕೃಷಿ ಬೆಳೆ ಇದ್ದಾಗ ಮಾತ್ರ ೪x೪ ಗ್ರಿಡ್ ನಕ್ಷೆಯನ್ನು ರಚಿಸಲಾಗುತ್ತದೆ.",
    hi: "ग्रिड नियम: 4x4 ग्रिड नक्शा केवल तभी बनता है जब मार्कर के नीचे वास्तविक फसल मौजूद हो।"
  },
  "Reset to Farm Plot": { kn: "ಕೃಷಿ ಜಮೀನಿಗೆ ಮರುಹೊಂದಿಸಿ", hi: "खेत के स्थान पर रीसेट करें" },

  // Satellite Metadata & Grid
  "🛰️ Satellite Metadata & Atmospheric Quality": { kn: "🛰️ ಉಪಗ್ರಹ ಮಾಹಿತಿ", hi: "🛰️ उपग्रह मेटाडेटा" },
  "🛰️ Satellite Imagery Metadata": { kn: "🛰️ ಉಪಗ್ರಹ ಮಾಹಿತಿ", hi: "🛰️ उपग्रह इमेजरी मेटाडेटा" },
  "Suitable for analysis": { kn: "ವಿಶ್ಲೇಷಣೆಗೆ ಸೂಕ್ತವಾಗಿದೆ", hi: "विश्लेषण के लिए उपयुक्त" },
  "Historical RGB Composite": { kn: "ಐತಿಹಾಸಿಕ ಆರ್‌ಜಿಬಿ ಸಂಯೋಜನೆ", hi: "ऐतिहासिक आरजीबी समग्र" },
  "Non-Vegetated Zone": { kn: "ಸಸ್ಯವರ್ಗವಿಲ್ಲದ ವಲಯ", hi: "गैर-वनस्पति क्षेत्र" },
  "Provider:": { kn: "ಒದಗಿಸುವವರು:", hi: "उपग्रह प्रदाता:" },
  "Acquisition Date:": { kn: "ಚಿತ್ರ ದಿನಾಂಕ:", hi: "छवि अधिग्रहण तिथि:" },
  "Coordinates:": { kn: "ನಿರ್ದೇಶಾಂಕಗಳು:", hi: "निर्देशांक:" },
  "Cloud Coverage:": { kn: "ಮೋಡದ ಪ್ರಮಾಣ:", hi: "बादल आवरण:" },
  "Sensor / Source:": { kn: "ಸಂವೇದಕ / ಮೂಲ:", hi: "सेंसर / स्रोत:" },
  "Ground Resolution:": { kn: "ನೆಲದ ರೆಸಲ್ಯೂಶನ್:", hi: "जमीनी रिज़ॉल्यूशन:" },
  "Imagery Type:": { kn: "ಚಿತ್ರದ ಪ್ರಕಾರ:", hi: "इमेजरी प्रकार:" },
  "Source Ref:": { kn: "ಮೂಲ ಉಲ್ಲೇಖ:", hi: "स्रोत संदर्भ:" },
  "Latest Available": { kn: "ಇತ್ತೀಚಿನ ಲಭ್ಯವಿರುವ", hi: "नवीनतम उपलब्ध" },
  "NDVI Field Heatmap": { kn: "ಜಿಎಲ್‌ಐ ಹಸಿರುತನ ಶಾಖ ನಕ್ಷೆ", hi: "जीएलआई हरियाली हीटमैप" },
  "GLI Canopy Greenness Heatmap": { kn: "ಜಿಎಲ್‌ಐ ಹಸಿರುತನ ಶಾಖ ನಕ್ಷೆ", hi: "जीएलआई हरियाली हीटमैप" },
  "Healthy": { kn: "ಹೆಚ್ಚಿನ ಹಸಿರು", hi: "उच्च हरियाली" },
  "High Green": { kn: "ಹೆಚ್ಚಿನ ಹಸಿರು", hi: "उच्च हरियाली" },
  "Higher Greenness (Heuristic)": { kn: "ಹೆಚ್ಚಿನ ಹಸಿರು (ಹ್ಯೂರಿಸ್ಟಿಕ್)", hi: "अधिक हरियाली (ह्यूरिस्टिक)" },
  "Moderate Green": { kn: "ಮಧ್ಯಮ ಹಸಿರು", hi: "मध्यम हरियाली" },
  "Moderate Greenness (Heuristic)": { kn: "ಮಧ್ಯಮ ಹಸಿರು (ಹ್ಯೂರಿಸ್ಟಿಕ್)", hi: "मध्यम हरियाली (ह्यूरिस्टिक)" },
  "Low Green / Non-Veg": { kn: "ಕಡಿಮೆ ಹಸಿರು / ಸಸ್ಯವರ್ಗರಹಿತ", hi: "कम हरियाली / वनस्पतिरहित" },
  "Lower Green / Non-Veg (Heuristic)": { kn: "ಕಡಿಮೆ ಹಸಿರು / ಸಸ್ಯರಹಿತ (ಹ್ಯೂರಿಸ್ಟಿಕ್)", hi: "कम हरियाली / वनस्पति-रहित (ह्यूरिस्टिक)" },
  "Higher Greenness (RGB Heuristic)": { kn: "ಹೆಚ್ಚಿನ ಹಸಿರು (ಆರ್‌ಜಿಬಿ ಹ್ಯೂರಿಸ್ಟಿಕ್)", hi: "अधिक हरियाली (आरजीबी ह्यूरिस्टिक)" },
  "Moderate Greenness (RGB Heuristic)": { kn: "ಮಧ್ಯಮ ಹಸಿರು (ಆರ್‌ಜಿಬಿ ಹ್ಯೂರಿಸ್ಟಿಕ್)", hi: "मध्यम हरियाली (आरजीबी ह्यूरिस्टिक)" },
  "Lower Greenness / Non-Vegetative (RGB Heuristic)": { kn: "ಕಡಿಮೆ ಹಸಿರು / ಸಸ್ಯರಹಿತ (ಆರ್‌ಜಿಬಿ ಹ್ಯೂರಿಸ್ಟಿಕ್)", hi: "कम हरियाली / वनस्पति-रहित (आरजीबी ह्यूरिस्टिक)" },
  "Moderate Stress": { kn: "ಮಧ್ಯಮ ಹಸಿರು", hi: "मध्यम हरियाली" },
  "High Stress": { kn: "ಕಡಿಮೆ ಹಸಿರು", hi: "कम हरियाली" },
  "Field Health Metrics": { kn: "ಕ್ಷೇತ್ರದ ಹಸಿರುತನ ಅಂಕಿಅಂಶಗಳು", hi: "खेत हरियाली आँकड़े" },
  "Canopy Greenness Metrics": { kn: "ಕ್ಷೇತ್ರದ ಹಸಿರುತನ ಅಂಕಿಅಂಶಗಳು", hi: "खेत हरियाली आँकड़े" },
  "Overall Canopy Health Score:": { kn: "ಒಟ್ಟಾರೆ ಹಸಿರುತನ ಅಂಕ:", hi: "कुल हरियाली स्कोर:" },
  "Overall Canopy Greenness Score:": { kn: "ಒಟ್ಟಾರೆ ಹಸಿರುತನ ಅಂಕ:", hi: "कुल हरियाली स्कोर:" },
  "Overall Canopy Greenness Score (RGB Heuristic):": { kn: "ಒಟ್ಟಾರೆ ಬೆಳೆ ಹಸಿರು ಅಂಕ (ಆರ್‌ಜಿಬಿ ಹ್ಯೂರಿಸ್ಟಿಕ್):", hi: "कुल कैनोपी हरियाली स्कोर (आरजीबी ह्यूरिस्टिक):" },
  "Mean Field NDVI:": { kn: "ಸರಾಸರಿ ಜಿಎಲ್‌ಐ:", hi: "औसत जीएलआई:" },
  "Mean Field GLI (Green Leaf Index):": { kn: "ಸರಾಸರಿ ಜಿಎಲ್‌ಐ:", hi: "औसत जीएलआई:" },
  "Healthy Canopy Area:": { kn: "ಹೆಚ್ಚಿನ ಹಸಿರು ಪ್ರದೇಶ:", hi: "उच्च हरियाली क्षेत्र:" },
  "High Green Canopy Area:": { kn: "ಹೆಚ್ಚಿನ ಹಸಿರು ಪ್ರದೇಶ:", hi: "उच्च हरियाली क्षेत्र:" },
  "Higher Greenness Area (RGB Heuristic):": { kn: "ಹೆಚ್ಚಿನ ಹಸಿರು ಪ್ರದೇಶ (ಆರ್‌ಜಿಬಿ ಹ್ಯೂರಿಸ್ಟಿಕ್):", hi: "अधिक हरियाली क्षेत्र (आरजीबी ह्यूरिस्टिक):" },
  "High Stress Anomaly:": { kn: "ಕಡಿಮೆ ಹಸಿರು ಪ್ರದೇಶ:", hi: "कम हरियाली क्षेत्र:" },
  "Low Green / Non-Vegetative:": { kn: "ಕಡಿಮೆ ಹಸಿರು / ಸಸ್ಯವರ್ಗರಹಿತ:", hi: "कम हरियाली / वनस्पतिरहित:" },
  "Lower Greenness / Non-Vegetative (RGB Heuristic):": { kn: "ಕಡಿಮೆ ಹಸಿರು / ಸಸ್ಯರಹಿತ ಪ್ರದೇಶ (ಆರ್‌ಜಿಬಿ ಹ್ಯೂರಿಸ್ಟಿಕ್):", hi: "कम हरियाली / वनस्पति-रहित क्षेत्र (आरजीबी ह्यूरिस्टिक):" },
  "Field Grid Matrix (A1 - D4)": { kn: "ಕ್ಷೇತ್ರ ಗ್ರಿಡ್ ಮ್ಯಾಟ್ರಿಕ್ಸ್ (A1 - D4)", hi: "खेत ग्रिड मैट्रिक्स (A1 - D4)" },
  "Approximate 4x4 Sampling Grid (~200m x 200m)": { kn: "ಅಂದಾಜು ೪x೪ ಮಾದರಿ ಗ್ರಿಡ್ (~೨೦೦ಮೀ x ೨೦೦ಮೀ)", hi: "अनुमानित 4x4 नमूना ग्रिड (~200m x 200m)" },
  "Click on any high-stress grid cell below to inspect it using the Live Camera Scanner:": {
    kn: "ಕ್ಯಾಮೆರಾದಲ್ಲಿ ಪರೀಕ್ಷಿಸಲು ಕೆಳಗಿನ ಹೆಚ್ಚಿನ ಒತ್ತಡದ ಗ್ರಿಡ್ ಮೇಲೆ ಕ್ಲಿಕ್ ಮಾಡಿ:",
    hi: "लाइव कैमरे से जांच करने के लिए उच्च-तनाव वाले ग्रिड पर क्लिक करें:"
  },
  "Selected Grid:": { kn: "ಆಯ್ಕೆಮಾಡಿದ ಗ್ರಿಡ್:", hi: "चयनित ग्रिड:" },
  "Proceed to Live Leaf Scanner for this Grid": { kn: "ಈ ಗ್ರಿಡ್‌ಗಾಗಿ ಲೈವ್ ಎಲೆ ಸ್ಕ್ಯಾನರ್‌ಗೆ ಮುಂದುವರಿಯಿರಿ", hi: "इस ग्रिड के लिए लाइव पत्ती स्कैनर पर जाएँ" },
  "High vegetation anomaly detected.": { kn: "ಹೆಚ್ಚಿನ ಸಸ್ಯವರ್ಗದ ಒತ್ತಡ ಪತ್ತೆಯಾಗಿದೆ.", hi: "उच्च वनस्पति तनाव का पता चला।" },
  "Moderate vegetation vigor.": { kn: "ಮಧ್ಯಮ ಸಸ್ಯವರ್ಗದ ಬೆಳವಣಿಗೆ.", hi: "मध्यम वनस्पति वृद्धि।" },
  "Healthy photosynthetic canopy.": { kn: "ಆರೋಗ್ಯಕರ ಹಸಿರು ಬೆಳೆ ಪ್ರದೇಶ.", hi: "स्वस्थ प्रकाश संश्लेषक फसल।" },

  // Camera Section
  "Real-Time Leaf Disease Camera Scanner": { kn: "ನೈಜ-ಸಮಯದ ಎಲೆ ರೋಗ ಪತ್ತೆ ಕ್ಯಾಮೆರಾ", hi: "रीयल-टाइम पत्ती रोग स्कैनर" },
  "AI leaf detection, crop identification, disease classification & severity grading": {
    kn: "ಎಐ ಮೂಲಕ ಬೆಳೆ ಗುರುತಿಸುವಿಕೆ, ರೋಗ ಪತ್ತೆ ಮತ್ತು ತೀವ್ರತೆಯ ಅಂದಾಜು",
    hi: "एआई द्वारा फसल पहचान, रोग निदान और गंभीरता का आकलन"
  },
  "Crop Mode (for accurate diagnosis):": { kn: "ಬೆಳೆ ವಿಧಾನ (ನಿಖರ ರೋಗನಿರ್ಣಯಕ್ಕಾಗಿ):", hi: "फसल मोड (सटीक निदान के लिए):" },
  "Auto-Detect Crop (AI)": { kn: "ಸ್ವಯಂಚಾಲಿತ ಬೆಳೆ ಪತ್ತೆ (AI)", hi: "स्वचालित फसल पहचान (एआई)" },
  "No webcam? Upload a leaf photo instead:": { kn: "ವೆಬ್‌ಕ್ಯಾಮ್ ಇಲ್ಲವೇ? ಬದಲಿಗೆ ಎಲೆಯ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ:", hi: "वेबकैम नहीं है? पत्ती का फोटो अपलोड करें:" },
  "Select any image from your phone or computer — works the same as a live scan.": {
    kn: "ನಿಮ್ಮ ಫೋನ್ ಅಥವಾ ಕಂಪ್ಯೂಟರ್‌ನಿಂದ ಫೋಟೋ ಆಯ್ಕೆಮಾಡಿ — ಲೈವ್ ಸ್ಕ್ಯಾನ್‌ನಂತೆಯೇ ಕಾರ್ಯನಿರ್ವಹಿಸುತ್ತದೆ.",
    hi: "अपने फोन या कंप्यूटर से फोटो चुनें — लाइव स्कैन की तरह काम करता है।"
  },
  "Upload Leaf Photo": { kn: "ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ", hi: "फोटो अपलोड करें" },
  "How to Start Your Webcam / Camera": { kn: "ನಿಮ್ಮ ಕ್ಯಾಮೆರಾ ಹೇಗೆ ಪ್ರಾರಂಭಿಸುವುದು", hi: "कैमरा कैसे शुरू करें" },
  "Click the Start Webcam / Camera button below.": { kn: "ಕೆಳಗಿನ ಕ್ಯಾಮೆರಾ ಪ್ರಾರಂಭಿಸಿ ಬಟನ್ ಕ್ಲಿಕ್ ಮಾಡಿ.", hi: "नीचे कैमरा शुरू करें बटन पर क्लिक करें।" },
  "Your browser will show a popup at the top of the page:": { kn: "ನಿಮ್ಮ ಬ್ರೌಸರ್ ಪುಟದ ಮೇಲ್ಭಾಗದಲ್ಲಿ ಪಾಪ್‌ಅಪ್ ತೋರಿಸುತ್ತದೆ:", hi: "आपका ब्राउज़र पेज के शीर्ष पर एक पॉपअप दिखाएगा:" },
  "Click Allow — the webcam will turn on immediately.": { kn: "Allow ಕ್ಲಿಕ್ ಮಾಡಿ — ಕ್ಯಾಮೆರಾ ತಕ್ಷಣ ಆನ್ ಆಗುತ್ತದೆ.", hi: "Allow पर क्लिक करें — कैमरा तुरंत चालू हो जाएगा।" },
  "Then hold a leaf in front of the camera and press Scan Leaf.": { kn: "ನಂತರ ಕ್ಯಾಮೆರಾ ಮುಂದೆ ಎಲೆಯನ್ನು ಹಿಡಿದು ಎಲೆ ಸ್ಕ್ಯಾನ್ ಮಾಡಿ ಕ್ಲಿಕ್ ಮಾಡಿ.", hi: "फिर कैमरे के सामने पत्ती रखें और पत्ती स्कैन करें दबाएँ।" },
  "Camera is used locally only. No video or photos are recorded unless you click \"Save to History\".": {
    kn: "ಕ್ಯಾಮೆರಾವನ್ನು ಸ್ಥಳೀಯವಾಗಿ ಮಾತ್ರ ಬಳಸಲಾಗುತ್ತದೆ. ನೀವು \"ದಾಖಲೆಯನ್ನು ಉಳಿಸಿ\" ಕ್ಲಿಕ್ ಮಾಡುವವರೆಗೆ ಯಾವುದೇ ಫೋಟೋ ಉಳಿಸುವುದಿಲ್ಲ.",
    hi: "कैमरा केवल स्थानीय रूप से उपयोग होता है। जब तक आप \"स्कैन सहेजें\" पर क्लिक नहीं करते, कोई फोटो रिकॉर्ड नहीं होता।"
  },
  "Camera Access Blocked — How to Fix:": { kn: "ಕ್ಯಾಮೆರಾ ಪ್ರವೇಶ ನಿರ್ಬಂಧಿಸಲಾಗಿದೆ — ಪರಿಹರಿಸುವುದು ಹೇಗೆ:", hi: "कैमरा एक्सेस ब्लॉक है — ठीक कैसे करें:" },
  "Try Camera Again": { kn: "ಕ್ಯಾಮೆರಾ ಮರುಪ್ರಯತ್ನಿಸಿ", hi: "कैमरा पुनः प्रयास करें" },
  "Align crop leaf inside green frame": { kn: "ಹಸಿರು ಚೌಕಟ್ಟಿನೊಳಗೆ ಎಲೆಯನ್ನು ಇರಿಸಿ", hi: "पत्ती को हरे फ्रेम के अंदर रखें" },
  "Start Webcam / Camera": { kn: "ಕ್ಯಾಮೆರಾ ಪ್ರಾರಂಭಿಸಿ", hi: "कैमरा शुरू करें" },
  "Switch Camera": { kn: "ಕ್ಯಾಮೆರಾ ಬದಲಿಸಿ", hi: "कैमरा बदलें" },
  "Leaf Focus: ON": { kn: "ಎಲೆ ಕೇಂದ್ರೀಕರಣ: ಆನ್", hi: "पत्ती फोकस: चालू" },
  "Leaf Focus: OFF": { kn: "ಎಲೆ ಕೇಂದ್ರೀಕರಣ: ಆಫ್", hi: "पत्ती फोकस: बंद" },
  "Auto-Scan: OFF": { kn: "ಸ್ವಯಂ ಸ್ಕ್ಯಾನ್: ಆಫ್", hi: "ऑटो-स्कैन: बंद" },
  "Auto-Scan: ON": { kn: "ಸ್ವಯಂ ಸ್ಕ್ಯಾನ್: ಆನ್", hi: "ऑटो-स्कैन: चालू" },
  "Stop Camera": { kn: "ಕ್ಯಾಮೆರಾ ನಿಲ್ಲಿಸಿ", hi: "कैमरा बंद करें" },
  "Scan Current Leaf": { kn: "ಪ್ರಸ್ತುತ ಎಲೆಯನ್ನು ಸ್ಕ್ಯಾನ್ ಮಾಡಿ", hi: "पत्ती स्कैन करें" },
  "Leaf Isolation Active:": { kn: "ಎಲೆ ಪ್ರತ್ಯೇಕತೆ ಸಕ್ರಿಯವಾಗಿದೆ:", hi: "पत्ती पृथक्करण सक्रिय:" },
  "Captures only inside the green frame; hands, face, and background are excluded.": {
    kn: "ಹಸಿರು ಚೌಕಟ್ಟಿನೊಳಗಿನ ಎಲೆಯನ್ನು ಮಾತ್ರ ಸೆರೆಹಿಡಿಯಲಾಗುತ್ತದೆ; ಕೈ, ಮುಖ ಮತ್ತು ಹಿನ್ನೆಲೆಯನ್ನು ಹೊರಗಿಡಲಾಗುತ್ತದೆ.",
    hi: "केवल हरे फ्रेम के अंदर की पत्ती को लिया जाता है; हाथ, चेहरा और पृष्ठभूमि बाहर रहती है।"
  },
  "Extracting botanical morphology & analyzing lesion pathology...": {
    kn: "ಎಲೆಯ ಚಿತ್ರವನ್ನು ವಿಶ್ಲೇಷಿಸಿ ರೋಗ ಪತ್ತೆಹಚ್ಚಲಾಗುತ್ತಿದೆ...",
    hi: "पत्ती की आकृति विज्ञान और घाव रोग विज्ञान का विश्लेषण किया जा रहा है..."
  },
  "🌿 AI Diagnostic Report": { kn: "🌿 ಎಐ ರೋಗನಿರ್ಣಯ ವರದಿ", hi: "🌿 एआई निदान रिपोर्ट" },
  "Identified Plant": { kn: "ಗುರುತಿಸಲಾದ ಸಸ್ಯ", hi: "पहचाना गया पौधा" },
  "Detected Disease": { kn: "ಪತ್ತೆಯಾದ ರೋಗ", hi: "पाया गया रोग" },
  "AI Confidence": { kn: "ಎಐ ಖಚಿತತೆ", hi: "एआई सटीकता" },
  "Estimated Severity": { kn: "ರೋಗದ ತೀವ್ರತೆ", hi: "अनुमानित गंभीरता" },
  "Affected Surface Area": { kn: "ಬಾಧಿತ ಎಲೆಯ ಭಾಗ", hi: "प्रभावित पत्ती क्षेत्र" },
  "Pathogen:": { kn: "ರೋಗಾಣು:", hi: "रोगजनक:" },
  "Affected Leaf Area:": { kn: "ಬಾಧಿತ ಎಲೆ ಪ್ರದೇಶ:", hi: "प्रभावित पत्ती क्षेत्र:" },
  "Isolated Leaf (Only)": { kn: "ಪ್ರತ್ಯೇಕಿಸಿದ ಎಲೆ", hi: "पृथक पत्ती" },
  "Lesion Segmentation": { kn: "ಗಾಯದ ವಿಭಜನೆ", hi: "घाव विभाजन" },
  "🌱 Recommended IPM Treatment Plan": { kn: "🌱 ಸಂಯೋಜಿತ ಕೀಟ ನಿರ್ವಹಣಾ ವಿಧಾನ (IPM)", hi: "🌱 अनुशंसित एकीकृत कीट प्रबंधन (IPM)" },
  "✓ Corroborated with Plant Specialist": { kn: "✓ ಸಸ್ಯ ತಜ್ಞರಿಂದ ದೃಢೀಕರಿಸಲಾಗಿದೆ", hi: "✓ पौध रोग विशेषज्ञ द्वारा सत्यापित" },
  "Organic / Bio-Control:": { kn: "ಸಾವಯವ / ಜೈವಿಕ ನಿಯಂತ್ರಣ:", hi: "जैविक / बायो-कंट्रोल उपचार:" },
  "Chemical Intervention & Dosage:": { kn: "ರಾಸಾಯನಿಕ ಚಿಕಿತ್ಸೆ ಮತ್ತು ಪ್ರಮಾಣ:", hi: "रासायनिक उपचार और सटीक मात्रा:" },
  "How to Mix & Apply Recommended Pesticide / Chemical:": {
    kn: "ಶಿಫಾರಸು ಮಾಡಿದ ಕೀಟನಾಶಕ ಬೆರೆಸುವುದು ಮತ್ತು ಸಿಂಪಡಿಸುವ ವಿಧಾನ:",
    hi: "दवा घोलने और छिड़काव करने की विधि:"
  },
  "Cultural Prevention:": { kn: "ಪೂರ್ವಭಾವಿ ಕೃಷಿ ಮುನ್ನೆಚ್ಚರಿಕೆ:", hi: "पारंपरिक कृषि सावधानियाँ:" },
  "Spray Schedule & Safety:": { kn: "ಸಿಂಪಡಣೆ ವೇಳಾಪಟ್ಟಿ ಮತ್ತು ಸುರಕ್ಷತೆ:", hi: "छिड़काव समय और सुरक्षा:" },
  "Save Scan to History": { kn: "ದಾಖಲೆಯನ್ನು ಉಳಿಸಿ", hi: "स्कैन सहेजें" },
  "Consult Expert with this Report": { kn: "ತಜ್ಞರೊಂದಿಗೆ ವರದಿ ಹಂಚಿಕೊಳ್ಳಿ", hi: "विशेषज्ञ से परामर्श करें" },

  // Market Forecast
  "Market Price Forecasting & Economic Advisory": { kn: "ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಮುನ್ಸೂಚನೆ ಮತ್ತು ಮಾರಾಟ ಸಲಹೆ", hi: "मंडी भाव पूर्वानुमान एवं बिक्री सलाह" },
  "3-Day, 7-Day & 10-Day ML Price Predictions with Sell/Wait signals": {
    kn: "೩, ೭ ಮತ್ತು ೧೦ ದಿನಗಳ ಭವಿಷ್ಯದ ಬೆಲೆ ಮತ್ತು ಮಾರಾಟ/ಕಾಯುವಿಕೆ ಸಲಹೆ",
    hi: "3, 7 और 10 दिनों का मूल्य पूर्वानुमान एवं बेचें/रुकें सलाह"
  },
  "3-Day, 7-Day & 10-Day ML Mandi Price Predictions with Sell/Wait signals": {
    kn: "೩, ೭ ಮತ್ತು ೧೦ ದಿನಗಳ ಭವಿಷ್ಯದ ಬೆಲೆ ಮತ್ತು ಮಾರಾಟ/ಕಾಯುವಿಕೆ ಸಲಹೆ",
    hi: "3, 7 और 10 दिनों का मूल्य पूर्वानुमान एवं बेचें/रुकें सलाह"
  },
  "Select Crop:": { kn: "ಬೆಳೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ:", hi: "फसल चुनें:" },
  "Calculating commodity time-series trajectory and market trends...": {
    kn: "ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಪ್ರವೃತ್ತಿ ಮತ್ತು ಸಮಯ ಸರಣಿ ಮುನ್ಸೂಚನೆಯನ್ನು ಲೆಕ್ಕಹಾಕಲಾಗುತ್ತಿದೆ...",
    hi: "बाजार रुझानों और समय-श्रृंखला के आधार पर कीमतों का अनुमान लगाया जा रहा है..."
  },
  "AI Economic Advisory": { kn: "ಎಐ ಆರ್ಥಿಕ ಸಲಹೆ", hi: "एआई आर्थिक सलाह" },
  "Verified AGMARKNET Data (Actual)": { kn: "ಪರಿಶೀಲಿಸಿದ AGMARKNET ಡೇಟಾ (ನೈಜ)", hi: "सत्यापित AGMARKNET डेटा (वास्तविक)" },
  "Today's Market Price": { kn: "ಇಂದಿನ ಮಾರುಕಟ್ಟೆ ಬೆಲೆ", hi: "आज का बाजार भाव" },
  "Today's Mandi Price": { kn: "ಇಂದಿನ ಮಾರುಕಟ್ಟೆ ಬೆಲೆ", hi: "आज का बाजार भाव" },
  "3-Day Forecast": { kn: "೩-ದಿನಗಳ ಮುನ್ಸೂಚನೆ", hi: "3-दिवसीय पूर्वानुमान" },
  "7-Day Forecast": { kn: "೭-ದಿನಗಳ ಮುನ್ಸೂಚನೆ", hi: "7-दिवसीय पूर्वानुमान" },
  "10-Day Forecast": { kn: "೧೦-ದಿನಗಳ ಮುನ್ಸೂಚನೆ", hi: "10-दिवसीय पूर्वानुमान" },
  "Price Trajectory (14-Day History & 10-Day Projection)": {
    kn: "ಬೆಲೆ ಪ್ರವೃತ್ತಿ (೧೪ ದಿನಗಳ ಇತಿಹಾಸ ಮತ್ತು ೧೦ ದಿನಗಳ ಮುನ್ಸೂಚನೆ)",
    hi: "मूल्य प्रक्षेपवक्र (14-दिन का इतिहास और 10-दिन का पूर्वानुमान)"
  },
  "Data points represent daily modal mandi price benchmarks with upper & lower 95% confidence intervals.": {
    kn: "ದೈನಂದಿನ ಮಂಡಿ ದರಗಳು ಮತ್ತು ೯೫% ನಿಖರತೆಯ ಮಿತಿಗಳನ್ನು ಗ್ರಾಫ್ ತೋರಿಸುತ್ತದೆ.",
    hi: "आंकड़े 95% विश्वास अंतराल के साथ दैनिक मॉडल मंडी दरों को दर्शाते हैं।"
  },

  // Stores
  "Nearby Agriculture Input Stores & Dealers": { kn: "ಹತ್ತಿರದ ಕೃಷಿ ಸೇವಾ ಕೇಂದ್ರಗಳು ಮತ್ತು ಅಂಗಡಿಗಳು", hi: "नजदीकी कृषि सेवा केंद्र एवं खाद-बीज भंडार" },
  "Locate verified fertilizers, bio-fungicides & seed retailers near your live location": {
    kn: "ನಿಮ್ಮ ಸ್ಥಳದ ಹತ್ತಿರವಿರುವ ಪ್ರಮಾಣೀಕೃತ ರಸಗೊಬ್ಬರ ಮತ್ತು ಕೀಟನಾಶಕ ಮಳಿಗೆಗಳು",
    hi: "अपने स्थान के पास सत्यापित उर्वरक, कीटनाशक एवं बीज विक्रेता खोजें"
  },
  "Find Stores Near Me": { kn: "ನನ್ನ ಹತ್ತಿರದ ಮಳಿಗೆಗಳನ್ನು ಹುಡುಕಿ", hi: "मेरे नज़दीकी दुकानें खोजें" },
  "Locating stores...": { kn: "ಮಳಿಗೆಗಳನ್ನು ಹುಡುಕಲಾಗುತ್ತಿದೆ...", hi: "दुकानों की खोज जारी है..." },
  "Verified Agri Retailer": { kn: "ಪ್ರಮಾಣೀಕೃತ ಕೃಷಿ ಮಾರಾಟಗಾರ", hi: "सत्यापित कृषि विक्रेता" },
  "Contact Store": { kn: "ಸಂಪರ್ಕಿಸಿ", hi: "दुकान से संपर्क करें" },
  "Directions": { kn: "ದಾರಿಯ ನಕ್ಷೆ", hi: "दिशा-निर्देश" },
  "Distance:": { kn: "ದೂರ:", hi: "दूरी:" },
  "Specialties:": { kn: "ವಿಶೇಷತೆಗಳು:", hi: "उपलब्ध सामग्री:" },

  // Expert Consultation
  "Agricultural Extension Specialist Consultation": { kn: "ಕೃಷಿ ತಜ್ಞರ ನೇರ ಸಮಾಲೋಚನೆ", hi: "कृषि वैज्ञानिक / विशेषज्ञ परामर्श" },
  "Dedicated crop pathologists & agronomists for each plant with stage-specific clinical prescriptions": {
    kn: "ಪ್ರತಿ ಬೆಳೆಗೆ ಮೀಸಲಾದ ರೋಗಶಾಸ್ತ್ರಜ್ಞರು ಮತ್ತು ಹಂತವಾರು ಪರಿಹಾರಗಳು",
    hi: "प्रत्येक पौधे के लिए समर्पित रोग विशेषज्ञ और अवस्था-वार नुस्खे"
  },
  "View All 9 Plant Specialists": { kn: "ಎಲ್ಲಾ ೯ ಸಸ್ಯ ತಜ್ಞರನ್ನು ವೀಕ್ಷಿಸಿ", hi: "सभी 9 पौधा विशेषज्ञों को देखें" },
  "Dedicated Plant Specialists Directory:": { kn: "ಮೀಸಲಾದ ಸಸ್ಯ ತಜ್ಞರ ಪಟ್ಟಿ:", hi: "समर्पित पौध विशेषज्ञों की सूची:" },
  "Senior Solanaceous Crop Pathologist": { kn: "ಹಿರಿಯ ಸೋಲಾನೇಶಿಯಸ್ ಬೆಳೆ ರೋಗಶಾಸ್ತ್ರಜ್ಞರು", hi: "वरिष्ठ सोलानेसी फसल रोग विशेषज्ञ" },
  "University of Agricultural Sciences (UAS), Bengaluru": { kn: "ಕೃಷಿ ವಿಶ್ವವಿದ್ಯಾಲಯ (UAS), ಬೆಂಗಳೂರು", hi: "कृषि विज्ञान विश्वविद्यालय (UAS), बेंगलुरु" },
  "Submit Case to Dedicated Specialist": { kn: "ಮೀಸಲಾದ ತಜ್ಞರಿಗೆ ಕೇಸ್ ಸಲ್ಲಿಸಿ", hi: "समर्पित विशेषज्ञ को केस भेजें" },
  "1. Select Plant / Crop": { kn: "೧. ಸಸ್ಯ / ಬೆಳೆ ಆಯ್ಕೆಮಾಡಿ", hi: "1. पौधा / फसल चुनें" },
  "2. Disease Severity Stage": { kn: "೨. ರೋಗದ ತೀವ್ರತೆಯ ಹಂತ", hi: "2. रोग गंभीरता की अवस्था" },
  "Early Stage (0-15% leaf spots)": { kn: "ಆರಂಭಿಕ ಹಂತ (೦-೧೫% ಎಲೆ ಚುಕ್ಕೆಗಳು)", hi: "प्रारंभिक अवस्था (0-15% धब्बे)" },
  "Moderate Stage (15-35% spreading)": { kn: "ಮಧ್ಯಮ ಹಂತ (೧೫-೩೫% ಹರಡುವಿಕೆ)", hi: "मध्यम अवस्था (15-35% फैलाव)" },
  "Severe Stage (>35% heavy blight)": { kn: "ತೀವ್ರ ಹಂತ (>೩೫% ಭಾರಿ ಬಾಧೆ)", hi: "गंभीर अवस्था (>35% भारी प्रकोप)" },
  "Healthy / Prophylactic Shield": { kn: "ಆರೋಗ್ಯಕರ / ರಕ್ಷಣಾತ್ಮಕ ಕವಚ", hi: "स्वस्थ / निवारक सुरक्षा कवच" },
  "Issue Title": { kn: "ಸಮಸ್ಯೆಯ ಶೀರ್ಷಿಕೆ", hi: "समस्या का शीर्षक" },
  "Farmer Description & Symptoms": { kn: "ರೈತರ ವಿವರಣೆ ಮತ್ತು ಲಕ್ಷಣಗಳು", hi: "किसान का विवरण एवं लक्षण" },
  "Send Dossier to Plant Specialist": { kn: "ವರದಿಯನ್ನು ತಜ್ಞರಿಗೆ ಕಳುಹಿಸಿ", hi: "केस रिपोर्ट विशेषज्ञ को भेजें" },
  "Specialist Stage-Specific Protocol": { kn: "ತಜ್ಞರ ಹಂತವಾರು ಚಿಕಿತ್ಸಾ ಪ್ರೋಟೋಕಾಲ್", hi: "विशेषज्ञ का अवस्था-वार प्रोटोकॉल" },
  "Specialist Consultation": { kn: "ತಜ್ಞರ ಸಮಾಲೋಚನೆ", hi: "विशेषज्ञ परामर्श" },
  "Direct line to Plant Pathology Extension Department": { kn: "ಕೃಷಿ ವಿಸ್ತರಣಾ ಇಲಾಖೆಯೊಂದಿಗೆ ನೇರ ಸಂಪರ್ಕ", hi: "कृषि विस्तार विभाग से सीधा संपर्क" },
  "Live Case Thread": { kn: "ಲೈವ್ ಸಮಾಲೋಚನಾ ಸಂವಾದ", hi: "लाइव केस संवाद" },
  "Select your plant and submit a case to receive a comprehensive, stage-tailored clinical treatment recommendation directly from our verified university crop specialist.": {
    kn: "ವಿಶ್ವವಿದ್ಯಾಲಯದ ಪರಿಣಿತ ಕೃಷಿ ವಿಜ್ಞಾನಿಗಳಿಂದ ಹಂತವಾರು ಚಿಕಿತ್ಸಾ ಮಾರ್ಗದರ್ಶನ ಪಡೆಯಲು ನಿಮ್ಮ ಬೆಳೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ ಕೇಸ್ ಸಲ್ಲಿಸಿ.",
    hi: "सत्यापित कृषि विश्वविद्यालय विशेषज्ञों से अवस्था-वार उपचार प्राप्त करने के लिए अपनी फसल चुनें और केस सबमिट करें।"
  },
  "Quick Specialist Follow-ups:": { kn: "ತಜ್ಞರನ್ನು ಕೇಳಲು ತ್ವರಿತ ಪ್ರಶ್ನೆಗಳು:", hi: "त्वरित विशेषज्ञ प्रश्न:" },
  "Send": { kn: "ಕಳುಹಿಸಿ", hi: "भेजें" },
  "What if it rains shortly after applying the spray?": { kn: "ಸಿಂಪಡಣೆ ಮಾಡಿದ ತಕ್ಷಣ ಮಳೆ ಬಂದರೆ ಏನು ಮಾಡಬೇಕು?", hi: "छिड़काव के तुरंत बाद बारिश हो जाए तो क्या करें?" },
  "What is the exact chemical dosage per liter of water?": { kn: "ಪ್ರತಿ ಲೀಟರ್ ನೀರಿಗೆ ಶಿಫಾರಸು ಮಾಡಿದ ನಿಖರ ಔಷಧ ಪ್ರಮಾಣ ಎಷ್ಟು?", hi: "प्रति लीटर पानी में दवा की सटीक मात्रा क्या है?" },
  "Can I use organic neem and bio-fungicide instead of chemicals?": { kn: "ರಾಸಾಯನಿಕಗಳ ಬದಲಿಗೆ ಸಾವಯವ ಬೇವು ಮತ್ತು ಜೈವಿಕ ಶಿಲೀಂಧ್ರನಾಶಕ ಬಳಸಬಹುದೇ?", hi: "क्या रसायनों के स्थान पर जैविक नीम या बायो-फंगीसाइड इस्तेमाल कर सकते हैं?" },
  "Can I mix this fungicide with urea or NPK fertilizer?": { kn: "ಈ ಶಿಲೀಂಧ್ರನಾಶಕವನ್ನು ಯೂರಿಯಾ ಅಥವಾ ಎನ್‌ಪಿಕೆ ಗೊಬ್ಬರದೊಂದಿಗೆ ಬೆರೆಸಬಹುದೇ?", hi: "क्या इस फफूंदनाशक को यूरिया या एनपीके खाद के साथ मिला सकते हैं?" },

  // Field History
  "Farmer Disease Scan & Field Health Archive": { kn: "ರೈತರ ರೋಗ ಸ್ಕ್ಯಾನ್ ಮತ್ತು ಕ್ಷೇತ್ರ ಇತಿಹಾಸ", hi: "रोग स्कैन और खेत स्वास्थ्य इतिहास" },
  "Chronological history of leaf scans, severity tracking, and treatments applied": {
    kn: "ಎಲೆ ಸ್ಕ್ಯಾನ್‌ಗಳು, ತೀವ್ರತೆ ಮತ್ತು ಕೈಗೊಂಡ ಕ್ರಮಗಳ ದಿನಚರಿ",
    hi: "पत्ती स्कैन, गंभीरता और किए गए उपायों का कालानुक्रमिक इतिहास"
  },
  "Crop": { kn: "ಬೆಳೆ", hi: "फसल" },
  "Severity": { kn: "ತೀವ್ರತೆ", hi: "गंभीरता" },
  "Confidence": { kn: "ಖಚಿತತೆ", hi: "सटीकता" },
  "Affected Area": { kn: "ಬಾಧಿತ ಪ್ರದೇಶ", hi: "प्रभावित क्षेत्र" },
  "Date & Time": { kn: "ದಿನಾಂಕ ಮತ್ತು ಸಮಯ", hi: "दिनांक एवं समय" },
  "Loading history...": { kn: "ಇತಿಹಾಸವನ್ನು ಲೋಡ್ ಮಾಡಲಾಗುತ್ತಿದೆ...", hi: "इतिहास लोड हो रहा है..." },

  // Modals
  "Set Exact Farm Location": { kn: "ನಿಖರವಾದ ಕೃಷಿ ಸ್ಥಳವನ್ನು ನಿಗದಿಪಡಿಸಿ", hi: "सटीक खेत स्थान चुनें" },
  "Search": { kn: "ಹುಡುಕಿ", hi: "खोजें" },
  "Live GPS": { kn: "ಲೈವ್ ಜಿಪಿಎಸ್", hi: "लाइव जीपीएस" },
  "Selected Spot:": { kn: "ಆಯ್ಕೆಮಾಡಿದ ಸ್ಥಳ:", hi: "चयनित स्थान:" },
  "High-Precision Coordinates": { kn: "ಅತ್ಯಂತ ನಿಖರ ನಿರ್ದೇಶಾಂಕಗಳು", hi: "उच्च-सटीक निर्देशांक" },
  "Cancel": { kn: "ರದ್ದುಮಾಡಿ", hi: "रद्द करें" },
  "Apply & Set Live Location": { kn: "ಅನ್ವಯಿಸಿ ಮತ್ತು ಸ್ಥಳ ಹೊಂದಿಸಿ", hi: "लागू करें और स्थान सेट करें" },
  "Farmer Profile & Account Management": { kn: "ರೈತರ ಪ್ರೊಫೈಲ್ ಮತ್ತು ಖಾತೆ ನಿರ್ವಹಣೆ", hi: "किसान प्रोफाइल और खाता प्रबंधन" },
  "Edit Profile Details": { kn: "ಪ್ರೊಫೈಲ್ ವಿವರಗಳನ್ನು ತಿದ್ದಿ", hi: "प्रोफाइल विवरण संपादित करें" },
  "Switch / Login Account": { kn: "ಖಾತೆ ಬದಲಿಸಿ / ಲಾಗಿನ್", hi: "खाता बदलें / लॉगिन करें" },
  "Farmer / User Name": { kn: "ರೈತರ ಹೆಸರು", hi: "किसान का नाम" },
  "Phone Number": { kn: "ಮೊಬೈಲ್ ಸಂಖ್ಯೆ", hi: "फोन नंबर" },
  "Email Address": { kn: "ಇಮೇಲ್ ವಿಳಾಸ", hi: "ईमेल पता" },
  "Farm Location / District": { kn: "ಕೃಷಿ ಸ್ಥಳ / ಜಿಲ್ಲೆ", hi: "खेत का स्थान / ज़िला" },
  "Primary Cultivated Crop": { kn: "ಪ್ರಮುಖ ಬೆಳೆ", hi: "मुख्य फसल" },
  "Default Language": { kn: "ಆದ್ಯತೆಯ ಭಾಷೆ", hi: "पसंदीदा भाषा" },
  "Save Profile Changes": { kn: "ಬದಲಾವಣೆಗಳನ್ನು ಉಳಿಸಿ", hi: "बदलाव सहेजें" },
  "Login or Register with Phone / Email": { kn: "ಮೊಬೈಲ್ / ಇಮೇಲ್ ಮೂಲಕ ಲಾಗಿನ್ ಅಥವಾ ನೋಂದಣಿ", hi: "फोन / ईमेल द्वारा लॉगिन या पंजीकरण" },
  "Mobile Number / Email": { kn: "ಮೊಬೈಲ್ ಸಂಖ್ಯೆ / ಇಮೇಲ್", hi: "मोबाइल नंबर / ईमेल" },
  "Full Name (for new registration)": { kn: "ಪೂರ್ಣ ಹೆಸರು (ಹೊಸ ನೋಂದಣಿಗೆ)", hi: "पूरा नाम (नए पंजीकरण के लिए)" },
  "Login / Access Account": { kn: "ಲಾಗಿನ್ / ಖಾತೆಗೆ ಪ್ರವೇಶಿಸಿ", hi: "लॉगिन करें / खाता खोलें" },
  "Quick Switch Profiles (1-Click Demo)": { kn: "ತ್ವರಿತ ಪ್ರೊಫೈಲ್ ಬದಲಾವಣೆ (ಡೆಮೊ)", hi: "त्वरित प्रोफाइल स्विच (डेमो)" },
  "Click any profile below to instantly switch session, language, and farm location:": {
    kn: "ತಕ್ಷಣವೇ ಭಾಷೆ, ಸ್ಥಳ ಮತ್ತು ಖಾತೆ ಬದಲಾಯಿಸಲು ಕೆಳಗಿನ ಪ್ರೊಫೈಲ್ ಮೇಲೆ ಕ್ಲಿಕ್ ಮಾಡಿ:",
    hi: "भाषा, स्थान और खाता तुरंत बदलने के लिए नीचे किसी भी प्रोफाइल पर क्लिक करें:"
  },
  "Switch": { kn: "ಬದಲಾಯಿಸಿ", hi: "बदलें" },
  "ಬದಲಾಯಿಸಿ": { kn: "ಬದಲಾಯಿಸಿ", hi: "बदलें" },
  "बदलें": { kn: "ಬದಲಾಯಿಸಿ", hi: "बदलें" },

  // Crops
  "Tomato": { kn: "ಟೊಮೆಟೊ", hi: "टमाटर" },
  "Potato": { kn: "ಆಲೂಗಡ್ಡೆ", hi: "आलू" },
  "Corn (Maize)": { kn: "ಮೆಕ್ಕೆಜೋಳ", hi: "मक्का" },
  "Rice (Paddy)": { kn: "ಭತ್ತ", hi: "धान" },
  "Wheat": { kn: "ಗೋಧಿ", hi: "गेहूं" },
  "Bell Pepper": { kn: "ದೊಡ್ಡ ಮೆಣಸಿನಕಾಯಿ", hi: "शिमला मिर्च" },
  "Cotton": { kn: "ಹತ್ತಿ", hi: "कपास" },
  "Apple": { kn: "ಸೇಬು", hi: "सेब" },
  "Grape": { kn: "ದ್ರಾಕ್ಷಿ", hi: "अंगूर" },
  "Corn": { kn: "ಮೆಕ್ಕೆಜೋಳ", hi: "मक्का" },
  "Rice": { kn: "ಭತ್ತ", hi: "धान" },
  "All Crops": { kn: "ಎಲ್ಲಾ ಬೆಳೆಗಳು", hi: "सभी फसलें" },
  "Plant": { kn: "ಸಸ್ಯ", hi: "पौधा" },
  "Healthy Foliage": { kn: "ಆರೋಗ್ಯಕರ ಎಲೆಗಳು", hi: "स्वस्थ पत्तियां" },

  // Plant Pathology & Diseases
  "Tomato Early Blight": { kn: "ಟೊಮೆಟೊ ಆರಂಭಿಕ ಅಂಗಮಾರಿ ರೋಗ", hi: "टमाटर अगेती झुलसा रोग" },
  "Tomato Late Blight": { kn: "ಟೊಮೆಟೊ ತಡವಾದ ಅಂಗಮಾರಿ ರೋಗ", hi: "टमाटर पछेती झुलसा रोग" },
  "Tomato Leaf Mold": { kn: "ಟೊಮೆಟೊ ಎಲೆ ಬೂಜು ರೋಗ", hi: "टमाटर पत्ती फफूंद" },
  "Tomato Septoria Leaf Spot": { kn: "ಟೊಮೆಟೊ ಸೆಪ್ಟೋರಿಯಾ ಎಲೆ ಚುಕ್ಕೆ ರೋಗ", hi: "टमाटर सेप्टोरिया पत्ती धब्बा" },
  "Tomato Spider Mites": { kn: "ಟೊಮೆಟೊ ಕೆಂಪು ಜೇಡ ನುಸಿ", hi: "टमाटर लाल मकड़ी कीट" },
  "Tomato Target Spot": { kn: "ಟೊಮೆಟೊ ಟಾರ್ಗೆಟ್ ಸ್ಪಾಟ್", hi: "टमाटर टारगेट स्पॉट" },
  "Tomato Yellow Leaf Curl Virus": { kn: "ಟೊಮೆಟೊ ಹಳದಿ ಎಲೆ ಮುರುಟು ವೈರಸ್", hi: "टमाटर पीला पत्ती मरोड़ वायरस" },
  "Tomato Mosaic Virus": { kn: "ಟೊಮೆಟೊ ಮೊಸಾಯಿಕ್ ವೈರಸ್", hi: "टमाटर मोज़ेक वायरस" },
  "Tomato Healthy": { kn: "ಆರೋಗ್ಯಕರ ಟೊಮೆಟೊ", hi: "स्वस्थ टमाटर" },
  "Potato Early Blight": { kn: "ಆಲೂಗಡ್ಡೆ ಆರಂಭಿಕ ಅಂಗಮಾರಿ ರೋಗ", hi: "आलू अगेती झुलसा रोग" },
  "Potato Late Blight": { kn: "ಆಲೂಗಡ್ಡೆ ತಡವಾದ ಅಂಗಮಾರಿ ರೋಗ", hi: "आलू पछेती झुलसा रोग" },
  "Potato Healthy": { kn: "ಆರೋಗ್ಯಕರ ಆಲೂಗಡ್ಡೆ", hi: "स्वस्थ आलू" },
  "Corn Common Rust": { kn: "ಮೆಕ್ಕೆಜೋಳ ಸಾಮಾನ್ಯ ತುಕ್ಕು ರೋಗ", hi: "मक्का गेरूई / रतुआ रोग" },
  "Corn Northern Leaf Blight": { kn: "ಮೆಕ್ಕೆಜೋಳ ಉತ್ತರ ಎಲೆ ಅಂಗಮಾರಿ ರೋಗ", hi: "मक्का उत्तरी पत्ती झुलसा" },
  "Corn Gray Leaf Spot": { kn: "ಮೆಕ್ಕೆಜೋಳ ಬೂದು ಎಲೆ ಚುಕ್ಕೆ ರೋಗ", hi: "मक्का ग्रे लीफ स्पॉट" },
  "Corn Healthy": { kn: "ಆರೋಗ್ಯಕರ ಮೆಕ್ಕೆಜೋಳ", hi: "स्वस्थ मक्का" },
  "Rice Brown Spot": { kn: "ಭತ್ತ ಕಂದು ಚುಕ್ಕೆ ರೋಗ", hi: "धान भूरा धब्बा रोग" },
  "Rice Leaf Blast": { kn: "ಭತ್ತ ಎಲೆ ಬೆಂಕಿ ರೋಗ", hi: "धान पत्ती झुलसा / ब्लास्ट" },
  "Rice Neck Blast": { kn: "ಭತ್ತ ಕುತ್ತಿಗೆ ಬೆಂಕಿ ರೋಗ", hi: "धान ग्रीवा ब्लास्ट" },
  "Rice Bacterial Blight": { kn: "ಭತ್ತ ಬ್ಯಾಕ್ಟೀರಿಯಲ್ ಎಲೆ ಕರಕು ರೋಗ", hi: "धान जीवाणु पत्ती झुलसा" },
  "Rice Healthy": { kn: "ಆರೋಗ್ಯಕರ ಭತ್ತ", hi: "स्वस्थ धान" },
  "Wheat Stripe Rust": { kn: "ಗೋಧಿ ಹಳದಿ / ಪಟ್ಟೆ ತುಕ್ಕು ರೋಗ", hi: "गेहूं पीला रतुआ" },
  "Wheat Leaf Rust": { kn: "ಗೋಧಿ ಕಂದು ಎಲೆ ತುಕ್ಕು ರೋಗ", hi: "गेहूं भूरा रतुआ" },
  "Wheat Stem Rust": { kn: "ಗೋಧಿ ಕಪ್ಪು ಕಾಂಡ ತುಕ್ಕು ರೋಗ", hi: "गेहूं काला तना रतुआ" },
  "Wheat Powdery Mildew": { kn: "ಗೋಧಿ ಬೂದಿ ರೋಗ", hi: "गेहूं चूर्णिल आसिता" },
  "Wheat Healthy": { kn: "ಆರೋಗ್ಯಕರ ಗೋಧಿ", hi: "स्वस्थ गेहूं" },
  "Bell Pepper Bacterial Spot": { kn: "ದೊಡ್ಡ ಮೆಣಸಿನಕಾಯಿ ಬ್ಯಾಕ್ಟೀರಿಯಾ ಚುಕ್ಕೆ ರೋಗ", hi: "शिमला मिर्च जीवाणु धब्बा रोग" },
  "Bell Pepper Healthy": { kn: "ಆರೋಗ್ಯಕರ ದೊಡ್ಡ ಮೆಣಸಿನಕಾಯಿ", hi: "स्वस्थ शिमला मिर्च" },
  "Cotton Bacterial Blight": { kn: "ಹತ್ತಿ ಬ್ಯಾಕ್ಟೀರಿಯಾ ಕಪ್ಪು ತೋಳು ರೋಗ", hi: "कपास जीवाणु झुलसा / ब्लैक आर्म" },
  "Cotton Healthy": { kn: "ಆರೋಗ್ಯಕರ ಹತ್ತಿ", hi: "स्वस्थ कपास" },
  "Apple Scab": { kn: "ಸೇಬು ಸ್ಕ್ಯಾಬ್ ರೋಗ", hi: "सेब स्कैब रोग" },
  "Apple Black Rot": { kn: "ಸೇಬು ಕಪ್ಪು ಕೊಳೆತ ರೋಗ", hi: "सेब काला सड़न रोग" },
  "Apple Cedar Apple Rust": { kn: "ಸೇಬು ಸಿಡಾರ್ ತುಕ್ಕು ರೋಗ", hi: "सेब सीडार रतुआ" },
  "Apple Healthy": { kn: "ಆರೋಗ್ಯಕರ ಸೇಬು", hi: "स्वस्थ सेब" },
  "Grape Black Rot": { kn: "ದ್ರಾಕ್ಷಿ ಕಪ್ಪು ಕೊಳೆತ ರೋಗ", hi: "अंगूर काला सड़न रोग" },
  "Grape Esca": { kn: "ದ್ರಾಕ್ಷಿ ಎಸ್ಕಾ ರೋಗ", hi: "अंगूर एस्का रोग" },
  "Grape Leaf Blight": { kn: "ದ್ರಾಕ್ಷಿ ಎಲೆ ಅಂಗಮಾರಿ ರೋಗ", hi: "अंगूर पत्ती झुलसा" },
  "Grape Healthy": { kn: "ಆರೋಗ್ಯಕರ ದ್ರಾಕ್ಷಿ", hi: "स्वस्थ अंगूर" },
  "Early Blight": { kn: "ಆರಂಭಿಕ ಅಂಗಮಾರಿ ರೋಗ", hi: "अगेती झुलसा रोग" },
  "Late Blight": { kn: "ತಡವಾದ ಅಂಗಮಾರಿ ರೋಗ", hi: "पछेती झुलसा रोग" },
  "Common Rust": { kn: "ಸಾಮಾನ್ಯ ತುಕ್ಕು ರೋಗ", hi: "सामान्य रतुआ रोग" },
  "Leaf Blast": { kn: "ಎಲೆ ಬೆಂಕಿ ರೋಗ", hi: "पत्ती ब्लास्ट रोग" },
  "Bacterial Blight": { kn: "ಬ್ಯಾಕ್ಟೀರಿಯಾ ಅಂಗಮಾರಿ ರೋಗ", hi: "जीवाणु झुलसा रोग" },

  // Satellite notices & metrics
  "No Agricultural Vegetation / Crop Canopy Detected at this Location": {
    kn: "ಈ ಸ್ಥಳದಲ್ಲಿ ಯಾವುದೇ ಕೃಷಿ ಬೆಳೆ ಅಥವಾ ಸಸ್ಯವರ್ಗ ಕಂಡುಬಂದಿಲ್ಲ",
    hi: "इस स्थान पर कोई कृषि फसल या वनस्पति आवरण नहीं पाया गया"
  },
  "A 4x4 field grid map is only created when active crop canopy / agricultural vegetation exists directly under the map marker.": {
    kn: "ನಕ್ಷೆಯ ಮಾರ್ಕರ್ ಅಡಿಯಲ್ಲಿ ಸಕ್ರಿಯ ಕೃಷಿ ಬೆಳೆ ಅಥವಾ ಸಸ್ಯವರ್ಗವಿದ್ದಾಗ ಮಾತ್ರ ೪x೪ ಜಮೀನು ಗ್ರಿಡ್ ನಕ್ಷೆಯನ್ನು ರಚಿಸಲಾಗುತ್ತದೆ.",
    hi: "मानचित्र मार्कर के नीचे सक्रिय कृषि फसल या वनस्पति होने पर ही 4x4 खेत ग्रिड मानचित्र बनाया जाता है।"
  },
  "The selected coordinates show absence of crop canopy or agricultural vegetation.": {
    kn: "ಆಯ್ಕೆಮಾಡಿದ ನಿರ್ದೇಶಾಂಕಗಳಲ್ಲಿ ಬೆಳೆಯ ಅಥವಾ ಕೃಷಿ ಸಸ್ಯವರ್ಗದ ಅನುಪಸ್ಥಿತಿಯಿದೆ.",
    hi: "चयनित निर्देशांकों पर फसल या कृषि वनस्पति की अनुपस्थिति है।"
  },
  "Targeted Bio-Stimulant Spray & Soil Drenching": {
    kn: "ಗುರಿಪಡಿಸಿದ ಜೈವಿಕ ಉತ್ತೇಜಕ ಸಿಂಪಡಣೆ ಮತ್ತು ಮಣ್ಣಿನ ಸಂರಕ್ಷಣೆ",
    hi: "लक्षित बायो-उत्तेजक छिड़काव और मृदा उपचार"
  },
  "Optimal Health": { kn: "ಅತ್ಯುತ್ತಮ ಆರೋಗ್ಯ", hi: "इष्टतम स्वास्थ्य" },
  "Moderate Stress": { kn: "ಮಧ್ಯಮ ಒತ್ತಡ", hi: "मध्यम तनाव" },
  "High Stress": { kn: "ತೀವ್ರ ಒತ್ತಡ", hi: "उच्च तनाव" },
  "Dense Canopy": { kn: "ದಟ್ಟ ಬೆಳೆ", hi: "घनी फसल" },
  "Moderate Vegetation": { kn: "ಮಧ್ಯಮ ಸಸ್ಯವರ್ಗ", hi: "मध्यम वनस्पति" },
  "Sparse Canopy": { kn: "ವಿರಳ ಬೆಳೆ", hi: "विरल फसल" },
  "Non-Vegetated / Bare Soil": { kn: "ಸಸ್ಯವರ್ಗವಿಲ್ಲ / ಬಂಜರು ಮಣ್ಣು", hi: "वनस्पतिहीन / बंजर भूमि" },
  "Dense Vegetation": { kn: "ದಟ್ಟ ಸಸ್ಯವರ್ಗ", hi: "घनी वनस्पति" },
  "Sparse / Stressed": { kn: "ವಿರಳ / ಒತ್ತಡದ ಬೆಳೆ", hi: "विरल / तनावग्रस्त" },
  "Bare Soil / Non-Vegetated": { kn: "ಬಂಜರು ಮಣ್ಣು / ಸಸ್ಯವರ್ಗವಿಲ್ಲ", hi: "बंजर मिट्टी / वनस्पतिहीन" },
  "ESRI Optical Canopy Indices": { kn: "ಇಎಸ್‌ಆರ್‌ಐ ಆಪ್ಟಿಕಲ್ ಹಸಿರು ಸೂಚ್ಯಂಕಗಳು", hi: "ईएसआरआई ऑप्टिकल हरियाली इंडेक्स" },
  "ESRI World Imagery (GLI)": { kn: "ಇಎಸ್‌ಆರ್‌ಐ ವರ್ಲ್ಡ್ ಇಮೇಜರಿ (ಜಿಎಲ್‌ಐ)", hi: "ईएसआरआई वर्ल्ड इमेजरी (जीएलआई)" },

  // Camera & Diagnostics
  "No plant leaf detected in the frame. Please align the leaf clearly inside the green reticle.": {
    kn: "ಚೌಕಟ್ಟಿನಲ್ಲಿ ಯಾವುದೇ ಸಸ್ಯದ ಎಲೆ ಕಂಡುಬಂದಿಲ್ಲ. ದಯವಿಟ್ಟು ಹಸಿರು ಚೌಕಟ್ಟಿನೊಳಗೆ ಎಲೆಯನ್ನು ಸ್ಪಷ್ಟವಾಗಿ ಇರಿಸಿ.",
    hi: "फ्रेम में पौधे की कोई पत्ती नहीं पाई गई। कृपया हरे फ्रेम के अंदर पत्ती को स्पष्ट रूप से रखें।"
  },
  "Leaf detected! Hold steady...": { kn: "ಎಲೆ ಪತ್ತೆಯಾಗಿದೆ! ಸ್ಥಿರವಾಗಿ ಹಿಡಿಯಿರಿ...", hi: "पत्ती पाई गई! स्थिर रखें..." },
  "Scanning leaf...": { kn: "ಎಲೆಯನ್ನು ಸ್ಕ್ಯಾನ್ ಮಾಡಲಾಗುತ್ತಿದೆ...", hi: "पत्ती को स्कैन किया जा रहा है..." },
  "Align crop leaf inside green frame": { kn: "ಹಸಿರು ಚೌಕಟ್ಟಿನೊಳಗೆ ಬೆಳೆಯ ಎಲೆಯನ್ನು ಜೋಡಿಸಿ", hi: "हरे फ्रेम के अंदर फसल की पत्ती को संरेखित करें" },
  "Hold and Wait": { kn: "ಕಾಯಿರಿ (ಹೋಲ್ಡ್)", hi: "प्रतीक्षा करें (होल्ड)" },
  "Sell Now": { kn: "ಈಗಲೇ ಮಾರಿ", hi: "अभी बेचें" },
  "Wait and Sell (Hold)": { kn: "ಕಾಯಿರಿ ಮತ್ತು ನಂತರ ಮಾರಿ (ಹೋಲ್ಡ್)", hi: "प्रतीक्षा करें और बेचें (होल्ड)" },
  "Sell Immediately (Clear)": { kn: "ತಕ್ಷಣವೇ ಮಾರಿ (ತೆರವುಗೊಳಿಸಿ)", hi: "तुरंत बेचें (निकासी)" },
  "Hold and Watch": { kn: "ಹೋಲ್ಡ್ ಮಾಡಿ ಗಮನಿಸಿ", hi: "होल्ड करें और देखें" },
  "No active pathogen hazard alerts.": { kn: "ಯಾವುದೇ ಸಕ್ರಿಯ ರೋಗಕಾರಕ ಅಪಾಯದ ಎಚ್ಚರಿಕೆಗಳಿಲ್ಲ.", hi: "कोई सक्रिय रोगज़नक़ जोखिम चेतावनी नहीं।" },
  "No plant scans recorded yet.": { kn: "ಇನ್ನೂ ಯಾವುದೇ ಸಸ್ಯ ಸ್ಕ್ಯಾನ್ ದಾಖಲಾಗಿಲ್ಲ.", hi: "अभी तक कोई पौधा स्कैन दर्ज नहीं हुआ।" },
  "Open Full Diagnostic Dossier": { kn: "ಸಂಪೂರ್ಣ ರೋಗನಿರ್ಣಯ ವರದಿ ತೆರೆಯಿರಿ", hi: "पूर्ण नैदानिक डोजियर खोलें" },
  "Recent Scan Detected:": { kn: "ಇತ್ತೀಚಿನ ಸ್ಕ್ಯಾನ್ ಫಲಿತಾಂಶ:", hi: "हालिया स्कैन परिणाम:" },
  "View Action Plan": { kn: "ಕ್ರಮ ಯೋಜನೆ ವೀಕ್ಷಿಸಿ", hi: "कार्य योजना देखें" },
  "Take a scan to track plant health history over time.": { kn: "ಸಮಯಕ್ಕೆ ಸರಿಯಾಗಿ ಸಸ್ಯದ ಆರೋಗ್ಯ ತಿಳಿಯಲು ಸ್ಕ್ಯಾನ್ ಮಾಡಿ.", hi: "पौधे के स्वास्थ्य पर नजर रखने के लिए एक स्कैन लें।" },
  "Searching places and villages…": { kn: "ಸ್ಥಳಗಳು ಮತ್ತು ಹಳ್ಳಿಗಳನ್ನು ಹುಡುಕಲಾಗುತ್ತಿದೆ…", hi: "स्थानों और गांवों की खोज की जा रही है…" },
  "No places found. Please try a different village, town, or PIN code.": {
    kn: "ಯಾವುದೇ ಸ್ಥಳ ಕಂಡುಬಂದಿಲ್ಲ. ದಯವಿಟ್ಟು ಬೇರೆ ಗ್ರಾಮ, ಪಟ್ಟಣ ಅಥವಾ ಪಿನ್ ಕೋಡ್ ಪ್ರಯತ್ನಿಸಿ.",
    hi: "कोई स्थान नहीं मिला। कृपया भिन्न गाँव, शहर या पिन कोड आज़माएँ।"
  },
  "Search lookup failed. Please try again.": { kn: "ಹುಡುಕಾಟ ವಿಫಲವಾಗಿದೆ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.", hi: "खोज विफल रही। कृपया पुनः प्रयास करें।" },
  "High-Precision Coordinates": { kn: "ಉನ್ನತ ನಿಖರತೆಯ ನಿರ್ದೇಶಾಂಕಗಳು", hi: "उच्च सटीकता निर्देशांक" },
  "Loading address...": { kn: "ವಿಳಾಸವನ್ನು ಲೋಡ್ ಮಾಡಲಾಗುತ್ತಿದೆ...", hi: "पता लोड हो रहा है..." },
  "Loading conversation...": { kn: "ಸಂಭಾಷಣೆಯನ್ನು ಲೋಡ್ ಮಾಡಲಾಗುತ್ತಿದೆ...", hi: "बातचीत लोड हो रही है..." },
  "Ask follow-up question to the specialist...": { kn: "ತಜ್ಞರಿಗೆ ನಿಮ್ಮ ಪ್ರಶ್ನೆಯನ್ನು ಕೇಳಿ...", hi: "विशेषज्ञ से कोई भी प्रश्न पूछें..." },
  "Type village, taluk, town, city, or PIN code (e.g. Kolar, Mandya, 560064)...": {
    kn: "ಗ್ರಾಮ, ತಾಲೂಕು, ಪಟ್ಟಣ, ಅಥವಾ ಪಿನ್ ಕೋಡ್ ಟೈಪ್ ಮಾಡಿ (ಉದಾ. ಕೋಲಾರ, ಮಂಡ್ಯ, 560064)...",
    hi: "गांव, तहसील, कस्बा, शहर या पिन कोड दर्ज करें (उदा. कोलार, 560064)..."
  },
  "Enter your name": { kn: "ನಿಮ್ಮ ಹೆಸರನ್ನು ನಮೂದಿಸಿ", hi: "अपना नाम दर्ज करें" },
  "+91 98765 43210 or email": { kn: "+91 98765 43210 ಅಥವಾ ಇಮೇಲ್", hi: "+91 98765 43210 या ईमेल" },
  "Describe symptoms, field area affected, and recent weather...": {
    kn: "ರೋಗದ ಲಕ್ಷಣಗಳು, ಬಾಧಿತ ಜಮೀನಿನ ವಿಸ್ತೀರ್ಣ ಮತ್ತು ಇತ್ತೀಚಿನ ಹವಾಮಾನವನ್ನು ವಿವರಿಸಿ...",
    hi: "लक्षण, प्रभावित खेत क्षेत्र और हाल के मौसम का वर्णन करें..."
  },
  "Suspected Early Blight & Foliar Necrosis": {
    kn: "ಆರಂಭಿಕ ಅಂಗಮಾರಿ ಮತ್ತು ಎಲೆ ಕೊಳೆತ ರೋಗದ ಶಂಕೆ",
    hi: "संभावित अगेती झुलसा और पत्ती परिगलन"
  },
  "Noticed circular concentric brown spots on lower foliage spreading upwards. High humidity observed over the last 3 days.": {
    kn: "ಕೆಳಗಿನ ಎಲೆಗಳಲ್ಲಿ ಕಂದು ಬಣ್ಣದ ವೃತ್ತಾಕಾರದ ಚುಕ್ಕೆಗಳು ಕಂಡುಬಂದಿದ್ದು ಮೇಲಕ್ಕೆ ಹರಡುತ್ತಿವೆ. ಕಳೆದ ೩ ದಿನಗಳಿಂದ ಹೆಚ್ಚಿನ ತೇವಾಂಶವಿದೆ.",
    hi: "निचली पत्तियों पर गोलाकार भूरे धब्बे दिखाई दिए जो ऊपर की ओर फैल रहे हैं। पिछले 3 दिनों में उच्च आर्द्रता देखी गई।"
  },
  "Early Stage Protocol": { kn: "ಆರಂಭಿಕ ಹಂತದ ಪ್ರೋಟೋಕಾಲ್", hi: "प्रारंभिक अवस्था प्रोटोकॉल" },
  "Moderate Stage Protocol": { kn: "ಮಧ್ಯಮ ಹಂತದ ಪ್ರೋಟೋಕಾಲ್", hi: "मध्यम अवस्था प्रोटोकॉल" },
  "Severe Stage Protocol": { kn: "ತೀವ್ರ ಹಂತದ ಪ್ರೋಟೋಕಾಲ್", hi: "गंभीर अवस्था प्रोटोकॉल" },
  "Healthy Stage Protocol": { kn: "ಆರೋಗ್ಯಕರ ಹಂತದ ಪ್ರೋಟೋಕಾಲ್", hi: "स्वस्थ अवस्था प्रोटोकॉल" },
  "Halt active fungal mycelial penetration and arrest lesion expansion.": {
    kn: "ಶಿಲೀಂಧ್ರದ ಬೆಳವಣಿಗೆಯನ್ನು ತಡೆಯಿರಿ ಮತ್ತು ರೋಗ ಹರಡುವಿಕೆಯನ್ನು ನಿಯಂತ್ರಿಸಿ.",
    hi: "सक्रिय कवक के प्रसार को रोकें और घावों के फैलाव को नियंत्रित करें।"
  },
  "Loading protocol...": { kn: "ಶಿಷ್ಟಾಚಾರ ಲೋಡ್ ಆಗುತ್ತಿದೆ...", hi: "प्रोटोकॉल लोड हो रहा है..." },
  "Loading chemical...": { kn: "ಔಷಧಿ ವಿವರ ಲೋಡ್ ಆಗುತ್ತಿದೆ...", hi: "दवा लोड हो रही है..." },
  "Loading timing...": { kn: "ಸಮಯ ಲೋಡ್ ಆಗುತ್ತಿದೆ...", hi: "समय लोड हो रहा है..." },

  // Weather descriptions & risk
  "Favorable conditions for fungal spore germination. High morning dew and moderate canopy temperatures.": {
    kn: "ಶಿಲೀಂಧ್ರ ಬೀಜಕಗಳ ಬೆಳವಣಿಗೆಗೆ ಅನುಕೂಲಕರ ವಾತಾವರಣವಿದೆ. ಬೆಳಗಿನ ಹೆಚ್ಚಿನ ಇಬ್ಬನಿ ಮತ್ತು ಎಲೆಗಳ ತೇವಾಂಶವಿದೆ.",
    hi: "कवक बीजाणुओं के अंकुरण के लिए अनुकूल परिस्थितियां। सुबह की अधिक ओस और मध्यम तापमान।"
  },
  "Apply preventive bio-fungicide (Trichoderma viride @ 5g/L) during morning hours. Ensure adequate field drainage.": {
    kn: "ಬೆಳಗಿನ ಜಾವದಲ್ಲಿ ತಡೆಗಟ್ಟುವ ಜೈವಿಕ ಶಿಲೀಂಧ್ರನಾಶಕ (ಟ್ರೈಕೋಡರ್ಮಾ ವಿರಿಡೆ @ ೫ ಗ್ರಾಂ/ಲೀಟರ್) ಸಿಂಪಡಿಸಿ. ಹೊಲದಲ್ಲಿ ನೀರು ನಿಲ್ಲದಂತೆ ನೋಡಿಕೊಳ್ಳಿ.",
    hi: "सुबह के समय निवारक जैव-कवकनाशी (ट्राइकोडर्मा विरिडे @ 5 ग्राम/लीटर) का छिड़काव करें। खेत में उचित जल निकासी सुनिश्चित करें।"
  },
  "Moderate risk of fungal pathogens. Preventive bio-control recommended.": {
    kn: "ಶಿಲೀಂಧ್ರ ರೋಗಕಾರಕಗಳ ಮಧ್ಯಮ ಅಪಾಯ. ತಡೆಗಟ್ಟುವ ಜೈವಿಕ ನಿಯಂತ್ರಣ ಶಿಫಾರಸು ಮಾಡಲಾಗಿದೆ.",
    hi: "कवक रोगजनकों का मध्यम जोखिम। निवारक जैव-नियंत्रण की सिफारिश की जाती है।"
  },
  "High pathogen risk. Humid microclimate favorable for blight & mildews.": {
    kn: "ಹೆಚ್ಚಿನ ರೋಗಕಾರಕ ಅಪಾಯ. ತೇವಾಂಶದ ವಾತಾವರಣವು ಅಂಗಮಾರಿ ಮತ್ತು ಬೂದಿ ರೋಗಕ್ಕೆ ಅನುಕೂಲಕರವಾಗಿದೆ.",
    hi: "उच्च रोगजनक जोखिम। आर्द्र सूक्ष्म जलवायु झुलसा और फफूंदी के लिए अनुकूल है।"
  },
  "Low pathogen risk. Canopy microclimate is dry and stable.": {
    kn: "ಕಡಿಮೆ ರೋಗಕಾರಕ ಅಪಾಯ. ಹವಾಮಾನವು ಶುಷ್ಕ ಮತ್ತು ಸ್ಥಿರವಾಗಿದೆ.",
    hi: "कम रोगजनक जोखिम। फसल का सूक्ष्म वातावरण शुष्क और स्थिर है।"
  },
  "Critical pathogen risk. Immediate protective foliar spray advised.": {
    kn: "ಅತ್ಯಂತ ಗಂಭೀರ ರೋಗಕಾರಕ ಅಪಾಯ. ತಕ್ಷಣದ ರಕ್ಷಣಾತ್ಮಕ ಎಲೆ ಸಿಂಪಡಣೆ ಸಲಹೆ ಮಾಡಲಾಗಿದೆ.",
    hi: "गंभीर रोगजनक जोखिम। तत्काल सुरक्षात्मक छिड़काव की सलाह दी जाती है।"
  },
  "Low Risk": { kn: "ಕಡಿಮೆ ಅಪಾಯ", hi: "कम जोखिम" },
  "Moderate Risk": { kn: "ಮಧ್ಯಮ ಅಪಾಯ", hi: "मध्यम जोखिम" },
  "High Risk": { kn: "ಹೆಚ್ಚಿನ ಅಪಾಯ", hi: "उच्च जोखिम" },
  "Critical Risk": { kn: "ಗಂಭೀರ ಅಪಾಯ", hi: "गंभीर जोखिम" },
  "Very High Risk": { kn: "ಅತ್ಯಂತ ಹೆಚ್ಚಿನ ಅಪಾಯ", hi: "बहुत उच्च जोखिम" },
  "Clear Sky": { kn: "ಸ್ವಚ್ಛ ಆಕಾಶ", hi: "साफ आसमान" },
  "Few Clouds": { kn: "ಸ್ವಲ್ಪ ಮೋಡ", hi: "हल्के बादल" },
  "Scattered Clouds": { kn: "ಚದುರಿದ ಮೋಡಗಳು", hi: "बिखरे बादल" },
  "Broken Clouds": { kn: "ಭಾಗಶಃ ಮೋಡ ಕವಿದ", hi: "आंशिक रूप से बादल" },
  "Overcast Clouds": { kn: "ಮೋಡ ಮುಸುಕಿದ ವಾತಾವರಣ", hi: "घने बादल" },
  "Light Rain": { kn: "ಹಗುರ ಮಳೆ", hi: "हल्की बारिश" },
  "Moderate Rain": { kn: "ಮಧ್ಯಮ ಮಳೆ", hi: "मध्यम बारिश" },
  "Heavy Rain": { kn: "ಭಾರಿ ಮಳೆ", hi: "भारी बारिश" },
  "Thunderstorm": { kn: "ಗುಡುಗು ಸಹಿತ ಮಳೆ", hi: "आंधी-तूफान" },
  "Mist": { kn: "ಮಂಜು", hi: "धुंध" },
  "Haze": { kn: "ದಟ್ಟ ಮಂಜು", hi: "कुहासा" },
  "Fog": { kn: "ದಟ್ಟ ಮಂಜು", hi: "कोहरा" },

  // Specialists & Names
  "Dr. K. Rao": { kn: "ಡಾ. ಕೆ. ರಾವ್", hi: "डॉ. के. राव" },
  "Dr. Meera Sharma": { kn: "ಡಾ. ಮೀರಾ ಶರ್ಮಾ", hi: "डॉ. मीरा शर्मा" },
  "Dr. Rajeshwari Patil": { kn: "ಡಾ. ರಾಜೇಶ್ವರಿ ಪಾಟೀಲ್", hi: "डॉ. राजेश्वरी पाटिल" },
  "Dr. Ananda Kumar": { kn: "ಡಾ. ಆನಂದ್ ಕುಮಾರ್", hi: "डॉ. आनंद कुमार" },
  "Dr. Harpreet Singh": { kn: "ಡಾ. ಹರ್‌ಪ್ರೀತ್ ಸಿಂಗ್", hi: "डॉ. हरप्रीत सिंह" },
  "Dr. Lakshmi Narayanan": { kn: "ಡಾ. ಲಕ್ಷ್ಮಿ ನಾರಾಯಣನ್", hi: "डॉ. लक्ष्मी नारायणन" },
  "Dr. Ramesh Chander": { kn: "ಡಾ. ರಮೇಶ್ ಚಂದರ್", hi: "डॉ. रमेश चंदर" },
  "Dr. Sunil Dogra": { kn: "ಡಾ. ಸುನಿಲ್ ಡೋಗ್ರಾ", hi: "डॉ. सुनील डोगरा" },
  "Dr. Vinod Jadhav": { kn: "ಡಾ. ವಿನೋದ್ ಜಾಧವ್", hi: "डॉ. विनोद जाधव" },
  "Ramesh Patel": { kn: "ರಮೇಶ್ ಪಟೇಲ್", hi: "रमेश पटेल" },
  "Suresh Gowda": { kn: "ಸುರೇಶ್ ಗೌಡ", hi: "सुरेश गौड़ा" },
  "Vikram Singh": { kn: "ವಿಕ್ರಮ್ ಸಿಂಗ್", hi: "विक्रम सिंह" },
  "Kolar APMC Mandi": { kn: "ಕೋಲಾರ ಎಪಿಎಂಸಿ ಮಂಡಿ", hi: "कोलार एपीएमसी मंडी" },
  "Projected price peak in 7 days. Holding harvest suggested.": {
    kn: "೭ ದಿನಗಳಲ್ಲಿ ಗರಿಷ್ಠ ಬೆಲೆ ನಿರೀಕ್ಷಿಸಲಾಗಿದೆ. ಕೊಯ್ಲು ತಡೆಹಿಡಿಯಲು ಸಲಹೆ ಮಾಡಲಾಗಿದೆ.",
    hi: "7 दिनों में उच्चतम भाव का अनुमान है। फसल रोककर रखने की सलाह दी जाती है।"
  },
  "Bengaluru Rural • Tomato • English": {
    kn: "ಬೆಂಗಳೂರು ಗ್ರಾಮಾಂತರ • ಟೊಮೆಟೊ • ಇಂಗ್ಲಿಷ್",
    hi: "बेंगलुरु ग्रामीण • टमाटर • अंग्रेजी"
  },
  "Kolar • Potato • ಕನ್ನಡ (Kannada)": {
    kn: "ಕೋಲಾರ • ಆಲೂಗಡ್ಡೆ • ಕನ್ನಡ",
    hi: "कोलार • आलू • कन्नड़"
  },
  "Ludhiana • Wheat • हिंदी (Hindi)": {
    kn: "ಲುಧಿಯಾನ • ಗೋಧಿ • ಹಿಂದಿ",
    hi: "लुधियाना • गेहूँ • हिंदी"
  },
  "Extension Specialist • All Crops": {
    kn: "ವಿಸ್ತರಣಾ ತಜ್ಞರು • ಎಲ್ಲಾ ಬೆಳೆಗಳು",
    hi: "विस्तार विशेषज्ञ • सभी फसलें"
  },
  "Alternaria solani": {
    kn: "ಆಲ್ಟರ್ನೇರಿಯಾ ಸೊಲಾನಿ",
    hi: "अल्टरनेरिया सोलानी"
  },
  "ESRI World Imagery Optical": {
    kn: "ಇಎಸ್‌ಆರ್‌ಐ ವರ್ಲ್ಡ್ ಇಮೇಜರಿ",
    hi: "ईएसआरआई वर्ल्ड इमेजरी"
  },
  "ESRI World Imagery": {
    kn: "ಇಎಸ್‌ಆರ್‌ಐ ವರ್ಲ್ಡ್ ಇಮೇಜರಿ",
    hi: "ईएसआरआई वर्ल्ड इमेजरी"
  },
  "Loading...": { kn: "ಲೋಡ್ ಆಗುತ್ತಿದೆ...", hi: "लोड हो रहा है..." },
  "Loading scan...": { kn: "ಸ್ಕ್ಯಾನ್ ಲೋಡ್ ಆಗುತ್ತಿದೆ...", hi: "स्कैन लोड हो रहा है..." },
  "Evaluating...": { kn: "ಮೌಲ್ಯಮಾಪನ ಮಾಡಲಾಗುತ್ತಿದೆ...", hi: "मूल्यांकन जारी है..." },
  "Detecting your location…": { kn: "ನಿಮ್ಮ ಸ್ಥಳವನ್ನು ಪತ್ತೆಹಚ್ಚಲಾಗುತ್ತಿದೆ…", hi: "आपका स्थान पता लगाया जा रहा है…" },
  "Assessing relative humidity and temperature suitability for fungal spores...": {
    kn: "ಶಿಲೀಂಧ್ರ ಬೀಜಕಗಳ ಹರಡುವಿಕೆಗೆ ತೇವಾಂಶ ಮತ್ತು ತಾಪಮಾನದ ಸೂಕ್ತತೆಯನ್ನು ಪರಿಶೀಲಿಸಲಾಗುತ್ತಿದೆ...",
    hi: "फफूंद बीजाणुओं के लिए सापेक्ष आर्द्रता और तापमान की उपयुक्तता का आकलन किया जा रहा है..."
  },
  "Loading agronomic advisory...": { kn: "ಕೃಷಿ ಸಲಹೆಯನ್ನು ಲೋಡ್ ಮಾಡಲಾಗುತ್ತಿದೆ...", hi: "कृषि संबंधी सलाह लोड हो रही है..." },
  "AI Scan": { kn: "ಎಐ ಸ್ಕ್ಯಾನ್", hi: "एआई स्कैन" },
  "Real-Time": { kn: "ನೈಜ-ಸಮಯ", hi: "रीयल-टाइम" },
  "WAIT & SELL": { kn: "ಕಾಯಿರಿ ಮತ್ತು ಮಾರಿ", hi: "रुकें और बेचें" },
  "SELL NOW": { kn: "ಈಗಲೇ ಮಾರಿ", hi: "अभी बेचें" },
  "HOLD": { kn: "ಹಿಡಿದುಕೊಳ್ಳಿ", hi: "होल्ड करें" },
  "SELL": { kn: "ಮಾರಿ", hi: "बेचें" },
  "WAIT": { kn: "ಕಾಯಿರಿ", hi: "रुकें" },
  "Wait and Sell (Hold)": { kn: "ಕಾಯಿರಿ ಮತ್ತು ಮಾರಿ (ಹಿಡಿದುಕೊಳ್ಳಿ)", hi: "रुकें और बेचें (होल्ड करें)" },
  "Wait and Sell (Short Hold 5-7 Days)": { kn: "ಕಾಯಿರಿ ಮತ್ತು ಮಾರಿ (೫-೭ ದಿನಗಳು ಹಿಡಿದುಕೊಳ್ಳಿ)", hi: "रुकें और बेचें (5-7 दिन रुकें)" },
  "Sell Now": { kn: "ಈಗಲೇ ಮಾರಿ", hi: "अभी बेचें" },
  "Sell Now (Perishable)": { kn: "ಈಗಲೇ ಮಾರಿ (ಬೇಗ ಕೆಡುವ ಸರಕು)", hi: "अभी बेचें (शीघ्र खराब होने वाली फसल)" },
  "Monitor Closely / Staggered Sale": { kn: "ಸೂಕ್ಷ್ಮವಾಗಿ ಗಮನಿಸಿ / ಹಂತ-ಹಂತವಾಗಿ ಮಾರಿ", hi: "बारीकी से निगरानी करें / चरणबद्ध बिक्री" },
  "Strong Bullish": { kn: "ಬಲವಾದ ಏರಿಕೆಯ ಪ್ರವೃತ್ತಿ", hi: "मजबूत तेजी" },
  "Mild Bullish": { kn: "ಸಾಧಾರಣ ಏರಿಕೆಯ ಪ್ರವೃತ್ತಿ", hi: "मामूली तेजी" },
  "Stable": { kn: "ಸ್ಥಿರ", hi: "स्थिर" },
  "Bearish": { kn: "ಇಳಿಕೆಯ ಪ್ರವೃತ್ತಿ", hi: "मंदी" },
  "Volatile": { kn: "ಅಸ್ಥಿರ", hi: "अस्थिर" },
  "No scans saved yet. Use your camera or upload a leaf photo to diagnose plant health.": {
    kn: "ಇನ್ನೂ ಯಾವುದೇ ಸ್ಕ್ಯಾನ್‌ಗಳನ್ನು ಉಳಿಸಲಾಗಿಲ್ಲ. ಸಸ್ಯದ ಆರೋಗ್ಯ ತಿಳಿಯಲು ಕ್ಯಾಮರಾ ಬಳಸಿ ಅಥವಾ ಎಲೆಯ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.",
    hi: "अभी तक कोई स्कैन सहेजा नहीं गया है। पौधे के स्वास्थ्य की जांच के लिए अपने कैमरे का उपयोग करें या पत्ती की फोटो अपलोड करें।"
  },
  "Scan Leaf Now": { kn: "ಈಗಲೇ ಎಲೆ ಸ್ಕ್ಯಾನ್ ಮಾಡಿ", hi: "अब पत्ती स्कैन करें" },
  "New Scan": { kn: "ಹೊಸ ಸ್ಕ್ಯಾನ್", hi: "नया स्कैन" },
  "Expert": { kn: "ತಜ್ಞರು", hi: "विशेषज्ञ" },
  "Healthy Foliage": { kn: "ಆರೋಗ್ಯಕರ ಎಲೆಗಳು", hi: "स्वस्थ पत्तियां" },
  "Plant": { kn: "ಸಸ್ಯ", hi: "पौधा" },
  "Recent": { kn: "ಇತ್ತೀಚಿನ", hi: "हालिया" },
  "View Diagnosis Dossier": { kn: "ರೋಗನಿರ್ಣಯ ವರದಿ ವೀಕ್ಷಿಸಿ", hi: "नैदानिक डोजियर देखें" },
  "Locating...": { kn: "ಸ್ಥಳ ಪತ್ತೆಮಾಡಲಾಗುತ್ತಿದೆ...", hi: "स्थान खोजा जा रहा है..." },
  "Use My GPS Location": { kn: "ನನ್ನ ಜಿಪಿಎಸ್ ಸ್ಥಳ ಬಳಸಿ", hi: "मेरा जीपीएस स्थान उपयोग करें" },
  "Vegetation vigor is optimal. Maintain routine cultivation.": {
    kn: "ಸಸ್ಯವರ್ಗದ ಸಮೃದ್ಧಿ ಅತ್ಯುತ್ತಮವಾಗಿದೆ. ನಿಯಮಿತ ಕೃಷಿ ಮುಂದುವರಿಸಿ.",
    hi: "वनस्पति का स्वास्थ्य उत्तम है। नियमित कृषि जारी रखें।"
  },
  "Foliar vigor slightly lowered. Check for nutrient deficiency or early moisture stress.": {
    kn: "ಎಲೆಯ ಹಸಿರು ಸ್ವಲ್ಪ ಕಡಿಮೆಯಾಗಿದೆ. ಪೋಷಕಾಂಶದ ಕೊರತೆ ಅಥವಾ ಆರಂಭಿಕ ತೇವಾಂಶದ ಕೊರತೆ ಪರಿಶೀಲಿಸಿ.",
    hi: "पत्तियों का स्वास्थ्य थोड़ा कम है। पोषक तत्वों की कमी या नमी की कमी की जाँच करें।"
  },
  "Saved Exact Spot": { kn: "ಉಳಿಸಲಾದ ನಿಖರ ಸ್ಥಳ", hi: "सहेजा गया सटीक स्थान" },
  "Approximate": { kn: "ಅಂದಾಜು", hi: "अनुमानित" },
  "Pin Exact Farm Spot": { kn: "ನಿಖರ ಜಮೀನಿನ ಸ್ಥಳವನ್ನು ಗುರುತಿಸಿ", hi: "सटीक खेत का स्थान चिह्नित करें" },
  "Exact Spot": { kn: "ನಿಖರ ಸ್ಥಳ", hi: "सटीक स्थान" },
  "Searching places and villages…": { kn: "ಸ್ಥಳಗಳು ಮತ್ತು ಹಳ್ಳಿಗಳನ್ನು ಹುಡುಕಲಾಗುತ್ತಿದೆ…", hi: "स्थानों और गांवों की खोज की जा रही है…" },
  "No places found. Please try a different village, town, or PIN code.": {
    kn: "ಯಾವುದೇ ಸ್ಥಳ ಕಂಡುಬಂದಿಲ್ಲ. ದಯವಿಟ್ಟು ಬೇರೆ ಊರು ಅಥವಾ ಪಿನ್‌ಕೋಡ್ ಪ್ರಯತ್ನಿಸಿ.",
    hi: "कोई स्थान नहीं मिला। कृपया भिन्न गांव, कस्बा या पिन कोड आज़माएं।"
  },
  "Search lookup failed. Please try again.": { kn: "ಹುಡುಕಾಟ ವಿಫಲವಾಗಿದೆ. ದಯವಿಟ್ಟು ಪುನಃ ಪ್ರಯತ್ನಿಸಿ.", hi: "खोज विफल रही। कृपया पुनः प्रयास करें।" },
  "No active pathogen hazard alerts.": { kn: "ಯಾವುದೇ ಸಕ್ರಿಯ ರೋಗಕಾರಕ ಅಪಾಯಕಾರಿ ಎಚ್ಚರಿಕೆಗಳಿಲ್ಲ.", hi: "कोई सक्रिय रोगजनक खतरा चेतावनी नहीं है।" },
  "All Clear": { kn: "ಎಲ್ಲವೂ ಸುರಕ್ಷಿತ", hi: "सब सुरक्षित" },
  "High Humidity Alert (>85%) - Increased Fungal Blight Risk": {
    kn: "ಹೆಚ್ಚಿನ ತೇವಾಂಶದ ಎಚ್ಚರಿಕೆ (>85%) - ಶಿಲೀಂಧ್ರ ಅಂಗಮಾರಿ ಅಪಾಯ ಹೆಚ್ಚಳ",
    hi: "उच्च आर्द्रता चेतावनी (>85%) - फफूंद झुलसा रोग का खतरा बढ़ा"
  },
  "Persistent morning fog and 87% relative humidity observed in your zone. Monitor tomato/potato fields for Early/Late Blight lesions.": {
    kn: "ನಿಮ್ಮ ವಲಯದಲ್ಲಿ ಮುಂಜಾನೆಯ ದಟ್ಟ ಮಂಜು ಮತ್ತು ೮೭% ಸಾಪೇಕ್ಷ ಆರ್ದ್ರತೆ ದಾಖಲಾಗಿದೆ. ಮುಂಚಿನ/ತಡವಾದ ಅಂಗಮಾರಿ ರೋಗಲಕ್ಷಣಗಳಿಗಾಗಿ ಟೊಮೆಟೊ/ಆಲೂಗಡ್ಡೆ ಹೊಲಗಳನ್ನು ಪರಿಶೀಲಿಸಿ.",
    hi: "आपके क्षेत्र में सुबह का लगातार कोहरा और 87% सापेक्ष आर्द्रता देखी गई। अगेती/पछेती झुलसा के लक्षणों के लिए टमाटर/आलू के खेतों की निगरानी करें।"
  },
  "High Vegetation Stress in Grid B2 & C3": {
    kn: "ಗ್ರಿಡ್ ಬಿ೨ ಮತ್ತು ಸಿ೩ ರಲ್ಲಿ ಹೆಚ್ಚಿನ ಸಸ್ಯವರ್ಗ ಒತ್ತಡ",
    hi: "ग्रिड B2 और C3 में उच्च वनस्पति तनाव"
  },
  "Satellite optical analysis detected lower canopy greenness (GLI: 0.28) in north-eastern quadrant of Field 1. Recommended action: In-person leaf inspection.": {
    kn: "ಉಪಗ್ರಹ ವಿಶ್ಲೇಷಣೆಯು ಜಮೀನು ೧ ರ ಈಶಾನ್ಯ ಭಾಗದಲ್ಲಿ ಕಡಿಮೆ ಹಸಿರು (ಜಿಎಲ್‌ಐ: ೦.೨೮) ಪತ್ತೆಹಚ್ಚಿದೆ. ಶಿಫಾರಸು ಮಾಡಿದ ಕ್ರಮ: ಎಲೆಗಳನ್ನು ನೇರವಾಗಿ ಪರಿಶೀಲಿಸಿ.",
    hi: "उपग्रह विश्लेषण ने खेत 1 के उत्तर-पूर्वी चतुर्थांश में कम हरियाली (जीएलआई: 0.28) का पता लगाया। अनुशंसित कार्रवाई: पत्तियों का व्यक्तिगत निरीक्षण।"
  },
  "Tomato Mandi Price Surging (+18%)": {
    kn: "ಟೊಮೆಟೊ ಮಂಡಿ ಬೆಲೆ ಏರಿಕೆ (+18%)",
    hi: "टमाटर मंडी भाव में उछाल (+18%)"
  },
  "Kolar APMC modal price jumped to Rs 2,100/Qtl. Forecast suggests holding for 7 days for peak profit.": {
    kn: "ಕೋಲಾರ ಎಪಿಎಂಸಿ ಮಾದರಿ ಬೆಲೆ ರೂ ೨,೧೦೦/ಕ್ವಿಂಟಾಲ್‌ಗೆ ಏರಿದೆ. ಗರಿಷ್ಠ ಲಾಭಕ್ಕಾಗಿ ೭ ದಿನಗಳ ಕಾಲ ಹಿಡಿದಿಟ್ಟುಕೊಳ್ಳಲು ಮುನ್ಸೂಚನೆ ಸೂಚಿಸುತ್ತದೆ.",
    hi: "कोलार एपीएमसी मॉडल मूल्य बढ़कर 2,100 रुपये/क्विंटल हो गया। पूर्वानुमान अधिकतम लाभ के लिए 7 दिनों तक फसल रोके रखने का सुझाव देता है।"
  },
  "Getting your GPS location…": { kn: "ನಿಮ್ಮ ಜಿಪಿಎಸ್ ಸ್ಥಳ ಪಡೆಯಲಾಗುತ್ತಿದೆ…", hi: "आपका जीपीएस स्थान प्राप्त किया जा रहा है…" },
  "📍 Using verified field location": { kn: "📍 ಪರಿಶೀಲಿಸಿದ ಜಮೀನಿನ ಸ್ಥಳವನ್ನು ಬಳಸಲಾಗುತ್ತಿದೆ", hi: "📍 सत्यापित खेत के स्थान का उपयोग किया जा रहा है" },
  "Using verified field location": { kn: "ಪರಿಶೀಲಿಸಿದ ಜಮೀನಿನ ಸ್ಥಳವನ್ನು ಬಳಸಲಾಗುತ್ತಿದೆ", hi: "सत्यापित खेत के स्थान का उपयोग किया जा रहा है" },
  "Searching agri stores near you…": { kn: "ನಿಮ್ಮ ಸಮೀಪದ ಕೃಷಿ ಮಳಿಗೆಗಳನ್ನು ಹುಡುಕಲಾಗುತ್ತಿದೆ…", hi: "आपके निकटतम कृषि दुकानों की खोज की जा रही है…" },
  "No agri stores found within search radius.": { kn: "ಹುಡುಕಾಟದ ವ್ಯಾಪ್ತಿಯಲ್ಲಿ ಯಾವುದೇ ಕೃಷಿ ಮಳಿಗೆಗಳು ಕಂಡುಬಂದಿಲ್ಲ.", hi: "खोज दायरे में कोई कृषि दुकान नहीं मिली।" },
  "Try expanding radius or pinning a nearby town.": { kn: "ವ್ಯಾಪ್ತಿಯನ್ನು ಹೆಚ್ಚಿಸಲು ಅಥವಾ ಹತ್ತಿರದ ಪಟ್ಟಣವನ್ನು ಗುರುತಿಸಲು ಪ್ರಯತ್ನಿಸಿ.", hi: "दायरा बढ़ाने या नजदीकी कस्बे को पिन करने का प्रयास करें।" },
  "straight-line": { kn: "ನೇರ ಅಂತರ", hi: "सीधी दूरी" },
  "Navigate": { kn: "ಮಾರ್ಗದರ್ಶನ", hi: "दिशा-निर्देश" },
  "Verified": { kn: "ಪರಿಶೀಲಿಸಲಾಗಿದೆ", hi: "सत्यापित" },
  "Fertilizer Dealer": { kn: "ಗೊಬ್ಬರ ವಿತರಕರು", hi: "उर्वरक विक्रेता" },
  "Seed Store": { kn: "ಬೀಜ ಮಾರಾಟ ಕೇಂದ್ರ", hi: "बीज भंडार" },
  "Agri Input Shop": { kn: "ಕೃಷಿ ಪರಿಕರಗಳ ಮಳಿಗೆ", hi: "कृषि इनपुट दुकान" },
  "Pesticide Retailer": { kn: "ಕೀಟನಾಶಕ ಚಿಲ್ಲರೆ ವ್ಯಾಪಾರಿ", hi: "कीटनाशक विक्रेता" },
  "Krishi Seva Kendra": { kn: "ಕೃಷಿ ಸೇವಾ ಕೇಂದ್ರ", hi: "कृषि सेवा केंद्र" },
  "Routing Case to Specialist...": { kn: "ಪ್ರಕರಣವನ್ನು ತಜ್ಞರಿಗೆ ರವಾನಿಸಲಾಗುತ್ತಿದೆ...", hi: "मामला विशेषज्ञ को भेजा जा रहा है..." },
  "Send Dossier to Plant Specialist": { kn: "ಸಸ್ಯ ತಜ್ಞರಿಗೆ ವಿವರಗಳನ್ನು ಕಳುಹಿಸಿ", hi: "पौधा विशेषज्ञ को डोजियर भेजें" },
  "Loading conversation...": { kn: "ಸಂಭಾಷಣೆಯನ್ನು ಲೋಡ್ ಮಾಡಲಾಗುತ್ತಿದೆ...", hi: "बातचीत लोड हो रही है..." },
  "You (Farmer)": { kn: "ನೀವು (ರೈತ)", hi: "आप (किसान)" },
  "Verified Extension Lead": { kn: "ಪರಿಶೀಲಿಸಿದ ವಿಸ್ತರಣಾ ಮುಖ್ಯಸ್ಥರು", hi: "सत्यापित विस्तार प्रमुख" },
  "Agricultural Research Station": { kn: "ಕೃಷಿ ಸಂಶೋಧನಾ ಕೇಂದ್ರ", hi: "कृषि अनुसंधान केंद्र" },
  "No scan history recorded yet.": { kn: "ಇನ್ನೂ ಯಾವುದೇ ಸ್ಕ್ಯಾನ್ ಇತಿಹಾಸ ದಾಖಲಾಗಿಲ್ಲ.", hi: "अभी तक कोई स्कैन इतिहास दर्ज नहीं हुआ है।" },
  "Failed to load market predictions.": { kn: "ಮಾರುಕಟ್ಟೆ ಮುನ್ಸೂಚನೆಗಳನ್ನು ಲೋಡ್ ಮಾಡಲು ವಿಫಲವಾಗಿದೆ.", hi: "बाजार के पूर्वानुमान लोड करने में विफल।" },
  "Historical Market Price (₹/Qtl)": { kn: "ಐತಿಹಾಸಿಕ ಮಾರುಕಟ್ಟೆ ಬೆಲೆ (₹/ಕ್ವಿಂಟಾಲ್)", hi: "ऐतिहासिक बाजार भाव (₹/क्विंटल)" },
  "Historical Mandi Price (₹/Qtl)": { kn: "ಐತಿಹಾಸಿಕ ಮಾರುಕಟ್ಟೆ ಬೆಲೆ (₹/ಕ್ವಿಂಟಾಲ್)", hi: "ऐतिहासिक बाजार भाव (₹/क्विंटल)" },
  "Predicted Price (3, 7, 10 Days)": { kn: "ಅಂದಾಜು ಬೆಲೆ (೩, ೭, ೧೦ ದಿನಗಳು)", hi: "अनुमानित भाव (3, 7, 10 दिन)" },
  "Upper Confidence Limit": { kn: "ಗರಿಷ್ಠ ವಿಶ್ವಾಸಾರ್ಹ ಮಿತಿ", hi: "ऊपरी विश्वास सीमा" },
  "Lower Confidence Limit": { kn: "ಕನಿಷ್ಠ ವಿಶ್ವಾಸಾರ್ಹ ಮಿತಿ", hi: "निचली विश्वास सीमा" },
  "Dr. Specialist": { kn: "ಡಾ. ತಜ್ಞರು", hi: "डॉ. विशेषज्ञ" },
  "Hold": { kn: "ಹಿಡಿದುಕೊಳ್ಳಿ", hi: "होल्ड" },
  "Sell": { kn: "ಮಾರಿ", hi: "बेचें" },
  "Wait": { kn: "ಕಾಯಿರಿ", hi: "रुकें" },
  "⚠️ Geolocation not supported by this browser.": { kn: "⚠️ ಈ ಬ್ರೌಸರ್‌ನಲ್ಲಿ ಭೌಗೋಳಿಕ ಸ್ಥಳ ಬೆಂಬಲಿತವಾಗಿಲ್ಲ.", hi: "⚠️ इस ब्राउज़र द्वारा जियोलोकेशन समर्थित नहीं है।" },
  "⏳ Waiting for camera permission... Click 'Allow' in your browser popup.": {
    kn: "⏳ ಕ್ಯಾಮೆರಾ ಅನುಮತಿಗಾಗಿ ಕಾಯಲಾಗುತ್ತಿದೆ... ನಿಮ್ಮ ಬ್ರೌಸರ್ ಪಾಪ್ಅಪ್‌ನಲ್ಲಿ 'Allow' ಕ್ಲಿಕ್ ಮಾಡಿ.",
    hi: "⏳ कैमरा अनुमति की प्रतीक्षा है... अपने ब्राउज़र पॉपअप में 'Allow' पर क्लिक करें।"
  },
  "💻 Laptop Webcam live! Hold a leaf in frame, then click Scan Leaf.": {
    kn: "💻 ಲ್ಯಾಪ್‌ಟಾಪ್ ವೆಬ್‌ಕ್ಯಾಮ್ ಲೈವ್ ಆಗಿದೆ! ಎಲೆಯನ್ನು ಚೌಕಟ್ಟಿನಲ್ಲಿ ಹಿಡಿದು 'ಎಲೆ ಸ್ಕ್ಯಾನ್ ಮಾಡಿ' ಕ್ಲಿಕ್ ಮಾಡಿ.",
    hi: "💻 लैपटॉप वेबकैम लाइव है! पत्ती को फ्रेम में रखें, फिर 'पत्ती स्कैन करें' पर क्लिक करें।"
  },
  "📱 Mobile Camera live! Hold a leaf in frame, then click Scan Leaf.": {
    kn: "📱 ಮೊಬೈಲ್ ಕ್ಯಾಮೆರಾ ಲೈವ್ ಆಗಿದೆ! ಎಲೆಯನ್ನು ಚೌಕಟ್ಟಿನಲ್ಲಿ ಹಿಡಿದು 'ಎಲೆ ಸ್ಕ್ಯಾನ್ ಮಾಡಿ' ಕ್ಲಿಕ್ ಮಾಡಿ.",
    hi: "📱 मोबाइल कैमरा लाइव है! पत्ती को फ्रेम में रखें, फिर 'पत्ती स्कैन करें' पर क्लिक करें।"
  },
  "❌ Camera access denied. See the fix guide above.": {
    kn: "❌ ಕ್ಯಾಮೆರಾ ಪ್ರವೇಶ ನಿರಾಕರಿಸಲಾಗಿದೆ. ಮೇಲಿನ ಮಾರ್ಗದರ್ಶನ ನೋಡಿ.",
    hi: "❌ कैमरा एक्सेस अस्वीकृत। ऊपर दी गई मार्गदर्शिका देखें।"
  },
  "❌ No camera device found. Please upload a leaf photo instead.": {
    kn: "❌ ಯಾವುದೇ ಕ್ಯಾಮೆರಾ ಸಾಧನ ಕಂಡುಬಂದಿಲ್ಲ. ದಯವಿಟ್ಟು ಎಲೆಯ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.",
    hi: "❌ कोई कैमरा डिवाइस नहीं मिला। कृपया पत्ती की फोटो अपलोड करें।"
  },
  "❌ Camera is busy (used by another app). Close it and try again.": {
    kn: "❌ ಕ್ಯಾಮೆರಾ ಬಳಕೆಯಲ್ಲಿದೆ (ಇನ್ನೊಂದು ಅಪ್ಲಿಕೇಶನ್ ಬಳಸುತ್ತಿದೆ). ಅದನ್ನು ಮುಚ್ಚಿ ಪುನಃ ಪ್ರಯತ್ನಿಸಿ.",
    hi: "❌ कैमरा व्यस्त है (अन्य ऐप द्वारा उपयोग में)। इसे बंद करें और पुनः प्रयास करें।"
  },
  "Camera / Webcam stopped": { kn: "ಕ್ಯಾಮೆರಾ / ವೆಬ್‌ಕ್ಯಾಮ್ ನಿಲ್ಲಿಸಲಾಗಿದೆ", hi: "कैमरा / वेबकैम बंद कर दिया गया" },
  "Auto-Detecting crop species & disease...": { kn: "ಬೆಳೆ ತಳಿ ಮತ್ತು ರೋಗವನ್ನು ಸ್ವಯಂಚಾಲಿತವಾಗಿ ಪತ್ತೆಹಚ್ಚಲಾಗುತ್ತಿದೆ...", hi: "फसल प्रजाति और बीमारी का स्वचालित पता लगाया जा रहा है..." },
  "Align crop leaf within green frame": { kn: "ಹಸಿರು ಚೌಕಟ್ಟಿನೊಳಗೆ ಬೆಳೆಯ ಎಲೆಯನ್ನು ಜೋಡಿಸಿ", hi: "हरे फ्रेम के भीतर फसल की पत्ती को संरेखित करें" },
  "Auto-Scan: OFF": { kn: "ಸ್ವಯಂ-ಸ್ಕ್ಯಾನ್: ಆಫ್", hi: "ऑटो-स्कैन: बंद" },
  "Leaf Focus: ON": { kn: "ಎಲೆ ಫೋಕಸ್: ಆನ್", hi: "पत्ती फोकस: चालू" },
  "Leaf Focus: OFF": { kn: "ಎಲೆ ಫೋಕಸ್: ಆಫ್", hi: "पत्ती फोकस: बंद" },
  "👨‍🌾 Suresh Gowda": { kn: "👨‍🌾 ಸುರೇಶ್ ಗೌಡ", hi: "👨‍🌾 सुरेश गौड़ा" },
  "👨‍🌾 ಸುರೇಶ್ ಗೌಡ (Suresh Gowda)": { kn: "👨‍🌾 ಸುರೇಶ್ ಗೌಡ (Suresh Gowda)", hi: "👨‍🌾 सुरेश गौड़ा (Suresh Gowda)" },
  "👨‍🌾 Vikram Singh": { kn: "👨‍🌾 ವಿಕ್ರಮ್ ಸಿಂಗ್", hi: "👨‍🌾 विक्रम सिंह" },
  "👨‍🌾 विक्रम सिंह (Vikram Singh)": { kn: "👨‍🌾 ವಿಕ್ರಮ್ ಸಿಂಗ್ (Vikram Singh)", hi: "👨‍🌾 विक्रम सिंह (Vikram Singh)" },
  "👨‍🌾 Ramesh Patel": { kn: "👨‍🌾 ರಮೇಶ್ ಪಟೇಲ್", hi: "👨‍🌾 रमेश पटेल" },
  "👨‍🔬 Dr. K. Rao (Agronomist)": { kn: "👨‍🔬 ಡಾ. ಕೆ. ರಾವ್ (ಕೃಷಿ ತಜ್ಞ)", hi: "👨‍🔬 डॉ. के. राव (कृषि विज्ञानी)" },
  "(Farmer)": { kn: "(ರೈತ)", hi: "(किसान)" },
  "(Expert)": { kn: "(ತಜ್ಞ)", hi: "(विशेषज्ञ)" }
};

let currentLanguage = "en";
let isTranslating = false;

/**
 * Universal text translation helper
 * Handles exact matches, emojis, common prefixes, dynamic patterns and templates
 */
function translateText(str, lang = currentLanguage) {
  if (!str || typeof str !== "string") return str;
  if (lang === "en") return str;

  const leadingSpace = str.match(/^\s*/)[0];
  const trailingSpace = str.match(/\s*$/)[0];
  let text = str.trim();
  if (!text) return str;

  // 1. Direct exact match in dictionary
  if (PHRASE_DICTIONARY[text] && PHRASE_DICTIONARY[text][lang]) {
    return leadingSpace + PHRASE_DICTIONARY[text][lang] + trailingSpace;
  }

  // 2. Case-insensitive exact match
  const lowerKey = Object.keys(PHRASE_DICTIONARY).find(k => k.toLowerCase() === text.toLowerCase());
  if (lowerKey && PHRASE_DICTIONARY[lowerKey][lang]) {
    return leadingSpace + PHRASE_DICTIONARY[lowerKey][lang] + trailingSpace;
  }

  // 3. Emoji or Symbol Prefix Extraction (e.g. "🍅 Tomato", "🟢 Early", "💡 Tip")
  const emojiMatch = text.match(/^([\p{Emoji}\u2000-\u3300\uFE00-\uFEFF\s•★⭐✓📋💡📍🔍⚠️🌱🌿🌾🍅🥔🌽🫑☁️🍎🍇👨]+)\s*(.*)$/u);
  if (emojiMatch && emojiMatch[2]) {
    const prefix = emojiMatch[1];
    const core = emojiMatch[2].trim();
    if (PHRASE_DICTIONARY[core] && PHRASE_DICTIONARY[core][lang]) {
      return leadingSpace + prefix.trim() + " " + PHRASE_DICTIONARY[core][lang] + trailingSpace;
    }
  }

  // 4. Dynamic Patterns
  // "Selected Grid: B2"
  const gridMatch = text.match(/^Selected Grid:\s*([A-D][1-4])$/i);
  if (gridMatch) {
    const lbl = lang === "kn" ? "ಆಯ್ಕೆಮಾಡಿದ ಗ್ರಿಡ್:" : "चयनित ग्रिड:";
    return leadingSpace + `${lbl} ${gridMatch[1]}` + trailingSpace;
  }

  // "Selected Grid: "
  if (text.startsWith("Selected Grid:")) {
    const lbl = lang === "kn" ? "ಆಯ್ಕೆಮಾಡಿದ ಗ್ರಿಡ್:" : "चयनित ग्रिड:";
    return leadingSpace + text.replace("Selected Grid:", lbl) + trailingSpace;
  }

  // "Accuracy: ±15m"
  if (text.includes("Accuracy: ±")) {
    const lbl = lang === "kn" ? "ನಿಖರತೆ:" : "सटीकता:";
    return leadingSpace + text.replace("Accuracy:", lbl) + trailingSpace;
  }

  // "[Count] Active"
  const activeMatch = text.match(/^(\d+)\s+Active$/i);
  if (activeMatch) {
    const lbl = lang === "kn" ? "ಸಕ್ರಿಯ" : "सक्रिय";
    return leadingSpace + `${activeMatch[1]} ${lbl}` + trailingSpace;
  }

  // "High Risk (82/100)"
  const riskMatch = text.match(/^(Low|Moderate|High|Very High)\s+Risk\s*\(([^)]+)\)$/i);
  if (riskMatch) {
    const levelKey = `${riskMatch[1].charAt(0).toUpperCase() + riskMatch[1].slice(1).toLowerCase()} Risk`;
    const translatedLevel = (PHRASE_DICTIONARY[levelKey] && PHRASE_DICTIONARY[levelKey][lang]) || riskMatch[1];
    return leadingSpace + `${translatedLevel} (${riskMatch[2]})` + trailingSpace;
  }

  // "Confidence: 94%" or "AI Confidence: 94%"
  const confMatch = text.match(/^(AI\s+)?Confidence:\s*(.+)$/i);
  if (confMatch) {
    const isAi = !!confMatch[1];
    const lbl = isAi ? (lang === "kn" ? "ಎಐ ಖಚಿತತೆ:" : "एआई सटीकता:") : (lang === "kn" ? "ಖಚಿತತೆ:" : "सटीकता:");
    return leadingSpace + `${lbl} ${confMatch[2]}` + trailingSpace;
  }

  // "Affected Leaf Area: 18.5%"
  const areaMatch = text.match(/^Affected Leaf Area:\s*(.+)$/i);
  if (areaMatch) {
    const lbl = lang === "kn" ? "ಬಾಧಿತ ಎಲೆ ಪ್ರದೇಶ:" : "प्रभावित पत्ती क्षेत्र:";
    return leadingSpace + `${lbl} ${areaMatch[1]}` + trailingSpace;
  }

  // "Overall Canopy Greenness Score (RGB Heuristic): 82/100"
  if (text.startsWith("Overall Canopy Greenness Score (RGB Heuristic):") || text.startsWith("Overall Canopy Health Score:")) {
    const lbl = lang === "kn" ? "ಒಟ್ಟಾರೆ ಬೆಳೆ ಹಸಿರು ಅಂಕ (ಆರ್‌ಜಿಬಿ ಹ್ಯೂರಿಸ್ಟಿಕ್):" : "कुल कैनोपी हरियाली स्कोर (आरजीबी ह्यूरिस्टिक):";
    const prefix = text.startsWith("Overall Canopy Greenness Score (RGB Heuristic):") ? "Overall Canopy Greenness Score (RGB Heuristic):" : "Overall Canopy Health Score:";
    return leadingSpace + text.replace(prefix, lbl) + trailingSpace;
  }

  // "Mean Field GLI (Green Leaf Index): 0.28" or "Mean Field NDVI: 0.68"
  if (text.startsWith("Mean Field GLI (Green Leaf Index):") || text.startsWith("Mean Field NDVI:")) {
    const lbl = lang === "kn" ? "ಸರಾಸರಿ ಜಿಎಲ್‌ಐ (ಗ್ರೀನ್ ಲೀಫ್ ಇಂಡೆಕ್ಸ್):" : "औसत जीएलआई (ग्रीन लीफ इंडेक्स):";
    const prefix = text.startsWith("Mean Field GLI (Green Leaf Index):") ? "Mean Field GLI (Green Leaf Index):" : "Mean Field NDVI:";
    return leadingSpace + text.replace(prefix, lbl) + trailingSpace;
  }

  // "Higher Greenness Area (RGB Heuristic): 75%" or "Healthy Canopy Area: 75%"
  if (text.startsWith("Higher Greenness Area (RGB Heuristic):") || text.startsWith("Healthy Canopy Area:")) {
    const lbl = lang === "kn" ? "ಹೆಚ್ಚಿನ ಹಸಿರು ಪ್ರದೇಶ (ಆರ್‌ಜಿಬಿ ಹ್ಯೂರಿಸ್ಟಿಕ್):" : "अधिक हरियाली क्षेत्र (आरजीबी ह्यूरिस्टिक):";
    const prefix = text.startsWith("Higher Greenness Area (RGB Heuristic):") ? "Higher Greenness Area (RGB Heuristic):" : "Healthy Canopy Area:";
    return leadingSpace + text.replace(prefix, lbl) + trailingSpace;
  }

  // "Lower Greenness / Non-Vegetative (RGB Heuristic): 12.5%" or "High Stress Anomaly: 12.5%"
  if (text.startsWith("Lower Greenness / Non-Vegetative (RGB Heuristic):") || text.startsWith("High Stress Anomaly:")) {
    const lbl = lang === "kn" ? "ಕಡಿಮೆ ಹಸಿರು / ಸಸ್ಯರಹಿತ ಪ್ರದೇಶ (ಆರ್‌ಜಿಬಿ ಹ್ಯೂರಿಸ್ಟಿಕ್):" : "कम हरियाली / वनस्पति-रहित क्षेत्र (आरजीबी ह्यूरिस्टिक):";
    const prefix = text.startsWith("Lower Greenness / Non-Vegetative (RGB Heuristic):") ? "Lower Greenness / Non-Vegetative (RGB Heuristic):" : "High Stress Anomaly:";
    return leadingSpace + text.replace(prefix, lbl) + trailingSpace;
  }

  // "Switch to Tomato (94%)"
  const switchToMatch = text.match(/^Switch to\s+([^()]+)\s*\(([^)]+)\)$/i);
  if (switchToMatch) {
    const crop = switchToMatch[1].trim();
    const transCrop = (PHRASE_DICTIONARY[crop] && PHRASE_DICTIONARY[crop][lang]) || crop;
    const prefix = lang === "kn" ? "ಬದಲಾಯಿಸಿ:" : "बदलें:";
    return leadingSpace + `${prefix} ${transCrop} (${switchToMatch[2]})` + trailingSpace;
  }

  // "Dr. K. Rao (Agronomist)" or "Ramesh Patel (Farmer)"
  const roleMatch = text.match(/^(.+?)\s*\((Farmer|Agronomist|Expert)\)$/i);
  if (roleMatch) {
    const name = roleMatch[1].trim();
    const role = roleMatch[2].toLowerCase();
    let transRole = role;
    if (role === "farmer") transRole = lang === "kn" ? "ರೈತ" : "किसान";
    else if (role === "agronomist") transRole = lang === "kn" ? "ಕೃಷಿ ತಜ್ಞ" : "कृषि वैज्ञानिक";
    else if (role === "expert") transRole = lang === "kn" ? "ತಜ್ಞ" : "विशेषज्ञ";
    return leadingSpace + `${name} (${transRole})` + trailingSpace;
  }

  // "Tomato: Tomato Early Blight"
  if (text.includes(": ")) {
    const [left, right] = text.split(": ");
    const transLeft = (PHRASE_DICTIONARY[left.trim()] && PHRASE_DICTIONARY[left.trim()][lang]) || left;
    const transRight = (PHRASE_DICTIONARY[right.trim()] && PHRASE_DICTIONARY[right.trim()][lang]) || right;
    if (transLeft !== left || transRight !== right) {
      return leadingSpace + `${transLeft}: ${transRight}` + trailingSpace;
    }
  }

  // "Trend: Bullish (+24%)"
  const trendConfMatch = text.match(/^Trend:\s*(Bullish|Bearish)([^|]*)\|\s*AI Confidence:\s*(.+)$/i);
  if (trendConfMatch) {
    const isBull = trendConfMatch[1].toLowerCase() === "bullish";
    const tr = isBull ? (lang === "kn" ? "ಪ್ರವೃತ್ತಿ: ಏರಿಕೆ" : "रुझान: तेजी") : (lang === "kn" ? "ಪ್ರವೃತ್ತಿ: ಇಳಿಕೆ" : "रुझान: मंदी");
    const confLbl = lang === "kn" ? "ಎಐ ಖಚಿತತೆ:" : "एआई सटीकता:";
    return leadingSpace + `${tr}${trendConfMatch[2]}| ${confLbl} ${trendConfMatch[3]}` + trailingSpace;
  }
  if (text.startsWith("Trend: Bullish")) {
    const tr = lang === "kn" ? "ಪ್ರವೃತ್ತಿ: ಏರಿಕೆ" : "रुझान: तेजी";
    return leadingSpace + text.replace("Trend: Bullish", tr) + trailingSpace;
  }
  if (text.startsWith("Trend: Bearish")) {
    const tr = lang === "kn" ? "ಪ್ರವೃತ್ತಿ: ಇಳಿಕೆ" : "रुझान: मंदी";
    return leadingSpace + text.replace("Trend: Bearish", tr) + trailingSpace;
  }

  // "Targeting Grid B2 (Moderate Stress). Align leaf in camera."
  const targetGridMatch = text.match(/^Targeting Grid\s+([A-D][1-4])\s*\(([^)]+)\)\.\s*Align leaf in camera\.?$/i);
  if (targetGridMatch) {
    const gridCode = targetGridMatch[1];
    const stress = (PHRASE_DICTIONARY[targetGridMatch[2]] && PHRASE_DICTIONARY[targetGridMatch[2]][lang]) || targetGridMatch[2];
    if (lang === "kn") return leadingSpace + `ಗ್ರಿಡ್ ${gridCode} ಗುರಿಪಡಿಸಲಾಗಿದೆ (${stress}). ಕ್ಯಾಮೆರಾದಲ್ಲಿ ಎಲೆಯನ್ನು ಜೋಡಿಸಿ.` + trailingSpace;
    return leadingSpace + `ग्रिड ${gridCode} को लक्षित किया गया (${stress})। कैमरे में पत्ती संरेखित करें।` + trailingSpace;
  }

  // "🟢 Scanned: Tomato • Tomato Early Blight (Moderate)"
  const scannedMatch = text.match(/^🟢\s*Scanned:\s*(.+?)\s*•\s*(.+?)\s*\(([^)]+)\)$/u);
  if (scannedMatch) {
    const crop = (PHRASE_DICTIONARY[scannedMatch[1].trim()] && PHRASE_DICTIONARY[scannedMatch[1].trim()][lang]) || scannedMatch[1].trim();
    const disease = (PHRASE_DICTIONARY[scannedMatch[2].trim()] && PHRASE_DICTIONARY[scannedMatch[2].trim()][lang]) || scannedMatch[2].trim();
    const sev = (PHRASE_DICTIONARY[scannedMatch[3].trim()] && PHRASE_DICTIONARY[scannedMatch[3].trim()][lang]) || scannedMatch[3].trim();
    const prefix = lang === "kn" ? "🟢 ಸ್ಕ್ಯಾನ್ ಮಾಡಲಾಗಿದೆ:" : "🟢 स्कैन किया गया:";
    return leadingSpace + `${prefix} ${crop} • ${disease} (${sev})` + trailingSpace;
  }

  // "3 stores found near Bengaluru Rural" or "1 store found near Kolar"
  const storesNearMatch = text.match(/^(\d+)\s+stores?\s+found\s+near\s+(.+)$/i);
  if (storesNearMatch) {
    const count = storesNearMatch[1];
    const place = storesNearMatch[2];
    if (lang === "kn") return leadingSpace + `${place} ಸಮೀಪ ${count} ಮಳಿಗೆಗಳು ಕಂಡುಬಂದಿವೆ` + trailingSpace;
    return leadingSpace + `${place} के पास ${count} दुकानें मिलीं` + trailingSpace;
  }

  // "Dr. K. Rao (Tomato Specialist)"
  const specialistCropMatch = text.match(/^(.+?)\s*\((.+?)\s+Specialist\)$/i);
  if (specialistCropMatch) {
    const docName = specialistCropMatch[1].trim();
    const cropName = (PHRASE_DICTIONARY[specialistCropMatch[2].trim()] && PHRASE_DICTIONARY[specialistCropMatch[2].trim()][lang]) || specialistCropMatch[2].trim();
    const specLbl = lang === "kn" ? "ತಜ್ಞರು" : "विशेषज्ञ";
    return leadingSpace + `${docName} (${cropName} ${specLbl})` + trailingSpace;
  }

  // "Lat: 13.082700, Lon: 77.587700"
  const latLonMatch = text.match(/^Lat:\s*([0-9.]+),\s*Lon:\s*([0-9.]+)$/i);
  if (latLonMatch) {
    const latLbl = lang === "kn" ? "ಅಕ್ಷಾಂಶ:" : "अक्षांश:";
    const lonLbl = lang === "kn" ? "ರೇಖಾಂಶ:" : "देशांतर:";
    return leadingSpace + `${latLbl} ${latLonMatch[1]}, ${lonLbl} ${latLonMatch[2]}` + trailingSpace;
  }

  // "Pattern: Concentric rings with chlorotic halo"
  if (text.startsWith("Pattern: ")) {
    const lbl = lang === "kn" ? "ಲಕ್ಷಣದ ಮಾದರಿ:" : "लक्षण पैटर्न:";
    return leadingSpace + text.replace("Pattern:", lbl) + trailingSpace;
  }

  // "Focus: Early/Late Blight..."
  if (text.startsWith("Focus: ")) {
    const lbl = lang === "kn" ? "ವಿಶೇಷತೆ:" : "फोकस:";
    return leadingSpace + text.replace("Focus:", lbl) + trailingSpace;
  }

  // "Spray Schedule: ..."
  if (text.startsWith("Spray Schedule: ")) {
    const lbl = lang === "kn" ? "ಸಿಂಪಡಣೆ ವೇಳಾಪಟ್ಟಿ:" : "छिड़काव कार्यक्रम:";
    return leadingSpace + text.replace("Spray Schedule:", lbl) + trailingSpace;
  }

  // "High vegetation anomaly detected. Visit grid B2 with mobile camera scanner to inspect leaves."
  const anomalyGridMatch = text.match(/^High vegetation anomaly detected\.\s*Visit grid\s+([A-D][1-4])\s+with mobile camera scanner to inspect leaves\.?$/i);
  if (anomalyGridMatch) {
    const gridCode = anomalyGridMatch[1];
    if (lang === "kn") return leadingSpace + `ಹೆಚ್ಚಿನ ಸಸ್ಯವರ್ಗ ಅಸಹಜತೆ ಕಂಡುಬಂದಿದೆ. ಎಲೆಗಳನ್ನು ಪರಿಶೀಲಿಸಲು ಮೊಬೈಲ್ ಕ್ಯಾಮೆರಾ ಸ್ಕ್ಯಾನರ್‌ನೊಂದಿಗೆ ಗ್ರಿಡ್ ${gridCode} ಗೆ ಭೇಟಿ ನೀಡಿ.` + trailingSpace;
    return leadingSpace + `उच्च वनस्पति विसंगति का पता चला। पत्तियों का निरीक्षण करने के लिए मोबाइल कैमरा स्कैनर के साथ ग्रिड ${gridCode} पर जाएं।` + trailingSpace;
  }

  // "Crop locked: Tomato. Scanning..."
  const cropLockMatch = text.match(/^Crop locked:\s*([^.]+)\.\s*Scanning\.{2,3}$/i);
  if (cropLockMatch) {
    const crop = (PHRASE_DICTIONARY[cropLockMatch[1].trim()] && PHRASE_DICTIONARY[cropLockMatch[1].trim()][lang]) || cropLockMatch[1].trim();
    if (lang === "kn") return leadingSpace + `ಬೆಳೆ ನಿಗದಿಪಡಿಸಲಾಗಿದೆ: ${crop}. ಸ್ಕ್ಯಾನ್ ಮಾಡಲಾಗುತ್ತಿದೆ...` + trailingSpace;
    return leadingSpace + `फसल निर्धारित: ${crop}। स्कैन किया जा रहा है...` + trailingSpace;
  }

  // "Crop set to: Tomato. Start webcam or upload photo."
  const cropSetMatch = text.match(/^Crop set to:\s*([^.]+)\.\s*Start webcam or upload photo\.?$/i);
  if (cropSetMatch) {
    const crop = (PHRASE_DICTIONARY[cropSetMatch[1].trim()] && PHRASE_DICTIONARY[cropSetMatch[1].trim()][lang]) || cropSetMatch[1].trim();
    if (lang === "kn") return leadingSpace + `ಬೆಳೆ ನಿಗದಿಪಡಿಸಲಾಗಿದೆ: ${crop}. ವೆಬ್‌ಕ್ಯಾಮ್ ಪ್ರಾರಂಭಿಸಿ ಅಥವಾ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.` + trailingSpace;
    return leadingSpace + `फसल निर्धारित: ${crop}। वेबकैम शुरू करें या फोटो अपलोड करें।` + trailingSpace;
  }

  // "✓ Corroborated with Dr. K. Rao"
  const corroMatch = text.match(/^✓\s*Corroborated with\s*(.+)$/i);
  if (corroMatch) {
    const docName = (PHRASE_DICTIONARY[corroMatch[1].trim()] && PHRASE_DICTIONARY[corroMatch[1].trim()][lang]) || corroMatch[1].trim();
    if (lang === "kn") return leadingSpace + `✓ ${docName} ಅವರೊಂದಿಗೆ ದೃಢೀಕರಿಸಲಾಗಿದೆ` + trailingSpace;
    return leadingSpace + `✓ ${docName} द्वारा सत्यापित` + trailingSpace;
  }

  // "• Dosage: 200 L/acre"
  const dosageMatch = text.match(/^•\s*Dosage:\s*(.+)$/i);
  if (dosageMatch) {
    const lbl = lang === "kn" ? "• ಡೋಸೇಜ್ (ಪ್ರಮಾಣ):" : "• खुराक (मात्रा):";
    return leadingSpace + `${lbl} ${dosageMatch[1]}` + trailingSpace;
  }

  // "Coords: 13.0832° N, 77.5882° E"
  if (text.startsWith("Coords:")) {
    const lbl = lang === "kn" ? "ಸ್ಥಳ ನಿರ್ದೇಶಾಂಕಗಳು:" : "निर्देशांक:";
    return leadingSpace + text.replace("Coords:", lbl) + trailingSpace;
  }

  // "GLI: 0.28" or "NDVI: 0.28"
  if (text.startsWith("GLI:") || text.startsWith("NDVI:")) {
    const lbl = lang === "kn" ? "ಜಿಎಲ್‌ಐ:" : "जीएलआई:";
    const prefix = text.startsWith("GLI:") ? "GLI:" : "NDVI:";
    return leadingSpace + text.replace(prefix, lbl) + trailingSpace;
  }

  // "2.45 km away" or "650 m away"
  const distMatch = text.match(/^([0-9.]+)\s+(km|m)\s+away$/i);
  if (distMatch) {
    const num = distMatch[1];
    const unit = distMatch[2].toLowerCase();
    if (lang === "kn") {
      const u = unit === "km" ? "ಕಿಮೀ" : "ಮೀ";
      return leadingSpace + `${num} ${u} ದೂರ` + trailingSpace;
    }
    const u = unit === "km" ? "किमी" : "मीटर";
    return leadingSpace + `${num} ${u} दूर` + trailingSpace;
  }

  // "Search on Google Maps"
  if (text === "Search on Google Maps") {
    return leadingSpace + (lang === "kn" ? "ಗೂಗಲ್ ನಕ್ಷೆಗಳಲ್ಲಿ ಹುಡುಕಿ" : "गूगल मैप्स पर खोजें") + trailingSpace;
  }

  // "Early Stage Protocol", "Moderate Stage Protocol", etc.
  const stageProtoMatch = text.match(/^(Early|Moderate|Severe|Healthy)\s+Stage\s+Protocol$/i);
  if (stageProtoMatch) {
    const s = stageProtoMatch[1].toLowerCase();
    let transStage = stageProtoMatch[1];
    if (s === "early") transStage = lang === "kn" ? "ಆರಂಭಿಕ ಹಂತದ ಶಿಷ್ಟಾಚಾರ" : "प्रारंभिक चरण प्रोटोकॉल";
    else if (s === "moderate") transStage = lang === "kn" ? "ಮಧ್ಯಮ ಹಂತದ ಶಿಷ್ಟಾಚಾರ" : "मध्यम चरण प्रोटोकॉल";
    else if (s === "severe") transStage = lang === "kn" ? "ತೀವ್ರ ಹಂತದ ಶಿಷ್ಟಾಚಾರ" : "गंभीर चरण प्रोटोकॉल";
    else if (s === "healthy") transStage = lang === "kn" ? "ಆರೋಗ್ಯಕರ ಹಂತದ ಶಿಷ್ಟಾಚಾರ" : "स्वस्थ चरण प्रोटोकॉल";
    return leadingSpace + transStage + trailingSpace;
  }

  // "⭐ 4.9 Verified Specialist"
  const verSpecMatch = text.match(/^⭐\s*([0-9.]+)\s+Verified\s+Specialist$/i);
  if (verSpecMatch) {
    const specLbl = lang === "kn" ? "ಪರಿಶೀಲಿಸಿದ ತಜ್ಞರು" : "सत्यापित विशेषज्ञ";
    return leadingSpace + `⭐ ${verSpecMatch[1]} ${specLbl}` + trailingSpace;
  }

  // "Dosage: Mancozeb 2.5g/L..."
  if (text.startsWith("Dosage: ")) {
    const lbl = lang === "kn" ? "ಡೋಸೇಜ್:" : "खुराक:";
    return leadingSpace + text.replace("Dosage:", lbl) + trailingSpace;
  }

  return str;
}

/**
 * Global translation alias
 */
window.t = function(str) {
  return translateText(str, currentLanguage);
};

/**
 * Translates a single DOM text node safely
 */
function translateSingleTextNode(node, lang) {
  if (!node || node.nodeType !== Node.TEXT_NODE) return;
  const parent = node.parentElement;
  if (!parent) return;

  const skipTags = new Set(["SCRIPT", "STYLE", "NOSCRIPT", "CODE", "CANVAS", "SVG", "PATH"]);
  if (skipTags.has(parent.tagName)) return;
  if (parent.closest && parent.closest(".leaflet-container")) return;
  if (parent.hasAttribute("data-i18n") || (parent.closest && parent.closest("[data-i18n]"))) return;

  const rawText = node.nodeValue;
  if (!rawText || !rawText.trim()) return;

  if (!node._origEnText) {
    node._origEnText = rawText;
  }

  if (lang === "en") {
    if (node.nodeValue !== node._origEnText) {
      node.nodeValue = node._origEnText;
    }
  } else {
    const translated = translateText(node._origEnText, lang);
    if (translated && translated !== node.nodeValue) {
      node.nodeValue = translated;
    }
  }
}

/**
 * Traverses DOM tree and translates text nodes, inputs, options, titles
 */
function translateElementTree(rootNode, lang) {
  if (!rootNode) return;

  const skipTags = new Set(["SCRIPT", "STYLE", "NOSCRIPT", "CODE", "CANVAS", "SVG", "PATH"]);

  const walker = document.createTreeWalker(
    rootNode,
    NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT,
    {
      acceptNode: function(node) {
        if (node.nodeType === Node.ELEMENT_NODE) {
          if (skipTags.has(node.tagName)) return NodeFilter.FILTER_REJECT;
          if (node.classList && (node.classList.contains("leaflet-tile") || node.classList.contains("leaflet-container"))) {
            return NodeFilter.FILTER_REJECT;
          }
        }
        return NodeFilter.FILTER_ACCEPT;
      }
    }
  );

  let currentNode = walker.currentNode;
  while (currentNode) {
    if (currentNode.nodeType === Node.TEXT_NODE) {
      translateSingleTextNode(currentNode, lang);
    } else if (currentNode.nodeType === Node.ELEMENT_NODE) {
      const el = currentNode;

      // 1. data-i18n attributes
      if (el.hasAttribute("data-i18n")) {
        const key = el.getAttribute("data-i18n");
        if (TRANSLATIONS[lang] && TRANSLATIONS[lang][key]) {
          el.textContent = TRANSLATIONS[lang][key];
        }
      }

      // 2. data-i18n-placeholder
      if (el.hasAttribute("data-i18n-placeholder")) {
        const key = el.getAttribute("data-i18n-placeholder");
        if (TRANSLATIONS[lang] && TRANSLATIONS[lang][key]) {
          el.setAttribute("placeholder", TRANSLATIONS[lang][key]);
        }
      }

      // 3. Generic inputs & textareas
      if ((el.tagName === "INPUT" || el.tagName === "TEXTAREA") && el.placeholder) {
        if (!el._origPlaceholder) {
          el._origPlaceholder = el.placeholder;
        }
        if (lang === "en") {
          el.placeholder = el._origPlaceholder;
        } else {
          el.placeholder = translateText(el._origPlaceholder, lang);
        }
      }

      // 4. Dropdown <option> elements
      if (el.tagName === "OPTION") {
        if (!el._origOptionText) {
          el._origOptionText = el.textContent;
        }
        if (lang === "en") {
          el.textContent = el._origOptionText;
        } else {
          el.textContent = translateText(el._origOptionText, lang);
        }
      }
    }

    currentNode = walker.nextNode();
  }
}

/**
 * Switches the active language for the ENTIRE website immediately
 */
function setLanguage(lang) {
  if (!TRANSLATIONS[lang]) lang = "en";
  currentLanguage = lang;
  localStorage.setItem("trcef_lang", lang);

  document.documentElement.lang = lang;

  // Update Document title
  if (TRANSLATIONS[lang] && TRANSLATIONS[lang].app_title) {
    document.title = TRANSLATIONS[lang].app_title;
  }

  // Synchronize language dropdowns
  const langSel = document.getElementById("language-selector");
  if (langSel && langSel.value !== lang) {
    langSel.value = lang;
  }
  const profLang = document.getElementById("prof-lang-input");
  if (profLang && profLang.value !== lang) {
    profLang.value = lang;
  }

  // Execute universal tree walk
  isTranslating = true;
  translateElementTree(document.body, lang);
  isTranslating = false;

  // Dispatch custom event for dynamic modules
  window.dispatchEvent(new CustomEvent("languageChanged", { detail: { language: lang } }));
}

// Global MutationObserver to translate any dynamically inserted or updated DOM elements
document.addEventListener("DOMContentLoaded", () => {
  let debounceTimer = null;
  const pendingNodes = new Set();

  const observer = new MutationObserver((mutations) => {
    if (isTranslating || currentLanguage === "en") return;

    mutations.forEach(mutation => {
      if (mutation.type === "childList") {
        mutation.addedNodes.forEach(node => pendingNodes.add(node));
      } else if (mutation.type === "characterData") {
        pendingNodes.add(mutation.target);
      }
    });

    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => {
      isTranslating = true;
      pendingNodes.forEach(node => {
        if (node.nodeType === Node.ELEMENT_NODE) {
          translateElementTree(node, currentLanguage);
        } else if (node.nodeType === Node.TEXT_NODE) {
          translateSingleTextNode(node, currentLanguage);
        }
      });
      pendingNodes.clear();
      isTranslating = false;
    }, 30);
  });

  observer.observe(document.body, { childList: true, subtree: true, characterData: true });
});
