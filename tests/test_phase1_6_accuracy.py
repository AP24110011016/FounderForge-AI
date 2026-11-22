"""Phase 1.6: Intelligence Accuracy and Evidence Validation Test Suite.

Validates:
1. Classification confidence calibration & uncertainty status.
2. Specialized industry recognition (all 8 target ideas accurately categorized).
3. Guardrails: needs_review never appears as verified; zero domain matches flagged.
4. Conflicting evidence detection & selection rationale explanation.
5. Market evidence validation: real source name, valid publication year, portal URL, assumptions.
6. Financial scenario & FormulaEngine consistency (unit economics, milestones, stress tests).
7. Full report regression across MealMate, ReVolt, FarmBridge, PayTrack, ArenaPlay, and the 8 specialized ideas.
"""
from typing import Any
import pytest

from app.services.classification_engine import classify_startup_idea
from app.services.financial_engine import build_forecast, calculate_financial_metrics
from app.services.formula_engine import FormulaEngine
from app.services.market_research import build_market
from app.services.report_generator import generate_report
from app.services.stress_test_engine import run_startup_stress_test
from app.services.validator import determine_feasibility_status, score_idea


# ==============================================================================
# SECTION 1: SPECIALIZED INDUSTRY RECOGNITION (8 TEST IDEAS)
# ==============================================================================

SPECIALIZED_TEST_IDEAS = [
    {
        "key": "drone_pipeline",
        "title": "Drone-based thermal pipeline inspection software.",
        "description": "Drone-based thermal pipeline inspection software for oil, gas and utility infrastructure.",
        "industry": "SaaS",
        "expected_sub_industry": "Drone Inspection & Infrastructure Analytics Software",
        "expected_business_model": "B2B SaaS (Software-as-a-Service)",
        "expected_target_customer": "Oil & Gas Pipeline Operators, Utility Grids & Critical Infrastructure Asset Managers",
    },
    {
        "key": "legaltech_patent",
        "title": "AI patent prior-art search and legal compliance software.",
        "description": "AI patent prior-art search and legal compliance software for IP attorneys and corporate patent agents.",
        "industry": "AI",
        "expected_sub_industry": "LegalTech & Patent Prior-Art Intelligence Software",
        "expected_business_model": "B2B SaaS (Software-as-a-Service)",
        "expected_target_customer": "Patent Law Firms, In-House Corporate IP Counsel & R&D Innovation Centers",
    },
    {
        "key": "construction_machinery",
        "title": "Heavy construction machinery rental marketplace.",
        "description": "Heavy construction machinery rental marketplace connecting infrastructure contractors with excavators and cranes.",
        "industry": "Marketplace",
        "expected_sub_industry": "Heavy Construction Equipment Rental & Machinery Marketplace",
        "expected_business_model": "Two-Sided Marketplace (Commission / Rental Take-Rate)",
        "expected_target_customer": "Infrastructure Contractors, Civil Engineering Firms & Heavy Machinery Fleet Owners",
    },
    {
        "key": "hydroponic_farming",
        "title": "Urban rooftop hydroponic farming.",
        "description": "Urban rooftop hydroponic farming producing fresh pesticide-free leafy greens and microgreens for restaurants.",
        "industry": "AgriTech",
        "expected_sub_industry": "Urban Hydroponic & Vertical Indoor Farming",
        "expected_business_model": "D2C / B2B Fresh Produce Supply (Subscription & Wholesale)",
        "expected_target_customer": "Gourmet Restaurants, Premium Urban Households & High-End Specialty Retailers",
    },
    {
        "key": "expense_saas",
        "title": "AI-powered expense management SaaS.",
        "description": "AI-powered expense management SaaS for freelancers and small businesses.",
        "industry": "FinTech",
        "expected_sub_industry": "Expense Management & Cash-Flow Analytics Software",
        "expected_business_model": "B2B SaaS (Software-as-a-Service)",
        "expected_target_customer": "Freelancers and Small Businesses",
    },
    {
        "key": "produce_marketplace",
        "title": "Agricultural produce procurement marketplace.",
        "description": "Agricultural produce procurement marketplace connecting commercial buyers directly with farm producer organizations.",
        "industry": "AgriTech",
        "expected_sub_industry": "Agricultural Produce Marketplace & Procurement",
        "expected_business_model": "B2B Agricultural Marketplace (Transaction Commission)",
        "expected_target_customer": "Farmers, Restaurants, Retailers and Commercial Produce Buyers",
    },
    {
        "key": "ev_battery",
        "title": "EV battery reuse marketplace.",
        "description": "EV battery reuse marketplace connecting commercial fleets with battery recyclers and energy storage integrators.",
        "industry": "EV & Clean Energy",
        "expected_sub_industry": "EV Battery Reuse & Second-Life Energy Storage Marketplace",
        "expected_business_model": "Two-Sided Marketplace (Commission / Transaction-Based)",
        "expected_target_customer": "EV Fleet Operators, Battery Recyclers, Renewable Energy Storage Developers & Battery Repurposers",
    },
    {
        "key": "biotech_diagnostics",
        "title": "Biotech diagnostic-kit licensing.",
        "description": "Biotech diagnostic-kit licensing providing molecular pathogen assays to accredited clinical pathology labs.",
        "industry": "Healthcare",
        "expected_sub_industry": "Molecular Diagnostics & Rapid Assays",
        "expected_business_model": "Proprietary IP Licensing & Diagnostic Reagent Kit Supply",
        "expected_target_customer": "Diagnostic Laboratory Chains, Hospitals & Infectious Disease Research Centers",
    },
]


