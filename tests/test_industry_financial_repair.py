"""Comprehensive Regression Test Suite for FounderForge AI 2.0
Industry Classification, Financial Engine & Report Consistency Repair.
"""
import math
import pytest
from app.services.classification_engine import (
    OFFICIAL_INDUSTRY_CATEGORIES,
    classify_startup_idea,
)
from app.services.competitor_engine import build_competitors
from app.services.financial_engine import (
    build_forecast,
    calculate_financial_metrics,
    calculate_monthly_expenses,
    calculate_setup_and_working_capital,
    generate_scenario_projections,
)
from app.services.market_research import build_market
from app.services.report_generator import generate_report
from app.services.roadmap_generator import build_roadmap
from app.services.stress_test_engine import run_startup_stress_test


# 1. 20 Official Categories Test
def test_all_20_official_categories_supported():
    expected_categories = [
        "FinTech", "Food & Beverage", "Healthcare", "Education", "E-commerce",
        "SaaS", "AI", "Mobility", "EV & Clean Energy", "Logistics",
        "AgriTech", "Social", "Entertainment", "Travel", "PropTech",
        "Manufacturing", "Marketplace", "Cybersecurity", "Sustainability", "Other",
    ]
    assert len(OFFICIAL_INDUSTRY_CATEGORIES) == 20
    for cat in expected_categories:
        assert cat in OFFICIAL_INDUSTRY_CATEGORIES, f"Missing category: {cat}"


# 2. Formula Math Verification Tests
def test_ceiling_breakeven_units():
    # If fixed opex is 100,000 and contribution per unit is 930:
    # 100000 / 930 = 107.526...
    # math.ceil MUST round this UP to 108 units (never 107)
    res = calculate_financial_metrics({
        "monthly_fixed_opex": 100000.0,
        "price_per_unit": 1000.0,
        "variable_cost_per_unit": 70.0,
        "paying_units": 150,
    })
    assert res["breakeven_units"] == 108
    assert res["breakeven_monthly_revenue"] == 108 * 1000.0


def test_zero_tax_on_loss():
    # When business operates at a loss, tax MUST be strictly 0.0
    res = calculate_financial_metrics({
        "monthly_gross_revenue": 50000.0,
        "direct_cogs": 30000.0,
        "monthly_fixed_opex": 40000.0,  # operating profit = -20000.0
    })
    assert res["operating_profit"] == -20000.0
    assert res["tax_provision"] == 0.0
    assert res["monthly_net_profit"] == -20000.0


def test_marketplace_gmv_vs_revenue_separation():
    # Two-sided marketplace: GMV = 35 * ₹65,000 = ₹2,275,000
    # Platform take rate: 12% -> Revenue = ₹273,000 (NOT ₹2,275,000!)
    res = calculate_financial_metrics({
        "gmv": 2275000.0,
        "take_rate_pct": 12.0,
        "paying_units": 35,
        "cogs_rate_pct": 14.0,
        "monthly_fixed_opex": 90000.0,
        "starting_budget": 500000.0,
        "setup_capex": 150000.0,
        "reserve_months": 3,
    })
    assert res["gmv"] == 2275000.0
    assert res["take_rate_pct"] == 12.0
    assert res["monthly_gross_revenue"] == 273000.0
    assert res["working_capital_reserve_3m"] == 270000.0
    assert res["total_initial_investment"] == 420000.0
    assert res["capital_surplus"] == 80000.0
    assert res["capital_deficit"] == 0.0
    assert res["capital_status"] == "Well Capitalized"


