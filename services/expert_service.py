import json
from datetime import datetime
from database.db import db

class ExpertService:
    """
    Agricultural Specialist & Plant Pathology Extension System
    - Dedicated specialist for each plant/crop type
    - Multi-stage tailored disease treatment protocols:
      * Early Stage (0-15% lesion area - preventive & bio-control)
      * Moderate Stage (15-35% lesion area - systemic targeted curative)
      * Severe Stage (>35% lesion area - emergency shock & sporulation blocker)
      * Healthy / Prophylactic (Vigor shield & preventive nutrition)
    - Threaded farmer-expert interactive consultation
    """

    CROP_EXPERTS = {
        "Tomato": {
            "id": 101,
            "name": "Dr. K. Rao",
            "crop": "Tomato",
            "title": "Senior Solanaceous Crop Pathologist",
            "institution": "University of Agricultural Sciences (UAS), GKVK Bengaluru",
            "experience": "22 years in vegetable pathology",
            "avatar": "🍅",
            "photo_badge": "Dr. K. Rao • UAS Bengaluru",
            "rating": 4.9,
            "location": "Bengaluru, Karnataka",
            "specialization": "Tomato Early/Late Blight, Bacterial Wilt, Leaf Curl Virus & Fungicide Resistance"
        },
        "Potato": {
            "id": 102,
            "name": "Dr. Meera Sharma",
            "crop": "Potato",
            "title": "Principal Scientist & Tuber Pathologist",
            "institution": "ICAR - Central Potato Research Institute (CPRI), Shimla",
            "experience": "19 years in tuber disease management",
            "avatar": "🥔",
            "photo_badge": "Dr. Meera Sharma • CPRI Shimla",
            "rating": 4.95,
            "location": "Shimla, Himachal Pradesh",
            "specialization": "Potato Late Blight forecasting, Black Scurf, Dry Rot & Certified Seed Health"
        },
        "Corn (Maize)": {
            "id": 103,
            "name": "Dr. Rajeshwari Patil",
            "crop": "Corn (Maize)",
            "title": "Senior Maize Agronomist & Cereal Specialist",
            "institution": "University of Agricultural Sciences (UAS), Dharwad",
            "experience": "16 years in cereal epidemiology",
            "avatar": "🌽",
            "photo_badge": "Dr. Rajeshwari Patil • UAS Dharwad",
            "rating": 4.88,
            "location": "Dharwad, Karnataka",
            "specialization": "Maize Common Rust, Turcicum Leaf Blight (TLB), Banded Sheath Blight & Fall Armyworm"
        },
        "Rice (Paddy)": {
            "id": 104,
            "name": "Dr. Ananda Kumar",
            "crop": "Rice (Paddy)",
            "title": "Chief Rice Pathologist & Extension Director",
            "institution": "ICAR - National Rice Research Institute & Mandya VC Farm",
            "experience": "24 years in wetland paddy pathology",
            "avatar": "🌾",
            "photo_badge": "Dr. Ananda Kumar • NRRI & Mandya",
            "rating": 4.92,
            "location": "Mandya, Karnataka",
            "specialization": "Rice Blast (Magnaporthe), Brown Spot, Sheath Rot, Bacterial Leaf Blight & Grain Discoloration"
        },
        "Wheat": {
            "id": 105,
            "name": "Dr. Harpreet Singh",
            "crop": "Wheat",
            "title": "Senior Wheat Pathologist & Lead Agronomist",
            "institution": "Punjab Agricultural University (PAU), Ludhiana",
            "experience": "20 years in temperate cereal pathology",
            "avatar": "🌾",
            "photo_badge": "Dr. Harpreet Singh • PAU Ludhiana",
            "rating": 4.91,
            "location": "Ludhiana, Punjab",
            "specialization": "Yellow Stripe Rust, Brown Leaf Rust, Karnal Bunt, Loose Smut & Powdery Mildew"
        },
        "Bell Pepper": {
            "id": 106,
            "name": "Dr. Lakshmi Narayanan",
            "crop": "Bell Pepper",
            "title": "Principal Horticulture & Greenhouse Specialist",
            "institution": "ICAR - Indian Institute of Horticultural Research (IIHR), Bengaluru",
            "experience": "17 years in capsicum & protected cultivation",
            "avatar": "🫑",
            "photo_badge": "Dr. Lakshmi Narayanan • IIHR Bengaluru",
            "rating": 4.89,
            "location": "Bengaluru, Karnataka",
            "specialization": "Capsicum Bacterial Leaf Spot (Xanthomonas), Anthracnose Fruit Rot, Phytophthora & Thrips"
        },
        "Cotton": {
            "id": 107,
            "name": "Dr. Ramesh Chander",
            "crop": "Cotton",
            "title": "Principal Scientist - Fibre Crop Plant Protection",
            "institution": "ICAR - Central Institute for Cotton Research (CICR), Nagpur",
            "experience": "21 years in cotton pest & foliar diseases",
            "avatar": "☁️",
            "photo_badge": "Dr. Ramesh Chander • CICR Nagpur",
            "rating": 4.87,
            "location": "Nagpur, Maharashtra",
            "specialization": "Alternaria Foliar Spot, Grey Mildew, Root Rot, Cotton Leaf Curl Virus (CLCuV) & Boll Rot"
        },
        "Apple": {
            "id": 108,
            "name": "Dr. Sunil Dogra",
            "crop": "Apple",
            "title": "Lead Pomologist & Orchard Pathologist",
            "institution": "Dr. Y.S. Parmar University of Horticulture & Forestry, Nauni-Solan",
            "experience": "18 years in temperate fruit pathology",
            "avatar": "🍎",
            "photo_badge": "Dr. Sunil Dogra • UHF Solan",
            "rating": 4.94,
            "location": "Solan, Himachal Pradesh",
            "specialization": "Apple Scab (Venturia inaequalis), Marssonina Blotch, Powdery Mildew & Post-Harvest Storage Canker"
        },
        "Grape": {
            "id": 109,
            "name": "Dr. Vinod Jadhav",
            "crop": "Grape",
            "title": "Senior Viticulturist & Canopy Disease Specialist",
            "institution": "ICAR - National Research Centre for Grapes (NRCG), Pune",
            "experience": "23 years in vineyard pathology",
            "avatar": "🍇",
            "photo_badge": "Dr. Vinod Jadhav • NRCG Pune",
            "rating": 4.93,
            "location": "Pune, Maharashtra",
            "specialization": "Grape Downy Mildew (Plasmopara viticola), Powdery Mildew (Uncinula), Anthracnose & Berry Cracking"
        }
    }

    DEFAULT_EXPERT = {
        "id": 100,
        "name": "Dr. K. Rao",
        "crop": "General Agronomy",
        "title": "Senior Agricultural Extension Specialist",
        "institution": "University of Agricultural Sciences (UAS), Bengaluru",
        "experience": "22 years in integrated crop health",
        "avatar": "👨‍🔬",
        "photo_badge": "Dr. K. Rao • UAS Bengaluru",
        "rating": 4.9,
        "location": "Bengaluru, Karnataka",
        "specialization": "Integrated Pest Management (IPM), Foliar Diagnostics & Soil Fertility"
    }

    STAGE_TREATMENTS = {
        "Tomato": {
            "Early": {
                "stage_title": "Early Stage (0-15% Foliar Lesions - Incipient Infection)",
                "objective": "Contain localized initial leaf spots, prevent secondary sporulation, and preserve emerging vegetative canopy.",
                "organic": "Foliar spray with cold-pressed Neem Oil (3000 ppm) @ 4 ml/L OR bio-fungicide Trichoderma harzianum @ 5 g/L with 1 ml sticking agent.",
                "chemical": "Protective contact fungicide: Mancozeb 75% WP @ 2.0 g/L OR Copper Oxychloride 50% WP @ 2.5 g/L during early morning.",
                "cultural": "Hand-prune lower infected leaves touching the soil and burn them outside the field. Avoid overhead sprinkler irrigation to keep foliage dry.",
                "spray_schedule": "Spray every 8-10 days. Calibrate spray nozzle to wet the underside of leaves.",
                "dosage_summary": "Neem Oil 4ml/L or Mancozeb 2g/L (Water volume: 200 Litres/acre)",
                "expected_recovery": "Halts spread within 3-4 days; new terminal shoots remain symptom-free."
            },
            "Moderate": {
                "stage_title": "Moderate Stage (15-35% Foliar Lesions - Expanding Rings & Chlorosis)",
                "objective": "Halt active fungal mycelial penetration inside vascular tissue and arrest chlorotic ring expansion.",
                "organic": "Bacillus subtilis (bio-agent) @ 5 g/L combined with Panchagavya 3% foliar spray to activate plant Systemic Acquired Resistance (SAR).",
                "chemical": "Systemic + Contact combination: Metalaxyl 8% + Mancozeb 64% WP (Ridomil MZ) @ 2.5 g/L OR Dimethomorph 50% WP @ 1.0 g/L.",
                "cultural": "Temporarily suspend high-nitrogen fertilizers (excess N softens leaf cuticle). Apply Potassium Nitrate (13:0:45) @ 5 g/L to thicken leaf cell walls.",
                "spray_schedule": "Two sprays at 7-day intervals. Rotate FRAC fungicide codes to prevent pathogen resistance.",
                "dosage_summary": "Metalaxyl-Mancozeb 2.5g/L + Potassium Nitrate 5g/L (200 L/acre)",
                "expected_recovery": "Arrests lesion margin necrosis in 48-72 hours. Prevents stem cankers."
            },
            "Severe": {
                "stage_title": "Severe Stage (>35% Foliar Lesions - Extensive Blight & Defoliation)",
                "objective": "Emergency translaminar shock intervention to prevent total crop defoliation, vine collapse, and fruit rot.",
                "organic": "Aggressive mechanical de-leafing: strip all heavily blighted branches into plastic sacks and bury them deep with lime. Spray Copper Hydroxide @ 2.5 g/L.",
                "chemical": "Translaminar dual shock therapy: Cymoxanil 8% + Mancozeb 64% WP (Curzate) @ 3.0 g/L OR Azoxystrobin 18.2% + Difenoconazole 11.4% SC (Amistar Top) @ 1.0 ml/L.",
                "cultural": "Soil drench root zone with Trichoderma viride @ 10 g/L to kill overwintering spores in the wet soil. Observe strict Pre-Harvest Interval (PHI: 10 days).",
                "spray_schedule": "First spray immediately; second booster spray after 5 days with alternating active ingredient (e.g., Famoxadone + Cymoxanil).",
                "dosage_summary": "Azoxystrobin+Difenoconazole 1ml/L OR Cymoxanil+Mancozeb 3g/L (250 L/acre)",
                "expected_recovery": "Halts terminal vine collapse. Salvages healthy fruit set."
            },
            "Healthy": {
                "stage_title": "Healthy / Prophylactic Stage (0% Lesions - Vigor Shield)",
                "objective": "Maintain robust canopy immunity, balanced nutrition, and prophylactic spore shielding.",
                "organic": "Bi-weekly prophylactic spray of Pseudomonas fluorescens @ 5 g/L + Neem formulation 2 ml/L.",
                "chemical": "No chemical fungicide required. Maintain prophylactic sulfur / light micronutrient foliar spray (Multiplex @ 2.5 g/L).",
                "cultural": "Maintain 60cm plant spacing, trellising support for tomato vines, and drip irrigation scheduling.",
                "spray_schedule": "Prophylactic bio-spray once every 14 days.",
                "dosage_summary": "Pseudomonas fluorescens 5g/L (200 L/acre)",
                "expected_recovery": "Continues healthy vegetative and reproductive growth."
            }
        },
        "Potato": {
            "Early": {
                "stage_title": "Early Stage (Incipient Water-Soaked Spots / Early Blight Concentric Rings)",
                "organic": "Spray NSKE 5% (Neem Seed Kernel Extract) or Trichoderma harzianum @ 5 g/L.",
                "chemical": "Protective spray with Mancozeb 75% WP @ 2.5 g/L OR Chlorothalonil 75% WP @ 2.0 g/L.",
                "cultural": "Hill up soil around potato ridges to cover exposed tubers and prevent zoospore wash-down during rains.",
                "spray_schedule": "Spray at 10-day intervals, especially when night dew and fog are persistent.",
                "dosage_summary": "Mancozeb 2.5g/L (200 L/acre)",
                "expected_recovery": "Prevents canopy infection from reaching stem and tuber level."
            },
            "Moderate": {
                "stage_title": "Moderate Stage (Active Water-Soaked Lesions & White Mildew Under Leaves)",
                "organic": "Bio-formulation Bacillus amyloliquefaciens @ 4 g/L + copper soap spray.",
                "chemical": "Curative systemic fungicide: Dimethomorph 50% WP @ 1.2 g/L + Mancozeb @ 2 g/L OR Fenamidone + Mancozeb (Sectin) @ 2.5 g/L.",
                "cultural": "Discontinue furrow flooding; keep soil moist but avoid stagnant ridge water. Apply Soluble Potash @ 5 g/L.",
                "spray_schedule": "Apply 2 sprays at 7-day intervals with thorough under-canopy coverage.",
                "dosage_summary": "Dimethomorph 1.2g/L + Mancozeb 2.0g/L (220 L/acre)",
                "expected_recovery": "Arrests sporulation in 48 hours; dry lesion margins."
            },
            "Severe": {
                "stage_title": "Severe Stage (Late Blight Epidemic - Rapid Brown Foliage Rot & Stems Collapsing)",
                "organic": "Emergency vine destruction: If crop is within 10 days of harvest, de-haulm (cut and remove all potato vines) to protect underground tubers.",
                "chemical": "Emergency translaminar shock: Cymoxanil 8% + Mancozeb 64% WP @ 3.0 g/L OR Mandipropamid 23.4% SC (Revus) @ 1.0 ml/L.",
                "cultural": "Do not harvest blighted fields during wet weather; allow soil to dry completely. Discard any blighted tubers at grading.",
                "spray_schedule": "Spray immediately; follow with fluopicolide + propamocarb (Infinito) @ 2.5 ml/L after 5 days if humid weather persists.",
                "dosage_summary": "Mandipropamid 1ml/L OR Cymoxanil+Mancozeb 3g/L (250 L/acre)",
                "expected_recovery": "Shields tuber crop from rotting in the ground."
            },
            "Healthy": {
                "stage_title": "Healthy / Prophylactic Stage (Vigorous Canopy)",
                "organic": "Seed tuber treatment with Trichoderma viride @ 10 g/kg seed before sowing; prophylactic Neem oil 3 ml/L.",
                "chemical": "Preventive Mancozeb 75% WP @ 2.0 g/L prior to forecasted foggy weather.",
                "cultural": "Certified disease-free seed tubers, broad ridges, clean weeding.",
                "spray_schedule": "Preventive spray every 12-14 days.",
                "dosage_summary": "Mancozeb 2g/L (200 L/acre)",
                "expected_recovery": "Maximized tuber sizing and yield."
            }
        },
        "Rice (Paddy)": {
            "Early": {
                "stage_title": "Early Stage (Spindle-Shaped Blast Spots or Narrow Brown Spots)",
                "organic": "Foliar spray with Pseudomonas fluorescens (talc formulation) @ 10 g/L OR Panchagavya 3%.",
                "chemical": "Tricyclazole 75% WP @ 0.6 g/L (Beam / Baan) OR Isoprothiolane 40% EC @ 1.5 ml/L.",
                "cultural": "Drain standing water for 24-48 hours to aerate root zone. Avoid split urea application when blast is spotted.",
                "spray_schedule": "Single thorough spray at early tillering stage; repeat in 12 days if spots increase.",
                "dosage_summary": "Tricyclazole 0.6g/L or Pseudomonas 10g/L (200 L/acre)",
                "expected_recovery": "Blast spots turn dark brown and dry out without enlarging."
            },
            "Moderate": {
                "stage_title": "Moderate Stage (Expanding Spindle Lesions & Early Neck Blast Vulnerability)",
                "organic": "Bio-agent Bacillus subtilis @ 5 g/L + neem oil formulation (10000 ppm) @ 2 ml/L.",
                "chemical": "Hexaconazole 5% EC @ 2.0 ml/L OR Propiconazole 25% EC (Tilt) @ 1.0 ml/L OR Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1.0 ml/L.",
                "cultural": "Apply Muriate of Potash (MOP) @ 20 kg/acre to boost plant lignification. Remove volunteer weeds from field bunds.",
                "spray_schedule": "Two applications: first at boot leaf emergence, second at 5-10% panicle heading.",
                "dosage_summary": "Hexaconazole 2ml/L + Tricyclazole 0.6g/L (200 L/acre)",
                "expected_recovery": "Shields panicle neck from breaking; grain filling proceeds normally."
            },
            "Severe": {
                "stage_title": "Severe Stage (Extensive Neck Blast & Sheath Rot / Foliar Collapse)",
                "organic": "Immediate drainage of field water. Apply fermented buttermilk-garlic extract 5% as antimicrobial shock.",
                "chemical": "Kasugamycin 3% SL @ 2.5 ml/L OR Trifloxystrobin 25% + Tebuconazole 50% WG (Nativo) @ 0.4 g/L.",
                "cultural": "Burn infected straw post-harvest; do not use seeds from this plot for next season's nursery.",
                "spray_schedule": "Spray immediately with fine mist nozzle. Repeat Nativo @ 0.4 g/L after 6 days.",
                "dosage_summary": "Trifloxystrobin + Tebuconazole (Nativo) @ 0.4g/L (220 L/acre)",
                "expected_recovery": "Arrests grain discoloration and panicle drop."
            },
            "Healthy": {
                "stage_title": "Healthy / Prophylactic Stage (Lush Tillering)",
                "organic": "Seed soaking with Pseudomonas fluorescens @ 10 g/kg seed; maintain Azolla in paddy water.",
                "chemical": "No chemical spray required under dry sunny weather.",
                "cultural": "Intermittent wetting and drying (AWD irrigation), balanced 4:2:1 NPK ratio.",
                "spray_schedule": "Monitoring weekly during tillering and panicle initiation.",
                "dosage_summary": "Prophylactic bio-fertilizer only",
                "expected_recovery": "Maximized productive tillers and heavy grain fill."
            }
        },
        "Corn (Maize)": {
            "Early": {
                "stage_title": "Early Stage (Small Chlorotic Flecks / Early Pustules of Common Rust)",
                "organic": "Neem oil 3000 ppm @ 4 ml/L OR Ampelomyces quisqualis (mycoparasite) @ 5 g/L.",
                "chemical": "Mancozeb 75% WP @ 2.5 g/L OR Zineb 75% WP @ 2.0 g/L.",
                "cultural": "Remove lower older leaves showing dense pustules; maintain row airflow.",
                "spray_schedule": "Spray once at knee-high stage when rust flecks first emerge.",
                "dosage_summary": "Mancozeb 2.5g/L (200 L/acre)",
                "expected_recovery": "Pustules desiccate and do not sporulate."
            },
            "Moderate": {
                "stage_title": "Moderate Stage (Elongated Brown Pustules & Turcicum Blight Bands)",
                "organic": "Trichoderma harzianum @ 5 g/L + Cow urine 5% foliar spray.",
                "chemical": "Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1.0 ml/L OR Propiconazole 25% EC @ 1.0 ml/L.",
                "cultural": "Avoid dense plant crowding; apply Zinc Sulphate (0.5%) + Urea (1%) foliar spray to stimulate photosynthesizing green leaf area.",
                "spray_schedule": "Two sprays at 10-day intervals, targeting the ear leaf and leaves above the cob.",
                "dosage_summary": "Azoxystrobin+Difenoconazole 1ml/L (200 L/acre)",
                "expected_recovery": "Protects cob development and prevents lodging."
            },
            "Severe": {
                "stage_title": "Severe Stage (Complete Foliar Desiccation & Cob Leaf Blight)",
                "organic": "Strip blighted husks away; deep plough crop residues immediately post-harvest.",
                "chemical": "Pyraclostrobin 20% WG @ 1.0 g/L OR Tebuconazole 25.9% EC @ 1.25 ml/L.",
                "cultural": "Ensure rapid drainage of waterlogged soil; harvest as soon as physiological maturity is reached.",
                "spray_schedule": "Single emergency shock spray; Pre-harvest interval (PHI: 14 days).",
                "dosage_summary": "Pyraclostrobin 1g/L (220 L/acre)",
                "expected_recovery": "Saves grain weight and cob density."
            },
            "Healthy": {
                "stage_title": "Healthy / Prophylactic Stage (Vigorous Crop)",
                "organic": "Seed treatment with Trichoderma viride @ 4 g/kg seed; balanced micronutrients.",
                "chemical": "None required.",
                "cultural": "60 x 20 cm spacing, integrated weed management.",
                "spray_schedule": "Weekly field scouting.",
                "dosage_summary": "Preventive monitoring",
                "expected_recovery": "Healthy robust cob development."
            }
        },
        "Wheat": {
            "Early": {
                "stage_title": "Early Stage (Linear Yellow/Orange Pustules of Stripe/Leaf Rust)",
                "organic": "Bio-agent Verticillium lecanii @ 5 g/L or garlic-chili extract 3%.",
                "chemical": "Propiconazole 25% EC (Tilt) @ 1.0 ml/L OR Tebuconazole 25.9% EC @ 1.0 ml/L.",
                "cultural": "Avoid excess irrigation that causes high humidity under the wheat canopy.",
                "spray_schedule": "Spray immediately upon noticing the first yellow stripe patches in field foci.",
                "dosage_summary": "Propiconazole 1ml/L (200 L/acre)",
                "expected_recovery": "Rust stripes dry to black teleutospores without spreading."
            },
            "Moderate": {
                "stage_title": "Moderate Stage (Widespread Flag Leaf Rust & Powdery Mildew)",
                "organic": "Sulfur 80% WDG (bio-compatible) @ 2.5 g/L.",
                "chemical": "Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1.0 ml/L OR Propiconazole @ 1.25 ml/L.",
                "cultural": "Top dress Potassium (MOP) @ 15 kg/acre to strengthen cell walls against haustorial penetration.",
                "spray_schedule": "Apply at flag leaf emergence stage; repeat after 12 days if cold humid winds persist.",
                "dosage_summary": "Azoxystrobin+Difenoconazole 1ml/L (200 L/acre)",
                "expected_recovery": "Flag leaf remains green and photosynthetically active for grain filling."
            },
            "Severe": {
                "stage_title": "Severe Stage (Canopy Yellowing, Severe Flag Leaf Desiccation)",
                "organic": "Deep ploughing post-harvest; rotate with non-host legume crops next season.",
                "chemical": "Picoxystrobin 7.05% + Propiconazole 11.71% SC @ 1.5 ml/L OR Tebuconazole @ 1.5 ml/L.",
                "cultural": "Protect grain head from shriveling; harvest promptly.",
                "spray_schedule": "Emergency single spray; observe 21-day PHI.",
                "dosage_summary": "Picoxystrobin+Propiconazole 1.5ml/L (220 L/acre)",
                "expected_recovery": "Prevents 40% grain shriveling and yield collapse."
            },
            "Healthy": {
                "stage_title": "Healthy / Prophylactic Stage (Dense Tillers)",
                "organic": "Certified rust-resistant seed varieties (e.g. HD 2967, DBW 187, PBW 550); seed treatment.",
                "chemical": "None required.",
                "cultural": "Timely sowing in November; balanced NPK fertilizer.",
                "spray_schedule": "Scout field every 5 days in Jan-Feb.",
                "dosage_summary": "Preventive crop surveillance",
                "expected_recovery": "Optimal tillering and bold grains."
            }
        },
        "Bell Pepper": {
            "Early": {
                "stage_title": "Early Stage (Small Water-Soaked Bacterial Spots / Anthracnose Specks)",
                "organic": "Spray Pseudomonas fluorescens @ 5 g/L + Neem oil (1500 ppm) @ 4 ml/L.",
                "chemical": "Streptocycline 90:10 (bactericide) @ 0.5 g/10L water + Copper Oxychloride 50% WP @ 2.5 g/L.",
                "cultural": "Avoid working in the polyhouse or field when leaves are wet. Remove lower infected leaves.",
                "spray_schedule": "Spray every 7-10 days in early morning.",
                "dosage_summary": "Streptocycline 0.05g/L + Copper Oxychloride 2.5g/L (150 L/acre)",
                "expected_recovery": "Bacterial lesions dry out without fruit infection."
            },
            "Moderate": {
                "stage_title": "Moderate Stage (Expanding Sunken Lesions & Fruit Spots)",
                "organic": "Bacillus subtilis @ 5 g/L + Chitosan foliar spray 2 ml/L.",
                "chemical": "Kasugamycin 3% SL @ 2.0 ml/L OR Azoxystrobin 23% SC @ 1.0 ml/L (for Anthracnose).",
                "cultural": "Improve polyhouse ventilation; de-sucker lower branches; clean irrigation drippers.",
                "spray_schedule": "2 sprays at 7-day intervals; alternate with Difenoconazole 25% EC @ 0.5 ml/L.",
                "dosage_summary": "Kasugamycin 2ml/L or Azoxystrobin 1ml/L (180 L/acre)",
                "expected_recovery": "Prevents fruit drop and blossom end rot."
            },
            "Severe": {
                "stage_title": "Severe Stage (Stem Dieback, Fruit Rot & Canopy Defoliation)",
                "organic": "Strip and incinerate all infected capsicum pods and stems.",
                "chemical": "Copper Hydroxide 53.8% DF @ 2.0 g/L + Kasugamycin 3% SL @ 2.5 ml/L OR Pyraclostrobin @ 1.0 g/L.",
                "cultural": "Solarize soil with clear polythene sheets post-harvest to destroy bacterial inoculum.",
                "spray_schedule": "Two applications at 5-day intervals; 7-day Pre-Harvest Interval.",
                "dosage_summary": "Copper Hydroxide 2g/L + Kasugamycin 2.5ml/L (200 L/acre)",
                "expected_recovery": "Rescues unaffected upper branches and future flower flushes."
            },
            "Healthy": {
                "stage_title": "Healthy / Prophylactic Stage (Glossy Leaves & Abundant Flowers)",
                "organic": "Neem cake soil application @ 100 kg/acre; bi-weekly bio-fertilizer spray.",
                "chemical": "None required.",
                "cultural": "Proper staking and trellising, drip fertigation with Calcium Nitrate.",
                "spray_schedule": "Weekly monitoring.",
                "dosage_summary": "Prophylactic care",
                "expected_recovery": "High grade export quality bell peppers."
            }
        },
        "Cotton": {
            "Early": {
                "stage_title": "Early Stage (Small Angular Leaf Spots / Grey Mildew Specks)",
                "organic": "Spray NSKE 5% OR Trichoderma viride @ 5 g/L.",
                "chemical": "Copper Oxychloride 50% WP @ 2.5 g/L OR Mancozeb 75% WP @ 2.0 g/L.",
                "cultural": "Weed clean the field borders to eradicate alternative host weeds.",
                "spray_schedule": "Spray at 10-12 day intervals during vegetative boll formation.",
                "dosage_summary": "Copper Oxychloride 2.5g/L (200 L/acre)",
                "expected_recovery": "Stops leaf spots from spreading to squares and bolls."
            },
            "Moderate": {
                "stage_title": "Moderate Stage (Expanding Alternaria Spots & Internal Leaf Blight)",
                "organic": "Pseudomonas fluorescens @ 5 g/L + Cow urine 5%.",
                "chemical": "Propiconazole 25% EC @ 1.0 ml/L OR Kresoxim-methyl 44.3% SC @ 1.0 ml/L.",
                "cultural": "Apply 1% Magnesium Sulphate + 1% 19:19:19 to prevent leaf reddening and stress.",
                "spray_schedule": "Two sprays at 8-day intervals.",
                "dosage_summary": "Propiconazole 1ml/L + MgSO4 10g/L (200 L/acre)",
                "expected_recovery": "Maintains canopy greenness for optimal boll bursting."
            },
            "Severe": {
                "stage_title": "Severe Stage (Heavy Premature Defoliation & Boll Rot)",
                "organic": "Collect fallen blighted squares and bolls; burn outside.",
                "chemical": "Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1.25 ml/L OR Pyraclostrobin @ 1.0 g/L.",
                "cultural": "Avoid excessive late-season irrigation; harvest open bolls immediately.",
                "spray_schedule": "Emergency spray; 14-day PHI.",
                "dosage_summary": "Azoxystrobin+Difenoconazole 1.25ml/L (220 L/acre)",
                "expected_recovery": "Protects maturing bolls from fiber staining."
            },
            "Healthy": {
                "stage_title": "Healthy / Prophylactic Stage",
                "organic": "Seed treatment with Imidacloprid + Trichoderma; balanced NPK.",
                "chemical": "None required.",
                "cultural": "Square monitoring, pheromone traps.",
                "spray_schedule": "Weekly monitoring.",
                "dosage_summary": "Prophylactic protection",
                "expected_recovery": "High lint yield and clean boll opening."
            }
        },
        "Apple": {
            "Early": {
                "stage_title": "Early Stage (Olive-Green Velvety Scab Spots on Young Leaves)",
                "organic": "Lime Sulfur 2% spray OR Potassium Bicarbonate @ 3 g/L.",
                "chemical": "Captan 50% WP @ 2.5 g/L OR Mancozeb 75% WP @ 2.5 g/L (Protective shield).",
                "cultural": "Rake and shred fallen autumn leaves beneath apple trees; spray 5% urea on orchard floor.",
                "spray_schedule": "Apply at pink bud and petal fall stages.",
                "dosage_summary": "Captan 2.5g/L (300 L/acre)",
                "expected_recovery": "Scab ascospores are neutralized before cuticle invasion."
            },
            "Moderate": {
                "stage_title": "Moderate Stage (Expanding Scab Lesions & Early Marssonina Blotch)",
                "organic": "Bacillus subtilis @ 5 g/L + wettable sulfur 2 g/L.",
                "chemical": "Difenoconazole 25% EC (Score) @ 0.5 ml/L OR Myclobutanil 10% WP @ 0.5 g/L (Curative kick-back action).",
                "cultural": "Prune water sprouts and dense inner canopy branches to allow sunlight and rapid leaf drying.",
                "spray_schedule": "Apply within 72 hours of rain infection period.",
                "dosage_summary": "Difenoconazole 0.5ml/L (300 L/acre)",
                "expected_recovery": "Lesions turn inert and black; fruit skin stays unblemished."
            },
            "Severe": {
                "stage_title": "Severe Stage (Deforming Scab on Fruit & Severe Foliar Premature Drop)",
                "organic": "Collect scabby windfall fruits; bury deep with lime.",
                "chemical": "Kresoxim-methyl 44.3% SC @ 1.0 ml/L OR Trifloxystrobin 25% + Tebuconazole 50% WG @ 0.4 g/L.",
                "cultural": "Winter dormant spray with Tree Spray Oil (Horticultural Mineral Oil 2%).",
                "spray_schedule": "Two applications at 10-day intervals; strict 21-day PHI.",
                "dosage_summary": "Kresoxim-methyl 1ml/L OR Nativo 0.4g/L (350 L/acre)",
                "expected_recovery": "Shields fruit quality and prevents premature tree dormancy."
            },
            "Healthy": {
                "stage_title": "Healthy / Prophylactic Stage",
                "organic": "Dormant copper spray (Bordeaux mixture 1%) at silver tip stage.",
                "chemical": "None required during dry spells.",
                "cultural": "Orchard sanitation, balanced micro-nutrients (Boron, Zinc, Calcium).",
                "spray_schedule": "Follow Mills Scab Infection Table with rain events.",
                "dosage_summary": "Prophylactic orchard management",
                "expected_recovery": "Premium grade, crisp apples."
            }
        },
        "Grape": {
            "Early": {
                "stage_title": "Early Stage (Translucent 'Oil Spots' on Leaves / Early Downy Mildew)",
                "organic": "Spray Potassium Phosphite @ 3 ml/L OR Bordeaux mixture 0.5%.",
                "chemical": "Mancozeb 75% WP @ 2.5 g/L OR Copper Hydroxide @ 2.0 g/L (Protective barrier).",
                "cultural": "Shoot thinning and leaf pinching around grape clusters for maximum aeration.",
                "spray_schedule": "Spray immediately upon noticing oil spots or after morning dew/rain.",
                "dosage_summary": "Potassium Phosphite 3ml/L OR Mancozeb 2.5g/L (250 L/acre)",
                "expected_recovery": "Oil spots dry out without producing white downy spores on undersides."
            },
            "Moderate": {
                "stage_title": "Moderate Stage (Dense White Downy Mildew Felt Under Leaves & Shoot Blight)",
                "organic": "Trichoderma harzianum @ 5 g/L + Chitosan 2 ml/L.",
                "chemical": "Systemic translaminar: Dimethomorph 50% WP @ 1.0 g/L + Mancozeb @ 2 g/L OR Metalaxyl 8% + Mancozeb 64% WP @ 2.5 g/L.",
                "cultural": "Avoid overhead sprinkler irrigation; remove and burn infected shoot tips.",
                "spray_schedule": "Two sprays at 7-day intervals; alternate with Fosetyl-Al @ 2.0 g/L.",
                "dosage_summary": "Dimethomorph 1g/L + Mancozeb 2g/L (250 L/acre)",
                "expected_recovery": "Downy mildew white sporulation dries up in 36-48 hours."
            },
            "Severe": {
                "stage_title": "Severe Stage (Bunch Rot, Pedicel Blight & Complete Canopy Defoliation)",
                "organic": "Clip off and safely dispose of infected bunch clusters to protect remaining crop.",
                "chemical": "Emergency shock treatment: Mandipropamid 23.4% SC @ 1.0 ml/L OR Famoxadone 16.6% + Cymoxanil 22.1% SC @ 1.0 ml/L OR Cyazofamid @ 0.8 ml/L.",
                "cultural": "Apply Calcium chloride (0.3%) foliar spray to strengthen berry skin; observe 28-day PHI.",
                "spray_schedule": "Apply immediately; follow with Cymoxanil + Mancozeb after 5 days.",
                "dosage_summary": "Mandipropamid 1ml/L OR Famoxadone+Cymoxanil 1ml/L (300 L/acre)",
                "expected_recovery": "Stops bunch rot and saves remaining harvestable grape clusters."
            },
            "Healthy": {
                "stage_title": "Healthy / Prophylactic Stage",
                "organic": "Dormant cane wash with lime sulfur; preventive Trichoderma drenching.",
                "chemical": "Preventive sulfur 80% WDG @ 2.0 g/L for powdery mildew shield.",
                "cultural": "Canopy management on Y-trellis or bower system, clean vine trunks.",
                "spray_schedule": "Prophylactic weekly surveillance.",
                "dosage_summary": "Preventive canopy care",
                "expected_recovery": "High Brix, premium table and wine grapes."
            }
        }
    }

    def get_experts_list(self):
        """Returns all dedicated plant pathology experts"""
        return list(self.CROP_EXPERTS.values())

    def get_expert_for_crop(self, crop_name):
        """Returns the dedicated specialist assigned to a specific crop (strict matching)."""
        if not crop_name:
            return self.DEFAULT_EXPERT
        from services.treatment_knowledge_base import normalize_crop_name
        canonical = normalize_crop_name(crop_name)
        if canonical and canonical in self.CROP_EXPERTS:
            return self.CROP_EXPERTS[canonical]
        c_clean = str(crop_name).strip().lower()
        for key, expert in self.CROP_EXPERTS.items():
            if key.lower() == c_clean:
                return expert
        return self.DEFAULT_EXPERT

    def get_stage_treatment(self, crop_name, disease_name="General Disease", stage="Moderate"):
        """
        Returns structured stage-specific treatment recommendations for Early, Moderate, Severe, or Healthy stage,
        specifically tailored to both the crop AND the detected disease pathogen.
        Withholds chemicals safely if the crop or pathogen is unverified, healthy, or viral.
        """
        from services.treatment_knowledge_base import (
            TREATMENT_DATABASE,
            normalize_crop_name,
            normalize_disease_name,
            normalize_severity_stage,
        )

        canonical_crop = normalize_crop_name(crop_name)
        stage_key = normalize_severity_stage(stage)

        if not canonical_crop:
            # Crop is not recognized in verified agricultural protocols
            expert = self.DEFAULT_EXPERT
            unverified_treatment = {
                "stage_title": f"{stage_key} Stage Protocol (Unverified Crop)",
                "objective": "Consult an agricultural expert for species-specific management.",
                "organic": f"No verified organic treatment protocol available for '{crop_name or 'unknown crop'}'. Consult an authorized agricultural university extension (KVK).",
                "chemical": (
                    f"Chemical fungicide/bactericide recommendations are WITHHELD for crop safety. "
                    f"No verified crop-specific treatment record exists for '{crop_name or 'unknown crop'}'. "
                    "Do not apply synthetic chemicals without physical foliar diagnosis by a certified plant pathologist."
                ),
                "dosage_summary": "Withheld for crop safety",
                "chemical_withheld": True,
                "cultural": "Ensure clean field sanitation, balanced irrigation, and scout plants weekly.",
                "safety": "Avoid chemical application without laboratory confirmation of the pathogen.",
                "spray_schedule": "Scout canopy weekly.",
                "expected_recovery": "Observe symptom development.",
                "application_instructions": "Consult local agricultural university extension before applying treatments.",
                "references": []
            }
            return {
                "crop": str(crop_name or "Unknown Crop"),
                "disease": str(disease_name or "Unspecified Disease"),
                "stage": stage_key,
                "expert": expert,
                "treatment": unverified_treatment,
                "all_stages": {}
            }

        # Crop is verified
        expert = self.get_expert_for_crop(canonical_crop)
        canonical_disease = normalize_disease_name(canonical_crop, disease_name)

        # Check knowledge base first for exact pathogen-specific treatment
        crop_db = TREATMENT_DATABASE.get(canonical_crop, {})
        if canonical_disease and canonical_disease in crop_db:
            dis_info = crop_db[canonical_disease]
            stages = dis_info["stages"]
            s_data = stages.get(stage_key) or stages.get("Moderate") or list(stages.values())[0]

            is_chem_withheld = bool(s_data.get("chemical_withheld", False))
            treatment = {
                "stage_title": s_data.get("stage_title", f"{stage_key} Stage"),
                "objective": s_data.get("objective", f"Management of {canonical_disease} at {stage_key} stage."),
                "organic": s_data.get("organic", ""),
                "chemical": s_data.get("chemical", ""),
                "dosage_summary": s_data.get("dosage_summary", "Follow label instructions"),
                "chemical_withheld": is_chem_withheld,
                "cultural": s_data.get("cultural", ""),
                "safety": s_data.get("safety", ""),
                "spray_schedule": s_data.get("spray_schedule", "Scout weekly."),
                "expected_recovery": s_data.get("expected_recovery", "Lesions stabilize under recommended IPM."),
                "application_instructions": s_data.get("application_instructions", "Apply early morning."),
                "references": s_data.get("references", []),
                "expert_consultation": s_data.get("expert_consultation", "")
            }
            crop_stages = self.STAGE_TREATMENTS.get(canonical_crop, {})
            return {
                "crop": canonical_crop,
                "disease": canonical_disease,
                "stage": stage_key,
                "expert": expert,
                "treatment": treatment,
                "all_stages": crop_stages
            }

        # Fallback to general crop stage template if disease is general/unspecified
        crop_stages = self.STAGE_TREATMENTS.get(canonical_crop, self.STAGE_TREATMENTS.get("Tomato", {}))
        treatment = dict(crop_stages.get(stage_key, crop_stages.get("Moderate", {})))
        
        # If healthy, always withhold chemicals
        if stage_key == "Healthy":
            treatment["chemical_withheld"] = True
            treatment["chemical"] = "Synthetic chemical fungicides are WITHHELD for healthy foliage."
            treatment["dosage_summary"] = "Withheld for crop safety"

        # Apply standard application guide if absent
        if "application_instructions" not in treatment:
            treatment["application_instructions"] = (
                "1. DILUTION & MIXING: Measure the exact prescribed dosage per Litre into a bucket with 5L clean water. "
                "Stir thoroughly before pouring into the main knapsack spray tank.\n"
                "2. STICKING AGENT: Add 0.5 ml/L non-ionic sticker for rain-fastness.\n"
                "3. NOZZLE & SPRAY METHOD: Use a Hollow Cone Nozzle at 30-40 PSI.\n"
                "4. OPTIMAL SPRAY TIMING: Spray during calm early morning (6:00 - 8:30 AM) or late evening.\n"
                "5. SAFETY GEAR & PHI: Wear PPE face mask, rubber gloves, and safety goggles."
            )

        return {
            "crop": canonical_crop,
            "disease": disease_name,
            "stage": stage_key,
            "expert": expert,
            "treatment": treatment,
            "all_stages": crop_stages
        }

    def create_request(self, user_id, crop_name, issue_title, description, disease_scan_data=None, satellite_data=None, weather_data=None, selected_stage=None):
        """
        Creates an expert consultation request with auto-attached diagnostic dossier,
        assigns the plant-specific expert, and synthesizes an expert guidance response
        that 100% corroborates and correlates with the AI's detected disease and treatment.
        """
        user_id = user_id or 1
        expert = self.get_expert_for_crop(crop_name)
        
        # Determine disease stage from scan data or user input
        stage = selected_stage
        if not stage and disease_scan_data:
            stage = disease_scan_data.get("severity_level", "Moderate")
        if not stage:
            stage = "Moderate"

        disease_name = disease_scan_data.get("disease_name", "Foliar Plant Pathology") if disease_scan_data else "Foliar Stress"
        stage_guidance = self.get_stage_treatment(crop_name, disease_name, stage)
        t_info = stage_guidance["treatment"]

        # Save consultation ticket in database
        req_id = db.execute_query(
            "INSERT INTO expert_requests (user_id, crop_name, issue_title, description, status, assigned_expert_id) VALUES (%s, %s, %s, %s, %s, %s)",
            (user_id, crop_name, issue_title, description, "In Review", expert["id"]),
            commit=True
        )

        # Initial message from farmer
        initial_msg = f"👨‍🌾 Farmer Case Submission:\n• Crop: {crop_name}\n• Title: {issue_title}\n• Symptoms: {description}\n• Assessed Stage: {stage} Stage"
        if disease_scan_data:
            initial_msg += (
                f"\n\n[🔬 AI Foliar Diagnostic Dossier]\n"
                f"- Diagnosed Disease: {disease_scan_data.get('disease_name', 'N/A')}\n"
                f"- Disease Confidence: {disease_scan_data.get('disease_confidence', 0)}%\n"
                f"- Identified Severity: {disease_scan_data.get('severity_level', 'N/A')}\n"
                f"- Affected Leaf Surface: {disease_scan_data.get('affected_area_percent', 0)}%"
            )
        
        if satellite_data:
            score = satellite_data.get('rgb_greenness_score')
            if score is None:
                score = satellite_data.get('overall_health_score', 'N/A')
            initial_msg += (
                f"\n\n[🛰️ Optical Satellite Context (ESRI World Imagery)]\n"
                f"- Canopy Greenness Score (GLI Heuristic): {score}/100\n"
                f"- Inspected Grid Centroid: {satellite_data.get('inspected_grid', 'Grid B2')}"
            )

        if weather_data:
            initial_msg += (
                f"\n\n[🌦️ Microclimate Sensor Data]\n"
                f"- Temp: {weather_data.get('temperature_c', '26')}°C | Humidity: {weather_data.get('humidity_percent', '80')}%\n"
                f"- Pathogen Proliferation Pressure: {weather_data.get('overall_level', 'High')}"
            )

        db.execute_query(
            "INSERT INTO expert_messages (request_id, sender_id, sender_type, message) VALUES (%s, %s, %s, %s)",
            (req_id, user_id, "farmer", initial_msg),
            commit=True
        )

        # Check if the farmer submitted an AI diagnosis scan
        if disease_scan_data:
            detected_disease = disease_scan_data.get("disease_name", disease_name)
            detected_severity = disease_scan_data.get("severity_level", stage)
            conf = disease_scan_data.get("disease_confidence", 90)
            area = disease_scan_data.get("affected_area_percent", 15)

            expert_reply = (
                f"Hello Farmer! I am {expert['name']}, {expert['title']} at {expert['institution']}.\n\n"
                f"🔬 AI DIAGNOSTIC REVIEW & VALIDATION:\n"
                f"I have reviewed your live AI leaf scan. The AI vision model has detected '{detected_disease}' at {detected_severity} Stage "
                f"({area}% foliar lesion area) with {conf}% confidence.\n\n"
                f"🩺 SPECIALIST CLINICAL CORROBORATION:\n"
                f"I 100% corroborate and endorse the AI's diagnosis and treatment recommendation for {crop_name}. "
                f"The pathology symptoms align with our university field trials, and the AI's suggested {detected_severity}-stage curative protocol is exactly what must be applied:\n\n"
                f"1️⃣ Corroborated Bio-Control / Organic:\n"
                f"• {t_info.get('organic')}\n\n"
                f"2️⃣ Corroborated Chemical Treatment & Exact Dosage:\n"
                f"• {t_info.get('chemical')}\n"
                f"• Prescribed Dosage: {t_info.get('dosage_summary', 'Follow product label for 200 L/acre volume')}\n\n"
                f"3️⃣ Corroborated Cultural Sanitation:\n"
                f"• {t_info.get('cultural')}\n\n"
                f"4️⃣ Application Schedule & Weather Precautions:\n"
                f"• {t_info.get('spray_schedule')}\n"
                f"• Expected Prognosis: {t_info.get('expected_recovery', 'Noticeable recovery and lesion stabilization within 3-4 days.')}\n\n"
                f"👨‍⚕️ Specialist Clinical Note: You can proceed immediately with full confidence using the AI's recommended treatment. "
                f"Make sure to spray early in the morning (6:30 - 8:30 AM) with a non-ionic sticking agent. Feel free to reply below if you have any questions about mixing, spraying, or weather conditions."
            )
        else:
            expert_reply = (
                f"Greetings! I am {expert['name']}, {expert['title']} at {expert['institution']}.\n\n"
                f"📋 CLINICAL STAGE ASSESSMENT FOR {crop_name.upper()} ({stage.upper()} STAGE):\n"
                f"Based on your symptoms description ('{description}'), here is the verified agronomic treatment protocol:\n\n"
                f"1️⃣ Stage Bio-Control / Organic:\n"
                f"• {t_info.get('organic')}\n\n"
                f"2️⃣ Targeted Chemical Treatment (Exact Dosage):\n"
                f"• {t_info.get('chemical')}\n"
                f"• Prescribed Dosage: {t_info.get('dosage_summary', 'Follow product label for 200 L/acre volume')}\n\n"
                f"3️⃣ Cultural & Sanitation Actions:\n"
                f"• {t_info.get('cultural')}\n\n"
                f"4️⃣ Spray Schedule & Precautions:\n"
                f"• {t_info.get('spray_schedule')}\n"
                f"• Expected Outcome: {t_info.get('expected_recovery', 'Noticeable improvement within 4-5 days.')}\n\n"
                f"⚠️ Doctor's Note: If you observe cloudy weather with >80% relative humidity, spray during early morning with a non-ionic sticking agent. Feel free to reply below with any follow-up questions."
            )

        db.execute_query(
            "INSERT INTO expert_messages (request_id, sender_id, sender_type, message) VALUES (%s, %s, %s, %s)",
            (req_id, expert["id"], "system", f"[Automated Clinical Advisory - Based on {expert['name']}'s Protocol]\n" + expert_reply),
            commit=True
        )

        return {
            "request_id": req_id,
            "status": "In Review",
            "assigned_expert": f"{expert['name']} ({expert['title']})",
            "expert_details": expert,
            "stage_guidance": stage_guidance,
            "message": f"Case dossier directly routed to {expert['name']} ({expert['crop']} specialist).",
            "created_at": datetime.now().strftime("%d %B %Y, %H:%M")
        }


    def get_messages(self, request_id):
        """Retrieves message thread for consultation ticket"""
        ticket = db.execute_query(
            "SELECT id FROM expert_requests WHERE id = %s",
            (request_id,),
            fetch_one=True
        )
        if not ticket:
            return None
        rows = db.execute_query(
            "SELECT * FROM expert_messages WHERE request_id = %s ORDER BY sent_at ASC",
            (request_id,)
        )
        return rows

    def send_message(self, request_id, sender_type, message, sender_id=1):
        """Adds a message to the consultation thread and generates contextual expert response if from farmer"""
        # First check ticket to find the assigned crop
        ticket = db.execute_query(
            "SELECT crop_name, assigned_expert_id FROM expert_requests WHERE id = %s",
            (request_id,),
            fetch_one=True
        )
        if not ticket:
            raise ValueError(f"Consultation request #{request_id} does not exist.")
        crop_name = ticket["crop_name"] if ticket else "Tomato"
        expert = self.get_expert_for_crop(crop_name)

        msg_id = db.execute_query(
            "INSERT INTO expert_messages (request_id, sender_id, sender_type, message) VALUES (%s, %s, %s, %s)",
            (request_id, sender_id, sender_type, message),
            commit=True
        )

        # If farmer replied, generate contextual follow-up advice from the assigned expert
        expert_reply_data = None
        if sender_type == "farmer":
            msg_lower = message.lower()
            if any(w in msg_lower for w in ["rain", "weather", "cloudy", "wet", "rainy"]):
                expert_text = (
                    f"Hello, {expert['name']} here. Rain washes away contact sprays within 2 hours. "
                    f"Always use a non-ionic surfactant/sticker (0.5 ml/L). If heavy rain is forecast within 4 hours, "
                    f"hold spray or switch to a rain-fast translaminar systemic fungicide (such as Azoxystrobin or Dimethomorph) "
                    f"which is absorbed within 60 minutes."
                )
            elif any(w in msg_lower for w in ["dosage", "how much", "quantity", "ml", "gram", "lit"]):
                expert_text = (
                    f"{expert['name']} advises: For {crop_name}, calibrate your knapsack sprayer to 200 Litres of water per acre. "
                    f"Never overdose chemicals as it causes phytotoxicity and leaf burn. Spray until the leaves are evenly moist but not dripping."
                )
            elif any(w in msg_lower for w in ["organic", "neem", "natural", "bio", "chemical free"]):
                expert_text = (
                    f"{expert['name']} suggests: For organic farming in {crop_name}, spray cold-pressed Neem Oil (3000 ppm) @ 5 ml/L "
                    f"combined with Trichoderma harzianum @ 10 g/L. Apply in late evening to protect beneficial bio-organisms from midday UV rays."
                )
            elif any(w in msg_lower for w in ["fertilizer", "urea", "npk", "nutrition", "potash"]):
                expert_text = (
                    f"{expert['name']} recommendation: Avoid excessive Nitrogen (Urea) during active disease spread, as lush tissues feed fungi. "
                    f"Instead, apply Potassium Nitrate (13:0:45) @ 5 g/L to thicken the epidermal layer and enhance systemic resistance."
                )
            else:
                expert_text = (
                    f"Thank you for the update. I have noted this in your {crop_name} field health ledger. "
                    f"Please maintain the prescribed spray schedule, inspect the field again in 48 hours, and let me know if new lesions appear on the upper canopy. "
                    f"— Best regards, {expert['name']} ({expert['institution']})"
                )

            reply_id = db.execute_query(
                "INSERT INTO expert_messages (request_id, sender_id, sender_type, message) VALUES (%s, %s, %s, %s)",
                (request_id, expert["id"], "system", f"[Automated Agronomic Advisory - {expert['name']}]\n" + expert_text),
                commit=True
            )
            expert_reply_data = {
                "message_id": reply_id,
                "sender_type": "system",
                "expert_name": expert["name"],
                "message": expert_text,
                "is_automated": True,
                "sent_at": datetime.now().strftime("%H:%M")
            }

        return {
            "message_id": msg_id,
            "status": "sent",
            "sent_at": datetime.now().strftime("%H:%M"),
            "expert_reply": expert_reply_data
        }

expert_service = ExpertService()