def test_specialized_industry_recognition_all_eight_ideas():
    """Verify each of the 8 specialized business ideas is accurately recognized without generic fallbacks."""
    for item in SPECIALIZED_TEST_IDEAS:
        res = classify_startup_idea(
            item["description"],
            user_title=item["title"],
            user_industry=item["industry"],
        )
        assert res["sub_industry"] == item["expected_sub_industry"], (
            f"Expected sub-industry {item['expected_sub_industry']} for {item['title']}, got {res['sub_industry']}"
        )
        assert res["business_model"] == item["expected_business_model"], (
            f"Expected business model {item['expected_business_model']} for {item['title']}, got {res['business_model']}"
        )
        assert res["target_customer"] == item["expected_target_customer"], (
            f"Expected target customer {item['expected_target_customer']} for {item['title']}, got {res['target_customer']}"
        )
        assert res["classification_status"] in ("classified", "tentative")
        assert res["confidence"] >= 0.70
        assert "Unspecified" not in res["target_customer"]
        assert "Unspecified" not in res["business_model"]


def test_unseen_specialized_ideas_require_review_without_founder_guidance():
    """When specialized ideas are submitted without founder-selected industry, they must require review."""
    novel_unseen = [
        ("Urban rooftop vertical hydroponic microgreens farm selling subscriptions to local restaurants.", "GreenRoof Farms"),
        ("Drone-based thermal pipeline inspection SaaS for cross-country gas pipelines.", "AeroThermal"),
        ("AI automated patent prior art search & filing compliance tool for IP law firms.", "PatentMind"),
        ("Peer-to-peer heavy construction excavator and crane rental marketplace with operator matching.", "HeavyMatch"),
    ]
    for text, title in novel_unseen:
        res = classify_startup_idea(text, title)
        assert res["classification_status"] == "needs_review"
        assert res["confidence"] < 0.60
        assert res["confidence_label"] == "Low / Uncertain"


# ==============================================================================
# SECTION 2: CONFIDENCE CALIBRATION & GUARDRAILS
# ==============================================================================