def test_capital_deficit_when_budget_insufficient():
    # Setup 200,000 + 3M reserve (3 * 50,000 = 150,000) = 350,000 initial capital
    # If starting budget is 200,000 -> deficit is 150,000
    res = calculate_financial_metrics({
        "monthly_gross_revenue": 100000.0,
        "monthly_fixed_opex": 50000.0,
        "setup_capex": 200000.0,
        "starting_budget": 200000.0,
        "reserve_months": 3,
    })
    assert res["working_capital_reserve_3m"] == 150000.0
    assert res["total_initial_investment"] == 350000.0
    assert res["capital_surplus"] == 0.0
    assert res["capital_deficit"] == 150000.0
    assert res["capital_status"] == "Funding Deficit / Capital Required"


# 3. Edge Cases & Zero Division Prevention
def test_zero_revenue_and_div_zero_safety():
    res = calculate_financial_metrics({
        "monthly_gross_revenue": 0.0,
        "paying_units": 0,
        "price_per_unit": 0.0,
        "monthly_fixed_opex": 0.0,
        "starting_budget": 0.0,
        "setup_capex": 0.0,
    })
    assert res["gross_margin_pct"] == 0.0
    assert res["net_margin_pct"] == 0.0
    assert res["breakeven_units"] == 0
    assert res["breakeven_monthly_revenue"] == 0.0
    assert not math.isnan(res["gross_profit"])
    assert not math.isinf(res["monthly_net_profit"])


# 4. MealMate Full Intelligence Test
def test_mealmate_classification_and_financials():
    # MealMate must classify as Food & Beverage / Meal Subscriptions & Tiffin Service / Subscription-Based Food Service
    text = "MealMate daily healthy tiffin and subscription meal delivery service for students and working professionals in Bengaluru"
    cls = classify_startup_idea(text, "MealMate", "Unhealthy oily hostel food", "Daily home-style tiffin subscription", user_industry="Food & Beverage")

    assert cls["primary_industry"] == "Food & Beverage"
    assert "Meal Subscriptions" in cls["sub_industry"] or "Tiffin" in cls["sub_industry"]
    assert "Subscription" in cls["business_model"]
    assert cls["is_category_mismatched"] is False

    # Financial model test
    idea = {
        "title": "MealMate",
        "industry": "Food & Beverage",
        "sub_industry": "Meal Subscriptions & Tiffin Service",
        "business_model": "Subscription-Based Food Service",
        "pricing_metric": "monthly_subscription",
        "city": "Bengaluru",
        "budget_amount": 500000.0,
        "customers": 180,
        "revenue_per_order": 3000.0,
    }
    fin = build_forecast(idea)
    assert fin["unit_economics"]["monthly_gross_revenue"] == 540000.0
    assert fin["unit_economics"]["breakeven_units"] > 0
    assert fin["initial_investment"]["capital_status"] == "Well Capitalized"

    # Competitor check
    comp = build_competitors(idea)
    comp_names = [r["name"] for r in comp.get("rows", [])]
    assert any("FreshMenu" in name for name in comp_names)
    assert any("EatFit" in name or "Curefoods" in name for name in comp_names)


# 5. ReVolt Exchange Full Intelligence Test
def test_revolt_classification_and_financials():
    # ReVolt Exchange must classify as EV & Clean Energy / EV Battery Reuse Marketplace / Two-Sided Marketplace
    text = "ReVolt Exchange B2B marketplace for buying, testing, grading and selling retired EV batteries for second-life stationary energy storage"
    cls = classify_startup_idea(text, "ReVolt Exchange", "Retired EV batteries dumped into scrap", "Certified B2B marketplace with SOH testing and escrow", user_industry="EV & Clean Energy")

    assert cls["primary_industry"] == "EV & Clean Energy"
    assert "Battery" in cls["sub_industry"]
    assert "Marketplace" in cls["business_model"]
    assert cls["is_category_mismatched"] is False

    # Financial model test
    idea = {
        "title": "ReVolt Exchange",
        "industry": "EV & Clean Energy",
        "sub_industry": "EV Battery Reuse & Second-Life Energy Storage Marketplace",
        "business_model": "Two-Sided Marketplace (Commission / Transaction-Based)",
        "pricing_metric": "marketplace_commission",
        "city": "Pune",
        "budget_amount": 700000.0,
        "customers": 35,
        "revenue_per_order": 65000.0,
    }
    fin = build_forecast(idea)
    assert fin["unit_economics"]["gmv"] == 2275000.0
    assert fin["unit_economics"]["monthly_gross_revenue"] == 273000.0
    assert fin["unit_economics"]["monthly_gross_revenue"] < fin["unit_economics"]["gmv"]
    assert fin["unit_economics"]["breakeven_units"] > 0

    # Competitor check
    comp = build_competitors(idea)
    comp_names = [r["name"] for r in comp.get("rows", [])]
    assert any("Lohum" in name for name in comp_names)
    assert any("B2U" in name for name in comp_names)


