"""City Intelligence Engine for FounderForge AI 2.0.

Provides structured, documented city economic classification, demographic indicators,
cost indices (commercial rent, labor, logistics), and location suitability scoring
for startup business models without maps or GPS.
"""
from functools import lru_cache
import json
from pathlib import Path
from typing import Any

from app.core.config import settings

CITIES_FILE = settings.ROOT / "ml" / "data" / "external" / "cities_reference.json"


@lru_cache(maxsize=1)
def _load_reference() -> dict[str, Any]:
    if CITIES_FILE.exists():
        try:
            return json.loads(CITIES_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"cities": []}


def normalize_city_name(raw: str) -> str:
    if not raw:
        return ""
    # Strip common noise and split city/state/country if user passed comma-separated
    first_part = raw.split(",")[0].strip().lower()
    return first_part


def get_city_profile(city: str, state: str = "", country: str = "") -> dict[str, Any]:
    """Retrieves verified city profile from reference data or provides structured baseline."""
    data = _load_reference()
    norm_city = normalize_city_name(city)
    norm_country = (country or "").strip().lower()
    norm_state = (state or "").strip().lower()

    # Search in reference cities
    for item in data.get("cities", []):
        c_name = item["city"].lower()
        aliases = [a.lower() for a in item.get("aliases", [])]
        if norm_city == c_name or norm_city in aliases or c_name in norm_city:
            return {
                **item,
                "is_verified_reference": True,
                "user_input_city": city,
                "user_input_state": state or item.get("state"),
                "user_input_country": country or item.get("country"),
            }

    # If city is not in curated reference database
    is_india = norm_country in ["india", "in", "ind"] or any(
        term in norm_state for term in ["andhra", "telangana", "karnataka", "tamil", "maharashtra", "rajasthan", "up", "delhi", "bengal"]
    )
    is_western = norm_country in ["united kingdom", "uk", "great britain", "united states", "usa", "us", "canada", "germany", "australia"]

    if is_india:
        default_rent = 1.0
        default_labor = 1.0
        default_logistics = 1.0
        default_spending = "Unavailable — local purchasing-power data was not retrieved"
        currency = "INR"
    elif is_western:
        default_rent = 1.0
        default_labor = 1.0
        default_logistics = 1.0
        default_spending = "Unavailable — local purchasing-power data was not retrieved"
        currency = "GBP" if "uk" in norm_country or "kingdom" in norm_country else "USD"
    else:
        default_rent = 1.0
        default_labor = 1.0
        default_logistics = 1.0
        default_spending = "Unavailable — local purchasing-power data was not retrieved"
        currency = "USD"

    return {
        "city": city.strip() or "Unspecified Location",
        "state": state.strip() or "Unspecified State/Region",
        "country": country.strip() or ("India" if is_india else "Global"),
        "tier": "City classification unavailable — further research required",
        "classification_source": "No city reference record available",
        "classification_note": "No local census, cost, demographic, or industry-strength data was retrieved for this city.",
        "population_indicator": "Unavailable",
        "target_demographics": {},
        "spending_capacity": default_spending,
        "cost_indices": {
            "commercial_rent_index": default_rent,
            "labor_cost_index": default_labor,
            "logistics_cost_index": default_logistics,
            "marketing_cpa_index": default_rent,
        },
        "logistics_infrastructure_tier": "Unavailable",
        "tech_ecosystem_density": "Unavailable",
        "local_business_environment": "Unavailable pending local research.",
        "strong_industries": [],
        "is_verified_reference": False,
        "data_status": "UNAVAILABLE",
        "user_input_city": city,
        "user_input_state": state,
        "user_input_country": country,
    }