def test_needs_review_classification_never_appears_verified_in_validation():
    """A classification marked needs_review must never receive 'Feasible with current resources' or 'Strong Feasibility'."""
    unverified_idea = {
        "title": "Mystery Venture",
        "description": "A thing for people.",
        "industry": "Other",
        "budget_amount": 1000000.0,
        "monthly_costs": 25000.0,
        "interviews_done": 20,
        "paying_customers": 50,
        "classification_status": "needs_review",
    }
    status = determine_feasibility_status(85, unverified_idea)
    assert status == "Requires Validation"

    score_result = score_idea(unverified_idea, [])
    assert score_result["feasibility_status"] == "Requires Validation"
    assert "Strong Feasibility" not in score_result["verdict"]
    assert "Under Review" in score_result["verdict"]
    assert score_result["confidence_level"] == "Initial Hypothesis"


def test_zero_domain_matches_guardrail():
    """Zero domain matches must never create an apparently reliable classification or fabricate personas."""
    res = classify_startup_idea(
        "We are building something truly revolutionary for everyone across the entire planet.",
        user_title="OmniWorld",
    )
    assert res["classification_status"] == "needs_review"
    assert res["confidence"] <= 0.50
    assert res["confidence_label"] == "Low / Uncertain"
    assert "Unspecified" in res["target_customer"]
    assert "Unspecified" in res["business_model"]
    assert res["classification_evidence"]["taxonomy_keyword_hits"] == 0


def test_conflicting_evidence_and_rationale_explanation():
    """Category mismatches and competing signals must be explicitly listed in conflicting_evidence."""
    res = classify_startup_idea(
        "Selling fresh fruits and vegetables online with 15-minute delivery to urban households.",
        user_title="SpeedFruit",
        user_industry="Cybersecurity",
    )
    assert res["is_category_mismatched"] is True
    assert res["classification_status"] == "needs_review"
    conflicts = res["classification_evidence"]["conflicting_evidence"]
    assert len(conflicts) >= 1
    assert any("Cybersecurity" in c and "FoodTech" in c for c in conflicts)
    assert res["classification_rationale"]


# ==============================================================================
# SECTION 3: MARKET EVIDENCE VALIDATION & SOURCE REALISM
# ==============================================================================

def test_market_evidence_provenance_and_publication_years():
    """TAM, SAM, SOM estimates must have exact integer publication years, real sources, URLs, and assumptions."""
    test_cases = [
        {"title": "AeroThermal", "industry": "SaaS", "description": "Drone-based thermal pipeline inspection software.", "city": "Ahmedabad"},
        {"title": "PatentMind", "industry": "AI", "description": "AI patent prior-art search and legal compliance software.", "city": "Bangalore"},
        {"title": "HeavyMatch", "industry": "Marketplace", "description": "Heavy construction machinery rental marketplace.", "city": "Chennai"},
        {"title": "GreenRoof", "industry": "AgriTech", "description": "Urban rooftop hydroponic farming.", "city": "Pune"},
        {"title": "SpendFlow", "industry": "FinTech", "description": "AI-powered expense management SaaS.", "city": "Mumbai"},
        {"title": "KisanMandi", "industry": "AgriTech", "description": "Agricultural produce procurement marketplace.", "city": "Nashik"},
        {"title": "VoltCycle", "industry": "EV & Clean Energy", "description": "EV battery reuse marketplace.", "city": "Delhi"},
        {"title": "BioAssay", "industry": "Healthcare", "description": "Biotech diagnostic-kit licensing.", "city": "Hyderabad"},
    ]

    for tc in test_cases:
        res = classify_startup_idea(tc["description"], user_title=tc["title"], user_industry=tc["industry"])
        idea_dict = {**tc, "classification": res}
        market = build_market(idea_dict)
        tss = market["tam_sam_som"]

        # Strict mathematical enforcement
        assert tss["som"]["value"] <= tss["sam"]["value"] <= tss["tam"]["value"]

        # Metadata provenance
        for scope_key in ("tam", "sam", "som"):
            scope_dict = tss[scope_key]
            assert isinstance(scope_dict["publication_year"], int), f"publication_year not int in {scope_key} for {tc['title']}"
            assert scope_dict["publication_year"] in (2023, 2024), f"publication_year {scope_dict['publication_year']} not valid for {tc['title']}"
            assert scope_dict["reference_year"] == "2024–2026"
            assert scope_dict["source_name"]
            assert scope_dict["source_url"] and scope_dict["source_url"].startswith("http")
            assert scope_dict["estimate_type"] == "MODEL_ESTIMATE"
            assert len(scope_dict["founder_assumptions"]) >= 1
            assert len(scope_dict["model_assumptions"]) >= 1
            assert scope_dict["limitations"]