# 6. Category Mismatch Detection Test
def test_category_mismatch_detection():
    # Founder selects FinTech, but idea is a dark-store grocery quick-commerce platform
    text = "Hyperlocal quick-commerce grocery dark store delivering fresh vegetables, milk, and FMCG essentials in 15 minutes"
    cls = classify_startup_idea(text, "QuickKirana", "Delayed grocery deliveries", "15-minute vegetable dark stores", user_industry="FinTech")

    # Primary selection must be preserved as FinTech
    assert cls["primary_industry"] == "FinTech"
    assert cls["founder_selected_industry"] == "FinTech"
    # Mismatch must be flagged with clear explanation
    assert cls["is_category_mismatched"] is True
    assert "FinTech" in cls["category_mismatch_reason"]
    assert "FoodTech" in cls["category_mismatch_reason"] or "Grocery" in cls["category_mismatch_reason"]


# 7. Scenario & Stress Test Reconciliation Test
def test_scenario_and_stress_test_reconciliation():
    idea = {
        "title": "SaaSFlow",
        "industry": "SaaS",
        "sub_industry": "B2B SaaS",
        "business_model": "B2B SaaS",
        "pricing_metric": "monthly_subscription",
        "city": "Hyderabad",
        "budget_amount": 600000.0,
        "customers": 25,
        "revenue_per_order": 3000.0,
    }
    fin = build_forecast(idea)
    base_rev = fin["unit_economics"]["monthly_gross_revenue"]

    # Scenarios expected month 1 revenue equals base_rev * factor
    exp_scen = fin["scenarios"]["expected"]["projection"][0]
    assert exp_scen["revenue"] == base_rev

    # Stress test baseline matches base_rev
    stress = run_startup_stress_test(fin, {"primary_industry": "SaaS"}, idea)
    base_stress = stress["macro_scenarios"][0]
    assert base_stress["monthly_gross_revenue"] == base_rev
    assert base_stress["gross_profit"] == fin["unit_economics"]["gross_profit"]
    assert base_stress["breakeven_units"] == fin["unit_economics"]["breakeven_units"]


# 8. End-to-End Report Generation Test
def test_full_report_generation_consistency():
    idea = {
        "title": "ClinicFlow AI",
        "industry": "Healthcare",
        "problem": "Independent clinics suffer 25% no-shows and reception chaos.",
        "solution": "WhatsApp-integrated appointment scheduling and EMR system.",
        "city": "Vijayawada",
        "budget_amount": 500000.0,
    }
    rep = generate_report(idea)
    assert rep["canonical_profile"]["identity"]["industry"] == "Healthcare"
    assert rep["canonical_profile"]["identity"]["founder_selected_industry"] == "Healthcare"
    assert rep["canonical_profile"]["financial"]["reserve_months"] == 3
    assert rep["canonical_profile"]["financial"]["working_capital_reserve_3m"] > 0
    assert rep["canonical_profile"]["financial"]["breakeven_units"] > 0
    assert len(rep["roadmap"]) == 4
    assert len(rep["competitors"]["rows"]) > 0
    assert rep["validation"]["overall_score"] > 0
