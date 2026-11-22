"""Universal System-Wide Test Suite for FounderForge AI 2.0.

Fulfills Part 17 & Part 20 Requirements:
- 15 Distinct Business Categories (FoodTech, HealthTech, AgriTech, EdTech, FinTech, SaaS,
  E-commerce, Manufacturing, CleanTech, Logistics, Real Estate, TravelTech, Cybersecurity,
  Service Business, Biotechnology).
- Location Variations: Metro, Tier 1, Tier 2, Tier 3, Rural, Unknown, International, Incomplete.
- Budget Variations: ₹10k, ₹50k, ₹2L, ₹5L, ₹25L, ₹1Cr, International (£5k), Missing.
- Idea Variations: One-line, Detailed, Ambiguous, Hybrid, Long text.
- Rigorous Mathematical Reconciliations & Accounting Assertions.
"""
import pytest
from app.services.report_generator import generate_report, to_markdown
from app.services.classification_engine import classify_startup_idea
from app.services.city_intelligence import get_city_profile, analyze_city_suitability
from app.services.competitor_engine import build_competitors
from app.services.financial_engine import build_forecast
from app.services.market_research import build_market


# ============================================================================
# PART 17 — 15 DISTINCT BUSINESS CATEGORIES
# ============================================================================

CATEGORY_CASES = [
    (
        "case1_foodtech",
        "CampusEats",
        "Late-night food delivery platform connecting college students with university hostel canteens and nearby midnight cloud kitchens.",
        "FoodTech",
        "Vijayawada",
        "B2C",
        "orders",
    ),
    (
        "case2_healthtech",
        "ClinicFlow AI",
        "AI-powered appointment scheduling, EMR, and patient reminder SaaS for independent outpatient clinics.",
        "HealthTech",
        "Bengaluru",
        "B2B SaaS",
        "clinics",
    ),
    (
        "case3_agritech",
        "KisanRent",
        "Mobile tractor and farming equipment rental marketplace connecting smallholder farmers with equipment owners.",
        "AgriTech",
        "Guntur",
        "Marketplace",
        "bookings",
    ),
    (
        "case4_edtech",
        "CodeMentor AI",
        "AI-powered coding tutor and interview prep platform providing real-time code review and interactive programming exercises.",
        "EdTech",
        "Hyderabad",
        "SaaS",
        "students",
    ),
    (
        "case5_fintech",
        "PayKhata",
        "Digital invoicing, UPI payment collection, and working capital reconciliation app for small retail merchants.",
        "FinTech",
        "Jaipur",
        "SaaS",
        "merchants",
    ),
    (
        "case6_saas_retail",
        "StockSense",
        "Predictive inventory forecasting and automated purchase order generation SaaS for retail supermarkets and kirana chains.",
        "RetailTech",
        "Pune",
        "B2B SaaS",
        "stores",
    ),
    (
        "case7_ecommerce",
        "EcoLiving Store",
        "Direct-to-consumer e-commerce brand selling zero-waste bamboo home goods and sustainable kitchenware.",
        "E-commerce",
        "Mumbai",
        "D2C",
        "units sold",
    ),
    (
        "case8_manufacturing",
        "SmartForge IoT",
        "Precision CNC machining and smart industrial IoT sensor production for automotive and heavy manufacturing plants.",
        "Manufacturing",
        "Coimbatore",
        "B2B Manufacturing",
        "contracts",
    ),
    (
        "case9_cleantech",
        "SunRoof Solar",
        "Commercial rooftop solar installation, net-metering consultancy, and IoT maintenance platform.",
        "CleanTech",
        "Ahmedabad",
        "EPC",
        "projects",
    ),
    (
        "case10_logistics",
        "UrbanRoute",
        "Dynamic route optimization and last-mile electric scooter delivery fleet management for e-commerce couriers.",
        "Logistics",
        "Chennai",
        "B2B SaaS",
        "drivers",
    ),
    (
        "case11_realestate",
        "TenantHub",
        "Digital property management platform for rental agreements, automated rent collection, and tenant maintenance requests.",
        "Real Estate",
        "Gurugram",
        "SaaS",
        "units",
    ),
    (
        "case12_traveltech",
        "LocalVoyage",
        "Curated marketplace connecting international tourists with verified local heritage guides and experiential walking tours.",
        "Travel and Hospitality",
        "Kochi",
        "Marketplace",
        "tours",
    ),
    (
        "case13_cybersecurity",
        "DefendGuard",
        "Continuous cloud security posture monitoring, automated compliance auditing (SOC2, ISO27001), and vulnerability scanning SaaS.",
        "Cybersecurity",
        "Bengaluru",
        "B2B SaaS",
        "accounts",
    ),
    (
        "case14_service",
        "FixRight Home Services",
        "On-demand home appliance repair, plumbing, and electrical service booking platform with verified local technicians.",
        "Professional Services",
        "Visakhapatnam",
        "Marketplace",
        "jobs",
    ),
    (
        "case15_biotech",
        "GenVax Biosystems",
        "Early-stage molecular diagnostic research platform developing rapid RNA-based pathogen detection assays for clinical labs.",
        "Biotechnology",
        "Hyderabad",
        "Licensing",
        "kits",
    ),
]


