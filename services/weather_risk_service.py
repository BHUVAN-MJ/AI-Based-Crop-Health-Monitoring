"""
Real-Time Weather Intelligence & Epidemiological Disease-Risk Engine
====================================================================
- Queries Open-Meteo Global Weather API (no API key required, public non-commercial service).
- Extracts: Temperature (°C), Relative Humidity (%), Rainfall (mm), Wind Speed (km/h),
  Surface Pressure (hPa), Weather Condition (WMO Code), and 5-Day Daily Forecast.
- Multi-tier Fallback Architecture:
    1. Live Open-Meteo Meteorological API (live_open_meteo)
    2. Most recent stored observation for coordinates in SQLite (cached_stale_record)
    3. Offline atmospheric reference estimate (simulated_fallback)
- Crop-Specific Pathogen Disease-Risk Profiling:
    * Tomato: Early Blight (Alternaria solani), Late Blight (Phytophthora infestans), Bacterial Spot (Xanthomonas)
    * Potato: Late Blight (Phytophthora infestans), Early Blight (Alternaria solani)
    * Rice (Paddy): Rice Blast (Magnaporthe oryzae), Bacterial Leaf Blight (Xanthomonas oryzae)
    * Wheat: Stripe/Yellow Rust (Puccinia striiformis), Leaf Rust (Puccinia triticina), Powdery Mildew (Blumeria graminis)
    * Corn (Maize): Common Rust (Puccinia sorghi), Northern Corn Leaf Blight (Exserohilum turcicum)
    * Grape: Downy Mildew (Plasmopara viticola), Powdery Mildew (Erysiphe necator), Black Rot (Guignardia bidwellii)
    * Cotton: Bacterial Blight (Xanthomonas citri pv. malvacearum), Alternaria Leaf Spot (Alternaria macrospora)
    * Apple: Apple Scab (Venturia inaequalis - Mills Periods), Cedar Apple Rust (Gymnosporangium)
    * Bell Pepper: Bacterial Spot (Xanthomonas campestris), Phytophthora Blight (Phytophthora capsici)
- Note: Weather metrics indicate environmental suitability and spore proliferation risk, NOT confirmed disease detection.
"""

import os
import json
import requests
from datetime import datetime, timezone, timedelta
from database.db import db


WMO_CODE_MAP = {
    0: ("Clear Sky", "☀️"),
    1: ("Mainly Clear", "🌤️"),
    2: ("Partly Cloudy", "⛅"),
    3: ("Overcast", "☁️"),
    45: ("Fog", "🌫️"),
    48: ("High Mist", "🌫️"),
    51: ("Light Drizzle", "🌦️"),
    53: ("Moderate Drizzle", "🌦️"),
    55: ("Dense Drizzle", "🌦️"),
    61: ("Slight Rain", "🌧️"),
    63: ("Moderate Rain", "🌧️"),
    65: ("Heavy Rain", "🌧️"),
    71: ("Slight Snow", "❄️"),
    73: ("Moderate Snow", "❄️"),
    75: ("Heavy Snow", "❄️"),
    80: ("Rain Showers", "🌦️"),
    81: ("Moderate Showers", "🌧️"),
    82: ("Violent Showers", "⛈️"),
    95: ("Thunderstorm", "⚡"),
    96: ("Thunderstorm with Slight Hail", "⛈️"),
    99: ("Thunderstorm with Heavy Hail", "⛈️")
}
CROP_ALIASES = {
    "tomato": "Tomato",
    "potato": "Potato",
    "corn (maize)": "Corn (Maize)",
    "corn": "Corn (Maize)",
    "maize": "Corn (Maize)",
    "rice (paddy)": "Rice (Paddy)",
    "rice": "Rice (Paddy)",
    "paddy": "Rice (Paddy)",
    "wheat": "Wheat",
    "bell pepper": "Bell Pepper",
    "capsicum": "Bell Pepper",
    "chilly capsicum": "Bell Pepper",
    "cotton": "Cotton",
    "apple": "Apple",
    "grape": "Grape",
    "grapes": "Grape"
}


# ── Scientifically Documented Pathogen Risk Profiles ───────────────────────────
def _eval_tomato_early_blight(temp, humidity, precip, wind):
    """
    Tomato Early Blight (Alternaria solani)
    Literature Source: USDA-ARS / University of California IPM (Tomato Early Blight Guidelines)
    Biology: Optimal temp 24-29°C (moderate-warm), high relative humidity >75-80%, rain or persistent leaf wetness.
    """
    score = 15.0
    factors = []
    if humidity > 80.0:
        score += 45.0
        factors.append(f"High relative humidity ({humidity}%) strongly promotes conidial sporulation")
    elif humidity > 65.0:
        score += 25.0
        factors.append(f"Moderate relative humidity ({humidity}%) supports spore survival")

    if 24.0 <= temp <= 29.0:
        score += 30.0
        factors.append(f"Temperature ({temp}°C) is in optimal range (24-29°C) for Alternaria mycelial growth")
    elif 18.0 <= temp <= 32.0:
        score += 15.0
        factors.append(f"Temperature ({temp}°C) supports secondary infection development")

    if precip > 0.0:
        score += 10.0
        factors.append(f"Free precipitation ({precip} mm) provides necessary leaf wetness duration")

    return min(100.0, score), factors, "Warm temperatures and high humidity favor Alternaria spore germination and foliar lesion expansion."


def _eval_tomato_late_blight(temp, humidity, precip, wind):
    """
    Tomato Late Blight (Phytophthora infestans)
    Literature Source: Wallin (1962) Late Blight Forecasting System; Krause et al. (1975) Blitecast
    Biology: Cool-moderate temperatures 15-22°C (inhibited >27°C), prolonged high humidity >85-90%, rain/dew.
    """
    score = 10.0
    factors = []
    if humidity >= 88.0:
        score += 50.0
        factors.append(f"Sustained elevated humidity ({humidity}%) satisfies Wallin sporangia formation criteria (>=88%)")
    elif humidity >= 75.0:
        score += 25.0
        factors.append(f"Moderate humidity ({humidity}%) allows zoospore survival")

    if 15.0 <= temp <= 22.0:
        score += 35.0
        factors.append(f"Cool-moderate temperature ({temp}°C) is optimal for Phytophthora zoospore release (15-22°C)")
    elif 12.0 <= temp <= 26.0:
        score += 15.0
        factors.append(f"Temperature ({temp}°C) is within secondary infection range")
    elif temp > 27.0:
        score = max(5.0, score - 20.0)
        factors.append(f"Warm temperature ({temp}°C > 27°C) suppresses Late Blight sporangia viability")

    if precip > 0.0:
        score += 15.0
        factors.append(f"Rainfall ({precip} mm) provides free water essential for zoospore encystment and penetration")

    return min(100.0, score), factors, "Cool, foggy or rainy weather with high humidity creates critical Late Blight infection windows."