def analyze_city_suitability(
    city_profile: dict[str, Any],
    industry: str,
    business_model: str = "",
    target_customer: str = "",
    budget_amount: float = 200000.0,
    currency: str = "INR",
) -> dict[str, Any]:
    """Evaluates whether the selected city is suitable for the startup's specific model and budget."""
    if not city_profile.get("is_verified_reference", False):
        return {
            "city": city_profile["city"], "state": city_profile.get("state"), "country": city_profile.get("country"),
            "tier": city_profile.get("tier", "Unavailable"), "suitability_score": 50,
            "verdict": "Limited assessment — local data unavailable",
            "summary": "FounderForge does not have a verified city profile for this location. Validate local demand, costs, regulations, and competitors before relying on financial or market estimates.",
            "positive_factors": ["The location has been recorded; you can add local customer interviews and supplier quotes to replace these unknowns."],
            "challenges": ["City-specific data is unavailable; no local advantage or cost claim is being made."],
            "rent_index": None, "labor_index": None, "spending_capacity": "Unavailable",
            "logistics_tier": "Unavailable", "business_environment": "Unavailable pending local research.",
            "classification_source": city_profile.get("classification_source"), "classification_note": city_profile.get("classification_note"),
            "is_verified": False, "verified": False, "data_status": "UNAVAILABLE", "score_is_estimate": True,
        }

    tier = city_profile.get("tier", "Other / Unclassified")
    is_metro = tier in ["Metro", "Global Hub"]
    cost_indices = city_profile.get("cost_indices", {"commercial_rent_index": 0.6, "labor_cost_index": 0.6})
    rent_idx = cost_indices.get("commercial_rent_index", 0.6)
    labor_idx = cost_indices.get("labor_cost_index", 0.6)
    strong_industries = [i.lower() for i in city_profile.get("strong_industries", [])]
    ind_lower = industry.lower()

    # Calculate industry alignment
    industry_match = any(ind_lower in s or s in ind_lower for s in strong_industries)

    # Cost advantage: In Tier 2 / 3, lower costs are a huge bonus for bootstrap/low budgets
    # In Metros, high costs require high budget
    budget_in_lakhs = (budget_amount / 100_000.0) if currency == "INR" else (budget_amount / 1000.0)
    
    score = 70.0  # base
    positives = []
    challenges = []

    # 1. Industry alignment scoring
    if industry_match:
        score += 15.0
        positives.append(f"{city_profile['city']} has demonstrated commercial strength in {industry}.")
    else:
        score += 5.0
        positives.append(f"Untapped market opportunity for modern {industry} solutions in {city_profile['city']}.")

    # 2. Cost runway vs Budget
    if tier in ["Tier 2", "Tier 3", "Other / Unclassified"]:
        score += 10.0
        runway_save = round((1.0 - rent_idx) * 100)
        positives.append(
            f"Favorable unit economics: Operating and rental costs are ~{runway_save}% lower than Tier-1 metros, extending your cash runway."
        )
        if budget_in_lakhs < 5:
            positives.append("Your starting budget aligns well with local launch and operational costs.")
        challenges.append("Specialized technical talent may require remote hires or targeted campus training.")
    elif tier in ["Metro", "Global Hub"]:
        if budget_in_lakhs >= 10:
            score += 10.0
            positives.append("Deep access to institutional capital, tech talent, and high disposable income customers.")
        else:
            score -= 10.0
            challenges.append(
                f"High commercial rent and customer acquisition costs in {city_profile['city']} require disciplined cash conservation on your starting budget."
            )
        challenges.append("Intense competition from well-funded incumbents and aggressive marketing players.")

    # 3. Dynamic Category-Specific Indicators
    target_lower = (target_customer or "").lower()
    demographics = city_profile.get("target_demographics", {})
    student_density = demographics.get("student_population_density", "")
    commercial_activity = demographics.get("commercial_trading_activity", "")
    tech_adoption = demographics.get("tech_adoption_level", "")
    ecosystem = city_profile.get("tech_ecosystem_density", "")

    if any(k in target_lower or k in ind_lower for k in ["student", "college", "youth", "campus", "hostel", "education"]):
        if "high" in student_density.lower() or "university" in student_density.lower():
            score += 10.0
            positives.append(
                f"Captive target audience: {city_profile['city']} features a high student/college density ({student_density.split('(')[-1].rstrip(')')})."
            )
        else:
            challenges.append("College student base is more dispersed; focus on targeted campus partnerships.")

    elif any(k in ind_lower for k in ["agri", "tractor", "farm", "crop"]):
        if tier in ["Tier 2", "Tier 3", "Other / Unclassified"]:
            score += 10.0
            positives.append(
                f"Agrarian proximity: {city_profile['city']} is strategically located adjacent to regional agricultural mandis and farming clusters."
            )
        else:
            challenges.append("Metro launch requires operating through peri-urban farmer networks and regional mandi transit.")

    elif any(k in ind_lower for k in ["retail", "pos", "kirana", "supermarket", "inventory"]):
        if "high" in commercial_activity.lower():
            score += 10.0
            positives.append(
                f"Dense commercial footprint: {city_profile['city']} boasts active retail trading hubs with high shopkeeper density."
            )
        else:
            positives.append(f"Independent retailers in {city_profile['city']} have urgent need for inventory automation.")

    elif any(k in ind_lower for k in ["manufacturing", "cnc", "industrial", "hardware"]):
        if tier in ["Tier 1", "Tier 2", "Metro"]:
            score += 8.0
            positives.append(
                f"Industrial ecosystem: {city_profile['city']} offers access to automotive vendors, machine tool suppliers, and industrial power infrastructure."
            )
        else:
            challenges.append("Access to specialized precision tooling calibration and testing rigs may require inter-city transit.")

    elif any(k in ind_lower for k in ["solar", "cleantech"]):
        score += 8.0
        positives.append(
            f"Favorable commercial tariff delta: Commercial and industrial electricity rates in {city_profile['city']} offer a strong payback for rooftop solar."
        )

    elif any(k in ind_lower for k in ["logistics", "courier", "fleet", "last mile"]):
        logistics_infra = city_profile.get("logistics_infrastructure_tier", "Established")
        if "established" in logistics_infra.lower() or "major" in logistics_infra.lower():
            score += 8.0
            positives.append(f"Strong freight connectivity: {city_profile['city']} is an established logistics crossroads with highway junction connectivity.")

    elif any(k in ind_lower for k in ["travel", "tour", "tourism", "heritage"]):
        positives.append(f"Experiential tourism demand: {city_profile['city']} possesses cultural/business visitor traffic ripe for curated local tours.")

    elif any(k in ind_lower for k in ["health", "clinic", "doctor"]):
        if tier in ["Metro", "Tier 1", "Tier 2"]:
            score += 8.0
            positives.append(f"Healthcare provider density: {city_profile['city']} features a high concentration of private standalone outpatient clinics and polyclinics.")

    elif any(k in ind_lower for k in ["cybersecurity", "saas"]):
        if "mature" in ecosystem.lower() or "established" in ecosystem.lower() or is_metro:
            score += 8.0
            positives.append(f"Tech talent corridor: {city_profile['city']} provides ready access to full-stack engineers and cloud security practitioners.")
        else:
            positives.append(f"Distributed cloud SaaS: Software operations in {city_profile['city']} leverage lower overhead while serving global buyers digitally.")

    # Clamp score
    final_score = int(max(35, min(95, round(score))))

    if final_score >= 80:
        verdict = "Highly Favorable Location"
        summary = f"{city_profile['city']} offers strong demographic demand and operating advantages for your {industry} venture."
    elif final_score >= 60:
        verdict = "Viable with Targeted Positioning"
        summary = f"{city_profile['city']} provides a solid launchpad, provided you tailor customer acquisition to local channels."
    else:
        verdict = "Challenging Local Dynamics"
        summary = f"Launching in {city_profile['city']} will require tight cost controls and careful differentiation."

    return {
        "city": city_profile["city"],
        "state": city_profile.get("state"),
        "country": city_profile.get("country"),
        "tier": tier,
        "suitability_score": final_score,
        "verdict": verdict,
        "summary": summary,
        "positive_factors": positives,
        "challenges": challenges,
        "rent_index": rent_idx,
        "labor_index": labor_idx,
        "spending_capacity": city_profile.get("spending_capacity", "Moderate"),
        "logistics_tier": city_profile.get("logistics_infrastructure_tier", "Established"),
        "business_environment": city_profile.get("local_business_environment", ""),
        "classification_source": city_profile.get("classification_source"),
        "classification_note": city_profile.get("classification_note"),
        "is_verified": city_profile.get("is_verified_reference", False),
        "verified": city_profile.get("is_verified_reference", False),
        "data_status": "REFERENCE_BASELINE",
        "score_is_estimate": False,
    }
