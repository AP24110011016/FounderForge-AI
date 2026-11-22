"""Comprehensive Validation Test Suite for FounderForge AI Phase 1.5
Financial and Intelligence Reliability Upgrade.

Verifies:
1. Financial Engine Authority Consolidation (formula_engine is single source of truth)
2. Classification Uncertainty Tiering (classified, tentative, needs_review)
3. Non-Invention Guardrails (no fabricated personas/models on insufficient inputs)
4. Defensible Market Intelligence (MODEL_ESTIMATE, reference_year, geography, limitations, SOM <= SAM <= TAM)
5. End-to-End Report Consistency across CanonicalProfile, TopSummary, Financial, and Market sections
6. Full regression across 7 canonical cases and 5 unseen startup descriptions
"""
import pytest
from app.services.classification_engine import classify_startup_idea
from app.services.financial_engine import (
    build_forecast,
    calculate_financial_metrics as fe_calculate_metrics,
    calculate_setup_and_working_capital,
)
from app.services.formula_engine import formula_engine
from app.services.market_research import build_market
from app.services.report_generator import generate_report
from app.services.startup_profile import build_startup_profile


# ==============================================================================
# SECTION 1: FINANCIAL ENGINE AUTHORITY CONSOLIDATION
# ==============================================================================

def test_financial_engine_delegates_to_formula_engine():
    """Verify formula_engine and financial_engine produce 100% identical results."""
    test_inputs = {
        "monthly_gross_revenue": 250000.0,
        "direct_cogs": 75000.0,
        "monthly_fixed_opex": 90000.0,
        "setup_capex": 150000.0,
        "starting_budget": 500000.0,
        "paying_units": 100,
        "price_per_unit": 2500.0,
        "reserve_months": 3,
        "currency_symbol": "₹",
    }
    from_formula = formula_engine.calculate_financial_metrics(test_inputs)
    from_financial = fe_calculate_metrics(test_inputs)
    assert from_formula == from_financial


def test_gaap_profit_hierarchy_and_zero_tax_on_loss():
    """Verify standard GAAP accounting hierarchy and strict zero tax on operating losses."""
    # Profitable business
    profit_calc = formula_engine.calculate_financial_metrics({
        "monthly_gross_revenue": 100000.0,
        "direct_cogs": 30000.0,
        "monthly_fixed_opex": 40000.0,
        "setup_capex": 100000.0,
        "starting_budget": 300000.0,
    })
    assert profit_calc["gross_profit"] == 70000.0
    assert profit_calc["operating_profit"] == 30000.0
    assert profit_calc["tax_provision"] == 7500.0  # 25% of 30,000
    assert profit_calc["monthly_net_profit"] == 22500.0
    assert profit_calc["gross_margin_pct"] == 70.0
    assert profit_calc["net_margin_pct"] == 22.5

    # Loss-making business
    loss_calc = formula_engine.calculate_financial_metrics({
        "monthly_gross_revenue": 50000.0,
        "direct_cogs": 35000.0,
        "monthly_fixed_opex": 40000.0,
        "setup_capex": 100000.0,
        "starting_budget": 300000.0,
    })
    assert loss_calc["gross_profit"] == 15000.0
    assert loss_calc["operating_profit"] == -25000.0
    assert loss_calc["tax_provision"] == 0.0  # Strict 0 tax on loss
    assert loss_calc["monthly_net_profit"] == -25000.0


def test_math_ceil_breakeven_units():
    """Break-even must round UP to the nearest integer using math.ceil."""
    # 85,000 fixed opex / 780 contribution = 108.974... -> must be 109 units
    res = formula_engine.calculate_financial_metrics({
        "monthly_fixed_opex": 85000.0,
        "price_per_unit": 1000.0,
        "variable_cost_per_unit": 220.0,
        "paying_units": 150,
    })
    assert res["breakeven_units"] == 109
    assert res["breakeven_monthly_revenue"] == 109 * 1000.0


def test_initial_investment_and_capital_surplus_deficit():
    """Verify capex + 3-month working capital reserve separation and budget delta."""
    # Surplus scenario
    surplus_res = formula_engine.calculate_financial_metrics({
        "monthly_fixed_opex": 40000.0,
        "setup_capex": 100000.0,
        "starting_budget": 300000.0,
        "reserve_months": 3,
    })
    assert surplus_res["working_capital_reserve_3m"] == 120000.0
    assert surplus_res["total_initial_investment"] == 220000.0
    assert surplus_res["capital_surplus"] == 80000.0
    assert surplus_res["capital_deficit"] == 0.0
    assert surplus_res["capital_status"] == "Well Capitalized"

    # Deficit scenario
    deficit_res = formula_engine.calculate_financial_metrics({
        "monthly_fixed_opex": 50000.0,
        "setup_capex": 200000.0,
        "starting_budget": 250000.0,
        "reserve_months": 3,
    })
    assert deficit_res["working_capital_reserve_3m"] == 150000.0
    assert deficit_res["total_initial_investment"] == 350000.0
    assert deficit_res["capital_surplus"] == 0.0
    assert deficit_res["capital_deficit"] == 100000.0
    assert deficit_res["capital_status"] == "Funding Deficit / Capital Required"