def _eval_bacterial_spot(temp, humidity, precip, wind):
    """
    Bacterial Spot (Xanthomonas campestris pv. vesicatoria)
    Literature Source: Jones et al. (1991); Agrios Plant Pathology (5th ed.)
    Biology: Warm temperatures (25-30°C), driving rain and wind splashes (>15 km/h) causing stomatal water-congestion.
    """
    score = 10.0
    factors = []
    if temp >= 25.0 and humidity >= 70.0:
        score += 45.0
        factors.append(f"Warm temperature ({temp}°C) combined with humidity ({humidity}%) accelerates Xanthomonas multiplication")
    elif temp >= 22.0:
        score += 20.0
        factors.append(f"Moderate temperature ({temp}°C) permits bacterial proliferation")

    if wind >= 15.0 and precip > 0.0:
        score += 35.0
        factors.append(f"Wind speed ({wind} km/h) with rain ({precip} mm) causes micro-injuries and splash dispersal")
    elif precip > 0.0:
        score += 15.0
        factors.append(f"Precipitation ({precip} mm) provides film moisture for stomatal ingress")

    return min(100.0, score), factors, "Warm conditions with wind-driven rainfall accelerate bacterial splash dispersal."


def _eval_potato_late_blight(temp, humidity, precip, wind):
    """
    Potato Late Blight (Phytophthora infestans)
    Literature Source: Wallin (1962); Smith Periods (Smith, 1956); CIP (International Potato Center)
    Biology: Temperatures 10-24°C (optimum 16-21°C), relative humidity >= 90%, rainfall or heavy morning dew.
    """
    score = 10.0
    factors = []
    if humidity >= 90.0:
        score += 50.0
        factors.append(f"High relative humidity ({humidity}%) meets Smith Period criteria (>=90% RH for sporulation)")
    elif humidity >= 75.0:
        score += 25.0
        factors.append(f"Moderate humidity ({humidity}%) provides partial moisture for sporangia")

    if 14.0 <= temp <= 21.0:
        score += 35.0
        factors.append(f"Temperature ({temp}°C) is in critical Smith Period window (10-21°C) for potato haulm infection")
    elif 10.0 <= temp <= 25.0:
        score += 15.0
        factors.append(f"Temperature ({temp}°C) allows slow pathogen progression")
    elif temp > 27.0:
        score = max(5.0, score - 20.0)
        factors.append(f"High daytime temperature ({temp}°C) inhibits Phytophthora sporulation")

    if precip > 0.0:
        score += 15.0
        factors.append(f"Rainfall ({precip} mm) provides necessary leaf wetness duration")

    return min(100.0, score), factors, "High humidity coupled with cool-moderate temperatures generates high Late Blight pressure."


def _eval_rice_blast(temp, humidity, precip, wind):
    """
    Rice Blast (Magnaporthe oryzae / Pyricularia oryzae)
    Literature Source: IRRI Rice Knowledge Bank; Kato (2001); Agrometeorology Blast Forecasting
    Biology: Moderate temperatures (20-28°C, optimum 24-26°C), persistent high humidity >90%, overcast rainy days.
    """
    score = 10.0
    factors = []
    if humidity >= 90.0:
        score += 50.0
        factors.append(f"Relative humidity ({humidity}%) satisfies IRRI threshold (>=90%) for conidial sporulation and release")
    elif humidity >= 80.0:
        score += 25.0
        factors.append(f"Humidity ({humidity}%) provides favorable microclimate inside dense paddy canopy")

    if 20.0 <= temp <= 28.0:
        score += 30.0
        factors.append(f"Temperature ({temp}°C) matches optimal blast infection range (20-28°C)")
    elif 16.0 <= temp <= 32.0:
        score += 15.0
        factors.append(f"Temperature ({temp}°C) supports vegetative fungal survival")

    if precip > 0.0:
        score += 15.0
        factors.append(f"Precipitation ({precip} mm) promotes leaf surface water droplets for appressorium formation")

    return min(100.0, score), factors, "Persistent overcast conditions with high relative humidity and warm nights accelerate Rice Blast."


def _eval_rice_bacterial_blight(temp, humidity, precip, wind):
    """
    Bacterial Leaf Blight of Rice (Xanthomonas oryzae pv. oryzae)
    Literature Source: IRRI; Mew (1987); ICAR Directorate of Rice Research
    Biology: High temperatures (25-34°C, optimum 28-30°C), high humidity >75%, heavy rains with wind (>15 km/h).
    """
    score = 10.0
    factors = []
    if 26.0 <= temp <= 34.0 and humidity >= 75.0:
        score += 45.0
        factors.append(f"Warm humid conditions ({temp}°C, {humidity}% RH) favor Xanthomonas bacterial multiplication")
    elif temp >= 24.0:
        score += 20.0
        factors.append(f"Temperature ({temp}°C) supports bacterial survival")

    if wind >= 15.0 and precip > 0.0:
        score += 35.0
        factors.append(f"High wind speed ({wind} km/h) with rain causes foliar abrasion and rapid vascular entry")
    elif precip > 0.0:
        score += 15.0
        factors.append(f"Rainfall ({precip} mm) aids bacterial ooze dispersal across flooded paddy fields")

    return min(100.0, score), factors, "Rainy, windy weather during tillering/heading creates high bacterial blight hazard."


def _eval_wheat_stripe_rust(temp, humidity, precip, wind):
    """
    Wheat Stripe / Yellow Rust (Puccinia striiformis f. sp. tritici)
    Literature Source: Chen (2005); CIMMYT Yellow Rust Manual; Stubbs (1985)
    Biology: Cool temperatures (7-15°C, optimum 10-12°C; spore germination ceases >22-25°C), high humidity >85% or dew.
    """
    score = 10.0
    factors = []
    if humidity >= 85.0:
        score += 45.0
        factors.append(f"High humidity ({humidity}%) provides free moisture for urediniospore germination")
    elif humidity >= 70.0:
        score += 20.0
        factors.append(f"Moderate humidity ({humidity}%) supports spore survival")
    elif humidity < 50.0:
        # Fungal rust spores require ambient moisture/dew to penetrate stomata
        score = max(5.0, score - 15.0)
        factors.append(f"Low ambient humidity ({humidity}%) inhibits urediniospore germination")

    if 7.0 <= temp <= 16.0:
        if humidity >= 60.0:
            score += 40.0
            factors.append(f"Cool temperature ({temp}°C) in optimal yellow rust germination bracket with adequate moisture")
        else:
            score += 10.0
            factors.append(f"Cool temperature ({temp}°C) present, but dry air restricts spore germination")
    elif 16.1 <= temp <= 22.0:
        score += 15.0
        factors.append(f"Moderate temperature ({temp}°C) allows slow latent development")
    elif temp > 24.0:
        score = max(5.0, score - 25.0)
        factors.append(f"Warm temperature ({temp}°C > 24°C) strongly inhibits Stripe Rust urediniospore viability")

    if precip > 0.0:
        score += 10.0
        factors.append(f"Precipitation ({precip} mm) provides dew/rain film on leaves")

    return min(100.0, score), factors, "Cool, humid weather (typical of North Indian Rabi season) is highly inductive for Stripe Rust."


