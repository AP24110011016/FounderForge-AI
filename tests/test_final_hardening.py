"""Comprehensive Final Hardening & Cross-Industry Regression Test Suite.

Validates:
1. Canonical Startup Profile integrity and single source of truth across all engines.
2. Founder input preservation (original_idea remains untouched and separate from classification).
3. Feasibility determination (categorical feasibility_status based on structural evidence, not description length).
4. Genuine Stress-Testing Engine (4 Macro Scenarios + 6 Sensitivity Shocks with recalculated cash runway & burn).
5. 7 Mandated Cross-Industry Regression Test Cases:
   - Test A: AI Startup Stress Testing SaaS (FounderForge AI)
   - Test B: Healthcare Care Coordination (CareBridge)
   - Test C: Grocery E-Commerce / Quick Commerce (FreshCart AI)
   - Test D: B2B Industrial Component Manufacturing (PrecisionWorks)
   - Test E: Two-Sided Marketplace (ArtisanHub)
   - Test F: Food Business / Cloud Kitchen (SpiceCraft Kitchen)
   - Test G: Genuine EdTech Developer Platform (DevMaster Academy)
"""
import pytest
from app.services.report_generator import generate_report, to_markdown
from app.services.stress_test_engine import run_startup_stress_test


# ============================================================================
# 1. CANONICAL PROFILE & FOUNDER INPUT PRESERVATION TESTS
# ============================================================================

def test_canonical_profile_and_input_preservation():
    raw_idea = {
        "title": "FounderForge AI",
        "description": "FounderForge is an AI-powered startup validation and stress-testing platform that helps entrepreneurs evaluate startup viability before investing. It simulates demand, costs, competition, delays, and funding shocks.",
        "target_customer": "Early-Stage Startup Founders & Accelerators",
        "starting_budget": 500000,
        "city": "Bengaluru",
        "currency": "INR",
    }
    report = generate_report(raw_idea)

    # 1. Founder input must be preserved verbatim
    assert report["original_idea"]["title"] == "FounderForge AI"
    assert report["original_idea"]["description"] == raw_idea["description"]
    assert report["original_idea"]["starting_budget"] == 500000

    # 2. Canonical Profile must exist as single source of truth
    profile = report["canonical_profile"]
    assert profile is not None
    assert profile["identity"]["industry"] == "SaaS"
    assert "Startup Intelligence" in profile["identity"]["sub_industry"]
    assert "B2B SaaS" in profile["identity"]["business_model"]
    assert "Founders" in profile["customer"]["target_customer"] or "Entrepreneurs" in profile["customer"]["target_customer"]
    assert profile["financial"]["starting_budget"] == 500000
    assert profile["financial"]["monthly_gross_revenue"] > 0


# ============================================================================
# 2. STRESS TEST ENGINE STRUCTURAL & MATHEMATICAL INTEGRITY
# ============================================================================

def test_stress_test_engine_macro_and_sensitivity():
    raw_idea = {
        "title": "FounderForge AI",
        "description": "AI-powered startup validation and stress-testing SaaS platform for founders.",
        "target_customer": "Startup Founders",
        "starting_budget": 500000,
        "city": "Bengaluru",
        "currency": "INR",
    }
    report = generate_report(raw_idea)
    stress = report["stress_testing"]

    assert stress is not None
    # 4 Macro Scenarios
    scenarios = stress["macro_scenarios"]
    assert len(scenarios) == 4
    names = [s["scenario_name"] for s in scenarios]
    assert "Baseline Case" in names
    assert "Downside Case" in names
    assert "Severe Downside Case" in names
    assert "Optimistic Case" in names

    # Downside revenue must be strictly less than baseline revenue
    base = next(s for s in scenarios if s["scenario_name"] == "Baseline Case")
    down = next(s for s in scenarios if s["scenario_name"] == "Downside Case")
    severe = next(s for s in scenarios if s["scenario_name"] == "Severe Downside Case")
    assert down["monthly_gross_revenue"] < base["monthly_gross_revenue"]
    assert severe["monthly_gross_revenue"] < down["monthly_gross_revenue"]

    # Each scenario must calculate runway, survival risk, and founder playbook
    for sc in scenarios:
        assert "cash_runway_months" in sc
        assert "cash_runway_display" in sc
        assert "breakeven_units" in sc
        assert sc["survival_risk"] in ["Low", "Moderate", "High", "Critical"]
        assert len(sc["founder_playbook"]) > 10

    # 6 Sensitivity Shocks
    shocks = stress["sensitivity_shocks"]
    assert len(shocks) == 6
    shock_names = [s["shock_name"] for s in shocks]
    assert any("Demand" in name for name in shock_names)
    assert any("Pricing" in name for name in shock_names)
    assert any("Operating Cost" in name or "Opex" in name for name in shock_names)
    assert any("CAC" in name for name in shock_names)
    assert any("Capital" in name for name in shock_names)
    assert any("Churn" in name for name in shock_names)

    for sh in shocks:
        assert "new_revenue" in sh
        assert "new_net_profit" in sh
        assert "cash_runway_display" in sh
        assert "action_playbook" in sh or "founder_playbook" in sh