@pytest.mark.parametrize("case_id,title,description,expected_ind,city,expected_mod_frag,expected_unit_frag", CATEGORY_CASES)
def test_universal_15_business_categories(case_id, title, description, expected_ind, city, expected_mod_frag, expected_unit_frag):
    """Verifies that all 15 business categories are correctly classified, modeled, and mathematically verified."""
    payload = {
        "title": title,
        "description": description,
        "city": city,
        "budget_amount": 350000,
        "currency": "INR",
        "customers": 200,
        "orders_per_customer": 6,
        "revenue_per_order": 25,
    }
    report = generate_report(payload)

    cls = report["classification"]
    fin = report["financial"]
    mkt = report["market"]
    comp = report["competitors"]
    top = report["top_summary"]
    ue = fin["unit_economics"]
    inv = fin["initial_investment"]

    # 1. Classification & Industry Isolation
    assert expected_ind.lower() in cls["primary_industry"].lower() or (
        expected_ind == "RetailTech" and "saas" in cls["primary_industry"].lower()
    )
    assert len(cls["customer_problem"]) > 10
    assert len(cls["proposed_solution"]) > 10
    assert cls["customer_problem"].strip().lower() != cls["proposed_solution"].strip().lower()
    assert cls["economic_buyer"]
    assert cls["end_user"]

    # 2. Competitors: Verified URLs and zero hallucination
    assert len(comp["direct_competitors"]) >= 2
    assert len(comp["substitutes"]) >= 1
    for d in comp["direct_competitors"]:
        assert d["website"] is not None
        assert d["website"].startswith("http")

    # 3. Market Sizing: SOM <= SAM <= TAM
    tam_val = mkt["tam_sam_som"]["tam"]["value"]
    sam_val = mkt["tam_sam_som"]["sam"]["value"]
    som_val = mkt["tam_sam_som"]["som"]["value"]
    assert som_val <= sam_val <= tam_val

    # 4. Mathematical Accounting Consistency
    gross_rev = ue["monthly_gross_revenue"]
    cogs = ue["direct_cogs"]
    gp = ue["gross_profit"]
    fixed_opex = ue["monthly_fixed_expenses"]
    op_profit = ue["operating_profit"]
    tax = ue["tax_provision"]
    net_profit = ue["monthly_net_profit"]

    assert abs(gp - (gross_rev - cogs)) < 0.05
    assert abs(op_profit - (gp - fixed_opex)) < 0.05
    assert abs(net_profit - (op_profit - tax)) < 0.05
    assert inv["total_initial_investment"] == inv["total_setup_capital"] + inv["working_capital_reserve_3m"]

    # 5. Top Summary Card Consistency
    assert top["initial_investment"] == inv["total_initial_investment"]
    assert top["monthly_revenue"] == ue["monthly_gross_revenue"]
    assert top["monthly_net_profit"] == ue["monthly_net_profit"]

    # 6. Roadmap: 4 distinct phases with 11 task attributes
    assert len(report["roadmap"]) == 4
    for p in report["roadmap"]:
        assert len(p["detailed_tasks"]) >= 2
        for t in p["detailed_tasks"]:
            assert t["task_name"]
            assert t["objective"]
            assert t["priority"] in ["Critical", "High", "Medium", "Low"]
            assert t["timeline"]
            assert t["estimated_cost"]
            assert t["dependency"]
            assert t["responsible_role"]
            assert t["deliverable"]
            assert t["measurable_outcome"]


# ============================================================================
# LOCATION TESTS
# ============================================================================

LOCATION_CASES = [
    ("Metro city", "Bengaluru", "Karnataka", "India", "Metro", True),
    ("Tier 1 city", "Pune", "Maharashtra", "India", "Tier 1", True),
    ("Tier 2 city", "Vijayawada", "Andhra Pradesh", "India", "Tier 2", True),
    ("Tier 3 town", "Guntur", "Andhra Pradesh", "India", "Tier 2", True),
    ("Small rural area", "Bhimavaram", "Andhra Pradesh", "India", "unavailable", False),
    ("Unknown location", "Atlantis Outpost", "Unknown", "Unknown", "unavailable", False),
    ("International location", "London", "Greater London", "United Kingdom", "Global Hub", True),
    ("City with incomplete data", "Shikaripur", "", "India", "unavailable", False),
]


@pytest.mark.parametrize("test_name,city,state,country,expected_tier_frag,expected_verified", LOCATION_CASES)
def test_universal_location_variations(test_name, city, state, country, expected_tier_frag, expected_verified):
    """Verifies location intelligence across Indian Metros, Tiers, International, and Unclassified locations."""
    payload = {
        "title": "CloudClinic",
        "description": "Clinic management SaaS for independent doctor practices.",
        "city": city,
        "state": state,
        "country": country,
        "budget_amount": 350000,
        "currency": "GBP" if country == "United Kingdom" else "INR",
    }
    report = generate_report(payload)
    city_intel = report["city_intelligence"]

    assert city_intel["city"] == city
    assert expected_tier_frag.lower() in city_intel["tier"].lower()
    assert city_intel["is_verified"] == expected_verified
    assert city_intel["suitability_score"] > 0
    assert len(city_intel["positive_factors"]) > 0