def _eval_wheat_leaf_rust(temp, humidity, precip, wind):
    """
    Wheat Leaf / Brown Rust (Puccinia triticina)
    Literature Source: Roelfs et al. (1992) CIMMYT Rust Diseases of Wheat
    Biology: Moderate-warm temperatures (15-25°C, optimum 20°C), free moisture (rain or dew >=6 hrs), humidity >70%.
    """
    score = 10.0
    factors = []
    if humidity >= 75.0:
        score += 40.0
        factors.append(f"Relative humidity ({humidity}%) meets leaf rust sporulation threshold")
    elif humidity >= 60.0:
        score += 20.0
        factors.append(f"Moderate humidity ({humidity}%) maintains urediniospore viability")

    if 16.0 <= temp <= 25.0:
        score += 35.0
        factors.append(f"Temperature ({temp}°C) is within optimal range (15-25°C) for Brown Rust infection")
    elif 12.0 <= temp <= 30.0:
        score += 15.0
        factors.append(f"Temperature ({temp}°C) permits slow uredinial pustule formation")

    if precip > 0.0:
        score += 15.0
        factors.append(f"Rainfall ({precip} mm) provides free water film required for germ tube penetration")

    return min(100.0, score), factors, "Moderate temperatures with intermittent moisture favor Brown/Leaf Rust development."


def _eval_wheat_powdery_mildew(temp, humidity, precip, wind):
    """
    Wheat Powdery Mildew (Blumeria graminis f. sp. tritici)
    Literature Source: Bennett (1984); Wiese (1987) Compendium of Wheat Diseases
    Biology: Cool-moderate temperatures (15-22°C), high humidity (70-85%), develops WITHOUT rain (rain washes spores).
    """
    score = 10.0
    factors = []
    if 70.0 <= humidity <= 90.0:
        score += 45.0
        factors.append(f"High relative humidity ({humidity}%) strongly promotes conidiophore development")
    elif humidity > 90.0:
        score += 25.0
        factors.append(f"Very high humidity ({humidity}%) supports powdery mildew growth")

    if 15.0 <= temp <= 22.0:
        score += 35.0
        factors.append(f"Cool-moderate temperature ({temp}°C) is optimal for Blumeria conidial germination")
    elif 10.0 <= temp <= 26.0:
        score += 15.0
        factors.append(f"Temperature ({temp}°C) supports mildew colonies")

    if precip == 0.0:
        score += 10.0
        factors.append("Dry canopy without heavy rain prevents conidial wash-off, favoring powdery mildew")
    elif precip > 5.0:
        score = max(5.0, score - 15.0)
        factors.append(f"Significant rainfall ({precip} mm) physically washes off powdery mildew conidia")

    return min(100.0, score), factors, "Dry foliage with cool, humid air enables rapid powdery mildew spread across dense wheat canopies."


def _eval_corn_common_rust(temp, humidity, precip, wind):
    """
    Corn Common Rust (Puccinia sorghi)
    Literature Source: White (1999) Compendium of Corn Diseases; CIMMYT
    Biology: Moderate temperatures (16-25°C, inhibited >30°C), high relative humidity >85%, free moisture on leaves.
    """
    score = 10.0
    factors = []
    if humidity >= 85.0:
        score += 45.0
        factors.append(f"High humidity ({humidity}%) satisfies Puccinia sorghi urediniospore germination requirement")
    elif humidity >= 70.0:
        score += 20.0
        factors.append(f"Moderate humidity ({humidity}%) maintains viable rust spores")

    if 16.0 <= temp <= 25.0:
        score += 35.0
        factors.append(f"Temperature ({temp}°C) is in optimal bracket (16-25°C) for Common Rust")
    elif 12.0 <= temp <= 29.0:
        score += 15.0
        factors.append(f"Temperature ({temp}°C) allows pustule expansion")
    elif temp > 30.0:
        score = max(5.0, score - 20.0)
        factors.append(f"High temperature ({temp}°C > 30°C) retards Common Rust development")

    if precip > 0.0:
        score += 15.0
        factors.append(f"Dew or rainfall ({precip} mm) provides necessary leaf moisture")

    return min(100.0, score), factors, "Cool-to-moderate humid conditions promote rapid rust pustule eruption on maize leaves."


def _eval_corn_northern_leaf_blight(temp, humidity, precip, wind):
    """
    Northern Corn Leaf Blight (Exserohilum turcicum)
    Literature Source: Levy & Cohen (1983); Wise (2011) Purdue Extension
    Biology: Moderate temperatures (18-27°C), heavy dews, high humidity >75%, frequent light rain.
    """
    score = 10.0
    factors = []
    if humidity >= 80.0:
        score += 45.0
        factors.append(f"High humidity ({humidity}%) promotes Exserohilum conidial germination")
    elif humidity >= 65.0:
        score += 20.0
        factors.append(f"Moderate humidity ({humidity}%) supports foliar survival")

    if 18.0 <= temp <= 27.0:
        score += 35.0
        factors.append(f"Temperature ({temp}°C) is in prime range (18-27°C) for cigar-shaped lesion expansion")
    elif 15.0 <= temp <= 32.0:
        score += 15.0
        factors.append(f"Temperature ({temp}°C) supports secondary infection cycles")

    if precip > 0.0:
        score += 15.0
        factors.append(f"Rainfall ({precip} mm) provides leaf wetness required for appressorium penetration")

    return min(100.0, score), factors, "Moderate temperatures and persistent wet foliage favor Northern Corn Leaf Blight."


