"""
Agricultural Treatment & Integrated Pest Management (IPM) Advisory Service
===========================================================================
- Provides verified agronomic and pathological treatment recommendations
  strictly for validated crop and disease combinations.
- Protects crop safety by withholding synthetic chemical recommendations whenever:
  * The crop or disease is unverified or unsupported.
  * The disease is viral (e.g. Tomato Yellow Leaf Curl Virus, Tomato Mosaic Virus)
    which cannot be cured by chemical fungicides/antibiotics.
  * The disorder is an internal vascular wood decay (e.g. Grape Esca) where foliar
    chemicals are ineffective.
  * The foliage is classified as healthy (no chemical fungicides indicated).
- Cites authoritative agricultural research sources (ICAR-IIHR, ICAR-CPRI,
  ICAR-NRRI, ICAR-IIMR, ICAR-CICR, ICAR-NRCG, ICAR-IIWBR, Dr. YSP UHF Solan, PAU, CIBRC).
- Synchronizes with SQLite treatment_recommendations table.
- Does not present AI heuristics as guaranteed cures.
"""

import json
from typing import Dict, Any, Optional
from database.db import db
from services.treatment_knowledge_base import (
    TREATMENT_DATABASE,
    normalize_crop_name,
    normalize_disease_name,
    normalize_severity_stage,
)
from services.expert_service import expert_service