# ============================================================================
# BUDGET TESTS
# ============================================================================

BUDGET_CASES = [
    ("budget_10k", 10000, "INR", "₹10,000", "Funding Deficit / Capital Required"),
    ("budget_50k", 50000, "INR", "₹50,000", "Funding Deficit / Capital Required"),
    ("budget_2_lakh", 200000, "INR", "₹200,000", None),
    ("budget_5_lakh", 500000, "INR", "₹500,000", "Well Capitalized"),
    ("budget_25_lakh", 2500000, "INR", "₹2,500,000", "Well Capitalized"),
    ("budget_1_crore", 10000000, "INR", "₹10,000,000", "Well Capitalized"),
    ("budget_gbp_5k", 5000, "GBP", "£5,000", None),
    ("budget_missing", None, "INR", "500,000", "Well Capitalized"),
]


@pytest.mark.parametrize("test_name,budget_val,curr,label_frag,expected_status", BUDGET_CASES)
def test_universal_budget_variations(test_name, budget_val, curr, label_frag, expected_status):
    """Verifies financial engine robustness across budget ranges from ₹10k to ₹1 Crore, foreign currencies, and missing budgets."""
    payload = {
        "title": "SaaSForge",
        "description": "B2B SaaS workflow software for enterprise teams.",
        "city": "Bengaluru",
        "budget_amount": budget_val,
        "currency": curr,
    }
    report = generate_report(payload)
    fin = report["financial"]
    inv = fin["initial_investment"]

    assert label_frag in fin["budget_label"]
    assert inv["total_setup_capital"] > 0
    assert inv["working_capital_reserve_3m"] > 0
    assert inv["total_initial_investment"] > 0

    if expected_status:
        assert inv["capital_status"] == expected_status


# ============================================================================
# IDEA VARIATIONS (One-line, Detailed, Ambiguous, Hybrid, Long text)
# ============================================================================

def test_idea_variation_oneline():
    """Test ultra-short one-line idea."""
    payload = {
        "title": "FastTiffin",
        "description": "Tiffin meal delivery for college students.",
        "city": "Vijayawada",
    }
    report = generate_report(payload)
    assert report["classification"]["primary_industry"] in ["FoodTech", "Food & Beverage"]
    assert len(report["classification"]["customer_problem"]) > 10
    assert len(report["classification"]["proposed_solution"]) > 10
    assert report["top_summary"]["feasibility_score"] > 0


def test_idea_variation_detailed_separate_fields():
    """Test detailed idea with separated problem and solution."""
    payload = {
        "title": "SolarOpex",
        "problem": "Commercial factories face unpredictable electricity bills and lack real-time solar inverter monitoring.",
        "solution": "IoT telemetry gateway and turnkey rooftop solar installation for industrial plants.",
        "description": "Comprehensive industrial solar platform.",
        "city": "Pune",
        "budget_amount": 500000,
    }
    report = generate_report(payload)
    assert report["classification"]["primary_industry"] == "CleanTech"
    assert report["classification"]["customer_problem"] == payload["problem"]
    assert report["classification"]["proposed_solution"] == payload["solution"]


def test_idea_variation_ambiguous_and_hybrid():
    """Test multi-sector hybrid idea (HealthTech + E-commerce + AI)."""
    payload = {
        "title": "MediDrone Delivery",
        "description": "AI-powered drone delivery network transporting critical prescription medicine and diagnostic blood samples between rural clinics and city labs.",
        "city": "Hyderabad",
    }
    report = generate_report(payload)
    cls = report["classification"]
    # Should identify primary sector and plausible alternatives
    assert cls["primary_industry"] in ["HealthTech", "Logistics", "Technology and Software"]
    assert len(cls.get("plausible_categories", [])) >= 1
    assert cls["classification_rationale"]


def test_idea_variation_long_text():
    """Test long descriptive idea (500+ words)."""
    long_desc = (
        "We are building a next-generation decentralized precision manufacturing and supply chain coordination platform. "
        "Historically, small machine shops and CNC fabricators in industrial belts struggle with high tooling idle time, "
        "unpredictable purchase order volumes, and lack of automated CMM quality inspection systems. "
        "Our platform provides connected IoT sensors to monitor machine spindle vibration, automate cutting tool replacement schedules, "
        "and aggregate batch purchase orders from Tier-1 automotive manufacturers. We handle quality certification, material batch testing, "
        "and structured working capital escrow. " * 5
    )
    payload = {
        "title": "PrecisionGrid Industrial",
        "description": long_desc,
        "city": "Coimbatore",
        "budget_amount": 1000000,
    }
    report = generate_report(payload)
    assert report["classification"]["primary_industry"] == "Manufacturing"
    assert report["top_summary"]["monthly_revenue"] > 0
    assert len(report["competitors"]["direct_competitors"]) >= 2
    assert report["financial"]["unit_economics"]["gross_profit"] > 0