# ==============================================================================
# SECTION 4: FINANCIAL SCENARIO & FORMULA ENGINE DELEGATION
# ==============================================================================

def test_financial_engine_scenario_projections_consistency():
    """Scenario forecasts (M1-M12, M24, M36) must delegate to authoritative formulas and maintain operating profit."""
    idea = {
        "title": "AeroThermal",
        "industry": "SaaS",
        "sub_industry": "Drone Inspection & Infrastructure Analytics Software",
        "business_model": "B2B SaaS (Software-as-a-Service)",
        "city": "Ahmedabad",
        "budget_amount": 750000.0,
        "customers": 10,
        "revenue_per_order": 45000.0,
    }
    forecast = build_forecast(idea)
    scenarios = forecast["scenarios"]

    for name in ("conservative", "expected", "optimistic"):
        sc = scenarios[name]
        proj = sc["projection"]
        assert len(proj) == 12

        # Check operating profit in M6 and M12 matches trajectory
        m6 = sc["milestone_6m"]
        m12 = sc["milestone_12m"]
        assert m6["operating_profit"] == proj[5]["operating_profit"]
        assert m12["operating_profit"] == proj[11]["operating_profit"]
        assert sc["milestone_24m"]["revenue"] > m12["revenue"]
        assert sc["milestone_36m"]["revenue"] > sc["milestone_24m"]["revenue"]


def test_stress_test_engine_delegates_to_formula_engine():
    """Stress test simulations must compute runway, net burn, and break-even consistently."""
    idea = {
        "title": "PatentMind",
        "industry": "AI",
        "city": "Bangalore",
        "budget_amount": 500000.0,
        "customers": 15,
        "revenue_per_order": 25000.0,
    }
    forecast = build_forecast(idea)
    classification = classify_startup_idea(idea["title"], user_industry=idea["industry"])
    stress = run_startup_stress_test(forecast, classification, idea)

    assert "macro_scenarios" in stress
    assert len(stress["macro_scenarios"]) == 4

    for sc in stress["macro_scenarios"]:
        m = sc["metrics"]
        assert m["monthly_gross_revenue"] > 0
        assert m["gross_profit"] == round(m["monthly_gross_revenue"] - (m["monthly_gross_revenue"] * (forecast["unit_economics"]["cogs_rate_pct"] / 100.0)), 2)
        assert isinstance(sc["cash_runway_months"], (int, float))


# ==============================================================================
# SECTION 5: COMPLETE REPORT REGRESSION (13 STARTUPS)
# ==============================================================================