def _eval_grape_downy_mildew(temp, humidity, precip, wind):
    """
    Grape Downy Mildew (Plasmopara viticola)
    Literature Source: 3-10 Rule (Baldacci 1947; Goidanich 1964; UC IPM Grape Pest Management)
    Biology: Temperature >= 10°C, rainfall >= 10 mm (or RH >85%), optimal infection temperature 20-25°C.
    """
    score = 10.0
    factors = []
    if humidity >= 85.0:
        score += 45.0
        factors.append(f"High humidity ({humidity}%) satisfies Plasmopara sporangial viability requirement")
    elif humidity >= 70.0:
        score += 20.0
        factors.append(f"Moderate humidity ({humidity}%) supports nocturnal sporulation")

    if 18.0 <= temp <= 25.0:
        score += 35.0
        factors.append(f"Temperature ({temp}°C) is optimal (20-25°C) for Downy Mildew oil-spot manifestation")
    elif 11.0 <= temp <= 29.0:
        score += 15.0
        factors.append(f"Temperature ({temp}°C) meets minimum 3-10 Rule threshold (>=10°C)")

    if precip >= 5.0:
        score += 20.0
        factors.append(f"Precipitation ({precip} mm) satisfies primary oospore splash dispersal criteria")
    elif precip > 0.0:
        score += 10.0
        factors.append(f"Light rain ({precip} mm) maintains free water on grape leaves")

    return min(100.0, score), factors, "Warm wet weather triggers Plasmopara oospore germination and secondary foliar infection."


def _eval_grape_powdery_mildew(temp, humidity, precip, wind):
    """
    Grape Powdery Mildew (Erysiphe necator / Uncinula necator)
    Literature Source: Gubler et al. (1999) UC Davis Powdery Mildew Index (PMI)
    Biology: Mild-warm temperatures (21-30°C; inhibited >35°C), moderate humidity (40-90%), inhibited by heavy rain.
    """
    score = 10.0
    factors = []
    if 21.0 <= temp <= 30.0:
        score += 45.0
        factors.append(f"Temperature ({temp}°C) is in optimal bracket (21-30°C) where UC Davis PMI increases rapidly")
    elif 16.0 <= temp <= 34.0:
        score += 20.0
        factors.append(f"Temperature ({temp}°C) permits continuous colony reproduction")
    elif temp > 35.0:
        score = max(5.0, score - 30.0)
        factors.append(f"Extreme heat ({temp}°C > 35°C) severely damages Erysiphe conidia and stops PMI progression")

    if 40.0 <= humidity <= 85.0:
        score += 35.0
        factors.append(f"Moderate-high humidity ({humidity}%) supports conidial germination without free water")

    if precip == 0.0:
        score += 15.0
        factors.append("Absence of rain prevents physical wash-off, allowing white powdery mycelial spread")
    elif precip > 5.0:
        score = max(5.0, score - 20.0)
        factors.append(f"Significant rainfall ({precip} mm) washes conidia from grape cluster surfaces")

    return min(100.0, score), factors, "Warm, dry foliage under shaded vine canopies provides prime conditions for Powdery Mildew."


def _eval_cotton_bacterial_blight(temp, humidity, precip, wind):
    """
    Cotton Bacterial Blight / Angular Leaf Spot (Xanthomonas citri pv. malvacearum)
    Literature Source: Brinkerhoff (1970); Kirkpatrick & Rothrock (2001) Compendium of Cotton Diseases
    Biology: Warm-hot temperatures (28-36°C), high humidity >70%, driving rain with wind (>15 km/h).
    """
    score = 10.0
    factors = []
    if 26.0 <= temp <= 36.0 and humidity >= 70.0:
        score += 45.0
        factors.append(f"Warm-to-hot humid microclimate ({temp}°C, {humidity}%) accelerates Xanthomonas multiplying")
    elif temp >= 22.0:
        score += 20.0
        factors.append(f"Temperature ({temp}°C) supports bacterial survival")

    if wind >= 15.0 and precip > 0.0:
        score += 35.0
        factors.append(f"Strong wind gusts ({wind} km/h) with rain ({precip} mm) cause leaf abrasion and stomatal flooding")
    elif precip > 0.0:
        score += 15.0
        factors.append(f"Rainfall ({precip} mm) provides film for bacterial entry through stomata and water congestion")

    return min(100.0, score), factors, "Hot, humid storms with gusty winds trigger angular water-soaked leaf spots."


def _eval_cotton_alternaria(temp, humidity, precip, wind):
    """
    Cotton Alternaria Leaf Spot (Alternaria macrospora)
    Literature Source: Rotem (1994); Cotty (1987)
    Biology: Warm temperatures (25-30°C), periods of high humidity (>80%) or intermittent rains.
    """
    score = 10.0
    factors = []
    if humidity >= 80.0:
        score += 45.0
        factors.append(f"High relative humidity ({humidity}%) satisfies Alternaria conidial germination threshold")
    elif humidity >= 65.0:
        score += 20.0
        factors.append(f"Moderate humidity ({humidity}%) supports spore survival")

    if 23.0 <= temp <= 30.0:
        score += 35.0
        factors.append(f"Temperature ({temp}°C) matches optimal vegetative growth bracket (25-30°C)")
    elif 18.0 <= temp <= 34.0:
        score += 15.0
        factors.append(f"Temperature ({temp}°C) permits lesion development on boll bracts and leaves")

    if precip > 0.0:
        score += 15.0
        factors.append(f"Rainfall ({precip} mm) provides surface water droplets essential for germ tube growth")

    return min(100.0, score), factors, "Warm wet cycles promote Alternaria circular purple-bordered necrotic lesions on cotton."


def _eval_apple_scab(temp, humidity, precip, wind):
    """
    Apple Scab (Venturia inaequalis)
    Literature Source: Mills (1944) Apple Scab Infection Periods; MacHardy & Gadoury (1989)
    Biology: Temperature 10-24°C (optimum 16-20°C), leaf wetness from rain >= 6-9 hours, high humidity >80%.
    """
    score = 10.0
    factors = []
    if humidity >= 85.0:
        score += 45.0
        factors.append(f"High humidity ({humidity}%) satisfies Mills criteria for ascospore discharge and germination")
    elif humidity >= 70.0:
        score += 20.0
        factors.append(f"Moderate humidity ({humidity}%) supports conidial viability")

    if 14.0 <= temp <= 22.0:
        score += 35.0
        factors.append(f"Temperature ({temp}°C) falls inside optimal Mills infection window (16-20°C)")
    elif 8.0 <= temp <= 25.0:
        score += 15.0
        factors.append(f"Temperature ({temp}°C) permits slow ascospore germ-tube growth")
    elif temp > 26.0:
        score = max(5.0, score - 15.0)
        factors.append(f"Warm temperature ({temp}°C > 26°C) slows Venturia infection")

    if precip > 0.0:
        score += 15.0
        factors.append(f"Precipitation ({precip} mm) satisfies essential leaf wetness prerequisite")

    return min(100.0, score), factors, "Cool, rainy spring weather meets Mills Table criteria for primary Apple Scab infection."