# ============================================================================
# 3. FEASIBILITY STATUS DETERMINATION (CATEGORICAL & EVIDENCE-DRIVEN)
# ============================================================================

def test_explainable_feasibility_status():
    raw_idea = {
        "title": "B2B SaaS Platform",
        "description": "Enterprise cloud compliance and continuous security monitoring SaaS platform.",
        "target_customer": "CISOs and IT Directors",
        "starting_budget": 500000,
        "city": "Hyderabad",
        "currency": "INR",
        "interviews_done": 20,
        "paying_customers": 2,
    }
    report = generate_report(raw_idea)
    validation = report["validation"]

    valid_statuses = [
        "Feasible with current resources",
        "Feasible with additional resources",
        "Requires validation",
        "High-risk",
        "Currently infeasible",
    ]
    assert validation["feasibility_status"] in valid_statuses
    # Must not evaluate problem based on simple text character count
    assert validation["dimensions"][0]["score"] > 0


# ============================================================================
# 4. CROSS-INDUSTRY REGRESSION: 7 REQUIRED TEST CASES
# ============================================================================

def test_case_a_ai_startup_stress_testing_saas():
    """Test A: AI Startup Stress Testing SaaS (FounderForge AI) - NOT EdTech bootcamp."""
    idea = {
        "title": "FounderForge AI",
        "description": "FounderForge is an AI-powered startup validation and stress-testing platform that helps entrepreneurs evaluate startup viability before investing. It simulates demand, costs, competition, delays, and funding shocks.",
        "target_customer": "Early-Stage Startup Founders & Accelerators",
        "starting_budget": 500000,
        "city": "Bengaluru",
        "currency": "INR",
    }
    rep = generate_report(idea)

    cls = rep["classification"]
    assert cls["primary_industry"] == "SaaS"
    assert "Startup Intelligence" in cls["sub_industry"]
    assert "B2B SaaS" in cls["business_model"]
    assert "Founders" in cls["target_customer"] or "Entrepreneurs" in cls["target_customer"]

    # Competitors must include verified startup intelligence / planning platforms
    comp_names = [c["name"] for c in rep["competitors"]["rows"]]
    assert any(c in comp_names for c in ["LivePlan", "Strategyzer", "ProjectionHub"])
    # Must NOT recommend coding schools or clinic software
    assert not any(c in comp_names for c in ["freeCodeCamp", "Practo", "Zocdoc"])

    # Roadmap must be B2B SaaS validation & pilot scaling, NOT student cohorts
    tasks = [task.get("title") or task.get("task_name") or "" for phase in rep["roadmap"] for task in phase.get("detailed_tasks", [])]
    assert any("B2B" in t or "Deterministic Calculation" in t or "Alpha" in t for t in tasks)
    assert not any("Curriculum" in t or "Student" in t for t in tasks)


def test_case_b_healthcare_recovery_coordination():
    """Test B: Healthcare Care Coordination (CareBridge) - NOT clinic appointment booking."""
    idea = {
        "title": "CareBridge",
        "description": "CareBridge is a post-discharge care coordination platform that helps hospitals reduce readmissions by tracking patient recovery, medication adherence, and follow-up appointments.",
        "target_customer": "Hospitals and Outpatient Care Networks",
        "starting_budget": 1500000,
        "city": "Hyderabad",
        "currency": "INR",
    }
    rep = generate_report(idea)

    cls = rep["classification"]
    assert cls["primary_industry"] == "HealthTech"
    assert "Post-Discharge Care Coordination" in cls["sub_industry"]
    assert "Hospital" in cls["target_customer"] or "Care Networks" in cls["target_customer"]

    # Competitors must include Care Coordination tools like Wellbe or Force Therapeutics
    comp_names = [c["name"] for c in rep["competitors"]["rows"]]
    assert any(c in comp_names for c in ["Wellbe", "Force Therapeutics"])

    # Unit economics must use hospital departments or contracted care networks
    unit_label = rep["financial"]["unit_economics"]["unit_label"]
    assert "hospital" in unit_label.lower() or "department" in unit_label.lower()


def test_case_c_grocery_quick_commerce():
    """Test C: Grocery Quick Commerce (FreshCart AI) - retail order economics."""
    idea = {
        "title": "FreshCart AI",
        "description": "FreshCart is an automated grocery ordering and inventory forecasting platform for hyper-local dark stores delivering fresh produce in 15 minutes.",
        "target_customer": "Urban Household Consumers",
        "starting_budget": 2500000,
        "city": "Pune",
        "currency": "INR",
    }
    rep = generate_report(idea)

    cls = rep["classification"]
    assert cls["primary_industry"] in ["FoodTech", "E-commerce", "Quick Commerce"]
    assert "Quick-Commerce" in cls["business_model"] or "B2C" in cls["business_model"]

    # Unit economics must represent delivered retail orders, NOT student subscriptions
    unit_label = rep["financial"]["unit_economics"]["unit_label"]
    assert "household" in unit_label.lower() or "order" in unit_label.lower()
    assert rep["financial"]["unit_economics"]["monthly_gross_revenue"] > 0


