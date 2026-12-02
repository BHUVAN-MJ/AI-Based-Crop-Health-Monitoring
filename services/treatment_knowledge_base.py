"""
Verified Agricultural Treatment & Integrated Pest Management (IPM) Knowledge Base
=================================================================================
Authoritative agrometeorological and plant pathology treatment repository covering
the 9 core project crops and their specific foliar and systemic diseases:
1. Tomato
2. Potato
3. Corn (Maize)
4. Rice (Paddy)
5. Wheat
6. Bell Pepper (Capsicum)
7. Cotton
8. Apple
9. Grape

Scientific & Regulatory Standards:
- ICAR Research Institutes: IIHR (Bengaluru), CPRI (Shimla), NRRI (Cuttack),
  IIRR (Hyderabad), IIMR (Ludhiana), CICR (Nagpur), NRCG (Pune), IIWBR (Karnal), CITH (Srinagar).
- State Agricultural Universities: UAS GKVK Bengaluru, PAU Ludhiana, Dr. YSP UHF Solan, UAS Dharwad.
- Regulatory Adherence: Central Insecticides Board & Registration Committee (CIBRC) approved
  fungicides, bactericides, and bio-pesticides with label dosages, dilution ratios, and PHI.
- Safety: Chemical recommendations are explicitly WITHHELD for healthy foliage, viral infections,
  incurable vascular trunk diseases, and unverified/unsupported crops.
"""

from typing import Dict, Any, Optional, List