class TreatmentService:
    """
    Agricultural Treatment & Integrated Pest Management (IPM) Advisory Service
    """

    def __init__(self):
        self._ensure_database_records_seeded()

    def _ensure_database_records_seeded(self):
        """Ensures verified treatment records are synchronized in the SQLite database."""
        try:
            row = db.execute_query("SELECT COUNT(*) as count FROM treatment_recommendations")
            count = row[0]["count"] if row else 0
            if count < 10:
                # Seed verified records from knowledge base into SQLite
                for crop, diseases in TREATMENT_DATABASE.items():
                    for dis_name, dis_info in diseases.items():
                        for stage_key, stage_info in dis_info["stages"].items():
                            db.execute_query(
                                """INSERT INTO treatment_recommendations 
                                   (crop_name, disease_name, severity_level, organic_treatment, 
                                    chemical_treatment, preventive_measures, safety_precautions, 
                                    application_schedule) 
                                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                                (
                                    crop,
                                    dis_name,
                                    stage_key,
                                    stage_info.get("organic", ""),
                                    stage_info.get("chemical", ""),
                                    stage_info.get("cultural", ""),
                                    stage_info.get("safety", ""),
                                    stage_info.get("spray_schedule", "")
                                ),
                                commit=True
                            )
        except Exception as e:
            # Non-blocking database notice
            pass

    def get_full_recommendation(
        self,
        crop_name: Optional[str],
        disease_name: Optional[str],
        severity: Any = "Moderate",
        language: str = "en"
    ) -> Dict[str, Any]:
        """
        Retrieves a detailed IPM treatment plan tailored to crop, disease, and severity.
        Returns explicit unverified notices without synthetic chemical inventions
        if inputs are invalid or unsupported.
        """
        raw_crop = str(crop_name).strip() if crop_name else ""
        raw_disease = str(disease_name).strip() if disease_name else ""

        # 1. Validate Crop
        canonical_crop = normalize_crop_name(raw_crop)
        if not canonical_crop:
            return self._build_unverified_crop_response(raw_crop, raw_disease, severity, language)

        # 2. Validate Disease
        canonical_disease = normalize_disease_name(canonical_crop, raw_disease)
        if not canonical_disease:
            return self._build_unverified_disease_response(canonical_crop, raw_disease, severity, language)

        # 3. Validate Severity Stage
        stage_key = normalize_severity_stage(severity)

        # 4. Fetch Verified Treatment Entry
        crop_data = TREATMENT_DATABASE.get(canonical_crop, {})
        disease_data = crop_data.get(canonical_disease, {})
        stages_data = disease_data.get("stages", {})

        # Stage fallback if specific stage not defined
        stage_info = stages_data.get(stage_key)
        stage_adjusted = False
        if not stage_info:
            stage_info = stages_data.get("Moderate") or list(stages_data.values())[0]
            stage_adjusted = True

        expert = expert_service.get_expert_for_crop(canonical_crop)
        is_chemical_withheld = bool(stage_info.get("chemical_withheld", False))
        withhold_reason = stage_info.get("chemical_withhold_reason", "")

        organic_text = stage_info.get(
            "organic",
            "Consult local agricultural university extension (KVK) for non-chemical practices."
        )
        chemical_text = stage_info.get(
            "chemical",
            "No synthetic chemical indicated."
        )
        preventive_text = stage_info.get(
            "cultural",
            "Ensure proper crop spacing, field drainage, and sanitize pruning tools."
        )
        safety_text = stage_info.get(
            "safety",
            "Wear standard PPE (mask, gloves, boots). Follow registered product labels."
        )
        schedule_text = stage_info.get(
            "spray_schedule",
            "Scout crop weekly."
        )
        dosage_text = stage_info.get(
            "dosage_summary",
            "Follow registered pesticide label directions."
        )
        app_instructions = stage_info.get(
            "application_instructions",
            "Dilute measured agent in clean water; spray during calm early morning or late evening."
        )
        references = stage_info.get("references", [])
        expert_guidance = stage_info.get(
            "expert_consultation",
            "Consult an authorized agricultural university extension (KVK) specialist if symptoms persist."
        )

        return {
            "success": True,
            "crop_name": canonical_crop,
            "disease_name": canonical_disease,
            "pathogen": disease_data.get("pathogen", "Plant Pathology"),
            "severity_level": stage_key,
            "stage_title": stage_info.get("stage_title", f"{stage_key} Stage Protocol"),
            "stage_adjusted": stage_adjusted,
            "is_verified": True,
            "chemical_withheld": is_chemical_withheld,
            "chemical_withhold_reason": withhold_reason if is_chemical_withheld else None,
            "language": language,
            "corroborated_expert": expert.get("name", "Agricultural Specialist"),
            "expert_institution": expert.get("institution", "State Agricultural University Extension"),
            "expert_notice": (
                f"Agronomic treatment protocol aligned with extension recommendations from "
                f"{expert.get('name', 'Plant Pathologist')} ({expert.get('institution', 'UAS')})."
            ),
            "treatment_sections": {
                "organic_biocontrol": {
                    "title": "Organic & Biological Control (Eco-Friendly)",
                    "icon": "🌿",
                    "description": organic_text
                },
                "chemical_intervention": {
                    "title": "Chemical Intervention (CIBRC Approved Formulation)",
                    "icon": "🧪",
                    "description": chemical_text,
                    "dosage": dosage_text,
                    "chemical_withheld": is_chemical_withheld
                },
                "preventive_cultural": {
                    "title": "Cultural & Preventive Measures",
                    "icon": "🛡️",
                    "description": preventive_text
                },
                "safety_precautions": {
                    "title": "Operator Safety & Application Guidelines",
                    "icon": "⚠️",
                    "description": safety_text,
                    "schedule": schedule_text
                },
                "application_guide": {
                    "title": "Mixing & Spray Application Guide",
                    "icon": "📋",
                    "instructions": app_instructions
                }
            },
            "supporting_references": references,
            "expert_consultation_guidance": expert_guidance,
            "disclaimer": (
                "Agricultural treatment advisories are decision-support guidelines based on published "
                "ICAR/University recommendations. They do not constitute guaranteed cures. Always follow "
                "registered CIBRC pesticide labels and consult local agricultural extension officers before application."
            )
        }

    def _build_unverified_crop_response(
        self,
        raw_crop: str,
        raw_disease: str,
        severity: Any,
        language: str
    ) -> Dict[str, Any]:
        """Returns safe, transparent unverified payload when an unsupported crop is requested."""
        stage_key = normalize_severity_stage(severity)
        crop_label = raw_crop if raw_crop else "Unspecified Crop"
        
        return {
            "success": True,
            "crop_name": crop_label,
            "disease_name": raw_disease if raw_disease else "Unspecified Disease",
            "pathogen": "Unknown / Unverified",
            "severity_level": stage_key,
            "stage_title": f"{stage_key} Stage (Unverified Crop)",
            "is_verified": False,
            "chemical_withheld": True,
            "chemical_withhold_reason": f"No verified crop-specific treatment record exists for '{crop_label}'.",
            "language": language,
            "corroborated_expert": "Agricultural University Extension",
            "expert_institution": "State Agricultural University / ICAR KVK",
            "expert_notice": "No verified treatment recommendation available. Consult an agricultural expert.",
            "treatment_sections": {
                "organic_biocontrol": {
                    "title": "Organic & Biological Control",
                    "icon": "🌿",
                    "description": f"No verified treatment recommendation available for '{crop_label}'. Consult an agricultural expert."
                },
                "chemical_intervention": {
                    "title": "Chemical Intervention",
                    "icon": "🧪",
                    "description": (
                        f"Chemical fungicide/bactericide recommendations are WITHHELD for crop safety. "
                        f"No verified treatment record exists for '{crop_label}'. "
                        "Do not apply synthetic chemicals without physical foliar diagnosis by a certified plant pathologist."
                    ),
                    "dosage": "Withheld for crop safety",
                    "chemical_withheld": True
                },
                "preventive_cultural": {
                    "title": "Cultural & Preventive Measures",
                    "icon": "🛡️",
                    "description": "Ensure clean field sanitation, adequate crop spacing, balanced irrigation, and scout plants weekly."
                },
                "safety_precautions": {
                    "title": "Operator Safety & Application Guidelines",
                    "icon": "⚠️",
                    "description": "Avoid chemical application without laboratory confirmation of the pathogen.",
                    "schedule": "Scout canopy weekly."
                },
                "application_guide": {
                    "title": "Mixing & Spray Application Guide",
                    "icon": "📋",
                    "instructions": "Consult local agricultural university extension before applying any treatments."
                }
            },
            "supporting_references": [],
            "expert_consultation_guidance": "Physical plant pathology laboratory inspection recommended.",
            "disclaimer": "No verified treatment recommendation available. Consult an agricultural expert."
        }

    def _build_unverified_disease_response(
        self,
        canonical_crop: str,
        raw_disease: str,
        severity: Any,
        language: str
    ) -> Dict[str, Any]:
        """Returns safe, transparent unverified payload when an unsupported disease is requested for a crop."""
        stage_key = normalize_severity_stage(severity)
        disease_label = raw_disease if raw_disease else "Unspecified Disease"
        expert = expert_service.get_expert_for_crop(canonical_crop)

        return {
            "success": True,
            "crop_name": canonical_crop,
            "disease_name": disease_label,
            "pathogen": "Unknown / Unverified",
            "severity_level": stage_key,
            "stage_title": f"{stage_key} Stage (Unverified Disease)",
            "is_verified": False,
            "chemical_withheld": True,
            "chemical_withhold_reason": f"No verified treatment record for '{disease_label}' on '{canonical_crop}'.",
            "language": language,
            "corroborated_expert": expert.get("name", "Agricultural Specialist"),
            "expert_institution": expert.get("institution", "State Agricultural University Extension"),
            "expert_notice": "No verified treatment recommendation available. Consult an agricultural expert.",
            "treatment_sections": {
                "organic_biocontrol": {
                    "title": "Organic & Biological Control",
                    "icon": "🌿",
                    "description": f"No verified organic treatment protocol available for '{disease_label}' on '{canonical_crop}'. Consult an agricultural extension specialist."
                },
                "chemical_intervention": {
                    "title": "Chemical Intervention",
                    "icon": "🧪",
                    "description": (
                        f"Chemical fungicide/bactericide recommendations are WITHHELD for crop safety. "
                        f"No verified chemical treatment record is registered for '{disease_label}' on '{canonical_crop}'. "
                        "Do not apply synthetic chemicals without visual corroboration by a local university extension specialist (UAS / KVK)."
                    ),
                    "dosage": "Withheld for crop safety",
                    "chemical_withheld": True
                },
                "preventive_cultural": {
                    "title": "Cultural & Preventive Measures",
                    "icon": "🛡️",
                    "description": "Maintain clean field sanitation, avoid overhead irrigation, and prune suspicious foliage."
                },
                "safety_precautions": {
                    "title": "Operator Safety & Application Guidelines",
                    "icon": "⚠️",
                    "description": "Avoid chemical spraying until disease identity is confirmed by an agronomist.",
                    "schedule": "Scout canopy weekly."
                },
                "application_guide": {
                    "title": "Mixing & Spray Application Guide",
                    "icon": "📋",
                    "instructions": "Consult local agricultural extension before applying any treatments."
                }
            },
            "supporting_references": [],
            "expert_consultation_guidance": f"Consult {expert.get('institution', 'KVK')} for physical confirmation of '{disease_label}'.",
            "disclaimer": "No verified treatment recommendation available. Consult an agricultural expert."
        }


treatment_service = TreatmentService()