def test_case_d_b2b_industrial_manufacturing():
    """Test D: B2B Industrial Component Manufacturing (PrecisionWorks)."""
    idea = {
        "title": "PrecisionWorks",
        "description": "PrecisionWorks manufactures customized precision CNC machined aluminum components and fixtures for automotive Tier-1 suppliers on contractual purchase orders.",
        "target_customer": "Automotive Tier-1 Suppliers and OEM Equipment Manufacturers",
        "starting_budget": 5000000,
        "city": "Chennai",
        "currency": "INR",
    }
    rep = generate_report(idea)

    cls = rep["classification"]
    assert cls["primary_industry"] == "Manufacturing"
    assert "Manufacturing" in cls["business_model"] or "B2B" in cls["business_model"]

    # Unit economics must reflect production batches or contractual manufacturing volume
    unit_label = rep["financial"]["unit_economics"]["unit_label"]
    assert any(term in unit_label.lower() for term in ["batch", "contract", "unit", "order", "component"])


def test_case_e_two_sided_marketplace():
    """Test E: Two-Sided Marketplace (ArtisanHub) - commission take-rate economics."""
    idea = {
        "title": "ArtisanHub",
        "description": "ArtisanHub is a curated peer-to-peer marketplace connecting rural handicraft artisans with urban interior designers and corporate gift buyers, taking a 15% commission on each completed transaction.",
        "target_customer": "Rural Artisans (Sellers) and Urban Interior Designers / Corporate Gift Buyers (Buyers)",
        "starting_budget": 800000,
        "city": "Jaipur",
        "currency": "INR",
    }
    rep = generate_report(idea)

    cls = rep["classification"]
    assert "Marketplace" in cls["business_model"] or "Two-Sided" in cls["business_model"]
    assert "Commission" in cls["revenue_model"] or "Take Rate" in cls["revenue_model"]

    # Unit economics must evaluate transactions / bookings with take rate
    unit_econ = rep["financial"]["unit_economics"]
    assert "booking" in unit_econ["unit_label"].lower() or "transaction" in unit_econ["unit_label"].lower() or "order" in unit_econ["unit_label"].lower()


def test_case_f_food_business_cloud_kitchen():
    """Test F: Food Business / Cloud Kitchen (SpiceCraft Kitchen)."""
    idea = {
        "title": "SpiceCraft Kitchen",
        "description": "SpiceCraft is a delivery-only multi-brand cloud kitchen delivering authentic regional biryanis and slow-cooked gravies via Swiggy and Zomato.",
        "target_customer": "Urban Food Delivery Consumers & Office Professionals",
        "starting_budget": 1200000,
        "city": "Kolkata",
        "currency": "INR",
    }
    rep = generate_report(idea)

    cls = rep["classification"]
    assert cls["primary_industry"] in ["Food & Beverage", "FoodTech"]
    assert "Cloud Kitchen" in cls["sub_industry"] or "Delivery" in cls["product_type"]

    # Unit economics must reflect meal orders
    unit_econ = rep["financial"]["unit_economics"]
    assert "order" in unit_econ["unit_label"].lower() or "meal" in unit_econ["unit_label"].lower()
    # Must factor food cost / direct COGS
    assert unit_econ["direct_cogs"] > 0
    assert unit_econ["cogs_rate_pct"] >= 25.0


def test_case_g_genuine_edtech_coding_platform():
    """Test G: Genuine EdTech Developer Platform (DevMaster Academy)."""
    idea = {
        "title": "DevMaster Academy",
        "description": "DevMaster Academy is an interactive coding school and technical mentorship platform preparing engineering students for full-stack software careers through project-based curriculum.",
        "target_customer": "Engineering Students and Aspiring Software Developers",
        "starting_budget": 750000,
        "city": "Bengaluru",
        "currency": "INR",
    }
    rep = generate_report(idea)

    cls = rep["classification"]
    assert cls["primary_industry"] == "EdTech"
    assert "Coding" in cls["sub_industry"] or "Developer" in cls["sub_industry"]
    assert "Student" in cls["target_customer"] or "Learner" in cls["target_customer"] or "Developer" in cls["target_customer"]

    # Competitors must include developer training platforms
    comp_names = [c["name"] for c in rep["competitors"]["rows"]]
    assert any(c in comp_names for c in ["Coursera", "LeetCode", "freeCodeCamp", "Scaler Academy"])


# ============================================================================
# 5. MARKDOWN EXPORT INCLUDES SECTION 6B STRESS-TESTING
# ============================================================================

def test_markdown_export_includes_stress_testing():
    idea = {
        "title": "FounderForge AI",
        "description": "AI-powered startup validation and stress-testing platform.",
        "target_customer": "Startup Founders",
        "starting_budget": 500000,
        "city": "Bengaluru",
        "currency": "INR",
    }
    rep = generate_report(idea)
    md = to_markdown(rep)

    assert "## 6b. Startup Stress-Testing & Sensitivity Simulation" in md
    assert "Macro Scenario" in md
    assert "Sensitivity Shocks" in md
    assert "Founder Action Playbook" in md