TREATMENT_DATABASE: Dict[str, Dict[str, Dict[str, Any]]] = {
    # =========================================================================
    # 1. TOMATO (Solanum lycopersicum)
    # =========================================================================
    "Tomato": {
        "Tomato Early Blight": {
            "pathogen": "Alternaria solani (Fungus)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (0-15% Foliar Lesions - Incipient Target Spots)",
                    "objective": "Suppress initial conidial germination on lower leaves and protect expanding foliage.",
                    "organic": "Foliar spray with cold-pressed Neem Oil (3000 ppm) @ 4 ml/L OR bio-fungicide Trichoderma harzianum (2x10^9 CFU/g) @ 5 g/L with 1 ml/L non-ionic wetting agent.",
                    "chemical": "Protective contact fungicide: Mancozeb 75% WP @ 2.0-2.5 g/L OR Chlorothalonil 75% WP @ 2.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Mancozeb 2.0-2.5 g/L (Water volume: 200 Litres/acre)",
                    "cultural": "Prune lower infected canopy foliage touching the soil; incinerate outside field. Avoid overhead sprinkler irrigation to keep leaf surface dry.",
                    "spray_schedule": "Repeat spray at 8-10 day intervals during humid weather. Calibrate hollow cone nozzle for under-leaf wetting.",
                    "safety": "Wear PPE mask, rubber gloves, and eye protection. Spray during early morning (6:30-8:30 AM) when winds < 8 km/h. Pre-Harvest Interval (PHI): 7 days.",
                    "application_instructions": "Dilute measured powder into 5L clean water slurry before tank mixing. Add non-ionic sticker @ 0.5 ml/L.",
                    "expert_consultation": "Consult local Krishi Vigyan Kendra (KVK) if target spots spread to main stems or flower calyxes.",
                    "references": [
                        {
                            "institution": "ICAR - Indian Institute of Horticultural Research (IIHR), Bengaluru",
                            "publication": "Package of Practices for Solanaceous Vegetable Crops - Tomato Disease Management",
                            "url": "https://www.iihr.res.in"
                        },
                        {
                            "institution": "Central Insecticides Board & Registration Committee (CIBRC)",
                            "publication": "Major Uses of Pesticides (Fungicides registered under Insecticides Act, 1968)",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (15-35% Foliar Lesions - Expanding Concentric Rings)",
                    "objective": "Halt active mycelial penetration inside leaf parenchyma and prevent stem collar lesions.",
                    "organic": "Foliar spray of Bacillus subtilis (1x10^9 CFU/g) @ 5 g/L combined with Panchagavya 3% to induce systemic acquired resistance (SAR).",
                    "chemical": "Curative penetrant fungicide: Azoxystrobin 23% SC @ 1.0 ml/L OR Difenoconazole 25% EC @ 0.5 ml/L OR Metalaxyl 8% + Mancozeb 64% WP @ 2.5 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Azoxystrobin 1.0 ml/L OR Difenoconazole 0.5 ml/L (200 L/acre)",
                    "cultural": "Suspend high nitrogen fertilizers. Apply Potassium Nitrate (13:0:45) @ 5 g/L foliar spray to reinforce epidermal cell walls.",
                    "spray_schedule": "Apply 2 sprays at 7-8 day intervals. Alternate FRAC groups (FRAC 11 Strobilurin with FRAC 3 DMI) to avoid resistance.",
                    "safety": "Do not enter treated field within 24 hours without protective boots. PHI: 5-7 days before harvest.",
                    "application_instructions": "Ensure full canopy coverage. Avoid mixing with acidic foliar nutrients or sulfur.",
                    "expert_consultation": "Seek extension plant pathologist advice if dark concentric stem lesions exceed 20 mm.",
                    "references": [
                        {
                            "institution": "ICAR-IIHR Bengaluru",
                            "publication": "Technical Bulletin: Integrated Pest and Disease Management in Tomato",
                            "url": "https://www.iihr.res.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (>35% Foliar Lesions - Extensive Necrosis & Defoliation)",
                    "objective": "Emergency translaminar shock to halt total canopy defoliation and protect fruit clusters.",
                    "organic": "Mechanical de-leafing: collect and bag all severely blighted branches; bury in trenches with lime. Apply Copper Hydroxide 53.8% DF @ 2.0 g/L.",
                    "chemical": "Translaminar dual-action combination: Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1.0 ml/L OR Pyraclostrobin 20% WG @ 1.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Azoxystrobin + Difenoconazole @ 1.0 ml/L (220-250 L/acre volume)",
                    "cultural": "Improve drainage ridges immediately. Drench root zone with Trichoderma viride @ 10 g/L to reduce soil inocula.",
                    "spray_schedule": "First spray immediately; booster spray after 5-6 days. Strict observance of 7-day PHI.",
                    "safety": "Strict PPE mandatory. Do not spray near open water bodies or beehives. Toxicity class: Category II (Blue/Yellow).",
                    "application_instructions": "Use flat fan or hollow cone nozzle at 35-40 PSI. Ensure spray penetrates dense lower canopy.",
                    "expert_consultation": "Urgent field inspection by local KVK / University Agricultural Extension Officer required.",
                    "references": [
                        {
                            "institution": "University of Agricultural Sciences (UAS), Bengaluru",
                            "publication": "Foliar Fungicide Advisory Series for Solanaceous Crops",
                            "url": "https://uasbangalore.edu.in"
                        }
                    ]
                }
            }
        },
        "Tomato Late Blight": {
            "pathogen": "Phytophthora infestans (Oomycete)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Incipient Water-Soaked Lesions / Pale Green Margins)",
                    "objective": "Eradicate primary oospore / sporangial germination before sporulation occurs.",
                    "organic": "Foliar spray with Copper Hydroxide (Kocide 2000) @ 2.0 g/L OR Bacillus subtilis @ 5 g/L with 1 ml/L sticker.",
                    "chemical": "Protective contact spray: Mancozeb 75% WP @ 2.5 g/L OR Copper Oxychloride 50% WP @ 2.5 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Mancozeb 2.5 g/L (200 L/acre volume)",
                    "cultural": "Rogue out infected volunteer solanaceous hosts. Ensure field ridges permit rapid water runoff.",
                    "spray_schedule": "Apply within 24 hours of cool, humid weather alerts (RH >90%, Temp 15-22°C).",
                    "safety": "Wear protective gear. Pre-Harvest Interval (PHI): 7 days.",
                    "application_instructions": "Apply with knapsack sprayer using fine mist nozzle for uniform droplet distribution.",
                    "expert_consultation": "Consult plant pathologist immediately if lesions appear water-soaked with white mildew underside.",
                    "references": [
                        {
                            "institution": "ICAR-CPRI Shimla & ICAR-IIHR Bengaluru",
                            "publication": "Blightcast & Solanaceous Late Blight Advisory",
                            "url": "https://cpri.icar.gov.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Active Water-Soaked Blight & White Sporulation on Abaxial Leaf)",
                    "objective": "Arrest systemic vascular invasion and halt zoospore discharge.",
                    "organic": "Bio-agent Bacillus amyloliquefaciens @ 4 g/L combined with Panchagavya 3% foliar spray.",
                    "chemical": "Curative systemic + contact combination: Metalaxyl 8% + Mancozeb 64% WP (Ridomil MZ) @ 2.5 g/L OR Dimethomorph 50% WP @ 1.0 g/L + Mancozeb @ 2.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Metalaxyl-Mancozeb 2.5 g/L (220 L/acre)",
                    "cultural": "Suspend furrow flooding; irrigate strictly via drip. Apply potassium sulfate @ 5 g/L to bolster leaf strength.",
                    "spray_schedule": "Two sprays at 7-day intervals. Rotate with Cymoxanil to prevent phenylamide resistance.",
                    "safety": "Wear respirator mask and chemical-resistant gloves. PHI: 10 days.",
                    "application_instructions": "Spray early morning; ensure under-leaf surface coverage where white sporangia develop.",
                    "expert_consultation": "Mandatory KVK alert if late blight lesions spread across >25% of the field.",
                    "references": [
                        {
                            "institution": "Central Insecticides Board & Registration Committee (CIBRC)",
                            "publication": "Approved Uses of Metalaxyl-Mancozeb Formulations in India",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (>35% Foliar Destruction, Stem Cankers & Fruit Rot)",
                    "objective": "Emergency translaminar arrest of epidemic collapse and protection of remaining green fruit.",
                    "organic": "Emergency vine destruction: prune heavily blighted vines into bags and deep-bury with lime. Spray Copper Hydroxide @ 2.5 g/L.",
                    "chemical": "Translaminar shock intervention: Cymoxanil 8% + Mancozeb 64% WP @ 3.0 g/L OR Mandipropamid 23.4% SC @ 1.0 ml/L OR Famoxadone 16.6% + Cymoxanil 22.1% SC @ 1.0 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Cymoxanil + Mancozeb 3.0 g/L OR Mandipropamid 1.0 ml/L (250 L/acre)",
                    "cultural": "Destroy all culled blighted fruit away from water channels. Do not compost blighted residues.",
                    "spray_schedule": "Spray immediately; follow with fluopicolide + propamocarb (Infinito) after 5 days if foggy weather persists.",
                    "safety": "Severe aquatic toxicity. Maintain 10m buffer from irrigation ponds. PHI: 10 days.",
                    "application_instructions": "High volume spray (250-300 L/acre) with hollow cone nozzle.",
                    "expert_consultation": "Immediate notification to District Agricultural Officer / University Extension Specialist.",
                    "references": [
                        {
                            "institution": "ICAR-IIHR Bengaluru",
                            "publication": "Tomato Late Blight Emergency Management Protocol",
                            "url": "https://www.iihr.res.in"
                        }
                    ]
                }
            }
        },
        "Tomato Bacterial Spot": {
            "pathogen": "Xanthomonas campestris pv. vesicatoria (Bacteria)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Small Angular Water-Soaked Specks)",
                    "objective": "Prevent bacterial multiplication and spread via wind-driven rain droplets.",
                    "organic": "Foliar spray of Pseudomonas fluorescens (1x10^9 CFU/g) @ 5 g/L + Neem formulation (1500 ppm) @ 3 ml/L.",
                    "chemical": "Copper Oxychloride 50% WP @ 2.5 g/L combined with Streptocycline (90:10 Streptomycin-Tetracycline) @ 0.5 g per 10 Litres water.",
                    "chemical_withheld": False,
                    "dosage_summary": "Copper Oxychloride 2.5 g/L + Streptocycline 0.05 g/L (150 L/acre)",
                    "cultural": "Avoid working in or harvesting the field while foliage is wet. Disinfect pruning shears in 70% ethanol.",
                    "spray_schedule": "Spray at 7-10 day intervals, especially following windy thunderstorms.",
                    "safety": "Wear mask and gloves when handling antibiotic formulations. Wash hands thoroughly. PHI: 7 days.",
                    "application_instructions": "Dissolve Streptocycline in small warm water volume first, then combine with Copper Oxychloride suspension.",
                    "expert_consultation": "Consult horticultural specialist if lesions develop chlorotic halos on immature fruit.",
                    "references": [
                        {
                            "institution": "ICAR - Indian Institute of Horticultural Research (IIHR), Bengaluru",
                            "publication": "Management of Bacterial Diseases in Vegetables",
                            "url": "https://www.iihr.res.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Expanding Dark Scabby Spots & Defoliation)",
                    "objective": "Suppress bacterial ooze production and protect flower buds from shedding.",
                    "organic": "Bacteriophage / bio-agent Bacillus subtilis @ 5 g/L + Copper hydroxide @ 1.5 g/L.",
                    "chemical": "Kasugamycin 3% SL @ 2.0 ml/L OR Copper Hydroxide 53.8% DF @ 2.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Kasugamycin 2.0 ml/L OR Copper Hydroxide 2.0 g/L (180 L/acre)",
                    "cultural": "Prune lower infected leaves; burn outside field. Shift irrigation strictly to drip lines.",
                    "spray_schedule": "Apply 2 sprays at 7-day intervals during warm, wet spells.",
                    "safety": "Wear PPE. Do not spray during peak honeybee foraging hours. PHI: 7 days.",
                    "application_instructions": "Ensure complete wetting of leaf undersides where stomatal infection occurs.",
                    "expert_consultation": "Seek confirmation from plant pathology lab if fruit shows raised blister-like spots.",
                    "references": [
                        {
                            "institution": "Central Insecticides Board & Registration Committee (CIBRC)",
                            "publication": "Registered Bactericides and Copper Formulations in Vegetable Crops",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (>35% Foliar Damage, Blossom Drop & Scabbed Fruit)",
                    "objective": "Prevent total crop defoliation, sunburn of exposed fruit, and secondary rots.",
                    "organic": "Strict crop sanitation: strip infected stems and bury deeply with lime.",
                    "chemical": "Copper Hydroxide 53.8% DF @ 2.5 g/L combined with Kasugamycin 3% SL @ 2.5 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Copper Hydroxide 2.5 g/L + Kasugamycin 2.5 ml/L (200 L/acre)",
                    "cultural": "Do not save seeds from this crop. Plan 2-year crop rotation with non-solanaceous crops (maize, pulses).",
                    "spray_schedule": "Emergency application immediately; second spray after 6 days.",
                    "safety": "Avoid skin and eye contact. PHI: 10 days.",
                    "application_instructions": "Spray early morning using hollow cone nozzle at 30 PSI.",
                    "expert_consultation": "Urgent consultation with State Agricultural Extension Officer.",
                    "references": [
                        {
                            "institution": "University of Agricultural Sciences (UAS), Bengaluru",
                            "publication": "Bacterial Diseases of Vegetable Crops in Southern Transition Zone",
                            "url": "https://uasbangalore.edu.in"
                        }
                    ]
                }
            }
        },
        "Tomato Septoria Leaf Spot": {
            "pathogen": "Septoria lycopersici (Fungus)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Small Circular Spots with Dark Margins & Gray Centers)",
                    "objective": "Inhibit pycnidial fruiting bodies and prevent upward progression from lower canopy.",
                    "organic": "Neem seed kernel extract (NSKE 5%) or Trichoderma harzianum @ 5 g/L.",
                    "chemical": "Mancozeb 75% WP @ 2.0 g/L OR Chlorothalonil 75% WP @ 2.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Mancozeb 2.0 g/L (200 L/acre)",
                    "cultural": "Remove lower leaves showing pycnidia. Avoid handling wet plants.",
                    "spray_schedule": "Apply every 10-14 days during wet weather.",
                    "safety": "Standard PPE required. PHI: 7 days.",
                    "application_instructions": "Spray canopy thoroughly, especially lower 30 cm of tomato vines.",
                    "expert_consultation": "Consult local agronomist if spots appear on upper third of canopy.",
                    "references": [
                        {
                            "institution": "ICAR-IIHR Bengaluru",
                            "publication": "Diagnostic Guide for Foliar Spot Diseases of Tomato",
                            "url": "https://www.iihr.res.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Numerous Coalescing Circular Spots with Yellow Halos)",
                    "objective": "Arrest rapid leaf yellowing and prevent premature lower defoliation.",
                    "organic": "Bacillus subtilis @ 5 g/L + Copper oxychloride @ 1.5 g/L.",
                    "chemical": "Azoxystrobin 23% SC @ 1.0 ml/L OR Difenoconazole 25% EC @ 0.5 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Difenoconazole 0.5 ml/L (200 L/acre)",
                    "cultural": "Mulch soil around plants to prevent rain-splash of soil-borne pycnidiospores.",
                    "spray_schedule": "Apply 2 sprays at 8-10 day intervals.",
                    "safety": "Wear PPE. PHI: 7 days.",
                    "application_instructions": "Ensure complete wetting of foliage.",
                    "expert_consultation": "Seek extension advisory if defoliation exceeds 25%.",
                    "references": [
                        {
                            "institution": "CIBRC",
                            "publication": "Registered Fungicides for Solanaceous Crops",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (Severe Defoliation, Exposed Sun-Scalded Fruit)",
                    "objective": "Salvage remaining foliage and protect fruit trusses from sunscald.",
                    "organic": "Collect and burn fallen diseased leaves; prune dead branches.",
                    "chemical": "Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1.0 ml/L OR Pyraclostrobin 20% WG @ 1.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Azoxystrobin + Difenoconazole 1.0 ml/L (220 L/acre)",
                    "cultural": "Deep ploughing post-harvest to bury crop debris at least 20 cm.",
                    "spray_schedule": "Apply immediately; repeat in 7 days.",
                    "safety": "Strict PPE compliance. PHI: 7 days.",
                    "application_instructions": "High volume spray (220 L/acre) at 35 PSI.",
                    "expert_consultation": "Consult University Agricultural Extension Officer.",
                    "references": [
                        {
                            "institution": "ICAR-IIHR Bengaluru",
                            "publication": "IPM in Protected and Open Field Tomato",
                            "url": "https://www.iihr.res.in"
                        }
                    ]
                }
            }
        },
        "Tomato Leaf Mold": {
            "pathogen": "Passalora fulva / Cladosporium fulvum (Fungus)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Pale Green or Yellow Foliar Spots on Upper Surface, Olive Mold Underneath)",
                    "objective": "Lower polyhouse/field humidity and suppress conidial sporulation on leaf undersides.",
                    "organic": "Neem formulation (10000 ppm) @ 2 ml/L OR Potassium Bicarbonate @ 3 g/L.",
                    "chemical": "Chlorothalonil 75% WP @ 2.0 g/L OR Mancozeb 75% WP @ 2.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Chlorothalonil 2.0 g/L (200 L/acre)",
                    "cultural": "Enhance polyhouse ventilation; reduce relative humidity below 85%. Prune dense suckers.",
                    "spray_schedule": "Spray every 10 days during warm, humid conditions.",
                    "safety": "Wear PPE. PHI: 7 days.",
                    "application_instructions": "Direct spray to undersides of leaves where olive-brown mold develops.",
                    "expert_consultation": "Consult polyhouse horticulture specialist if humidity control is unfeasible.",
                    "references": [
                        {
                            "institution": "ICAR-IIHR Bengaluru",
                            "publication": "Protected Cultivation Disease Management - Tomato Leaf Mold",
                            "url": "https://www.iihr.res.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Dense Velvety Olive-Brown Mold Felt Underneath Leaves)",
                    "objective": "Halt mycelial spread and prevent foliage curling and premature drying.",
                    "organic": "Bacillus subtilis @ 5 g/L foliar spray.",
                    "chemical": "Difenoconazole 25% EC @ 0.5 ml/L OR Kresoxim-methyl 44.3% SC @ 1.0 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Difenoconazole 0.5 ml/L (200 L/acre)",
                    "cultural": "Increase spacing between plants; use exhaust fans in polyhouse.",
                    "spray_schedule": "Apply 2 sprays at 7-day intervals.",
                    "safety": "Standard PPE. PHI: 7 days.",
                    "application_instructions": "Spray early morning with fine hollow cone nozzle.",
                    "expert_consultation": "Seek greenhouse extension specialist advice.",
                    "references": [
                        {
                            "institution": "CIBRC",
                            "publication": "Fungicide Recommendations for Vegetable Crops",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (Foliage Wilting, Extensive Brown Necrosis & Defoliation)",
                    "objective": "Emergency translaminar suppression of spore clouds and canopy rescue.",
                    "organic": "Aggressively prune and burn lower blighted canopy leaves.",
                    "chemical": "Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1.0 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Azoxystrobin + Difenoconazole 1.0 ml/L (220 L/acre)",
                    "cultural": "Sterilize polyhouse structure with 1% formaldehyde post-season.",
                    "spray_schedule": "Apply immediately; observe strict 7-day PHI.",
                    "safety": "PPE mandatory. PHI: 7 days.",
                    "application_instructions": "Complete canopy wash with 220 L/acre volume.",
                    "expert_consultation": "Urgent consultation with University Extension Specialist.",
                    "references": [
                        {
                            "institution": "UAS Bengaluru",
                            "publication": "Polyhouse Tomato Pest & Disease Protocols",
                            "url": "https://uasbangalore.edu.in"
                        }
                    ]
                }
            }
        },
        "Tomato Target Spot": {
            "pathogen": "Corynespora cassiicola (Fungus)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Small Pinpoint Brown Lesions with Faint Concentric Rings)",
                    "objective": "Prevent lesion expansion on foliage and flower pedicels.",
                    "organic": "Neem oil 3000 ppm @ 4 ml/L or Trichoderma harzianum @ 5 g/L.",
                    "chemical": "Mancozeb 75% WP @ 2.0 g/L OR Chlorothalonil 75% WP @ 2.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Mancozeb 2.0 g/L (200 L/acre)",
                    "cultural": "Prune lower senescent leaves; avoid overhead irrigation.",
                    "spray_schedule": "Spray every 10-12 days.",
                    "safety": "Standard PPE. PHI: 7 days.",
                    "application_instructions": "Spray early morning.",
                    "expert_consultation": "Consult agronomist if spots appear on green fruit.",
                    "references": [
                        {
                            "institution": "ICAR-IIHR Bengaluru",
                            "publication": "Tomato Foliar Spot Diseases",
                            "url": "https://www.iihr.res.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Expanding Target-Like Lesions & Foliar Blight)",
                    "objective": "Halt fungal invasion of vascular tissues and prevent fruit lesions.",
                    "organic": "Bacillus subtilis @ 5 g/L + Cow urine 5%.",
                    "chemical": "Azoxystrobin 23% SC @ 1.0 ml/L OR Difenoconazole 25% EC @ 0.5 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Azoxystrobin 1.0 ml/L (200 L/acre)",
                    "cultural": "Apply balanced potassium fertilizer to improve cuticle toughness.",
                    "spray_schedule": "Two sprays at 8-day intervals.",
                    "safety": "Wear PPE. PHI: 7 days.",
                    "application_instructions": "Ensure full canopy coverage.",
                    "expert_consultation": "Seek extension advice if fruit develops sunken circular lesions.",
                    "references": [
                        {
                            "institution": "CIBRC",
                            "publication": "Major Uses of Registered Pesticides",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (Extensive Canopy Blight & Sunken Fruit Cankers)",
                    "objective": "Salvage harvestable fruit set and arrest plant decline.",
                    "organic": "Prune and dispose of heavily blighted foliage outside the field.",
                    "chemical": "Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1.0 ml/L OR Pyraclostrobin 20% WG @ 1.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Azoxystrobin + Difenoconazole 1.0 ml/L (220 L/acre)",
                    "cultural": "Sanitize field tools; rotate crops with non-hosts.",
                    "spray_schedule": "Apply immediately; follow with copper protectant after 7 days.",
                    "safety": "Strict PPE compliance. PHI: 7 days.",
                    "application_instructions": "Apply 220 L/acre volume at 35 PSI.",
                    "expert_consultation": "Consult local KVK agronomist.",
                    "references": [
                        {
                            "institution": "ICAR-IIHR Bengaluru",
                            "publication": "Disease Management in Tomato Cultivation",
                            "url": "https://www.iihr.res.in"
                        }
                    ]
                }
            }
        },
        "Tomato Yellow Leaf Curl Virus": {
            "pathogen": "Tomato Yellow Leaf Curl Virus (TYLCV - Begomovirus)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Leaf Curling, Stunting & Margin Chlorosis)",
                    "objective": "CRITICAL: Viruses have NO curative chemical sprays! Focus exclusively on Whitefly vector management and rogueing.",
                    "organic": "Install yellow sticky traps (15-20 traps/acre). Spray Neem Oil (10000 ppm) @ 2 ml/L or Lecanicillium lecanii (bio-agent) @ 5 g/L to manage Whitefly (Bemisia tabaci) vectors.",
                    "chemical": "Chemical fungicides/bactericides are WITHHELD (inoperable against viral pathogens). For insect vector containment only: Imidacloprid 17.8% SL @ 0.3 ml/L OR Thiamethoxam 25% WG @ 0.3 g/L.",
                    "chemical_withheld": True,
                    "chemical_withhold_reason": "Plant viruses cannot be cured with chemical fungicides or antibiotics. Chemical curative sprays are withheld for crop safety and regulatory compliance.",
                    "dosage_summary": "Vector Control: Imidacloprid 0.3 ml/L OR Thiamethoxam 0.3 g/L (200 L/acre)",
                    "cultural": "Immediately rogue out (uproot) and destroy virus-infected plants to eliminate the infection reservoir. Plant border barrier crops (3 rows of maize or sorghum).",
                    "spray_schedule": "Vector monitoring weekly. Rotate vector insecticides with different IRAC modes of action.",
                    "safety": "Follow insecticide label precautions for pollinators. Never spray during active bee foraging. PHI: 14 days for systemic insecticides.",
                    "application_instructions": "Spray vector control agents to leaf undersides where whitefly nymphs and adults shelter.",
                    "expert_consultation": "Consult plant virologist / KVK extension specialist to confirm whitefly biotype and virus strain.",
                    "references": [
                        {
                            "institution": "ICAR - Indian Institute of Horticultural Research (IIHR), Bengaluru",
                            "publication": "Management of Whitefly Transmitted Tomato Leaf Curl Virus in India",
                            "url": "https://www.iihr.res.in"
                        },
                        {
                            "institution": "FAO",
                            "publication": "Integrated Pest Management Guidelines for Solanaceous Crops - Viral Pathogens",
                            "url": "https://www.fao.org"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Puckered Cupped Leaves, Flower Shedding & Bushy Growth)",
                    "objective": "Suppress secondary whitefly transmission and protect surrounding unaffected plants.",
                    "organic": "Install yellow sticky traps; spray Pongamia oil @ 4 ml/L or NSKE 5%.",
                    "chemical": "Chemical curative sprays are WITHHELD for viruses. Vector containment: Diafenthiuron 50% WP @ 1.0 g/L OR Spiromesifen 22.9% SC @ 1.0 ml/L.",
                    "chemical_withheld": True,
                    "chemical_withhold_reason": "Curative chemicals are ineffective against viral diseases. Only insect vector management is applicable.",
                    "dosage_summary": "Vector Control: Diafenthiuron 1.0 g/L OR Spiromesifen 1.0 ml/L (200 L/acre)",
                    "cultural": "Remove infected plants; burn or deep bury. Apply reflective silver mulches to repel alighting whiteflies.",
                    "spray_schedule": "Apply vector spray every 10-12 days.",
                    "safety": "Wear PPE. Do not contaminate irrigation sources. PHI: 10 days.",
                    "application_instructions": "Target young emerging foliage where whiteflies oviposit.",
                    "expert_consultation": "Consult KVK entomologist/pathologist.",
                    "references": [
                        {
                            "institution": "ICAR-IIHR Bengaluru",
                            "publication": "Whitefly & Begomovirus Management Advisory",
                            "url": "https://www.iihr.res.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (Severe Stunting, Floral Abortion & Crop Loss)",
                    "objective": "Contain field-wide reservoir and prevent total farm devastation.",
                    "organic": "Complete removal and destruction of severely infected stunted plants.",
                    "chemical": "Curative chemicals are WITHHELD. Emergency vector spray: Cyantraniliprole 10.26% OD (Benevia) @ 1.8 ml/L.",
                    "chemical_withheld": True,
                    "chemical_withhold_reason": "Plant viruses cannot be cured with chemical fungicides or antibiotics.",
                    "dosage_summary": "Vector Control: Cyantraniliprole 1.8 ml/L (200 L/acre)",
                    "cultural": "Plan next season using verified TYLCV-resistant hybrids (e.g., US-618, Abhinav, Arka Rakshak, Arka Samrat).",
                    "spray_schedule": "Vector suppression immediately.",
                    "safety": "Observe 5-day PHI for Cyantraniliprole. Standard PPE required.",
                    "application_instructions": "Apply with fine mist nozzle early morning.",
                    "expert_consultation": "Contact State Agricultural Extension Officer for community vector management.",
                    "references": [
                        {
                            "institution": "UAS GKVK Bengaluru",
                            "publication": "Package of Practices for Vegetable Crops - TYLCV Resistant Hybrids",
                            "url": "https://uasbangalore.edu.in"
                        }
                    ]
                }
            }
        },
        "Tomato Mosaic Virus": {
            "pathogen": "Tomato Mosaic Virus (ToMV - Tobamovirus)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Mottled Dark/Light Green Mosaic Pattern on Foliage)",
                    "objective": "CRITICAL: Viruses have NO curative chemical sprays! Prevent mechanical transmission by hands, tools, and clothing.",
                    "organic": "Spray 10% reconstituted skimmed milk solution (antiviral coating) before handling plants. Uproot infected plants.",
                    "chemical": "Chemical fungicides/bactericides are WITHHELD (inoperable against viral pathogens).",
                    "chemical_withheld": True,
                    "chemical_withhold_reason": "Tobamoviruses have no curative chemical sprays. Chemical recommendations are withheld for crop safety.",
                    "dosage_summary": "No synthetic chemical indicated. Use 10% skim milk foliar wash.",
                    "cultural": "Wash hands and shears with Trisodium Phosphate (TSP 10%) or detergent soap before touching plants. Disallow smoking/chewing tobacco near crops.",
                    "spray_schedule": "Prophylactic sanitation before every pruning/trellising operation.",
                    "safety": "Non-toxic organic wash. Avoid handling plants in wet conditions.",
                    "application_instructions": "Dip hands and tools in disinfectant solution between rows.",
                    "expert_consultation": "Consult plant virologist to differentiate from nutrient deficiencies (e.g., zinc/magnesium).",
                    "references": [
                        {
                            "institution": "ICAR - Indian Institute of Horticultural Research (IIHR), Bengaluru",
                            "publication": "Tobamovirus Transmission & Sanitation in Protected Cultivation",
                            "url": "https://www.iihr.res.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Distorted Blistered Leaves, Fern-Leaf Symptoms)",
                    "objective": "Halt sap transmission and minimize harvest spread.",
                    "organic": "Rogue out infected plants into plastic bags and bury outside field. Spray Pseudomonas fluorescens @ 5 g/L.",
                    "chemical": "Chemical curative sprays are WITHHELD for viruses.",
                    "chemical_withheld": True,
                    "chemical_withhold_reason": "Viruses cannot be cured with chemical fungicides or antibiotics.",
                    "dosage_summary": "No chemical fungicide indicated.",
                    "cultural": "Sterilize stakes and trellising wires with 2% bleach or TSP solution.",
                    "spray_schedule": "Sanitation maintenance continuously.",
                    "safety": "Wear clean disposable gloves during pruning.",
                    "application_instructions": "Inspect and sanitize farm machinery.",
                    "expert_consultation": "Seek confirmation from agricultural university diagnostic clinic.",
                    "references": [
                        {
                            "institution": "FAO",
                            "publication": "Good Agricultural Practices for Vegetable Production - Seed Health",
                            "url": "https://www.fao.org"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (Extensive Mosaic, Internal Fruit Browning & Stunting)",
                    "objective": "Prevent field-wide transmission and seed contamination.",
                    "organic": "Complete rogueing and field sanitation.",
                    "chemical": "Chemical curative sprays are WITHHELD for viruses.",
                    "chemical_withheld": True,
                    "chemical_withhold_reason": "Plant viruses cannot be cured with chemical fungicides or antibiotics.",
                    "dosage_summary": "No synthetic chemical indicated.",
                    "cultural": "Do not harvest seed from infected fields. Use certified hot-water treated or dry-heat treated seed for next season.",
                    "spray_schedule": "Post-harvest sanitation.",
                    "safety": "Standard farm hygiene.",
                    "application_instructions": "Deep plough crop residues.",
                    "expert_consultation": "Consult District Agricultural Extension Officer.",
                    "references": [
                        {
                            "institution": "ICAR-IIHR Bengaluru",
                            "publication": "Tomato Seed-Borne Diseases Technical Bulletin",
                            "url": "https://www.iihr.res.in"
                        }
                    ]
                }
            }
        },
        "Tomato Spider Mites (Two-Spotted Spider Mite)": {
            "pathogen": "Tetranychus urticae (Arachnid / Acari Pest)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Fine Chlorotic Stippling on Upper Leaf Surface)",
                    "objective": "Suppress early mite colonies before dense webbing and defoliation occur.",
                    "organic": "Cold-pressed Neem Oil (10000 ppm) @ 2 ml/L OR wettable sulfur 80% WDG @ 2.5 g/L (acaricidal effect) OR release predatory mites (Neoseiulus californicus).",
                    "chemical": "Specific acaricide: Spiromesifen 22.9% SC @ 1.0 ml/L OR Propargite 57% EC @ 2.0 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Spiromesifen 1.0 ml/L (200 L/acre volume)",
                    "cultural": "Avoid water stress (drought encourages mite outbreaks). Increase relative humidity via overhead sprinkler or micro-sprinkler misting.",
                    "spray_schedule": "Apply at 10-14 day intervals. Rotate acaricide chemistries to prevent rapid resistance development.",
                    "safety": "Wear PPE mask and gloves. Avoid sulfur application if ambient temperature exceeds 32°C (prevents phytotoxic scorching). PHI: 7 days.",
                    "application_instructions": "Direct spray nozzles thoroughly to leaf undersides where mites colonize.",
                    "expert_consultation": "Consult horticultural entomologist if webbing covers growing tips.",
                    "references": [
                        {
                            "institution": "ICAR - Indian Institute of Horticultural Research (IIHR), Bengaluru",
                            "publication": "Pest Management in Solanaceous Vegetables - Mites Advisory",
                            "url": "https://www.iihr.res.in"
                        },
                        {
                            "institution": "Central Insecticides Board & Registration Committee (CIBRC)",
                            "publication": "Registered Acaricides for Vegetable Crops",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Dense Silken Webbing & Bronzing/Yellowing of Foliage)",
                    "objective": "Break mite reproductive cycle and kill nymphal and adult stages.",
                    "organic": "Pongamia oil @ 4 ml/L or Beauveria bassiana (1x10^8 CFU/g) @ 5 g/L.",
                    "chemical": "Abamectin 1.9% EC @ 0.5-0.75 ml/L OR Fenazaquin 10% EC @ 1.5 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Abamectin 0.5-0.75 ml/L (200 L/acre)",
                    "cultural": "Wash foliage with high-pressure water stream to physically disrupt webbing networks.",
                    "spray_schedule": "Apply 2 sprays at 7-day intervals.",
                    "safety": "Extremely toxic to aquatic organisms. Prevent spray runoff into ponds. PHI: 7 days.",
                    "application_instructions": "Add non-ionic wetting agent @ 0.5 ml/L to penetrate dense silken webs.",
                    "expert_consultation": "Seek extension entomology consultation for miticide rotation schedule.",
                    "references": [
                        {
                            "institution": "CIBRC",
                            "publication": "Approved Acaricide Uses and Safety Guidelines",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (Severe Webbing Encasing Shoot Terminals, Foliar Desiccation)",
                    "objective": "Emergency translaminar knockdown of explosive mite infestations.",
                    "organic": "Strip heavily webbed terminal shoots into sacks; burn immediately.",
                    "chemical": "Diafenthiuron 50% WP @ 1.25 g/L OR Spiromesifen 22.9% SC @ 1.25 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Diafenthiuron 1.25 g/L (250 L/acre volume)",
                    "cultural": "Eradicate alternative host weeds (Parthenium, Amaranthus) from field borders.",
                    "spray_schedule": "Apply immediately with motorized knapsack sprayer for deep canopy penetration.",
                    "safety": "Strict PPE compliance. PHI: 10 days.",
                    "application_instructions": "Ensure complete wetting of entire plant canopy (250 L/acre).",
                    "expert_consultation": "Consult local KVK entomologist immediately.",
                    "references": [
                        {
                            "institution": "UAS Bengaluru",
                            "publication": "Protected Cultivation Red Spider Mite Protocol",
                            "url": "https://uasbangalore.edu.in"
                        }
                    ]
                }
            }
        },
        "Tomato Healthy": {
            "pathogen": "None (Healthy Foliage)",
            "supported_stages": ["Healthy"],
            "stages": {
                "Healthy": {
                    "stage_title": "Healthy Foliage (Vigorous Canopy - Prophylactic Maintenance)",
                    "objective": "Maintain balanced crop nutrition, optimal irrigation, and natural plant immunity.",
                    "organic": "Prophylactic bio-fertilizer foliar spray: Pseudomonas fluorescens @ 5 g/L OR Panchagavya 3% bi-weekly. Apply neem cake to root zone @ 100 kg/acre.",
                    "chemical": "Synthetic chemical fungicides and bactericides are WITHHELD for healthy foliage.",
                    "chemical_withheld": True,
                    "chemical_withhold_reason": "Foliage is healthy. Synthetic chemical fungicides and bactericides are not indicated.",
                    "dosage_summary": "No chemical pesticide indicated. Maintain prophylactic organic nourishment.",
                    "cultural": "Maintain 60cm plant spacing, trellising support for tomato vines, and drip irrigation scheduling. Practice routine weekly crop scouting.",
                    "spray_schedule": "Prophylactic bio-spray once every 14 days.",
                    "safety": "Standard agricultural hygiene. No chemical exposure hazard.",
                    "application_instructions": "Spray bio-agents during late evening to protect beneficial phyllosphere bacteria from UV rays.",
                    "expert_consultation": "Routine monitoring; consult extension specialists during seasonal disease onset periods.",
                    "references": [
                        {
                            "institution": "ICAR - Indian Institute of Horticultural Research (IIHR), Bengaluru",
                            "publication": "Good Agricultural Practices (GAP) for Sustainable Tomato Production",
                            "url": "https://www.iihr.res.in"
                        }
                    ]
                }
            }
        }
    },

    # =========================================================================
    # 2. POTATO (Solanum tuberosum)
    # =========================================================================
    "Potato": {
        "Potato Early Blight": {
            "pathogen": "Alternaria solani (Fungus)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Incipient Concentric Target Spots on Lower Leaves)",
                    "objective": "Suppress spore germination on lower foliage and prevent canopy defoliation.",
                    "organic": "Neem seed kernel extract (NSKE 5%) or Trichoderma harzianum @ 5 g/L.",
                    "chemical": "Protective spray: Mancozeb 75% WP @ 2.5 g/L OR Chlorothalonil 75% WP @ 2.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Mancozeb 2.5 g/L (200 L/acre volume)",
                    "cultural": "Hill up soil around potato ridges to cover tubers. Avoid sprinkler irrigation late in the evening.",
                    "spray_schedule": "Spray at 10-12 day intervals when night dew and fog are persistent.",
                    "safety": "Standard PPE required. Pre-Harvest Interval (PHI): 14 days.",
                    "application_instructions": "Apply with knapsack sprayer using fine mist hollow cone nozzle.",
                    "expert_consultation": "Consult CPRI Shimla or local KVK if target spots spread to stems.",
                    "references": [
                        {
                            "institution": "ICAR - Central Potato Research Institute (CPRI), Shimla",
                            "publication": "Potato Diseases and Their Management - Technical Bulletin",
                            "url": "https://cpri.icar.gov.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Expanding Target Lesions with Chlorotic Halos)",
                    "objective": "Arrest mycelial expansion and preserve photosynthetically active green canopy.",
                    "organic": "Bacillus subtilis @ 5 g/L combined with Panchagavya 3%.",
                    "chemical": "Curative penetrant: Difenoconazole 25% EC @ 0.5 ml/L OR Azoxystrobin 23% SC @ 1.0 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Difenoconazole 0.5 ml/L OR Azoxystrobin 1.0 ml/L (200 L/acre)",
                    "cultural": "Apply Potassium Sulfate @ 5 g/L foliar spray to reinforce epidermal cell walls.",
                    "spray_schedule": "Apply 2 sprays at 7-8 day intervals.",
                    "safety": "Wear PPE mask and gloves. PHI: 14 days.",
                    "application_instructions": "Spray early morning; add non-ionic sticker @ 0.5 ml/L.",
                    "expert_consultation": "Seek CPRI extension advice if lesions coalesce rapidly.",
                    "references": [
                        {
                            "institution": "CIBRC",
                            "publication": "Approved Fungicides for Potato",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (>35% Foliar Blight, Stem Lesions & Premature Haulm Dying)",
                    "objective": "Emergency shock treatment to protect tuber bulking and prevent premature crop senescence.",
                    "organic": "Strip heavily blighted haulms; deep-bury with lime outside field.",
                    "chemical": "Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1.0 ml/L OR Pyraclostrobin 20% WG @ 1.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Azoxystrobin + Difenoconazole 1.0 ml/L (220 L/acre)",
                    "cultural": "De-haulm (cut potato vines) if crop has reached 80% tuber maturity to shield tubers.",
                    "spray_schedule": "Emergency application immediately; repeat in 7 days.",
                    "safety": "Strict PPE compliance. PHI: 14 days.",
                    "application_instructions": "High volume spray (220-250 L/acre) at 35 PSI.",
                    "expert_consultation": "Urgent consultation with District Horticulture Officer.",
                    "references": [
                        {
                            "institution": "ICAR-CPRI Shimla",
                            "publication": "Integrated Management of Potato Foliar Pathogens",
                            "url": "https://cpri.icar.gov.in"
                        }
                    ]
                }
            }
        },
        "Potato Late Blight": {
            "pathogen": "Phytophthora infestans (Oomycete)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Incipient Water-Soaked Lesions / White Mold Under Leaf Margins)",
                    "objective": "Halt primary sporangial germination and prevent field-wide epidemic breakout.",
                    "organic": "Spray Copper Oxychloride 50% WP @ 2.5 g/L OR Bacillus subtilis @ 5 g/L.",
                    "chemical": "Protective contact fungicide: Mancozeb 75% WP @ 2.5 g/L OR Chlorothalonil 75% WP @ 2.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Mancozeb 2.5 g/L (200 L/acre volume)",
                    "cultural": "Hill up soil around potato ridges to bury exposed tubers and prevent zoospore wash-down during rain.",
                    "spray_schedule": "Spray at 7-10 day intervals, especially when night dew and fog are persistent (Smith Periods).",
                    "safety": "Standard PPE required. PHI: 14 days.",
                    "application_instructions": "Ensure uniform under-leaf droplet coverage.",
                    "expert_consultation": "Notify CPRI Blightcast or local KVK immediately.",
                    "references": [
                        {
                            "institution": "ICAR - Central Potato Research Institute (CPRI), Shimla",
                            "publication": "Potato Late Blight Forecasting and Management",
                            "url": "https://cpri.icar.gov.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Active Water-Soaked Blight & White Sporulation on Underleaf)",
                    "objective": "Arrest translaminar mycelial penetration and suppress zoospore motility.",
                    "organic": "Bio-agent Bacillus amyloliquefaciens @ 4 g/L + copper soap spray.",
                    "chemical": "Curative systemic fungicide: Dimethomorph 50% WP @ 1.2 g/L + Mancozeb @ 2.0 g/L OR Fenamidone + Mancozeb (Sectin) @ 2.5 g/L OR Metalaxyl 8% + Mancozeb 64% WP @ 2.5 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Dimethomorph 1.2 g/L + Mancozeb 2.0 g/L (220 L/acre)",
                    "cultural": "Discontinue furrow flooding; keep soil moist but avoid stagnant water in furrows.",
                    "spray_schedule": "Apply 2 sprays at 7-day intervals with thorough under-canopy coverage.",
                    "safety": "Wear PPE mask and gloves. PHI: 14 days.",
                    "application_instructions": "Spray early morning before wind speed exceeds 8 km/h.",
                    "expert_consultation": "Seek CPRI extension advice if blight expands by >10% daily.",
                    "references": [
                        {
                            "institution": "ICAR - Central Potato Research Institute (CPRI), Shimla",
                            "publication": "Potato Late Blight Epidemic Management Protocol",
                            "url": "https://cpri.icar.gov.in"
                        },
                        {
                            "institution": "CIBRC",
                            "publication": "Approved Fungicide Formulations for Potato Late Blight",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (Blight Epidemic - Rapid Foliage Rot & Haulm Collapse)",
                    "objective": "Emergency translaminar shock to save underground tubers from rot.",
                    "organic": "Emergency vine destruction: If crop is within 10-12 days of harvest, de-haulm (cut and remove all potato vines) to protect underground tubers.",
                    "chemical": "Emergency translaminar shock: Cymoxanil 8% + Mancozeb 64% WP @ 3.0 g/L OR Mandipropamid 23.4% SC @ 1.0 ml/L OR Fluopicolide + Propamocarb (Infinito) @ 2.5 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Mandipropamid 1.0 ml/L OR Cymoxanil + Mancozeb 3.0 g/L (250 L/acre)",
                    "cultural": "Do not harvest blighted fields during wet weather; allow soil to dry completely. Discard any blighted tubers at grading.",
                    "spray_schedule": "Spray immediately; repeat after 5 days with alternating chemistry if rain persists.",
                    "safety": "Strict PPE compliance. Pre-Harvest Interval (PHI): 14 days.",
                    "application_instructions": "High volume spray (250-300 L/acre) with hollow cone nozzle.",
                    "expert_consultation": "Immediate notification to District Agriculture Officer / CPRI Shimla.",
                    "references": [
                        {
                            "institution": "ICAR-CPRI Shimla",
                            "publication": "Late Blight Management in North-Western and Eastern Plains",
                            "url": "https://cpri.icar.gov.in"
                        }
                    ]
                }
            }
        },
        "Potato Healthy": {
            "pathogen": "None (Healthy Foliage)",
            "supported_stages": ["Healthy"],
            "stages": {
                "Healthy": {
                    "stage_title": "Healthy Foliage (Vigorous Canopy - Prophylactic Shield)",
                    "objective": "Maintain tuber bulking, balanced nutrition, and prophylactic disease protection.",
                    "organic": "Seed tuber treatment with Trichoderma viride @ 10 g/kg seed before planting; prophylactic Neem oil 3 ml/L foliar spray.",
                    "chemical": "Synthetic chemical fungicides are WITHHELD for healthy foliage.",
                    "chemical_withheld": True,
                    "chemical_withhold_reason": "Foliage is healthy. Synthetic chemical fungicides are not indicated.",
                    "dosage_summary": "No chemical pesticide indicated.",
                    "cultural": "Use certified disease-free seed tubers, broad ridges, clean weeding, and balanced NPK (150:100:120 kg/ha).",
                    "spray_schedule": "Prophylactic weekly monitoring.",
                    "safety": "Standard farm safety. No chemical hazards.",
                    "application_instructions": "Monitor for seasonal late blight alerts.",
                    "expert_consultation": "Routine monitoring.",
                    "references": [
                        {
                            "institution": "ICAR - Central Potato Research Institute (CPRI), Shimla",
                            "publication": "Standard Operating Procedures for Seed Potato Production",
                            "url": "https://cpri.icar.gov.in"
                        }
                    ]
                }
            }
        }
    },

    # =========================================================================
    # 3. CORN (MAIZE) (Zea mays)
    # =========================================================================
    "Corn (Maize)": {
        "Corn Common Rust": {
            "pathogen": "Puccinia sorghi (Fungus)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Small Chlorotic Flecks / Scattered Reddish-Brown Pustules)",
                    "objective": "Suppress urediniospore germination and secondary dispersal.",
                    "organic": "Neem oil 3000 ppm @ 4 ml/L OR bio-formulation Ampelomyces quisqualis @ 5 g/L.",
                    "chemical": "Mancozeb 75% WP @ 2.5 g/L OR Zineb 75% WP @ 2.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Mancozeb 2.5 g/L (200 L/acre volume)",
                    "cultural": "Remove lower older leaves showing dense pustules; maintain row airflow.",
                    "spray_schedule": "Spray once at knee-high stage when rust flecks first emerge.",
                    "safety": "Standard PPE required. Pre-Harvest Interval (PHI): 14 days.",
                    "application_instructions": "Spray foliage thoroughly, targeting leaf surfaces on both sides.",
                    "expert_consultation": "Consult ICAR-IIMR Ludhiana if pustules appear before tasseling.",
                    "references": [
                        {
                            "institution": "ICAR - Indian Institute of Maize Research (IIMR), Ludhiana",
                            "publication": "Maize Diseases and Their Sustainable Management",
                            "url": "https://iimr.icar.gov.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Elongated Golden-Brown Pustules Spreading to Upper Leaves)",
                    "objective": "Arrest pustule sporulation and protect ear leaf during grain fill.",
                    "organic": "Trichoderma harzianum @ 5 g/L + Cow urine 5% foliar spray.",
                    "chemical": "Propiconazole 25% EC (Tilt) @ 1.0 ml/L OR Tebuconazole 25.9% EC @ 1.0 ml/L OR Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1.0 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Propiconazole 1.0 ml/L OR Azoxystrobin + Difenoconazole 1.0 ml/L (200 L/acre)",
                    "cultural": "Avoid dense plant crowding; apply Zinc Sulphate (0.5%) + Urea (1%) to boost green leaf area.",
                    "spray_schedule": "Two sprays at 10-12 day intervals, targeting the ear leaf and leaves above the cob.",
                    "safety": "Wear PPE. PHI: 14 days.",
                    "application_instructions": "Ensure thorough coverage of upper canopy leaves.",
                    "expert_consultation": "Seek maize pathologist consultation if flag leaf is infected.",
                    "references": [
                        {
                            "institution": "ICAR - Indian Institute of Maize Research (IIMR), Ludhiana",
                            "publication": "Common Rust Epidemiology and Control Bulletin",
                            "url": "https://iimr.icar.gov.in"
                        },
                        {
                            "institution": "CIBRC",
                            "publication": "Approved Fungicide Uses in Maize",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (Dense Pustules Covering >35% Canopy, Foliar Desiccation)",
                    "objective": "Emergency shock to save cob grain filling and prevent stem lodging.",
                    "organic": "Deep plough crop residues immediately post-harvest.",
                    "chemical": "Pyraclostrobin 20% WG @ 1.0 g/L OR Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1.25 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Pyraclostrobin 1.0 g/L (220 L/acre)",
                    "cultural": "Harvest as soon as physiological maturity (black layer) is reached.",
                    "spray_schedule": "Single emergency shock spray. Pre-Harvest Interval (PHI): 14 days.",
                    "safety": "Strict PPE compliance. PHI: 14 days.",
                    "application_instructions": "High volume spray (220 L/acre) at 35 PSI.",
                    "expert_consultation": "Consult District Agricultural Extension Officer.",
                    "references": [
                        {
                            "institution": "ICAR-IIMR Ludhiana",
                            "publication": "Management of Foliar Rusts in Maize",
                            "url": "https://iimr.icar.gov.in"
                        }
                    ]
                }
            }
        },
        "Corn Northern Leaf Blight": {
            "pathogen": "Exserohilum turcicum (Fungus)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Small Elliptical Gray-Green Water-Soaked Lesions)",
                    "objective": "Inhibit conidial sporulation and protect emerging canopy.",
                    "organic": "Neem oil 3000 ppm @ 4 ml/L or Trichoderma harzianum @ 5 g/L.",
                    "chemical": "Mancozeb 75% WP @ 2.5 g/L OR Zineb 75% WP @ 2.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Mancozeb 2.5 g/L (200 L/acre)",
                    "cultural": "Crop rotation with non-cereal crops (pulses, oilseeds); deep tillage.",
                    "spray_schedule": "Apply at first appearance of cigar-shaped lesions.",
                    "safety": "Standard PPE. PHI: 14 days.",
                    "application_instructions": "Spray early morning.",
                    "expert_consultation": "Consult ICAR-IIMR if lesions expand before tasseling.",
                    "references": [
                        {
                            "institution": "ICAR - Indian Institute of Maize Research (IIMR), Ludhiana",
                            "publication": "Turcicum Leaf Blight Management Protocol",
                            "url": "https://iimr.icar.gov.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Elongated Cigar-Shaped Gray-Tan Lesions)",
                    "objective": "Arrest lesion coalescence and protect cob leaves.",
                    "organic": "Pseudomonas fluorescens @ 5 g/L + Cow urine 5%.",
                    "chemical": "Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1.0 ml/L OR Propiconazole 25% EC @ 1.0 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Azoxystrobin + Difenoconazole 1.0 ml/L (200 L/acre)",
                    "cultural": "Avoid dense plant crowding; maintain adequate field drainage.",
                    "spray_schedule": "Two sprays at 10-day intervals.",
                    "safety": "Wear PPE. PHI: 14 days.",
                    "application_instructions": "Target leaves around the ear zone.",
                    "expert_consultation": "Seek extension advice if lesions cover >20% of ear leaf.",
                    "references": [
                        {
                            "institution": "CIBRC",
                            "publication": "Registered Fungicides for Maize",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (Extensive Blight Bands, Foliar Desiccation & Premature Death)",
                    "objective": "Emergency translaminar shock to salvage grain weight.",
                    "organic": "Deep ploughing post-harvest to decompose fungal stroma.",
                    "chemical": "Pyraclostrobin 20% WG @ 1.0 g/L OR Tebuconazole 25.9% EC @ 1.25 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Pyraclostrobin 1.0 g/L (220 L/acre)",
                    "cultural": "Harvest at black layer maturity.",
                    "spray_schedule": "Emergency application immediately.",
                    "safety": "Strict PPE compliance. PHI: 14 days.",
                    "application_instructions": "Apply 220 L/acre volume at 35 PSI.",
                    "expert_consultation": "Consult District Agricultural Extension Officer.",
                    "references": [
                        {
                            "institution": "ICAR-IIMR Ludhiana",
                            "publication": "Turcicum Leaf Blight Epidemic Guidelines",
                            "url": "https://iimr.icar.gov.in"
                        }
                    ]
                }
            }
        },
        "Corn Gray Leaf Spot": {
            "pathogen": "Cercospora zeae-maydis (Fungus)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Small Rectangular Lesions Confined by Leaf Veins)",
                    "objective": "Suppress early conidiophore development in humid weather.",
                    "organic": "Neem seed kernel extract (NSKE 5%) or Trichoderma viride @ 5 g/L.",
                    "chemical": "Mancozeb 75% WP @ 2.5 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Mancozeb 2.5 g/L (200 L/acre)",
                    "cultural": "Residue management; maintain 60 x 20 cm crop spacing.",
                    "spray_schedule": "Spray every 12-14 days.",
                    "safety": "Standard PPE. PHI: 14 days.",
                    "application_instructions": "Spray early morning.",
                    "expert_consultation": "Consult maize specialist if lesions appear before pollination.",
                    "references": [
                        {
                            "institution": "ICAR-IIMR Ludhiana",
                            "publication": "Gray Leaf Spot Disease Advisory",
                            "url": "https://iimr.icar.gov.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Elongated Rectangular Gray-Tan Lesions)",
                    "objective": "Halt block-like lesion expansion across vascular bundles.",
                    "organic": "Bacillus subtilis @ 5 g/L.",
                    "chemical": "Propiconazole 25% EC @ 1.0 ml/L OR Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1.0 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Propiconazole 1.0 ml/L (200 L/acre)",
                    "cultural": "Avoid excess nitrogen fertilization; ensure balanced potash.",
                    "spray_schedule": "Apply 2 sprays at 10-day intervals.",
                    "safety": "Wear PPE. PHI: 14 days.",
                    "application_instructions": "Target canopy leaves in middle and upper zones.",
                    "expert_consultation": "Seek extension agronomist consultation.",
                    "references": [
                        {
                            "institution": "CIBRC",
                            "publication": "Approved Fungicides for Maize",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (Extensive Canopy Blight & Premature Stalk Lodging)",
                    "objective": "Emergency canopy rescue to protect cob test weight.",
                    "organic": "Post-harvest residue burial.",
                    "chemical": "Pyraclostrobin 20% WG @ 1.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Pyraclostrobin 1.0 g/L (220 L/acre)",
                    "cultural": "Plant resistant hybrids (e.g. PMH series) in subsequent seasons.",
                    "spray_schedule": "Emergency single spray; observe 14-day PHI.",
                    "safety": "Strict PPE compliance. PHI: 14 days.",
                    "application_instructions": "Apply 220 L/acre volume at 35 PSI.",
                    "expert_consultation": "Consult District Agricultural Extension Officer.",
                    "references": [
                        {
                            "institution": "ICAR-IIMR Ludhiana",
                            "publication": "Integrated Management of Maize Foliar Blights",
                            "url": "https://iimr.icar.gov.in"
                        }
                    ]
                }
            }
        },
        "Corn Healthy": {
            "pathogen": "None (Healthy Foliage)",
            "supported_stages": ["Healthy"],
            "stages": {
                "Healthy": {
                    "stage_title": "Healthy Foliage (Vigorous Canopy - Prophylactic Nutrition)",
                    "objective": "Maintain robust stalk strength, cob development, and natural immunity.",
                    "organic": "Seed treatment with Trichoderma viride @ 4 g/kg seed; balanced micronutrient foliar spray (Zinc Sulfate 0.5% + Urea 1%).",
                    "chemical": "Synthetic chemical fungicides are WITHHELD for healthy foliage.",
                    "chemical_withheld": True,
                    "chemical_withhold_reason": "Foliage is healthy. Synthetic chemical fungicides are not indicated.",
                    "dosage_summary": "No chemical pesticide indicated.",
                    "cultural": "60 x 20 cm spacing, integrated weed management, and balanced NPK fertilization (120:60:40 kg/ha).",
                    "spray_schedule": "Weekly field scouting.",
                    "safety": "Standard farm safety. No chemical hazards.",
                    "application_instructions": "Scout field weekly.",
                    "expert_consultation": "Routine monitoring.",
                    "references": [
                        {
                            "institution": "ICAR - Indian Institute of Maize Research (IIMR), Ludhiana",
                            "publication": "Good Agricultural Practices for Maize Cultivation",
                            "url": "https://iimr.icar.gov.in"
                        }
                    ]
                }
            }
        }
    },

    # =========================================================================
    # 4. RICE (PADDY) (Oryza sativa)
    # =========================================================================
    "Rice (Paddy)": {
        "Rice Blast": {
            "pathogen": "Magnaporthe oryzae / Pyricularia oryzae (Fungus)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Spindle-Shaped Leaf Spots with Ashy Centers and Brown Margins)",
                    "objective": "Contain localized initial leaf lesions and prevent collar and neck blast.",
                    "organic": "Foliar spray with Pseudomonas fluorescens (talc formulation, 1x10^9 CFU/g) @ 10 g/L OR Panchagavya 3%.",
                    "chemical": "Tricyclazole 75% WP @ 0.6 g/L (Beam / Baan) OR Isoprothiolane 40% EC @ 1.5 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Tricyclazole 0.6 g/L OR Isoprothiolane 1.5 ml/L (200 L/acre volume)",
                    "cultural": "Drain standing water for 24-48 hours to aerate root zone. Suspend urea/nitrogen top-dressing immediately when blast spots emerge.",
                    "spray_schedule": "Single thorough spray at early tillering stage; repeat in 10-12 days if spots increase.",
                    "safety": "Wear protective boots and mask when spraying in standing water. Pre-Harvest Interval (PHI): 14 days.",
                    "application_instructions": "Calibrate knapsack sprayer to thoroughly wet both sides of erect paddy tillers.",
                    "expert_consultation": "Alert NRRI Cuttack / local KVK immediately if lesions appear at boot leaf stage.",
                    "references": [
                        {
                            "institution": "ICAR - National Rice Research Institute (NRRI), Cuttack",
                            "publication": "Rice Blast Disease Management - Advisory Series",
                            "url": "https://icar-nrri.gov.in"
                        },
                        {
                            "institution": "Central Insecticides Board & Registration Committee (CIBRC)",
                            "publication": "Approved Uses of Tricyclazole Formulations in Rice",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Expanding Spindle Lesions & Early Node/Neck Vulnerability)",
                    "objective": "Prevent pathogen invasion of panicle neck node and arrest grain sterility.",
                    "organic": "Bio-agent Bacillus subtilis @ 5 g/L + neem oil formulation (10000 ppm) @ 2 ml/L.",
                    "chemical": "Hexaconazole 5% EC @ 2.0 ml/L OR Propiconazole 25% EC (Tilt) @ 1.0 ml/L OR Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1.0 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Hexaconazole 2.0 ml/L + Tricyclazole 0.6 g/L (200 L/acre)",
                    "cultural": "Apply Muriate of Potash (MOP) @ 20 kg/acre to bolster silicon and lignin deposition in culm.",
                    "spray_schedule": "Two applications: first at late boot leaf emergence, second at 5-10% panicle heading.",
                    "safety": "Wear PPE. PHI: 14 days.",
                    "application_instructions": "Spray early morning; ensure panicle nodes receive spray droplets.",
                    "expert_consultation": "Seek rice pathologist advice if neck lesions show grayish-black constriction.",
                    "references": [
                        {
                            "institution": "ICAR-NRRI Cuttack & ICAR-IIRR Hyderabad",
                            "publication": "Package of Practices for Wetland Rice - Blast Control",
                            "url": "https://icar-nrri.gov.in"
                        },
                        {
                            "institution": "Central Insecticides Board & Registration Committee (CIBRC)",
                            "publication": "Approved Uses of Fungicides in Rice",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (Extensive Neck Blast, Panicle Lodging & Chaffy Grains)",
                    "objective": "Emergency translaminar shock to salvage remaining filled panicles.",
                    "organic": "Immediate drainage of field water. Apply fermented buttermilk-garlic extract 5%.",
                    "chemical": "Trifloxystrobin 25% + Tebuconazole 50% WG (Nativo) @ 0.4 g/L OR Kasugamycin 3% SL @ 2.5 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Trifloxystrobin + Tebuconazole (Nativo) @ 0.4 g/L (220 L/acre)",
                    "cultural": "Burn infected straw post-harvest; do not save seeds from this plot for the next nursery.",
                    "spray_schedule": "Spray immediately with fine mist nozzle. Repeat Nativo @ 0.4 g/L after 6-7 days.",
                    "safety": "Strict PPE compliance. Pre-Harvest Interval (PHI): 14 days.",
                    "application_instructions": "High volume spray (220 L/acre) at 35 PSI.",
                    "expert_consultation": "Immediate notification to District Agriculture Officer / NRRI Cuttack.",
                    "references": [
                        {
                            "institution": "ICAR-NRRI Cuttack",
                            "publication": "Emergency Management of Rice Neck Blast",
                            "url": "https://icar-nrri.gov.in"
                        }
                    ]
                }
            }
        },
        "Rice Bacterial Leaf Blight": {
            "pathogen": "Xanthomonas oryzae pv. oryzae (Bacteria)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Water-Soaked Translucent Streaks with Wavy Margins)",
                    "objective": "Suppress bacterial multiplying in xylem vessels and prevent kresek phase.",
                    "organic": "Spray fresh cow dung slurry supernatant (20%) OR Bleaching powder @ 5 kg/ha applied into irrigation water.",
                    "chemical": "Streptocycline 90:10 (bactericide) @ 0.1 g/L combined with Copper Oxychloride 50% WP @ 2.5 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Streptocycline 0.1 g/L + Copper Oxychloride 2.5 g/L (180 L/acre)",
                    "cultural": "Avoid clipping seedling tips during transplanting; drain excess flood water after windy rainstorms.",
                    "spray_schedule": "Apply immediately upon appearance of wavy margin stripes on leaf tips.",
                    "safety": "Wear mask and rubber gloves. PHI: 14 days.",
                    "application_instructions": "Dissolve Streptocycline in clean water before mixing with Copper Oxychloride.",
                    "expert_consultation": "Consult NRRI Cuttack or local KVK if tillers show systemic wilting (kresek).",
                    "references": [
                        {
                            "institution": "ICAR - National Rice Research Institute (NRRI), Cuttack",
                            "publication": "Management of Bacterial Blight of Rice",
                            "url": "https://icar-nrri.gov.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Straw-Colored Blight Bands with Yellow Margins, Milky Ooze)",
                    "objective": "Halt bacterial systemic movement inside vascular bundles.",
                    "organic": "Spray Pseudomonas fluorescens @ 10 g/L.",
                    "chemical": "Kasugamycin 3% SL @ 2.0 ml/L OR Copper Hydroxide 53.8% DF @ 2.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Kasugamycin 2.0 ml/L (200 L/acre)",
                    "cultural": "Suspend top-dressing of nitrogen; split potash application (50% basal + 50% panicle initiation).",
                    "spray_schedule": "Apply 2 sprays at 7-day intervals.",
                    "safety": "Wear PPE. PHI: 14 days.",
                    "application_instructions": "Spray early morning.",
                    "expert_consultation": "Seek extension advice if milky bacterial beads ooze in morning dew.",
                    "references": [
                        {
                            "institution": "CIBRC",
                            "publication": "Approved Bactericides in Rice",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (>35% Canopy Desiccation, Kresek Wilting & Panicle Sterility)",
                    "objective": "Contain field devastation and protect unaffected border blocks.",
                    "organic": "Complete field drainage; eradicate infected volunteer grass weeds.",
                    "chemical": "Kasugamycin 3% SL @ 2.5 ml/L combined with Copper Hydroxide 53.8% DF @ 2.5 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Kasugamycin 2.5 ml/L + Copper Hydroxide 2.5 g/L (220 L/acre)",
                    "cultural": "Plant resistant cultivars (e.g. Improved Samba Mahsuri, Swarna-Sub1) in subsequent seasons.",
                    "spray_schedule": "Emergency application immediately.",
                    "safety": "Strict PPE compliance. PHI: 14 days.",
                    "application_instructions": "Apply 220 L/acre volume at 35 PSI.",
                    "expert_consultation": "Consult District Agricultural Extension Officer.",
                    "references": [
                        {
                            "institution": "ICAR-IIRR Hyderabad",
                            "publication": "Integrated Management of Bacterial Diseases in Rice",
                            "url": "https://www.icar-iirr.org"
                        }
                    ]
                }
            }
        },
        "Rice Healthy": {
            "pathogen": "None (Healthy Foliage)",
            "supported_stages": ["Healthy"],
            "stages": {
                "Healthy": {
                    "stage_title": "Healthy Foliage (Lush Tillering - Prophylactic Water & Nutrition Management)",
                    "objective": "Maximized productive tillers, root aeration, and disease resilience.",
                    "organic": "Seed soaking with Pseudomonas fluorescens @ 10 g/kg seed; maintain Azolla bio-fertilizer in paddy water.",
                    "chemical": "Synthetic chemical fungicides are WITHHELD for healthy foliage.",
                    "chemical_withheld": True,
                    "chemical_withhold_reason": "Foliage is healthy. Synthetic chemical fungicides and bactericides are not indicated.",
                    "dosage_summary": "No chemical pesticide indicated.",
                    "cultural": "Practice Alternate Wetting and Drying (AWD) irrigation; maintain balanced 4:2:1 NPK ratio.",
                    "spray_schedule": "Monitoring weekly during tillering and panicle initiation.",
                    "safety": "Standard agricultural safety. No chemical hazards.",
                    "application_instructions": "Weekly scouting.",
                    "expert_consultation": "Routine monitoring.",
                    "references": [
                        {
                            "institution": "ICAR - National Rice Research Institute (NRRI), Cuttack",
                            "publication": "Good Agricultural Practices (GAP) for Rice Cultivation",
                            "url": "https://icar-nrri.gov.in"
                        }
                    ]
                }
            }
        }
    },

    # =========================================================================
    # 5. WHEAT (Triticum aestivum)
    # =========================================================================
    "Wheat": {
        "Wheat Stripe Rust": {
            "pathogen": "Puccinia striiformis f. sp. tritici (Fungus)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Linear Yellow/Lemon Pustules in Foliar Stripes)",
                    "objective": "Neutralize primary yellow rust foci before wind dispersal across northern wheat belt.",
                    "organic": "Bio-agent Verticillium lecanii @ 5 g/L OR garlic-chili extract 3%.",
                    "chemical": "Propiconazole 25% EC (Tilt) @ 1.0 ml/L OR Tebuconazole 25.9% EC @ 1.0 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Propiconazole 1.0 ml/L (200 L/acre volume)",
                    "cultural": "Avoid excess irrigation that causes high humidity under the dense wheat canopy.",
                    "spray_schedule": "Spray immediately upon noticing the first yellow stripe foci in field patches.",
                    "safety": "Wear PPE mask and gloves. Pre-Harvest Interval (PHI): 21 days.",
                    "application_instructions": "Calibrate spray nozzle to deliver uniform droplet coverage over flag leaf.",
                    "expert_consultation": "Notify ICAR-IIWBR Karnal / PAU Ludhiana Yellow Rust surveillance unit immediately.",
                    "references": [
                        {
                            "institution": "ICAR - Indian Institute of Wheat and Barley Research (IIWBR), Karnal",
                            "publication": "Yellow / Stripe Rust Surveillance & Management Bulletin",
                            "url": "https://iiwbr.icar.gov.in"
                        },
                        {
                            "institution": "Punjab Agricultural University (PAU), Ludhiana",
                            "publication": "Package of Practices for Rabi Crops - Wheat Plant Protection",
                            "url": "https://www.pau.edu"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Widespread Linear Yellow Pustules Covering Flag Leaves)",
                    "objective": "Halt haustorial nutrient draining and shield flag leaf for grain filling.",
                    "organic": "Sulfur 80% WDG (bio-compatible) @ 2.5 g/L.",
                    "chemical": "Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1.0 ml/L OR Propiconazole 25% EC @ 1.25 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Azoxystrobin + Difenoconazole 1.0 ml/L (200 L/acre)",
                    "cultural": "Top dress Potassium (MOP) @ 15 kg/acre to strengthen cell walls against fungal penetration.",
                    "spray_schedule": "Apply at flag leaf emergence stage; repeat after 10-12 days if cold humid winds persist.",
                    "safety": "Wear PPE. PHI: 21 days.",
                    "application_instructions": "Spray early morning.",
                    "expert_consultation": "Consult university wheat extension specialist.",
                    "references": [
                        {
                            "institution": "ICAR - Indian Institute of Wheat and Barley Research (IIWBR), Karnal",
                            "publication": "Wheat Rust Advisory & Package of Practices",
                            "url": "https://iiwbr.icar.gov.in"
                        },
                        {
                            "institution": "CIBRC",
                            "publication": "Registered Fungicides for Cereal Rusts",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (Complete Canopy Yellowing, Severe Flag Leaf Desiccation)",
                    "objective": "Emergency shock intervention to salvage grain test weight and prevent yield collapse.",
                    "organic": "Deep ploughing post-harvest; rotate with non-host legume crops next season.",
                    "chemical": "Picoxystrobin 7.05% + Propiconazole 11.71% SC @ 1.5 ml/L OR Tebuconazole @ 1.5 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Picoxystrobin + Propiconazole 1.5 ml/L (220 L/acre)",
                    "cultural": "Protect grain head from shriveling; harvest promptly upon physiological maturity.",
                    "spray_schedule": "Emergency single spray; observe 21-day PHI.",
                    "safety": "Strict PPE compliance. PHI: 21 days.",
                    "application_instructions": "Apply 220 L/acre volume at 35 PSI.",
                    "expert_consultation": "Urgent notification to District Agricultural Officer.",
                    "references": [
                        {
                            "institution": "ICAR-IIWBR Karnal",
                            "publication": "Epidemic Management of Stripe Rust in North-Western Plains",
                            "url": "https://iiwbr.icar.gov.in"
                        }
                    ]
                }
            }
        },
        "Wheat Leaf Rust": {
            "pathogen": "Puccinia triticina (Fungus)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Scattered Orange-Brown Round Pustules on Upper Leaf Blade)",
                    "objective": "Suppress urediniospore sporulation and protect photosynthesis.",
                    "organic": "Bio-agent Verticillium lecanii @ 5 g/L or garlic extract 3%.",
                    "chemical": "Propiconazole 25% EC @ 1.0 ml/L OR Mancozeb 75% WP @ 2.5 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Propiconazole 1.0 ml/L (200 L/acre)",
                    "cultural": "Avoid late sowing; ensure timely November sowing to escape peak spring rust temperatures.",
                    "spray_schedule": "Apply at first appearance of brown pustules.",
                    "safety": "Standard PPE. PHI: 21 days.",
                    "application_instructions": "Spray early morning.",
                    "expert_consultation": "Consult PAU Ludhiana / ICAR-IIWBR Karnal.",
                    "references": [
                        {
                            "institution": "ICAR-IIWBR Karnal",
                            "publication": "Brown / Leaf Rust Management in Wheat",
                            "url": "https://iiwbr.icar.gov.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Dense Orange-Brown Pustules Spreading to Flag Leaves)",
                    "objective": "Arrest pustule multiplication during anthesis.",
                    "organic": "Sulfur 80% WDG @ 2.5 g/L.",
                    "chemical": "Tebuconazole 25.9% EC @ 1.0 ml/L OR Propiconazole 25% EC @ 1.0 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Tebuconazole 1.0 ml/L (200 L/acre)",
                    "cultural": "Avoid excess irrigation; balanced potash application.",
                    "spray_schedule": "Two sprays at 12-day intervals.",
                    "safety": "Wear PPE. PHI: 21 days.",
                    "application_instructions": "Ensure full flag leaf wetting.",
                    "expert_consultation": "Seek extension advice if pustules cover >15% of flag leaf.",
                    "references": [
                        {
                            "institution": "CIBRC",
                            "publication": "Approved Fungicides for Wheat",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (Flag Leaf Desiccation, Premature Ripening & Shriveling)",
                    "objective": "Salvage grain weight and prevent terminal grain shriveling.",
                    "organic": "Deep ploughing post-harvest.",
                    "chemical": "Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1.0 ml/L OR Tebuconazole @ 1.25 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Azoxystrobin + Difenoconazole 1.0 ml/L (220 L/acre)",
                    "cultural": "Prompt harvest upon maturity.",
                    "spray_schedule": "Emergency application immediately.",
                    "safety": "Strict PPE compliance. PHI: 21 days.",
                    "application_instructions": "Apply 220 L/acre volume at 35 PSI.",
                    "expert_consultation": "Consult District Agricultural Extension Officer.",
                    "references": [
                        {
                            "institution": "ICAR-IIWBR Karnal",
                            "publication": "Wheat Rust Epidemic Management Bulletin",
                            "url": "https://iiwbr.icar.gov.in"
                        }
                    ]
                }
            }
        },
        "Wheat Healthy": {
            "pathogen": "None (Healthy Foliage)",
            "supported_stages": ["Healthy"],
            "stages": {
                "Healthy": {
                    "stage_title": "Healthy Foliage (Dense Tillers - Prophylactic Management)",
                    "objective": "Maintain optimal tiller counts, bold grain formation, and rust resistance.",
                    "organic": "Certified rust-resistant seed varieties (e.g. HD 2967, DBW 187, PBW 550, DBW 303); seed treatment with Trichoderma viride @ 4 g/kg seed.",
                    "chemical": "Synthetic chemical fungicides are WITHHELD for healthy foliage.",
                    "chemical_withheld": True,
                    "chemical_withhold_reason": "Foliage is healthy. Synthetic chemical fungicides are not indicated.",
                    "dosage_summary": "No chemical pesticide indicated.",
                    "cultural": "Timely sowing in November; balanced NPK fertilizer (120:60:40 kg/ha); timely crown root irrigation.",
                    "spray_schedule": "Scout field every 5-7 days in January-February for rust foci.",
                    "safety": "Standard agricultural safety. No chemical hazards.",
                    "application_instructions": "Weekly scouting.",
                    "expert_consultation": "Routine monitoring.",
                    "references": [
                        {
                            "institution": "ICAR - Indian Institute of Wheat and Barley Research (IIWBR), Karnal",
                            "publication": "Good Agricultural Practices (GAP) for Wheat Production in India",
                            "url": "https://iiwbr.icar.gov.in"
                        }
                    ]
                }
            }
        }
    },

    # =========================================================================
    # 6. BELL PEPPER (CAPSICUM) (Capsicum annuum)
    # =========================================================================
    "Bell Pepper": {
        "Pepper Bacterial Spot": {
            "pathogen": "Xanthomonas campestris pv. vesicatoria (Bacteria)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Small Water-Soaked Lesions / Yellowing Around Spots)",
                    "objective": "Suppress bacterial population on foliage and prevent flower shed.",
                    "organic": "Spray Pseudomonas fluorescens (1x10^9 CFU/g) @ 5 g/L + Neem oil (1500 ppm) @ 4 ml/L.",
                    "chemical": "Streptocycline 90:10 (bactericide) @ 0.5 g per 10 Litres water + Copper Oxychloride 50% WP @ 2.5 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Streptocycline 0.05 g/L + Copper Oxychloride 2.5 g/L (150 L/acre)",
                    "cultural": "Avoid working in the polyhouse or field when leaves are wet. Remove lower infected leaves.",
                    "spray_schedule": "Spray every 7-10 days in early morning.",
                    "safety": "Wear PPE mask and gloves. Pre-Harvest Interval (PHI): 7 days.",
                    "application_instructions": "Dissolve Streptocycline in clean water before tank mixing with Copper Oxychloride.",
                    "expert_consultation": "Consult ICAR-IIHR Bengaluru if lesions appear on developing bell pepper fruit.",
                    "references": [
                        {
                            "institution": "ICAR - Indian Institute of Horticultural Research (IIHR), Bengaluru",
                            "publication": "Protected Cultivation of Bell Pepper - Bacterial Disease Management",
                            "url": "https://www.iihr.res.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Expanding Sunken Lesions, Leaf Scorching & Fruit Blisters)",
                    "objective": "Arrest bacterial blight and protect capsicum pods from bacterial rots.",
                    "organic": "Bacillus subtilis @ 5 g/L + Chitosan foliar spray 2 ml/L.",
                    "chemical": "Kasugamycin 3% SL @ 2.0 ml/L OR Copper Hydroxide 53.8% DF @ 2.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Kasugamycin 2.0 ml/L (180 L/acre)",
                    "cultural": "Improve polyhouse ventilation; de-sucker lower branches; clean irrigation drippers.",
                    "spray_schedule": "2 sprays at 7-day intervals; alternate with fixed copper.",
                    "safety": "Wear PPE. PHI: 7 days.",
                    "application_instructions": "Spray early morning; ensure complete coverage of both leaf surfaces.",
                    "expert_consultation": "Seek extension specialist advice if fruit drop exceeds 15%.",
                    "references": [
                        {
                            "institution": "ICAR - Indian Institute of Horticultural Research (IIHR), Bengaluru",
                            "publication": "Protected Cultivation of Bell Pepper - Bacterial Disease Management",
                            "url": "https://www.iihr.res.in"
                        },
                        {
                            "institution": "CIBRC",
                            "publication": "Approved Bactericides for Capsicum",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (>35% Foliar Damage, Pod Rot & Stem Dieback)",
                    "objective": "Emergency intervention to rescue upper vegetative flushes and remaining fruit.",
                    "organic": "Strip and incinerate all infected capsicum pods and stems.",
                    "chemical": "Copper Hydroxide 53.8% DF @ 2.0 g/L + Kasugamycin 3% SL @ 2.5 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Copper Hydroxide 2.0 g/L + Kasugamycin 2.5 ml/L (200 L/acre)",
                    "cultural": "Solarize soil with clear polythene sheets post-harvest to destroy bacterial inoculum.",
                    "spray_schedule": "Two applications at 5-6 day intervals; observe 7-day PHI.",
                    "safety": "Strict PPE compliance. PHI: 7 days.",
                    "application_instructions": "Apply 200 L/acre volume at 35 PSI.",
                    "expert_consultation": "Urgent consultation with University Extension Officer.",
                    "references": [
                        {
                            "institution": "ICAR-IIHR Bengaluru",
                            "publication": "Capsicum Integrated Disease Management Bulletin",
                            "url": "https://www.iihr.res.in"
                        }
                    ]
                }
            }
        },
        "Pepper Healthy": {
            "pathogen": "None (Healthy Foliage)",
            "supported_stages": ["Healthy"],
            "stages": {
                "Healthy": {
                    "stage_title": "Healthy Foliage (Glossy Green Leaves - Prophylactic Management)",
                    "objective": "Maintain vigorous canopy, continuous fruit set, and prophylactic defense.",
                    "organic": "Neem cake soil application @ 100 kg/acre; bi-weekly bio-fertilizer spray (Pseudomonas fluorescens @ 5 g/L).",
                    "chemical": "Synthetic chemical fungicides are WITHHELD for healthy foliage.",
                    "chemical_withheld": True,
                    "chemical_withhold_reason": "Foliage is healthy. Synthetic chemical fungicides and bactericides are not indicated.",
                    "dosage_summary": "No chemical pesticide indicated.",
                    "cultural": "Proper staking and trellising, drip fertigation with Calcium Nitrate, clean weeding.",
                    "spray_schedule": "Weekly monitoring.",
                    "safety": "Standard farm safety. No chemical hazards.",
                    "application_instructions": "Weekly scouting.",
                    "expert_consultation": "Routine monitoring.",
                    "references": [
                        {
                            "institution": "ICAR - Indian Institute of Horticultural Research (IIHR), Bengaluru",
                            "publication": "Good Agricultural Practices (GAP) for Bell Pepper Cultivation",
                            "url": "https://www.iihr.res.in"
                        }
                    ]
                }
            }
        }
    },

    # =========================================================================
    # 7. COTTON (Gossypium hirsutum)
    # =========================================================================
    "Cotton": {
        "Cotton Bacterial Blight": {
            "pathogen": "Xanthomonas citri pv. malvacearum (Bacteria)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Small Angular Water-Soaked Spots Delimited by Veinlets)",
                    "objective": "Suppress bacterial multiplying and prevent black arm stem lesion development.",
                    "organic": "Spray NSKE 5% OR Trichoderma viride @ 5 g/L.",
                    "chemical": "Copper Oxychloride 50% WP @ 2.5 g/L + Streptocycline @ 0.1 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Copper Oxychloride 2.5 g/L + Streptocycline 0.1 g/L (200 L/acre volume)",
                    "cultural": "Weed clean the field borders to eradicate alternative host weeds. Avoid excess nitrogen.",
                    "spray_schedule": "Spray at 10-12 day intervals during vegetative boll formation.",
                    "safety": "Wear PPE. Pre-Harvest Interval (PHI): 14 days.",
                    "application_instructions": "Spray early morning; ensure undersides of leaves receive spray droplets.",
                    "expert_consultation": "Consult ICAR-CICR Nagpur if black arm lesions girdle vegetative branches.",
                    "references": [
                        {
                            "institution": "ICAR - Central Institute for Cotton Research (CICR), Nagpur",
                            "publication": "Cotton Diseases and Their Integrated Management",
                            "url": "https://cicr.icar.gov.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Black Arm Lesions on Petioles & Square/Boll Rot)",
                    "objective": "Arrest systemic branch cankers and protect boll development.",
                    "organic": "Pseudomonas fluorescens @ 5 g/L + Cow urine 5%.",
                    "chemical": "Copper Hydroxide 53.8% DF @ 2.0 g/L + Streptocycline @ 0.1 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Copper Hydroxide 2.0 g/L + Streptocycline 0.1 g/L (200 L/acre)",
                    "cultural": "Apply 1% Magnesium Sulphate + 1% 19:19:19 to prevent physiological leaf reddening and stress.",
                    "spray_schedule": "Two sprays at 8-10 day intervals.",
                    "safety": "Wear PPE mask and gloves. PHI: 14 days.",
                    "application_instructions": "High volume coverage.",
                    "expert_consultation": "Seek CICR extension advice if water-soaked lesions appear on green bolls.",
                    "references": [
                        {
                            "institution": "ICAR - Central Institute for Cotton Research (CICR), Nagpur",
                            "publication": "Cotton Diseases and Management - Advisory Series",
                            "url": "https://cicr.icar.gov.in"
                        },
                        {
                            "institution": "CIBRC",
                            "publication": "Approved Pesticides for Cotton",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (>35% Canopy Desiccation, Girdled Stems & Boll Rot)",
                    "objective": "Emergency intervention to protect maturing bolls from rot and fiber staining.",
                    "organic": "Collect fallen blighted squares and bolls; burn outside field.",
                    "chemical": "Kasugamycin 3% SL @ 2.5 ml/L combined with Copper Hydroxide @ 2.5 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Kasugamycin 2.5 ml/L + Copper Hydroxide 2.5 g/L (220 L/acre)",
                    "cultural": "Avoid excessive late-season irrigation; harvest open bolls promptly.",
                    "spray_schedule": "Emergency application immediately.",
                    "safety": "Strict PPE compliance. PHI: 14 days.",
                    "application_instructions": "Apply 220 L/acre volume at 35 PSI.",
                    "expert_consultation": "Consult District Agricultural Extension Officer.",
                    "references": [
                        {
                            "institution": "ICAR-CICR Nagpur",
                            "publication": "Bacterial Blight Management in Rainfed Cotton",
                            "url": "https://cicr.icar.gov.in"
                        }
                    ]
                }
            }
        },
        "Cotton Alternaria Leaf Spot": {
            "pathogen": "Alternaria macrospora (Fungus)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Small Circular Brown Spots with Purple Margins)",
                    "objective": "Suppress conidial sporulation during humid boll formation.",
                    "organic": "Foliar spray with Trichoderma harzianum @ 5 g/L or NSKE 5%.",
                    "chemical": "Mancozeb 75% WP @ 2.5 g/L OR Copper Oxychloride 50% WP @ 2.5 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Mancozeb 2.5 g/L (200 L/acre)",
                    "cultural": "Maintain balanced potash fertilization (potash deficiency triggers Alternaria susceptibility).",
                    "spray_schedule": "Spray every 10-14 days.",
                    "safety": "Standard PPE. PHI: 14 days.",
                    "application_instructions": "Spray early morning.",
                    "expert_consultation": "Consult CICR Nagpur if spots spread to young bolls.",
                    "references": [
                        {
                            "institution": "ICAR-CICR Nagpur",
                            "publication": "Foliar Fungal Diseases of Cotton",
                            "url": "https://cicr.icar.gov.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Expanding Concentric Ring Spots & Shot-Hole Perforations)",
                    "objective": "Arrest foliar necrosis and protect boll photosynthesis.",
                    "organic": "Pseudomonas fluorescens @ 5 g/L.",
                    "chemical": "Propiconazole 25% EC @ 1.0 ml/L OR Kresoxim-methyl 44.3% SC @ 1.0 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Propiconazole 1.0 ml/L (200 L/acre)",
                    "cultural": "Apply foliar Potassium Nitrate (13:0:45) @ 10 g/L.",
                    "spray_schedule": "Apply 2 sprays at 10-day intervals.",
                    "safety": "Wear PPE. PHI: 14 days.",
                    "application_instructions": "Ensure full canopy wetting.",
                    "expert_consultation": "Seek extension advice if premature defoliation occurs.",
                    "references": [
                        {
                            "institution": "CIBRC",
                            "publication": "Registered Fungicides for Cotton",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (>35% Defoliation, Premature Boll Opening & Fiber Damage)",
                    "objective": "Emergency shock treatment to protect harvestable lint quality.",
                    "organic": "Collect and burn fallen diseased leaves.",
                    "chemical": "Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1.25 ml/L OR Pyraclostrobin @ 1.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Azoxystrobin + Difenoconazole 1.25 ml/L (220 L/acre)",
                    "cultural": "Deep ploughing post-harvest to bury fungal conidia.",
                    "spray_schedule": "Emergency application immediately.",
                    "safety": "Strict PPE compliance. PHI: 14 days.",
                    "application_instructions": "Apply 220 L/acre volume at 35 PSI.",
                    "expert_consultation": "Consult District Agricultural Extension Officer.",
                    "references": [
                        {
                            "institution": "ICAR-CICR Nagpur",
                            "publication": "Management of Alternaria and Grey Mildew in Cotton",
                            "url": "https://cicr.icar.gov.in"
                        }
                    ]
                }
            }
        },
        "Cotton Healthy": {
            "pathogen": "None (Healthy Foliage)",
            "supported_stages": ["Healthy"],
            "stages": {
                "Healthy": {
                    "stage_title": "Healthy Foliage (Vigorous Canopy - Prophylactic Nutrition)",
                    "objective": "Maintain balanced vegetative and reproductive growth, high boll retention, and clean lint.",
                    "organic": "Seed treatment with Imidacloprid + Trichoderma viride @ 4 g/kg seed; balanced NPK with micronutrients (Zinc, Boron).",
                    "chemical": "Synthetic chemical fungicides are WITHHELD for healthy foliage.",
                    "chemical_withheld": True,
                    "chemical_withhold_reason": "Foliage is healthy. Synthetic chemical fungicides are not indicated.",
                    "dosage_summary": "No chemical pesticide indicated.",
                    "cultural": "Square monitoring, pheromone traps for bollworms, clean weeding, timely earthing up.",
                    "spray_schedule": "Weekly monitoring.",
                    "safety": "Standard agricultural safety. No chemical hazards.",
                    "application_instructions": "Weekly scouting.",
                    "expert_consultation": "Routine monitoring.",
                    "references": [
                        {
                            "institution": "ICAR - Central Institute for Cotton Research (CICR), Nagpur",
                            "publication": "Good Agricultural Practices (GAP) for Cotton Cultivation",
                            "url": "https://cicr.icar.gov.in"
                        }
                    ]
                }
            }
        }
    },

    # =========================================================================
    # 8. APPLE (Malus domestica)
    # =========================================================================
    "Apple": {
        "Apple Scab": {
            "pathogen": "Venturia inaequalis (Fungus)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Olive-Green Velvety Spots on Young Leaves & Calyx)",
                    "objective": "Neutralize primary ascospores discharging from overwintered floor leaves.",
                    "organic": "Lime Sulfur 2% spray OR Potassium Bicarbonate @ 3 g/L.",
                    "chemical": "Captan 50% WP @ 2.5 g/L OR Mancozeb 75% WP @ 2.5 g/L OR Dodine 65% WP @ 1.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Captan 2.5 g/L OR Mancozeb 2.5 g/L (300 L/acre volume)",
                    "cultural": "Rake and shred fallen autumn leaves beneath apple trees; spray 5% urea on orchard floor to accelerate microbial decomposition.",
                    "spray_schedule": "Apply at pink bud and petal fall stages (follow Mills Scab Infection Periods).",
                    "safety": "Wear PPE mask, rubber gloves, and safety goggles. Pre-Harvest Interval (PHI): 21 days.",
                    "application_instructions": "Calibrate orchard air-blast or power sprayer for complete tree canopy penetration.",
                    "expert_consultation": "Consult Dr. YSP UHF Solan / ICAR-CITH Srinagar Scab Monitoring Cell.",
                    "references": [
                        {
                            "institution": "Dr. Y.S. Parmar University of Horticulture & Forestry (UHF), Nauni-Solan",
                            "publication": "Spray Schedule for Apple Diseases and Pests in Himachal Pradesh",
                            "url": "http://www.yspuniversity.ac.in"
                        },
                        {
                            "institution": "Central Insecticides Board & Registration Committee (CIBRC)",
                            "publication": "Approved Fungicide Formulations for Apple Scab",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Expanding Olive-Brown Scabby Lesions & Early Fruit Scab)",
                    "objective": "Curative 'kick-back' suppression of fungal mycelium established beneath leaf cuticle.",
                    "organic": "Bacillus subtilis @ 5 g/L + wettable sulfur 2 g/L.",
                    "chemical": "Difenoconazole 25% EC (Score) @ 0.5 ml/L OR Myclobutanil 10% WP @ 0.5 g/L OR Trifloxystrobin 25% + Tebuconazole 50% WG @ 0.4 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Difenoconazole 0.5 ml/L OR Nativo 0.4 g/L (300 L/acre)",
                    "cultural": "Prune water sprouts and dense inner canopy branches to allow sunlight and rapid leaf drying.",
                    "spray_schedule": "Apply within 72-96 hours of an infection rain event.",
                    "safety": "Wear full PPE. PHI: 21 days.",
                    "application_instructions": "Spray during calm weather; ensure fruit clusters receive uniform mist.",
                    "expert_consultation": "Seek UHF Solan pomology extension advice if fruit shows crack deformities.",
                    "references": [
                        {
                            "institution": "Dr. Y.S. Parmar University of Horticulture & Forestry (UHF), Nauni-Solan",
                            "publication": "Apple Disease Management Calendar",
                            "url": "http://www.yspuniversity.ac.in"
                        },
                        {
                            "institution": "ICAR - Central Institute of Temperate Horticulture (CITH), Srinagar",
                            "publication": "Integrated Apple Scab Management Guidelines",
                            "url": "https://cith.icar.gov.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (Severe Deforming Corky Scab on Fruit & Premature Defoliation)",
                    "objective": "Emergency translaminar shock to protect remaining harvestable crop and tree vigor.",
                    "organic": "Collect and deep-bury scabby windfall fruits with lime.",
                    "chemical": "Kresoxim-methyl 44.3% SC @ 1.0 ml/L OR Trifloxystrobin 25% + Tebuconazole 50% WG @ 0.4 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Kresoxim-methyl 1.0 ml/L OR Nativo 0.4 g/L (350 L/acre)",
                    "cultural": "Apply post-harvest 5% urea spray on canopy before leaf fall. Winter dormant mineral oil spray (2%).",
                    "spray_schedule": "Two applications at 10-12 day intervals; strict 21-day PHI.",
                    "safety": "Strict PPE compliance. Pre-Harvest Interval (PHI): 21 days.",
                    "application_instructions": "High volume orchard spray (350 L/acre).",
                    "expert_consultation": "Immediate notification to District Horticulture Officer.",
                    "references": [
                        {
                            "institution": "Dr. YSP UHF Solan",
                            "publication": "Epidemic Apple Scab Contingency Action Plan",
                            "url": "http://www.yspuniversity.ac.in"
                        }
                    ]
                }
            }
        },
        "Apple Black Rot": {
            "pathogen": "Botryosphaeria obtusa (Fungus)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Frogeye Leaf Spots with Purple Margins & Tan Centers)",
                    "objective": "Suppress conidial sporulation on foliage and prevent fruit blossom-end rot.",
                    "organic": "Lime sulfur 2% or bio-fungicide Bacillus subtilis @ 5 g/L.",
                    "chemical": "Captan 50% WP @ 2.5 g/L OR Mancozeb 75% WP @ 2.5 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Captan 2.5 g/L (300 L/acre)",
                    "cultural": "Prune out dead fire-blight strikes, dead twigs, and mummified fruit from trees during winter.",
                    "spray_schedule": "Apply from silver tip to petal fall stage.",
                    "safety": "Standard orchard PPE. PHI: 21 days.",
                    "application_instructions": "Spray entire tree frame including bark.",
                    "expert_consultation": "Consult UHF Solan if cankers appear on main scaffold branches.",
                    "references": [
                        {
                            "institution": "Dr. YSP UHF Solan",
                            "publication": "Apple Canker and Rot Diseases Management",
                            "url": "http://www.yspuniversity.ac.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Expanding Cankers on Branches & Calyx-End Fruit Rot)",
                    "objective": "Halt canker enlargement and protect ripening fruit.",
                    "organic": "Scrape branch cankers to healthy green tissue; apply Chaubattia paste (Copper carbonate + Red lead + Linseed oil).",
                    "chemical": "Thiophanate Methyl 70% WP @ 1.0 g/L OR Carbendazim 50% WP @ 1.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Thiophanate Methyl 1.0 g/L (300 L/acre)",
                    "cultural": "Disinfect pruning tools with 70% ethanol between cuts.",
                    "spray_schedule": "Apply 2 sprays at 12-14 day intervals.",
                    "safety": "Wear PPE. PHI: 21 days.",
                    "application_instructions": "Direct spray to fruit clusters and scaffold limbs.",
                    "expert_consultation": "Seek orchard pathologist advice for limb surgery.",
                    "references": [
                        {
                            "institution": "ICAR-CITH Srinagar",
                            "publication": "Apple Black Rot and Canker Protocols",
                            "url": "https://cith.icar.gov.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (Extensive Cankers Girdling Limbs & Black Mummified Fruit)",
                    "objective": "Surgical removal of diseased wood to prevent tree death.",
                    "organic": "Excise girdled branches 15 cm below canker margin; burn immediately.",
                    "chemical": "Kresoxim-methyl 44.3% SC @ 1.0 ml/L OR Nativo @ 0.4 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Kresoxim-methyl 1.0 ml/L (350 L/acre)",
                    "cultural": "Paint all pruning wounds with Bordeaux paste (1:1:10) immediately.",
                    "spray_schedule": "Emergency application immediately.",
                    "safety": "Strict PPE compliance. PHI: 21 days.",
                    "application_instructions": "Apply 350 L/acre volume at 40 PSI.",
                    "expert_consultation": "Consult District Horticulture Officer.",
                    "references": [
                        {
                            "institution": "Dr. YSP UHF Solan",
                            "publication": "Standard Spray Schedule for Apple Orchards",
                            "url": "http://www.yspuniversity.ac.in"
                        }
                    ]
                }
            }
        },
        "Cedar Apple Rust": {
            "pathogen": "Gymnosporangium juniperi-virginianae (Fungus)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Small Bright Yellow-Orange Spots on Upper Leaf Surface)",
                    "objective": "Prevent spermogonial and aecial development on leaves and young fruit.",
                    "organic": "Sulfur 80% WDG @ 2.5 g/L or Bacillus subtilis @ 5 g/L.",
                    "chemical": "Myclobutanil 10% WP @ 0.5 g/L OR Mancozeb 75% WP @ 2.5 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Myclobutanil 0.5 g/L (300 L/acre)",
                    "cultural": "Remove cedar / juniper host plants within 1-2 km radius if feasible.",
                    "spray_schedule": "Apply from pink bud through petal fall.",
                    "safety": "Standard PPE. PHI: 21 days.",
                    "application_instructions": "Spray early morning.",
                    "expert_consultation": "Consult UHF Solan pomology extension.",
                    "references": [
                        {
                            "institution": "Dr. YSP UHF Solan",
                            "publication": "Rust Diseases of Temperate Fruit Crops",
                            "url": "http://www.yspuniversity.ac.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Orange Spots with Tube-Like Aecia Protruding Under Leaves)",
                    "objective": "Halt aeciospore maturation and protect developing fruitlets.",
                    "organic": "Neem formulation @ 3 ml/L.",
                    "chemical": "Difenoconazole 25% EC @ 0.5 ml/L OR Tebuconazole 25.9% EC @ 1.0 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Difenoconazole 0.5 ml/L (300 L/acre)",
                    "cultural": "Inspect nearby windbreak junipers for gelatinous orange rust galls.",
                    "spray_schedule": "Apply 2 sprays at 10-day intervals.",
                    "safety": "Wear PPE. PHI: 21 days.",
                    "application_instructions": "Ensure full canopy wetting.",
                    "expert_consultation": "Seek extension advice if fruit develops raised orange lesions.",
                    "references": [
                        {
                            "institution": "CIBRC",
                            "publication": "Approved Fungicides for Apple",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (>35% Foliar Damage & Deformed Rust-Blemished Fruit)",
                    "objective": "Salvage fruit quality and protect next year's fruit bud formation.",
                    "organic": "Prune infected shoots post-harvest.",
                    "chemical": "Trifloxystrobin 25% + Tebuconazole 50% WG (Nativo) @ 0.4 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Nativo 0.4 g/L (350 L/acre)",
                    "cultural": "Eradicate alternate juniper hosts during dormant winter period.",
                    "spray_schedule": "Emergency application immediately.",
                    "safety": "Strict PPE compliance. PHI: 21 days.",
                    "application_instructions": "Apply 350 L/acre volume at 40 PSI.",
                    "expert_consultation": "Consult District Horticulture Officer.",
                    "references": [
                        {
                            "institution": "Dr. YSP UHF Solan",
                            "publication": "Apple Disease Management Guidelines",
                            "url": "http://www.yspuniversity.ac.in"
                        }
                    ]
                }
            }
        },
        "Apple Healthy": {
            "pathogen": "None (Healthy Foliage)",
            "supported_stages": ["Healthy"],
            "stages": {
                "Healthy": {
                    "stage_title": "Healthy Foliage (Vigorous Canopy - Prophylactic Care)",
                    "objective": "Maintain balanced spur productivity, orchard hygiene, and crisp fruit sizing.",
                    "organic": "Dormant copper wash (Bordeaux mixture 1%) at silver tip stage; apply Tree Spray Oil (2%) for overwintering pest/scale suppression.",
                    "chemical": "Synthetic chemical fungicides are WITHHELD for healthy foliage during dry periods.",
                    "chemical_withheld": True,
                    "chemical_withhold_reason": "Foliage is healthy. Synthetic chemical fungicides are not indicated during dry weather.",
                    "dosage_summary": "No chemical pesticide indicated.",
                    "cultural": "Orchard sanitation, balanced micro-nutrients (Boron, Zinc, Calcium chloride sprays for bitter pit prevention).",
                    "spray_schedule": "Follow Mills Scab Infection Periods coinciding with rain events.",
                    "safety": "Standard orchard safety. No chemical hazards.",
                    "application_instructions": "Routine orchard surveillance.",
                    "expert_consultation": "Routine monitoring.",
                    "references": [
                        {
                            "institution": "Dr. Y.S. Parmar University of Horticulture & Forestry (UHF), Nauni-Solan",
                            "publication": "Package of Practices for Apple Cultivation in North-Western Himalayas",
                            "url": "http://www.yspuniversity.ac.in"
                        }
                    ]
                }
            }
        }
    },

    # =========================================================================
    # 9. GRAPE (Vitis vinifera)
    # =========================================================================
    "Grape": {
        "Grape Downy Mildew": {
            "pathogen": "Plasmopara viticola (Oomycete)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Translucent 'Oil Spots' on Upper Leaf, White Downy Felt Underneath)",
                    "objective": "Eradicate initial oospore infections and prevent zoospore shower on young clusters.",
                    "organic": "Foliar spray with Potassium Phosphite @ 3.0 ml/L OR Bordeaux mixture (0.5-0.8%) OR Trichoderma harzianum @ 5 g/L.",
                    "chemical": "Protective contact barrier: Mancozeb 75% WP @ 2.5 g/L OR Copper Hydroxide 53.8% DF @ 2.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Potassium Phosphite 3.0 ml/L OR Mancozeb 2.5 g/L (250 L/acre volume)",
                    "cultural": "Shoot thinning and leaf pinching around grape clusters ('fruit zone defoliation') for maximum canopy aeration. Follow the 3-10 rule (10°C temp, 10 cm shoot, 10 mm rain).",
                    "spray_schedule": "Apply immediately upon noticing oil spots or within 24 hours of warm morning rain/dew.",
                    "safety": "Wear PPE mask and gloves. Pre-Harvest Interval (PHI): 28 days for wine/table grapes.",
                    "application_instructions": "Calibrate vineyard mist-blower sprayer for complete under-leaf cluster coverage.",
                    "expert_consultation": "Consult ICAR - National Research Centre for Grapes (NRCG), Pune.",
                    "references": [
                        {
                            "institution": "ICAR - National Research Centre for Grapes (NRCG), Pune",
                            "publication": "Comprehensive Disease Management and Advisory for Grapes in India",
                            "url": "https://nrcgrapes.icar.gov.in"
                        },
                        {
                            "institution": "Central Insecticides Board & Registration Committee (CIBRC)",
                            "publication": "Approved Fungicides and Export MRL Guidelines for Grapes",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Dense White Downy Mildew Felt Underneath Leaves, Shoot Tip Blight)",
                    "objective": "Systemic translaminar arrest of fungal mycelium inside leaf veins and bunch rachis.",
                    "organic": "Trichoderma harzianum (2x10^9 CFU/g) @ 5 g/L + Chitosan 2 ml/L.",
                    "chemical": "Systemic translaminar combination: Dimethomorph 50% WP @ 1.0 g/L + Mancozeb @ 2.0 g/L OR Metalaxyl 8% + Mancozeb 64% WP @ 2.5 g/L OR Iprovalicarb + Propineb @ 2.5 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Dimethomorph 1.0 g/L + Mancozeb 2.0 g/L (250 L/acre)",
                    "cultural": "Avoid overhead sprinkler irrigation; remove and burn infected shoot tips ('curved shepherd's crook' tips).",
                    "spray_schedule": "Two sprays at 7-day intervals; alternate with Fosetyl-Al @ 2.0 g/L to prevent resistance.",
                    "safety": "Wear full PPE. Strictly adhere to CIBRC and NRCG export Maximum Residue Limits (MRL). PHI: 28 days.",
                    "application_instructions": "Spray during calm morning (6:30-8:30 AM); add non-ionic wetting agent @ 0.5 ml/L.",
                    "expert_consultation": "Seek NRCG Pune extension pathologist consultation if rachis turns black and twists.",
                    "references": [
                        {
                            "institution": "ICAR-NRCG Pune",
                            "publication": "Grape Downy Mildew Fungicide Resistance Advisory",
                            "url": "https://nrcgrapes.icar.gov.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (Bunch Rot, Pedicel Blight, Shriveled Brown Berries & Canopy Collapse)",
                    "objective": "Emergency translaminar shock to salvage remaining grape bunches and stop brown berry rot.",
                    "organic": "Clip off and safely dispose of infected bunch clusters to protect remaining crop.",
                    "chemical": "Emergency shock treatment: Mandipropamid 23.4% SC @ 1.0 ml/L OR Famoxadone 16.6% + Cymoxanil 22.1% SC @ 1.0 ml/L OR Cyazofamid 34.5% SC @ 0.8 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Mandipropamid 1.0 ml/L OR Famoxadone + Cymoxanil 1.0 ml/L (300 L/acre volume)",
                    "cultural": "Apply Calcium chloride (0.3%) foliar spray to strengthen berry skin. Ensure vineyard floor is free of standing water.",
                    "spray_schedule": "Apply immediately; follow with Cymoxanil + Mancozeb after 5-6 days.",
                    "safety": "Strict PPE compliance. Pre-Harvest Interval (PHI): 28 days. Avoid spraying within 30 days of harvest.",
                    "application_instructions": "High volume canopy and bunch spray (300 L/acre).",
                    "expert_consultation": "Immediate notification to District Viticulturist / NRCG Pune.",
                    "references": [
                        {
                            "institution": "ICAR-NRCG Pune",
                            "publication": "Emergency Protocol for Late Season Grape Downy Mildew and Bunch Rot",
                            "url": "https://nrcgrapes.icar.gov.in"
                        }
                    ]
                }
            }
        },
        "Grape Black Rot": {
            "pathogen": "Guignardia bidwellii (Fungus)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Small Reddish-Brown Circular Leaf Spots with Black Pycnidia Dots)",
                    "objective": "Suppress pycnidial ascospore spread to developing flower clusters.",
                    "organic": "Bordeaux mixture 0.5% OR Copper Hydroxide @ 2.0 g/L.",
                    "chemical": "Mancozeb 75% WP @ 2.5 g/L OR Chlorothalonil 75% WP @ 2.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Mancozeb 2.5 g/L (250 L/acre)",
                    "cultural": "Remove mummified berries hanging on vines or fallen onto vineyard floor from previous season.",
                    "spray_schedule": "Apply from early shoot growth through bloom.",
                    "safety": "Standard vineyard PPE. PHI: 28 days.",
                    "application_instructions": "Spray early morning.",
                    "expert_consultation": "Consult NRCG Pune if berries show sunken necrotic spots.",
                    "references": [
                        {
                            "institution": "ICAR - National Research Centre for Grapes (NRCG), Pune",
                            "publication": "Black Rot Disease Management in Vineyards",
                            "url": "https://nrcgrapes.icar.gov.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Sunken Black Cankers on Shoots, Berries Turning Purple-Black Mummies)",
                    "objective": "Curative arrest of berry shriveling and cluster desiccation.",
                    "organic": "Trichoderma harzianum @ 5 g/L.",
                    "chemical": "Myclobutanil 10% WP @ 0.5 g/L OR Difenoconazole 25% EC @ 0.5 ml/L OR Azoxystrobin 23% SC @ 1.0 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Myclobutanil 0.5 g/L OR Difenoconazole 0.5 ml/L (250 L/acre)",
                    "cultural": "Canopy shoot positioning to maximize sunlight exposure on fruit clusters.",
                    "spray_schedule": "Apply 2 sprays at 10-12 day intervals.",
                    "safety": "Wear PPE. PHI: 28 days.",
                    "application_instructions": "Direct spray nozzles directly at cluster zone.",
                    "expert_consultation": "Seek NRCG viticulture advice if cluster mummification exceeds 10%.",
                    "references": [
                        {
                            "institution": "CIBRC",
                            "publication": "Approved Fungicide Formulations for Grapes",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (Extensive Berry Mummification, Shriveled Hard Black Clusters)",
                    "objective": "Emergency cluster sanitization to salvage remaining uninfected bunches.",
                    "organic": "Clip off and incinerate all black mummified berry clusters.",
                    "chemical": "Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1.0 ml/L OR Kresoxim-methyl 44.3% SC @ 1.0 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Azoxystrobin + Difenoconazole 1.0 ml/L (300 L/acre)",
                    "cultural": "Winter dormant pruning of all infected cane spurs.",
                    "spray_schedule": "Emergency application immediately.",
                    "safety": "Strict PPE compliance. PHI: 28 days.",
                    "application_instructions": "Apply 300 L/acre volume at 35 PSI.",
                    "expert_consultation": "Consult District Horticultural Extension Officer.",
                    "references": [
                        {
                            "institution": "ICAR-NRCG Pune",
                            "publication": "Fungal Rot Management in Table Grapes",
                            "url": "https://nrcgrapes.icar.gov.in"
                        }
                    ]
                }
            }
        },
        "Grape Esca (Black Measles)": {
            "pathogen": "Phaeomoniella chlamydospora & Fomitiporia mediterranea (Vascular Wood Fungal Complex)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Interveinal Chlorosis 'Tiger-Striped Leaves' & Dark Berry Specks)",
                    "objective": "CRITICAL: Esca is a deep vascular trunk disease! Foliar chemical fungicides are INOPERABLE and WITHHELD. Focus on vine surgery and wound sanitation.",
                    "organic": "Treat pruning wounds with Trichoderma viride paste or liquid formulation within 24 hours of cutting to prevent fungal wound entry.",
                    "chemical": "Foliar chemical fungicides are WITHHELD. There are NO registered curative chemical sprays for internal trunk vascular esca infections.",
                    "chemical_withheld": True,
                    "chemical_withhold_reason": "Esca is caused by an internal wood decay fungal complex in vine cordons and trunks. Curative foliar chemical fungicides are ineffective and withheld for crop safety.",
                    "dosage_summary": "No foliar chemical spray indicated. Surgical trunk management and wound sealing only.",
                    "cultural": "Delay winter pruning until late dormant season (wounds heal faster). Paint all large pruning cuts (>2 cm) immediately with Bordeaux paste (1:1:10) or wound sealants. Disinfect pruning shears with 70% alcohol between vines.",
                    "spray_schedule": "Wound sealing immediately following every pruning pass.",
                    "safety": "Standard viticultural safety. Do not apply unverified synthetic chemicals.",
                    "application_instructions": "Apply wound sealant paste directly to cut surfaces with a brush.",
                    "expert_consultation": "Consult ICAR-NRCG Pune vineyard trunk disease specialist for vine renewal techniques.",
                    "references": [
                        {
                            "institution": "ICAR - National Research Centre for Grapes (NRCG), Pune",
                            "publication": "Management of Grapevine Trunk Diseases (GTDs) in India",
                            "url": "https://nrcgrapes.icar.gov.in"
                        },
                        {
                            "institution": "OIV (International Organisation of Vine and Wine)",
                            "publication": "Vascular Trunk Diseases of the Grapevine - Guidelines for Prevention",
                            "url": "https://www.oiv.int"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Severe Tiger-Striping, Dark Purple Measle Spots on Fruit)",
                    "objective": "Prevent apoplexy (sudden vine collapse) and isolate infected vine cordon.",
                    "organic": "Mark infected vines; prune them last to prevent mechanical spread to healthy vines.",
                    "chemical": "Foliar chemical fungicides are WITHHELD for Esca.",
                    "chemical_withheld": True,
                    "chemical_withhold_reason": "Curative foliar chemical sprays are ineffective against internal wood decay fungi.",
                    "dosage_summary": "No foliar chemical fungicide indicated.",
                    "cultural": "Trunk renewal: train a healthy basal water sprout / sucker from below the canker to replace the diseased cordon. Cut away necrotic cordon wood.",
                    "spray_schedule": "Sanitation maintenance continuously.",
                    "safety": "Wear gloves and eye protection during wood surgery.",
                    "application_instructions": "Cut cordon wood until clean white vascular tissue is exposed; seal cut.",
                    "expert_consultation": "Seek NRCG viticulture consultation on trunk renewal surgery.",
                    "references": [
                        {
                            "institution": "ICAR-NRCG Pune",
                            "publication": "Grapevine Trunk Disease Remediation",
                            "url": "https://nrcgrapes.icar.gov.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (Apoplexy - Sudden Mid-Summer Vine Wilt & Berry Desiccation)",
                    "objective": "Vine removal and replanting quarantine to protect vineyard block.",
                    "organic": "Uproot collapsed vines including root crown; incinerate outside vineyard.",
                    "chemical": "Foliar chemical fungicides are WITHHELD.",
                    "chemical_withheld": True,
                    "chemical_withhold_reason": "Collapsed vines cannot be cured with chemical fungicides.",
                    "dosage_summary": "No chemical pesticide indicated.",
                    "cultural": "Do not take cuttings from this block for propagation. Solarize or rest the vine site before replanting certified clean rootstocks.",
                    "spray_schedule": "Post-removal sanitation.",
                    "safety": "Standard agricultural safety.",
                    "application_instructions": "Excise root stump completely.",
                    "expert_consultation": "Consult District Viticulturist / NRCG Pune.",
                    "references": [
                        {
                            "institution": "ICAR-NRCG Pune",
                            "publication": "Good Viticultural Practices - Replanting Clean Vines",
                            "url": "https://nrcgrapes.icar.gov.in"
                        }
                    ]
                }
            }
        },
        "Grape Leaf Blight": {
            "pathogen": "Pseudocercospora cladosporioides / Isariopsis cladosporioides (Fungus)",
            "supported_stages": ["Early", "Moderate", "Severe"],
            "stages": {
                "Early": {
                    "stage_title": "Early Stage (Small Irregular Angular Brown Leaf Spots)",
                    "objective": "Suppress early foliar blight lesions during post-harvest and monsoon growth.",
                    "organic": "Bordeaux mixture 0.5% OR Copper Oxychloride @ 2.5 g/L.",
                    "chemical": "Mancozeb 75% WP @ 2.5 g/L OR Chlorothalonil 75% WP @ 2.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Mancozeb 2.5 g/L (250 L/acre)",
                    "cultural": "Prune lower senescent leaves; maintain adequate vineyard ventilation.",
                    "spray_schedule": "Apply at 12-14 day intervals.",
                    "safety": "Standard PPE. PHI: 28 days.",
                    "application_instructions": "Spray early morning.",
                    "expert_consultation": "Consult NRCG Pune if spots coalesce rapidly.",
                    "references": [
                        {
                            "institution": "ICAR-NRCG Pune",
                            "publication": "Management of Post-Harvest Foliar Blights in Grapes",
                            "url": "https://nrcgrapes.icar.gov.in"
                        }
                    ]
                },
                "Moderate": {
                    "stage_title": "Moderate Stage (Expanding Necrotic Blight Blotches Covering >20% Leaf Blade)",
                    "objective": "Prevent premature foliar drop and protect cane maturation.",
                    "organic": "Trichoderma harzianum @ 5 g/L.",
                    "chemical": "Carbendazim 50% WP @ 1.0 g/L OR Difenoconazole 25% EC @ 0.5 ml/L OR Kresoxim-methyl @ 1.0 ml/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Difenoconazole 0.5 ml/L OR Carbendazim 1.0 g/L (250 L/acre)",
                    "cultural": "Ensure proper cane thinning on bower / Y-trellis.",
                    "spray_schedule": "Apply 2 sprays at 10-day intervals.",
                    "safety": "Wear PPE. PHI: 28 days.",
                    "application_instructions": "Ensure full canopy wetting.",
                    "expert_consultation": "Seek extension viticulturist advice.",
                    "references": [
                        {
                            "institution": "CIBRC",
                            "publication": "Registered Fungicides for Grapes",
                            "url": "http://cibrc.nic.in"
                        }
                    ]
                },
                "Severe": {
                    "stage_title": "Severe Stage (Premature Cane Defoliation & Impaired Cane Lignification)",
                    "objective": "Arrest rapid defoliation to ensure carbohydrate storage in canes for next season.",
                    "organic": "Collect and burn fallen diseased leaves.",
                    "chemical": "Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1.0 ml/L OR Pyraclostrobin 20% WG @ 1.0 g/L.",
                    "chemical_withheld": False,
                    "dosage_summary": "Azoxystrobin + Difenoconazole 1.0 ml/L (300 L/acre)",
                    "cultural": "Post-harvest micronutrient spray (Zinc, Magnesium, Boron) to assist cane maturation.",
                    "spray_schedule": "Emergency application immediately.",
                    "safety": "Strict PPE compliance. PHI: 28 days.",
                    "application_instructions": "Apply 300 L/acre volume at 35 PSI.",
                    "expert_consultation": "Consult District Viticulturist.",
                    "references": [
                        {
                            "institution": "ICAR-NRCG Pune",
                            "publication": "Integrated Management of Grape Foliar Diseases",
                            "url": "https://nrcgrapes.icar.gov.in"
                        }
                    ]
                }
            }
        },
        "Grape Healthy": {
            "pathogen": "None (Healthy Foliage)",
            "supported_stages": ["Healthy"],
            "stages": {
                "Healthy": {
                    "stage_title": "Healthy Foliage (Lush Green Canopy - Prophylactic Vineyard Management)",
                    "objective": "Maintain optimal canopy microclimate, berry sugar accumulation (Brix), and cluster hygiene.",
                    "organic": "Dormant cane wash with lime sulfur (1-2%); preventive Trichoderma drenching in root zone.",
                    "chemical": "Synthetic chemical fungicides are WITHHELD for healthy foliage.",
                    "chemical_withheld": True,
                    "chemical_withhold_reason": "Foliage is healthy. Synthetic chemical fungicides are not indicated.",
                    "dosage_summary": "No chemical pesticide indicated. Prophylactic sulfur 80% WDG @ 2.0 g/L may be used as powdery mildew shield if weather turns warm and dry.",
                    "cultural": "Canopy shoot positioning on Y-trellis or bower system, clean vine trunks, balanced drip fertigation.",
                    "spray_schedule": "Weekly vineyard scouting.",
                    "safety": "Standard viticultural safety. No chemical hazards.",
                    "application_instructions": "Weekly scouting.",
                    "expert_consultation": "Routine monitoring.",
                    "references": [
                        {
                            "institution": "ICAR - National Research Centre for Grapes (NRCG), Pune",
                            "publication": "Good Agricultural Practices (GAP) for Indian Table and Wine Grapes",
                            "url": "https://nrcgrapes.icar.gov.in"
                        }
                    ]
                }
            }
        }
    }
}


# ── Canonical Crop Aliases Map ────────────────────────────────────────────────
CANONICAL_CROP_ALIASES: Dict[str, str] = {
    "tomato": "Tomato",
    "potato": "Potato",
    "corn": "Corn (Maize)",
    "maize": "Corn (Maize)",
    "corn (maize)": "Corn (Maize)",
    "rice": "Rice (Paddy)",
    "paddy": "Rice (Paddy)",
    "rice (paddy)": "Rice (Paddy)",
    "wheat": "Wheat",
    "bell pepper": "Bell Pepper",
    "pepper": "Bell Pepper",
    "capsicum": "Bell Pepper",
    "pepper, bell": "Bell Pepper",
    "pepper,_bell": "Bell Pepper",
    "cotton": "Cotton",
    "apple": "Apple",
    "grape": "Grape",
    "grapes": "Grape"
}


# ── Canonical Disease Normalizer Map ──────────────────────────────────────────
CANONICAL_DISEASE_LOOKUP: Dict[str, Dict[str, str]] = {
    "Tomato": {
        "early blight": "Tomato Early Blight",
        "tomato early blight": "Tomato Early Blight",
        "tomato___early_blight": "Tomato Early Blight",
        "late blight": "Tomato Late Blight",
        "tomato late blight": "Tomato Late Blight",
        "tomato___late_blight": "Tomato Late Blight",
        "bacterial spot": "Tomato Bacterial Spot",
        "tomato bacterial spot": "Tomato Bacterial Spot",
        "tomato___bacterial_spot": "Tomato Bacterial Spot",
        "septoria": "Tomato Septoria Leaf Spot",
        "septoria leaf spot": "Tomato Septoria Leaf Spot",
        "tomato septoria leaf spot": "Tomato Septoria Leaf Spot",
        "tomato___septoria_leaf_spot": "Tomato Septoria Leaf Spot",
        "leaf mold": "Tomato Leaf Mold",
        "tomato leaf mold": "Tomato Leaf Mold",
        "tomato___leaf_mold": "Tomato Leaf Mold",
        "target spot": "Tomato Target Spot",
        "tomato target spot": "Tomato Target Spot",
        "tomato___target_spot": "Tomato Target Spot",
        "yellow leaf curl": "Tomato Yellow Leaf Curl Virus",
        "yellow leaf curl virus": "Tomato Yellow Leaf Curl Virus",
        "tomato yellow leaf curl virus": "Tomato Yellow Leaf Curl Virus",
        "tomato___tomato_yellow_leaf_curl_virus": "Tomato Yellow Leaf Curl Virus",
        "mosaic virus": "Tomato Mosaic Virus",
        "tomato mosaic virus": "Tomato Mosaic Virus",
        "tomato___tomato_mosaic_virus": "Tomato Mosaic Virus",
        "spider mites": "Tomato Spider Mites (Two-Spotted Spider Mite)",
        "two-spotted spider mite": "Tomato Spider Mites (Two-Spotted Spider Mite)",
        "tomato spider mites": "Tomato Spider Mites (Two-Spotted Spider Mite)",
        "tomato___spider_mites two-spotted_spider_mite": "Tomato Spider Mites (Two-Spotted Spider Mite)",
        "healthy": "Tomato Healthy",
        "tomato healthy": "Tomato Healthy",
        "tomato___healthy": "Tomato Healthy"
    },
    "Potato": {
        "early blight": "Potato Early Blight",
        "potato early blight": "Potato Early Blight",
        "potato___early_blight": "Potato Early Blight",
        "late blight": "Potato Late Blight",
        "potato late blight": "Potato Late Blight",
        "potato___late_blight": "Potato Late Blight",
        "healthy": "Potato Healthy",
        "potato healthy": "Potato Healthy",
        "potato___healthy": "Potato Healthy"
    },
    "Corn (Maize)": {
        "common rust": "Corn Common Rust",
        "corn common rust": "Corn Common Rust",
        "corn_(maize)___common_rust_": "Corn Common Rust",
        "northern leaf blight": "Corn Northern Leaf Blight",
        "corn northern leaf blight": "Corn Northern Leaf Blight",
        "corn_(maize)___northern_leaf_blight": "Corn Northern Leaf Blight",
        "gray leaf spot": "Corn Gray Leaf Spot",
        "corn gray leaf spot": "Corn Gray Leaf Spot",
        "cercospora leaf spot": "Corn Gray Leaf Spot",
        "corn_(maize)___cercospora_leaf_spot gray_leaf_spot": "Corn Gray Leaf Spot",
        "healthy": "Corn Healthy",
        "corn healthy": "Corn Healthy",
        "corn_(maize)___healthy": "Corn Healthy"
    },
    "Rice (Paddy)": {
        "blast": "Rice Blast",
        "rice blast": "Rice Blast",
        "bacterial leaf blight": "Rice Bacterial Leaf Blight",
        "rice bacterial leaf blight": "Rice Bacterial Leaf Blight",
        "healthy": "Rice Healthy",
        "rice healthy": "Rice Healthy"
    },
    "Wheat": {
        "stripe rust": "Wheat Stripe Rust",
        "yellow rust": "Wheat Stripe Rust",
        "wheat stripe rust": "Wheat Stripe Rust",
        "leaf rust": "Wheat Leaf Rust",
        "brown rust": "Wheat Leaf Rust",
        "wheat leaf rust": "Wheat Leaf Rust",
        "healthy": "Wheat Healthy",
        "wheat healthy": "Wheat Healthy"
    },
    "Bell Pepper": {
        "bacterial spot": "Pepper Bacterial Spot",
        "pepper bacterial spot": "Pepper Bacterial Spot",
        "pepper,_bell___bacterial_spot": "Pepper Bacterial Spot",
        "healthy": "Pepper Healthy",
        "pepper healthy": "Pepper Healthy",
        "pepper,_bell___healthy": "Pepper Healthy"
    },
    "Cotton": {
        "bacterial blight": "Cotton Bacterial Blight",
        "angular leaf spot": "Cotton Bacterial Blight",
        "cotton bacterial blight": "Cotton Bacterial Blight",
        "alternaria leaf spot": "Cotton Alternaria Leaf Spot",
        "alternaria": "Cotton Alternaria Leaf Spot",
        "cotton alternaria leaf spot": "Cotton Alternaria Leaf Spot",
        "healthy": "Cotton Healthy",
        "cotton healthy": "Cotton Healthy"
    },
    "Apple": {
        "apple scab": "Apple Scab",
        "scab": "Apple Scab",
        "apple___apple_scab": "Apple Scab",
        "black rot": "Apple Black Rot",
        "apple black rot": "Apple Black Rot",
        "apple___black_rot": "Apple Black Rot",
        "cedar apple rust": "Cedar Apple Rust",
        "rust": "Cedar Apple Rust",
        "apple___cedar_apple_rust": "Cedar Apple Rust",
        "healthy": "Apple Healthy",
        "apple healthy": "Apple Healthy",
        "apple___healthy": "Apple Healthy"
    },
    "Grape": {
        "downy mildew": "Grape Downy Mildew",
        "grape downy mildew": "Grape Downy Mildew",
        "black rot": "Grape Black Rot",
        "grape black rot": "Grape Black Rot",
        "grape___black_rot": "Grape Black Rot",
        "esca": "Grape Esca (Black Measles)",
        "black measles": "Grape Esca (Black Measles)",
        "grape esca": "Grape Esca (Black Measles)",
        "grape___esca_(black_measles)": "Grape Esca (Black Measles)",
        "leaf blight": "Grape Leaf Blight",
        "grape leaf blight": "Grape Leaf Blight",
        "grape___leaf_blight_(isariopsis_leaf_spot)": "Grape Leaf Blight",
        "healthy": "Grape Healthy",
        "grape healthy": "Grape Healthy",
        "grape___healthy": "Grape Healthy"
    }
}


def normalize_crop_name(raw_crop: Optional[str]) -> Optional[str]:
    """
    Normalizes a crop name using strict lookup to prevent substring false-matches.
    (e.g., 'Pineapple' must NOT match 'Apple').
    """
    if not raw_crop or not str(raw_crop).strip():
        return None
    cleaned = str(raw_crop).strip().lower()
    return CANONICAL_CROP_ALIASES.get(cleaned, None)


def normalize_disease_name(canonical_crop: str, raw_disease: Optional[str]) -> Optional[str]:
    """
    Resolves the canonical disease name for a verified crop.
    """
    if not canonical_crop or not raw_disease or not str(raw_disease).strip():
        return None
    crop_diseases = CANONICAL_DISEASE_LOOKUP.get(canonical_crop, {})
    cleaned = str(raw_disease).strip().lower()
    
    # Direct match
    if cleaned in crop_diseases:
        return crop_diseases[cleaned]
    
    # Substring match within the same crop's valid diseases
    for alias_key, canonical_name in crop_diseases.items():
        if alias_key in cleaned or cleaned in alias_key:
            return canonical_name
            
    return None


def normalize_severity_stage(raw_severity: Any) -> str:
    """
    Normalizes severity or damage percentage into one of the 4 canonical stages:
    'Early', 'Moderate', 'Severe', or 'Healthy'.
    """
    if raw_severity is None:
        return "Moderate"
    
    # If a numeric percentage was passed
    try:
        val = float(raw_severity)
        if val <= 0.0:
            return "Healthy"
        elif val < 15.0:
            return "Early"
        elif val < 35.0:
            return "Moderate"
        else:
            return "Severe"
    except (ValueError, TypeError):
        pass
    
    s_str = str(raw_severity).strip().capitalize()
    if "Early" in s_str or "Minimal" in s_str or "Low" in s_str or "Incipient" in s_str:
        return "Early"
    elif "Severe" in s_str or "Critical" in s_str or "High" in s_str:
        return "Severe"
    elif "Healthy" in s_str or "Prophylactic" in s_str or "None" in s_str:
        return "Healthy"
    elif "Mod" in s_str or "Medium" in s_str:
        return "Moderate"
    
    return "Moderate"