# ==============================================================================
# SECTION 2: CANONICAL TEST IDEAS CLASSIFICATION
# ==============================================================================

def test_seven_canonical_ideas_classification():
    """Verify all 7 canonical cases achieve 'classified' status with confidence >= 0.78."""
    canonical_cases = [
        ("MealMate", "Meal subscription service connecting office workers to meal providers with recurring plans.", "", "Food", "Subscription"),
        ("ReVolt Exchange", "EV battery reuse marketplace matching fleet operators and storage buyers; earns transaction commission.", "", "EV", "Marketplace"),
        ("FarmBridge AI", "Agricultural produce marketplace connecting farmers with commercial produce buyers and taking commission.", "", "Agri", "Marketplace"),
        ("PayTrack AI", "Expense management SaaS for freelancers with monthly subscriptions.", "FinTech", "FinTech", "SaaS"),
        ("BuildFlow", "Construction workflow software for contractors to manage permits, material orders and site labour.", "", "Construction", "SaaS"),
        ("ArenaPlay", "Multiplayer mobile game with cosmetic in-app purchases and battle passes.", "", "Gaming", "In-App"),
        ("GeneSense", "RNA diagnostic assay startup selling pathogen test kits to hospital laboratories.", "", "Biotech", "Licensing"),
    ]
    for title, desc, ind, expected_ind, expected_model in canonical_cases:
        cls = classify_startup_idea(desc, title, user_industry=ind)
        assert cls["classification_status"] == "classified", f"{title} expected classified, got {cls['classification_status']}"
        assert cls["confidence"] >= 0.78, f"{title} expected confidence >= 0.78, got {cls['confidence']}"
        assert cls["classification_evidence"]["taxonomy_keyword_hits"] >= 3, f"{title} expected >= 3 hits"
        assert expected_ind.lower() in cls["primary_industry"].lower()
        assert expected_model.lower() in cls["business_model"].lower() or expected_model.lower() in cls["revenue_model"].lower()


# ==============================================================================
# SECTION 3: CLASSIFICATION UNCERTAINTY & UNSEEN STARTUP DESCRIPTIONS
# ==============================================================================

def test_five_unseen_startup_descriptions():
    """Verify honesty and uncertainty handling across 5 diverse unseen startup ideas."""
    # Idea 1: Urban rooftop vertical hydroponic microgreens farm
    res1 = classify_startup_idea(
        "Urban rooftop vertical hydroponic microgreens farm selling subscriptions to local restaurants.",
        "GreenRoof Farms"
    )
    # Unfamiliar urban farming model should be flagged for review (not claimed as verified)
    assert res1["classification_status"] == "needs_review"
    assert res1["confidence"] < 0.60

    # Idea 2: Drone-based thermal pipeline inspection SaaS
    res2 = classify_startup_idea(
        "Drone-based thermal pipeline inspection SaaS for cross-country gas pipelines.",
        "AeroThermal"
    )
    assert res2["classification_status"] == "needs_review"
    assert res2["confidence"] < 0.60

    # Idea 3: AI automated patent prior art search
    res3 = classify_startup_idea(
        "AI automated patent prior art search & filing compliance tool for IP law firms.",
        "PatentMind"
    )
    assert res3["classification_status"] == "needs_review"
    assert res3["confidence"] < 0.60

    # Idea 4: Peer-to-peer heavy construction excavator rental marketplace
    res4 = classify_startup_idea(
        "Peer-to-peer heavy construction excavator and crane rental marketplace with operator matching.",
        "HeavyMatch"
    )
    assert res4["classification_status"] == "needs_review"
    assert res4["confidence"] < 0.60

    # Idea 5: Ultra-short ambiguous idea "App for people"
    res5 = classify_startup_idea("App for people", "PeopleApp")
    assert res5["classification_status"] == "needs_review"
    assert res5["confidence"] <= 0.62
    # Non-invention guardrail: must NOT invent customer personas or business models
    assert "Unspecified" in res5["target_customer"]
    assert "Unspecified" in res5["business_model"]
    assert "Unspecified" in res5["economic_buyer"]
    assert "Unspecified" in res5["end_user"]
    assert any("brief" in w.lower() for w in res5["missing_information"])


def test_tentative_classification_tier():
    """Verify tentative status for plausible category with partial/incomplete signals."""
    res = classify_startup_idea("An online shop selling bamboo kitchenware.")
    assert res["classification_status"] == "tentative"
    assert 0.60 <= res["confidence"] < 0.78
    assert res["confidence_label"] == "Tentative / Incomplete Evidence"
    assert "tentative" in res["classification_rationale"].lower()