def _eval_bell_pepper_phytophthora(temp, humidity, precip, wind):
    """
    Bell Pepper Phytophthora Blight (Phytophthora capsici)
    Literature Source: Hausbeck & Lamour (2004); Ristaino & Johnston (1999)
    Biology: Warm-to-hot temperatures (24-33°C), water-saturated soils, heavy rainfall (>5 mm), standing surface water.
    """
    score = 10.0
    factors = []
    if humidity >= 80.0:
        score += 40.0
        factors.append(f"High relative humidity ({humidity}%) accelerates sporangial production")
    elif humidity >= 65.0:
        score += 20.0
        factors.append(f"Moderate humidity ({humidity}%) supports zoospore survival")

    if 24.0 <= temp <= 32.0:
        score += 35.0
        factors.append(f"Warm temperature ({temp}°C) matches optimal Phytophthora capsici growth rate (24-32°C)")
    elif 18.0 <= temp <= 35.0:
        score += 15.0
        factors.append(f"Temperature ({temp}°C) permits pathogen survival")

    if precip >= 5.0:
        score += 25.0
        factors.append(f"Heavy rainfall ({precip} mm) creates waterlogged soil conditions ideal for zoospore swimming")
    elif precip > 0.0:
        score += 10.0
        factors.append(f"Rainfall ({precip} mm) provides surface moisture film")

    return min(100.0, score), factors, "Heavy rain combined with warm temperatures triggers rapid crown and fruit rot."


# ── Canonical Registry of Crop Pathogen Evaluators ─────────────────────────────
CROP_PATHOGEN_REGISTRY = {
    "Tomato": [
        {
            "disease_name": "Early Blight",
            "scientific_name": "Alternaria solani",
            "literature_source": "USDA-ARS / UC IPM Tomato Pest Management Guidelines",
            "eval_fn": _eval_tomato_early_blight,
            "prevention": "Prune lower infected canopy foliage; apply prophylactic bio-fungicide (Trichoderma) or chlorothalonil; avoid overhead sprinkler irrigation."
        },
        {
            "disease_name": "Late Blight",
            "scientific_name": "Phytophthora infestans",
            "literature_source": "Wallin (1962) System / Blitecast (Krause et al., 1975)",
            "eval_fn": _eval_tomato_late_blight,
            "prevention": "Ensure field drainage ridges; apply protective copper hydroxide or cymoxanil/metalaxyl upon humid-cool alerts."
        },
        {
            "disease_name": "Bacterial Spot",
            "scientific_name": "Xanthomonas campestris pv. vesicatoria",
            "literature_source": "Jones et al. (1991); Agrios Plant Pathology (5th ed.)",
            "eval_fn": _eval_bacterial_spot,
            "prevention": "Avoid handling wet foliage; apply copper bactericide + mancozeb tank-mix; inspect leaves after windy rainstorms."
        }
    ],
    "Potato": [
        {
            "disease_name": "Late Blight",
            "scientific_name": "Phytophthora infestans",
            "literature_source": "Wallin (1962) / Smith Periods (Smith, 1956) / CIP Guidelines",
            "eval_fn": _eval_potato_late_blight,
            "prevention": "Inspect lower canopy in low-lying field spots; apply dimethomorph or metalaxyl preventative spray within 24-48h of Smith Period triggers."
        },
        {
            "disease_name": "Early Blight",
            "scientific_name": "Alternaria solani",
            "literature_source": "Pscheidt (1985) / Franc & Christ (2001)",
            "eval_fn": _eval_tomato_early_blight,
            "prevention": "Maintain balanced potassium/nitrogen nutrition; apply mancozeb or azoxystrobin on concentric target spots."
        }
    ],
    "Rice (Paddy)": [
        {
            "disease_name": "Rice Blast",
            "scientific_name": "Magnaporthe oryzae",
            "literature_source": "IRRI Rice Knowledge Bank / Kato (2001) Blast Forecasting",
            "eval_fn": _eval_rice_blast,
            "prevention": "Avoid excessive split nitrogen/urea application; maintain shallow water table (2-3 cm); apply tricyclazole or isoprothiolane at panicle emergence."
        },
        {
            "disease_name": "Bacterial Leaf Blight",
            "scientific_name": "Xanthomonas oryzae pv. oryzae",
            "literature_source": "IRRI / Mew (1987) / ICAR Directorate of Rice Research",
            "eval_fn": _eval_rice_bacterial_blight,
            "prevention": "Drain flooded water temporarily after storms; spray fresh cow dung slurry supernatant (20%) or streptocycline + copper oxychloride."
        }
    ],
    "Wheat": [
        {
            "disease_name": "Stripe / Yellow Rust",
            "scientific_name": "Puccinia striiformis f. sp. tritici",
            "literature_source": "Chen (2005) / CIMMYT Yellow Rust Manual / Stubbs (1985)",
            "eval_fn": _eval_wheat_stripe_rust,
            "prevention": "Scout northern-facing fields for yellow linear pustules; apply propiconazole (Tilt 25 EC) or tebuconazole immediately if cool humid weather persists."
        },
        {
            "disease_name": "Leaf / Brown Rust",
            "scientific_name": "Puccinia triticina",
            "literature_source": "Roelfs et al. (1992) CIMMYT Rust Diseases of Wheat",
            "eval_fn": _eval_wheat_leaf_rust,
            "prevention": "Monitor flag leaf for scattered orange-brown pustules; spray propiconazole @ 1 ml/L upon early detection."
        },
        {
            "disease_name": "Powdery Mildew",
            "scientific_name": "Blumeria graminis f. sp. tritici",
            "literature_source": "Bennett (1984) / Wiese (1987) Compendium of Wheat Diseases",
            "eval_fn": _eval_wheat_powdery_mildew,
            "prevention": "Ensure proper seed rate to prevent dense lodging; apply wettable sulfur or triadimefon if white fungal patches appear on lower stems."
        }
    ],
    "Corn (Maize)": [
        {
            "disease_name": "Common Rust",
            "scientific_name": "Puccinia sorghi",
            "literature_source": "White (1999) Compendium of Corn Diseases / CIMMYT",
            "eval_fn": _eval_corn_common_rust,
            "prevention": "Plant resistant hybrids; avoid excess nitrogen; apply tebuconazole or azoxystrobin if pustules appear before tasseling stage."
        },
        {
            "disease_name": "Northern Corn Leaf Blight",
            "scientific_name": "Exserohilum turcicum",
            "literature_source": "Levy & Cohen (1983) / Wise (2011) Purdue Extension",
            "eval_fn": _eval_corn_northern_leaf_blight,
            "prevention": "Rotate with non-host crops; apply pyraclostrobin or mancozeb when elongated grayish lesions appear during humid weather."
        }
    ],
    "Grape": [
        {
            "disease_name": "Downy Mildew",
            "scientific_name": "Plasmopara viticola",
            "literature_source": "3-10 Rule (Baldacci 1947; Goidanich 1964) / UC IPM Grape Guidelines",
            "eval_fn": _eval_grape_downy_mildew,
            "prevention": "Apply protective copper spray (Bordeaux mixture 1%) or metalaxyl before anticipated rain events >=10mm."
        },
        {
            "disease_name": "Powdery Mildew",
            "scientific_name": "Erysiphe necator",
            "literature_source": "Gubler et al. (1999) UC Davis Powdery Mildew Index (PMI)",
            "eval_fn": _eval_grape_powdery_mildew,
            "prevention": "Implement canopy leaf thinning for air and sunlight penetration; apply micronized wettable sulfur (3 g/L) or azoxystrobin during warm dry periods."
        }
    ],
    "Cotton": [
        {
            "disease_name": "Bacterial Blight / Angular Leaf Spot",
            "scientific_name": "Xanthomonas citri pv. malvacearum",
            "literature_source": "Brinkerhoff (1970) / Kirkpatrick & Rothrock (2001) Cotton Diseases",
            "eval_fn": _eval_cotton_bacterial_blight,
            "prevention": "Use acid-delinted certified seeds; spray copper oxychloride (3 g/L) + streptocycline (0.1 g/L) following heavy windy rain."
        },
        {
            "disease_name": "Alternaria Leaf Spot",
            "scientific_name": "Alternaria macrospora",
            "literature_source": "Rotem (1994) / Cotty (1987)",
            "eval_fn": _eval_cotton_alternaria,
            "prevention": "Ensure balanced potash nutrition; spray mancozeb or propiconazole at first sign of purple-rimmed circular spots."
        }
    ],
    "Apple": [
        {
            "disease_name": "Apple Scab",
            "scientific_name": "Venturia inaequalis",
            "literature_source": "Mills (1944) Apple Scab Infection Periods / MacHardy & Gadoury (1989)",
            "eval_fn": _eval_apple_scab,
            "prevention": "Apply captan, mancozeb, or dodine protectant spray ahead of predicted wetting periods satisfying Mills Table criteria."
        }
    ],
    "Bell Pepper": [
        {
            "disease_name": "Bacterial Spot",
            "scientific_name": "Xanthomonas campestris pv. vesicatoria",
            "literature_source": "Pohronezny & Volin (1983) / Pernezny et al. (2003)",
            "eval_fn": _eval_bacterial_spot,
            "prevention": "Avoid handling plants when wet; apply fixed copper + mancozeb tank mix; use drip rather than overhead sprinkler irrigation."
        },
        {
            "disease_name": "Phytophthora Blight",
            "scientific_name": "Phytophthora capsici",
            "literature_source": "Hausbeck & Lamour (2004) / Ristaino & Johnston (1999)",
            "eval_fn": _eval_bell_pepper_phytophthora,
            "prevention": "Plant on raised dome beds; improve drainage; apply mefenoxam or mandipropamid drench if fields become waterlogged."
        }
    ]
}