REPORT_REGRESSION_IDEAS = [
    {"title": "MealMate", "industry": "Food & Beverage", "description": "Daily home-cooked meal subscription delivery for corporate workers in Bangalore.", "city": "Bangalore", "budget_amount": 350000.0},
    {"title": "ReVolt Exchange", "industry": "EV & Clean Energy", "description": "Second-life EV battery reuse and resale marketplace connecting fleet operators with recyclers.", "city": "Delhi", "budget_amount": 500000.0},
    {"title": "FarmBridge AI", "industry": "AgriTech", "description": "On-demand agricultural machinery and tractor sharing marketplace for marginal farmers.", "city": "Pune", "budget_amount": 400000.0},
    {"title": "PayTrack AI", "industry": "FinTech", "description": "Small business invoice and expense tracking SaaS for retail merchants and freelancers.", "city": "Hyderabad", "budget_amount": 300000.0},
    {"title": "ArenaPlay", "industry": "Entertainment", "description": "Multiplayer mobile esports game with battle passes and in-game cosmetics.", "city": "Mumbai", "budget_amount": 600000.0},
    {"title": "AeroThermal Inspection", "industry": "SaaS", "description": "Drone-based thermal pipeline inspection software for oil, gas and utility infrastructure monitoring.", "city": "Ahmedabad", "budget_amount": 750000.0},
    {"title": "PatentMind AI", "industry": "AI", "description": "AI patent prior-art search and legal compliance software for IP attorneys and corporate patent agents.", "city": "Bangalore", "budget_amount": 500000.0},
    {"title": "HeavyMatch", "industry": "Marketplace", "description": "Heavy construction machinery rental marketplace connecting infrastructure contractors with excavators and cranes.", "city": "Chennai", "budget_amount": 800000.0},
    {"title": "GreenRoof Urban Farms", "industry": "AgriTech", "description": "Urban rooftop hydroponic farming producing fresh pesticide-free microgreens and salad vegetables for restaurants.", "city": "Bangalore", "budget_amount": 450000.0},
    {"title": "SpendFlow SaaS", "industry": "FinTech", "description": "AI-powered expense management SaaS for freelancers and small businesses.", "city": "Pune", "budget_amount": 350000.0},
    {"title": "KisanMandi", "industry": "AgriTech", "description": "Agricultural produce procurement marketplace connecting commercial buyers directly with farm producer organizations.", "city": "Nashik", "budget_amount": 400000.0},
    {"title": "VoltCycle", "industry": "EV & Clean Energy", "description": "EV battery reuse marketplace connecting commercial fleets with battery recyclers and energy storage integrators.", "city": "Delhi", "budget_amount": 500000.0},
    {"title": "BioAssay Diagnostics", "industry": "Healthcare", "description": "Biotech diagnostic-kit licensing providing molecular pathogen assays to accredited clinical pathology labs.", "city": "Hyderabad", "budget_amount": 1200000.0},
]


def test_complete_report_regression_across_thirteen_startups():
    """Generates and validates full 9-stage reports for all 13 startup concepts without contradictions."""
    for item in REPORT_REGRESSION_IDEAS:
        rep = generate_report(item)
        top = rep["top_summary"]
        fin = rep["financial"]
        val = rep["validation"]
        market = rep["market"]
        tss = market["tam_sam_som"]
        ue = fin["unit_economics"]
        init = fin["initial_investment"]

        # Top summary reconciliation
        assert top["feasibility_score"] == val["overall_score"]
        assert top["verdict"] == val["verdict"]
        assert top["monthly_revenue"] == ue["monthly_gross_revenue"]
        assert top["monthly_net_profit"] == ue["monthly_net_profit"]
        assert top["setup_capital"] == init["total_setup_capital"]
        assert top["working_capital_reserve"] == init["working_capital_reserve_3m"]
        assert isinstance(top["breakeven_units"], int)

        # Market sizing reconciliation: SOM <= SAM <= TAM
        assert tss["som"]["value"] <= tss["sam"]["value"] <= tss["tam"]["value"]

        # Financial profit hierarchy
        assert ue["gross_profit"] == round(ue["monthly_gross_revenue"] - ue["direct_cogs"], 2)
        assert ue["operating_profit"] == round(ue["gross_profit"] - fin["monthly_expenses"]["total_monthly_expenses"], 2)
        assert ue["monthly_net_profit"] == round(ue["operating_profit"] - ue["tax_provision"], 2)

        # Report markdown rendering check
        from app.services.report_generator import to_markdown
        md = to_markdown(rep)
        assert len(md) > 500
        assert item["title"] in md