def test_category_mismatch_triggers_needs_review():
    """Founder selects FinTech but describes a dark-store grocery quick-commerce platform."""
    res = classify_startup_idea(
        "Hyperlocal quick-commerce grocery dark store delivering fresh vegetables and essentials in 10 minutes",
        "FastVeg",
        user_industry="FinTech"
    )
    assert res["is_category_mismatched"] is True
    assert res["classification_status"] == "needs_review"
    assert res["primary_industry"] == "FinTech"  # Preserves founder selection
    assert "FinTech" in res["category_mismatch_reason"]


# ==============================================================================
# SECTION 4: MARKET INTELLIGENCE SIZING RELIABILITY
# ==============================================================================

def test_market_sizing_provenance_and_mathematical_order():
    """Verify TAM, SAM, SOM have explicit provenance tags and SOM <= SAM <= TAM."""
    frozen, _ = build_startup_profile({
        "title": "MealMate",
        "description": "Weekly tiffin meal subscription for office workers and students.",
        "city": "Bengaluru",
        "country": "India",
        "budget_amount": 350000,
    })
    market = build_market(dict(frozen))
    sizing = market["tam_sam_som"]

    # Mathematical constraint: SOM <= SAM <= TAM
    tam_val = sizing["tam"]["value"]
    sam_val = sizing["sam"]["value"]
    som_val = sizing["som"]["value"]
    assert som_val <= sam_val <= tam_val, f"Market hierarchy violated: {som_val} <= {sam_val} <= {tam_val}"

    # Metric-level provenance tags
    for metric_key in ["tam", "sam", "som"]:
        m = sizing[metric_key]
        assert m["estimate_type"] == "MODEL_ESTIMATE"
        assert m["reference_year"] == "2024–2026"
        assert m["geography"]
        assert m["calculation_methodology"]
        assert m["limitations"]
        assert m["source_citation"]

    # Top-level market attributes
    assert market["data_status"] == "MODEL_ESTIMATE"
    assert market["estimate_type"] == "MODEL_ESTIMATE"
    assert "2024–2026" in market["reference_year"]
    assert market["geography"] == "Bengaluru"


# ==============================================================================
# SECTION 5: END-TO-END REPORT CONSISTENCY
# ==============================================================================

@pytest.mark.parametrize("idea_payload", [
    {
        "title": "MealMate",
        "industry": "Food & Beverage",
        "description": "Weekly tiffin and daily meal subscription service for corporate professionals.",
        "city": "Hyderabad",
        "budget_amount": 300000,
    },
    {
        "title": "ReVolt Exchange",
        "industry": "EV & Clean Energy",
        "description": "Two-sided EV battery reuse marketplace matching fleet operators with energy storage buyers; earns 12% commission.",
        "city": "Bengaluru",
        "budget_amount": 500000,
    },
    {
        "title": "FarmBridge AI",
        "industry": "AgriTech",
        "description": "Agricultural produce marketplace connecting farmers with commercial restaurant buyers on commission.",
        "city": "Pune",
        "budget_amount": 400000,
    },
    {
        "title": "PayTrack AI",
        "industry": "FinTech",
        "description": "Expense management and cash-flow analytics SaaS for freelancers and small businesses.",
        "city": "Bengaluru",
        "budget_amount": 350000,
    },
])
def test_full_report_consistency_across_sections(idea_payload):
    """Verify that all report sections consume the canonical profile and share identical figures."""
    report = generate_report(idea_payload)
    canon = report["canonical_profile"]
    top = report["top_summary"]
    fin = report["financial"]
    cls = report["classification"]

    # 1. Identity & Industry consistency
    assert canon["identity"]["industry"] == cls["primary_industry"]
    assert top["industry"] == cls["primary_industry"]
    assert canon["identity"]["business_model"] == cls["business_model"]
    assert top["business_model"] == cls["business_model"]

    # 2. Financial projections consistency
    assert top["monthly_revenue"] == fin["unit_economics"]["monthly_gross_revenue"]
    assert canon["financial"]["monthly_gross_revenue"] == fin["unit_economics"]["monthly_gross_revenue"]
    assert top["monthly_net_profit"] == fin["unit_economics"]["monthly_net_profit"]
    assert canon["financial"]["monthly_net_profit"] == fin["unit_economics"]["monthly_net_profit"]
    assert top["breakeven_units"] == fin["unit_economics"]["breakeven_units"]
    assert canon["financial"]["breakeven_units"] == fin["unit_economics"]["breakeven_units"]
    assert top["initial_investment"] == fin["initial_investment"]["total_initial_investment"]
    assert canon["financial"]["total_initial_investment"] == fin["initial_investment"]["total_initial_investment"]

    # 3. Capital surplus / deficit consistency
    assert top["budget_status"] == fin["initial_investment"]["capital_status"]
    assert canon["financial"]["capital_status"] == fin["initial_investment"]["capital_status"]
    assert top["capital_surplus"] == fin["initial_investment"]["capital_surplus"]
    assert top["capital_deficit"] == fin["initial_investment"]["capital_deficit"]

    # 4. Classification status consistency
    assert top["classification_status"] == cls["classification_status"]
    assert canon["identity"]["classification_status"] == cls["classification_status"]