class WeatherRiskService:
    """
    Real-Time Weather Intelligence & Epidemiological Disease-Risk Engine
    - Queries Open-Meteo Global Weather API (no API key required, public non-commercial service).
    - Extracts: Temperature (°C), Relative Humidity (%), Rainfall (mm), Wind Speed (km/h),
      Surface Pressure (hPa), Weather Condition (WMO Code), and 5-Day Daily Forecast.
    - Multi-tier Fallback Architecture:
        1. Live Open-Meteo Meteorological API (live_open_meteo)
        2. Most recent stored observation for coordinates in SQLite (cached_stale_record)
        3. Offline atmospheric reference estimate (simulated_fallback)
    """

    def __init__(self):
        self.api_url = "https://api.open-meteo.com/v1/forecast"

    def normalize_crop_name(self, raw_crop):
        """Maps diverse user inputs to canonical crop profile names."""
        if not raw_crop or not str(raw_crop).strip():
            return "Tomato"
        cleaned = str(raw_crop).strip().lower()
        return CROP_ALIASES.get(cleaned, str(raw_crop).strip())

    def get_weather_and_risk(self, lat, lon, crop_name="Tomato"):
        """
        Retrieves real-time weather metrics and calculates crop pathogen risk scores.
        """
        lat = float(lat)
        lon = float(lon)
        canonical_crop = self.normalize_crop_name(crop_name)

        weather_data = self.fetch_weather_forecast(lat, lon)
        risk_evaluation = self._evaluate_disease_risk(weather_data, canonical_crop)

        # Store fresh live weather observations in database for future stale fallback
        if weather_data.get("is_live"):
            try:
                curr = weather_data["current_weather"]
                db.execute_query(
                    """INSERT INTO weather_records 
                       (latitude, longitude, temperature, humidity, rainfall, wind_speed, condition_text, forecast_data) 
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                    (lat, lon, curr["temperature_c"], curr["humidity_percent"], 
                     curr["precipitation_mm"], curr["wind_speed_kmh"], curr["condition"], 
                     json.dumps(weather_data.get("daily_forecast", []))),
                    commit=True
                )
            except Exception as e:
                print(f"[WeatherRiskService] DB log warning: {e}")

        result = {
            "location": {
                "latitude": lat,
                "longitude": lon,
                "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
            },
            "data_source": weather_data.get("data_source", "simulated_fallback"),
            "data_status": weather_data.get("data_status", "simulated"),
            "is_live": weather_data.get("is_live", False),
            "is_stale": weather_data.get("is_stale", False),
            "is_simulated": weather_data.get("is_simulated", False),
            "observation_timestamp": weather_data.get("observation_timestamp"),
            "current_weather": weather_data["current_weather"],
            "daily_forecast": weather_data.get("daily_forecast", []),
            "disease_risk": risk_evaluation
        }

        return result

    def _fetch_open_meteo_weather(self, lat, lon):
        """
        Calls Open-Meteo REST API. If network fails, checks for recent stored 
        observation in SQLite database. Falls back to simulated reference data as a last resort.
        """
        # Tier 1: Live Open-Meteo REST API call
        try:
            params = {
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,rain,weather_code,wind_speed_10m,surface_pressure",
                "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,wind_speed_10m_max",
                "timezone": "auto"
            }
            resp = requests.get(self.api_url, params=params, timeout=5, allow_redirects=False)
            if resp.status_code == 200:
                data = resp.json()
                curr = data.get("current", {})
                daily = data.get("daily", {})

                # Weather Code Mapping (WMO standard)
                w_code = curr.get("weather_code", 0)
                condition, icon = self._interpret_wmo_code(w_code)

                # Process up to 5-day daily forecast
                forecast_list = []
                dates = daily.get("time", [])
                max_temps = daily.get("temperature_2m_max", [])
                min_temps = daily.get("temperature_2m_min", [])
                precip_probs = daily.get("precipitation_probability_max", [])
                w_codes = daily.get("weather_code", [])

                for i in range(min(5, len(dates))):
                    c_text, c_icon = self._interpret_wmo_code(w_codes[i] if i < len(w_codes) else 0)
                    try:
                        day_label = datetime.strptime(dates[i], "%Y-%m-%d").strftime("%a")
                    except Exception:
                        day_label = f"Day {i+1}"

                    forecast_list.append({
                        "date": dates[i],
                        "day": day_label,
                        "temp_max": round(float(max_temps[i]), 1) if i < len(max_temps) else 28.0,
                        "temp_min": round(float(min_temps[i]), 1) if i < len(min_temps) else 19.0,
                        "rain_prob": int(precip_probs[i]) if (i < len(precip_probs) and precip_probs[i] is not None) else 20,
                        "condition": c_text,
                        "icon": c_icon
                    })

                obs_time = curr.get("time") or datetime.now(timezone.utc).isoformat()

                return {
                    "data_source": "live_open_meteo",
                    "data_status": "live",
                    "is_stale": False,
                    "is_simulated": False,
                    "observation_timestamp": obs_time,
                    "current": {
                        "temperature_c": round(float(curr.get("temperature_2m", 26.5)), 1),
                        "apparent_temp_c": round(float(curr.get("apparent_temperature", 27.0)), 1),
                        "humidity_percent": round(float(curr.get("relative_humidity_2m", 78.0)), 1),
                        "precipitation_mm": round(float(curr.get("precipitation", 0.0)), 1),
                        "wind_speed_kmh": round(float(curr.get("wind_speed_10m", 11.2)), 1),
                        "pressure_hpa": round(float(curr.get("surface_pressure", 1012.0)), 1),
                        "condition": condition,
                        "icon": icon,
                        "weather_code": w_code,
                        "is_live": True
                    },
                    "forecast": forecast_list
                }
        except Exception as e:
            print(f"[WeatherRiskService] Open-Meteo fetch failed ({e}). Checking local database cache...")

        # Tier 2: Check for stored historical weather observation in SQLite
        stale_rec = self._query_stale_cached_weather(lat, lon)
        if stale_rec:
            return stale_rec

        # Tier 3: Offline simulated atmospheric reference estimate
        return self._generate_fallback_weather(lat, lon)

    def _query_stale_cached_weather(self, lat, lon):
        """Queries local database for previous weather observations near target coordinates."""
        try:
            row = db.execute_query(
                """SELECT temperature, humidity, rainfall, wind_speed, condition_text, forecast_data, recorded_at
                   FROM weather_records
                   WHERE ABS(latitude - %s) <= 0.5 AND ABS(longitude - %s) <= 0.5
                   ORDER BY recorded_at DESC LIMIT 1""",
                (lat, lon)
            )
            if row and len(row) > 0:
                rec = row[0]
                temp = float(rec.get("temperature") or 25.0)
                hum = float(rec.get("humidity") or 75.0)
                rain = float(rec.get("rainfall") or 0.0)
                wind = float(rec.get("wind_speed") or 10.0)
                cond = rec.get("condition_text") or "Partly Cloudy"
                rec_at = rec.get("recorded_at") or datetime.now(timezone.utc).isoformat()
                
                stored_forecast = []
                if rec.get("forecast_data"):
                    try:
                        stored_forecast = json.loads(rec["forecast_data"])
                    except Exception:
                        stored_forecast = []

                icon = "⛅"
                if "rain" in cond.lower() or "shower" in cond.lower():
                    icon = "🌧️"
                elif "clear" in cond.lower() or "sunny" in cond.lower():
                    icon = "☀️"
                elif "overcast" in cond.lower() or "cloud" in cond.lower():
                    icon = "☁️"

                return {
                    "data_source": "cached_stale_record",
                    "data_status": "stale",
                    "is_stale": True,
                    "is_simulated": False,
                    "observation_timestamp": rec_at,
                    "current": {
                        "temperature_c": round(temp, 1),
                        "apparent_temp_c": round(temp + 1.0, 1),
                        "humidity_percent": round(hum, 1),
                        "precipitation_mm": round(rain, 1),
                        "wind_speed_kmh": round(wind, 1),
                        "pressure_hpa": 1013.0,
                        "condition": f"{cond} (Cached)",
                        "icon": icon,
                        "is_live": False
                    },
                    "forecast": stored_forecast
                }
        except Exception as db_err:
            print(f"[WeatherRiskService] DB cached record fetch error: {db_err}")
        return None

    def _generate_fallback_weather(self, lat, lon):
        """Generates seasonal atmospheric reference data when no network or database records exist."""
        return {
            "data_source": "simulated_fallback",
            "data_status": "simulated",
            "is_stale": False,
            "is_simulated": True,
            "observation_timestamp": datetime.now(timezone.utc).isoformat(),
            "current": {
                "temperature_c": 27.2,
                "apparent_temp_c": 28.4,
                "humidity_percent": 82.0,
                "precipitation_mm": 1.2,
                "wind_speed_kmh": 12.5,
                "pressure_hpa": 1013.2,
                "condition": "Scattered Showers / Humid (Simulated)",
                "icon": "🌧️",
                "is_live": False
            },
            "forecast": [
                {"date": "Day 1", "day": "Today", "temp_max": 28.5, "temp_min": 20.0, "rain_prob": 70, "condition": "Humid / Rain Showers", "icon": "🌧️"},
                {"date": "Day 2", "day": "Tomorrow", "temp_max": 29.0, "temp_min": 21.0, "rain_prob": 55, "condition": "Partly Cloudy", "icon": "⛅"},
                {"date": "Day 3", "day": "Day 3", "temp_max": 30.5, "temp_min": 21.5, "rain_prob": 30, "condition": "Mostly Sunny", "icon": "🌤️"},
                {"date": "Day 4", "day": "Day 4", "temp_max": 31.0, "temp_min": 22.0, "rain_prob": 20, "condition": "Clear Sky", "icon": "☀️"},
                {"date": "Day 5", "day": "Day 5", "temp_max": 29.8, "temp_min": 20.5, "rain_prob": 45, "condition": "Overcast", "icon": "☁️"}
            ]
        }

    def _interpret_wmo_code(self, code):
        """Translates WMO weather codes into descriptive status and icons"""
        if code in WMO_CODE_MAP:
            return WMO_CODE_MAP[code]
        return "Partly Cloudy", "⛅"

    def interpret_wmo_code(self, code):
        """Public translation helper returning condition text and icon dictionary."""
        cond, icon = self._interpret_wmo_code(code)
        return {"condition": cond, "icon": icon}

    def fetch_weather_forecast(self, lat, lon):
        """Public helper to fetch weather data with multi-tier fallback."""
        data = self._fetch_open_meteo_weather(lat, lon)
        return {
            "data_source": data.get("data_source", "simulated_fallback"),
            "data_status": data.get("data_status", "simulated"),
            "is_live": data.get("current", {}).get("is_live", False),
            "is_stale": data.get("is_stale", False),
            "is_simulated": data.get("is_simulated", False),
            "observation_timestamp": data.get("observation_timestamp"),
            "current_weather": data["current"],
            "daily_forecast": data.get("forecast", [])
        }

    def calculate_crop_disease_risk(self, weather_data, crop_name="Tomato"):
        """Public helper to calculate disease risk for a given weather state and crop."""
        canonical_crop = self.normalize_crop_name(crop_name)
        adapted_data = dict(weather_data)
        if "current_weather" in adapted_data and "current" not in adapted_data:
            adapted_data["current"] = adapted_data["current_weather"]
        return self._evaluate_disease_risk(adapted_data, canonical_crop)

    def _evaluate_disease_risk(self, weather_data, canonical_crop):
        """
        Applies crop-specific agronomic epidemiological rules to evaluate disease risk.
        Weather conditions indicate environmental vulnerability, NOT confirmed disease infection.
        """
        curr = weather_data.get("current", {})
        temp = float(curr.get("temperature_c", 25.0))
        humidity = float(curr.get("humidity_percent", 70.0))
        precip = float(curr.get("precipitation_mm", 0.0))
        wind = float(curr.get("wind_speed_kmh", 10.0))

        pathogen_list = CROP_PATHOGEN_REGISTRY.get(canonical_crop)
        evaluated_pathogens = []
        max_score = 0.0
        primary_threat = None

        if pathogen_list:
            for pat in pathogen_list:
                score, factors, summary_note = pat["eval_fn"](temp, humidity, precip, wind)
                score = round(score, 1)

                if score >= 75.0:
                    level = "High"
                elif score >= 48.0:
                    level = "Moderate"
                else:
                    level = "Low"

                evaluated_pathogens.append({
                    "pathogen": pat["disease_name"],
                    "disease_name": pat["disease_name"],
                    "scientific_name": pat["scientific_name"],
                    "risk_score": score,
                    "risk_level": level,
                    "contributing_factors": factors,
                    "biology_summary": summary_note,
                    "literature_source": pat["literature_source"],
                    "prevention": pat["prevention"]
                })

                if score > max_score:
                    max_score = score
                    primary_threat = evaluated_pathogens[-1]

        else:
            # Fallback general foliar profile for uncataloged crops
            fungal_score = min(100.0, 15.0 + (40.0 if humidity > 80 else (20.0 if humidity > 65 else 0)) + (30.0 if 18 <= temp <= 27 else 15.0) + (15.0 if precip > 0 else 0))
            evaluated_pathogens.append({
                "disease_name": "General Foliar Fungal Blight",
                "scientific_name": "Unspecified Foliar Pathogens",
                "risk_score": round(fungal_score, 1),
                "risk_level": "High" if fungal_score >= 75.0 else ("Moderate" if fungal_score >= 48.0 else "Low"),
                "contributing_factors": [f"Temperature: {temp}°C", f"Humidity: {humidity}%"],
                "biology_summary": "General environmental humidity and temperature index for foliar spore germination.",
                "literature_source": "General Agrometeorological Moisture Indices (Agrios, 2005)",
                "prevention": "Inspect lower leaves regularly; avoid overhead irrigation; maintain field drainage."
            })
            max_score = fungal_score
            primary_threat = evaluated_pathogens[0]

        # Overall Risk Categorization (Low < 48, Moderate 48-74, High >= 75)
        if max_score >= 75.0:
            overall_level = "High"
            badge_color = "danger"
            summary = (
                f"High environmental vulnerability for {primary_threat['disease_name']} on {canonical_crop}. "
                f"Elevated humidity ({humidity}%) and temperature ({temp}°C) create optimal spore germination conditions."
            )
            prevention = primary_threat["prevention"]
        elif max_score >= 48.0:
            overall_level = "Moderate"
            badge_color = "warning"
            summary = (
                f"Moderate disease development pressure for {canonical_crop}. "
                f"Conditions are favorable for {primary_threat['disease_name']} if leaf wetness persists."
            )
            prevention = primary_threat["prevention"]
        else:
            overall_level = "Low"
            badge_color = "success"
            summary = f"Current meteorological conditions present low pathogen infection pressure for {canonical_crop}."
            prevention = "Maintain standard balanced irrigation and crop nutrition schedules."

        literature_sources = list(dict.fromkeys(p["literature_source"] for p in evaluated_pathogens if p.get("literature_source")))
        return {
            "crop_name": canonical_crop,
            "overall_level": overall_level,
            "risk_score": round(max_score, 1),
            "badge_color": badge_color,
            "primary_threat": primary_threat["disease_name"] if primary_threat else "None",
            "summary": summary,
            "prevention_guidance": prevention,
            "evaluated_pathogens": evaluated_pathogens,
            "literature_sources": literature_sources,
            "rule_statement": "Weather metrics indicate microclimate vulnerability and spore proliferation risk, not confirmed disease detection.",
            "disclaimer": "Agricultural disease risk indices are predictive models based on published epidemiological literature and microclimate correlations; they do not replace direct scouting by agronomists."
        }


# Backwards-compatibility and alias exports
CROP_DISEASE_PROFILES = CROP_PATHOGEN_REGISTRY

weather_risk_service = WeatherRiskService()
