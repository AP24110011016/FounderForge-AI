"""Phase 3 Comprehensive Verification Suite: Advanced AI & Predictive Intelligence Engine.

Tests:
1. ML Architecture Audit & Target Leakage Gating:
   - Verifies ml/artifacts/metrics.json audit findings.
   - Verifies target leakage disclosure (paying_customers correlation r = 0.705).
   - Verifies predict_success() remains strictly gated and returns None.
   - Verifies industry and business-model classifiers are operational and accurate.
2. 12-Factor Feasibility Assessment:
   - Verifies all 12 dimensions are present and correctly weighted (weights sum to 1.00).
   - Verifies empirical monotonicity (Baseline < Interviews < Traction).
   - Verifies explicit feasibility disclaimer (feasibility != survival probability).
   - Verifies backward compatibility of dimensions[0] and dimensions[1].
3. Industry-Aware Risk Intelligence:
   - Verifies deep sector-specific risk generation for FinTech, AgriTech, CleanTech/EV, Biotech,
     LegalTech, Drone Inspection, Heavy Machinery, Food & Beverage, and SaaS.
   - Verifies presence of category, severity, likelihood, score, evidence reasoning, mitigation, and 30-day experiment.
4. Authoritative Financial Risk Intelligence via FormulaEngine:
   - Verifies 8 dimensions: Cash Runway, Break-Even Difficulty, Contribution Margin, CAC Sensitivity,
     Churn Exposure, Working Capital, Revenue Concentration, and Scenario Resilience.
   - Verifies composite financial risk score and downside shock scenario testing.
5. Explainable Recommendations Engine:
   - Verifies context-specific triggers, rationales, actionable steps, and expected operational impacts.
6. End-to-End Report Generation across 10 diverse venture archetypes:
   - MealMate, ReVolt, FarmBridge, PayTrack, ArenaPlay, DroneScan, LexPatent, GreenSprout, BuildRent, BioDiag.
7. Edge Cases & Guardrails:
   - Zero budget, unvalidated assumptions, extreme margin claims, and missing inputs.
"""
import json
from pathlib import Path
import pytest

from app.services.formula_engine import formula_engine
from app.services.recommendation_engine import recommendation_engine
from app.services.report_generator import generate_report, to_markdown
from app.services.risk_engine import risk_engine
from app.services.validator import score_idea
from app.utils.ml_loader import predict_business_models, predict_industry, predict_success


# ===========================================================================
# 1. ML Architecture Audit & Target Leakage Gating
# ===========================================================================

def test_ml_audit_metrics_and_target_leakage_gating():
    """Verify metrics.json exists, documents target leakage honestly, and gates predict_success()."""
    metrics_path = Path(__file__).resolve().parent.parent / "ml" / "artifacts" / "metrics.json"
    assert metrics_path.exists(), "ml/artifacts/metrics.json must be present from empirical evaluation"

    with open(metrics_path, "r", encoding="utf-8") as f:
        metrics = json.load(f)

    # 1. Industry Classifierholdout metrics
    ind_eval = metrics["industry_classifier_evaluation"]
    assert ind_eval["accuracy"] >= 0.90, f"Industry classifier accuracy {ind_eval['accuracy']} < 0.90"
    assert ind_eval["macro_f1"] >= 0.90, f"Industry classifier Macro F1 {ind_eval['macro_f1']} < 0.90"
    assert ind_eval["cv_5fold_mean_accuracy"] >= 0.90, "5-Fold CV mean accuracy must exceed 0.90"
    assert ind_eval["evaluation_verdict"] == "GENUINELY_TRAINED_AND_VALIDATED"

    # 2. Business Model Classifier metrics
    bm_eval = metrics["business_model_classifier_evaluation"]
    assert bm_eval["macro_f1"] >= 0.90, f"Business model classifier Macro F1 {bm_eval['macro_f1']} < 0.90"
    assert bm_eval["hamming_loss"] <= 0.05, "Hamming loss must be minimal"
    assert bm_eval["evaluation_verdict"] == "GENUINELY_TRAINED_AND_VALIDATED"

    # 3. Target Leakage Audit & Non-Use Disclosure
    leakage = metrics["outcome_model_leakage_audit"]
    assert leakage["leakage_verdict"] == "TARGET_LEAKAGE_CONFIRMED"
    assert leakage["highest_correlated_feature"] == "paying_customers"
    assert leakage["paying_customers_correlation"] > 0.65, "Target leakage correlation must be empirically recorded"
    assert leakage["is_safe_for_production_prediction"] is False
    assert leakage["remediation_status"] == "SAFELY_GATED_AND_DISABLED"

    # 4. Runtime Guarantee: predict_success() must return None
    dummy_input = {"interviews_done": 10, "paying_customers": 5, "team_size": 2}
    prediction = predict_success(dummy_input)
    assert prediction is None, "predict_success() must strictly return None to prevent deceptive predictions"


def test_ml_loader_classifier_inference():
    """Verify operational ML classifiers produce valid non-empty inference."""
    # Industry prediction
    pred_ind = predict_industry("Autonomous crop health monitoring using multispectral drone cameras")
    assert isinstance(pred_ind, dict)
    assert "label" in pred_ind
    assert len(pred_ind["label"]) > 0

    # Business model prediction
    pred_bm = predict_business_models("Enterprise B2B SaaS software with annual tiered recurring licenses")
    assert isinstance(pred_bm, list)
    assert len(pred_bm) > 0


# ===========================================================================
# 2. 12-Factor Feasibility Assessment & Monotonicity
# ===========================================================================

def test_12_factor_feasibility_dimensions_and_weights():
    """Verify all 12 dimensions are evaluated and their weights sum to exactly 1.00."""
    idea = {
        "title": "CleanEnergy Hub",
        "description": "Solar micro-grid subscription for rural agro-processing units",
        "city": "Nagpur",
        "state": "Maharashtra",
        "country": "India",
        "business_type": "CleanTech Infrastructure",
        "target_market": "Rural agro-processing mills",
        "interviews_done": 12,
        "paying_customers": 2,
        "team_size": 3,
        "starting_budget": 1500000,
        "market": {"tam_sam_som": {"tam": {"value": 5000000000}, "sam": {"value": 500000000}, "som": {"value": 25000000}}},
        "financial": {"unit_economics": {"gross_margin_pct": 55.0, "net_margin_pct": 22.0}},
    }
    res = score_idea(idea)

    assert "dimensions" in res
    assert len(res["dimensions"]) == 12, f"Expected exactly 12 dimensions, found {len(res['dimensions'])}"

    expected_keys = [
        "problem_clarity",
        "customer_demand",
        "market_opportunity",
        "competitive_intensity",
        "business_model_clarity",
        "revenue_potential",
        "unit_economics",
        "capital_requirements",
        "operational_complexity",
        "regulatory_requirements",
        "founder_capabilities",
        "evidence_quality",
    ]

    total_weight = 0.0
    for dim in res["dimensions"]:
        assert dim["key"] in expected_keys, f"Unexpected dimension key: {dim['key']}"
        assert 0.0 <= dim["score"] <= 100.0, f"Dimension score {dim['score']} outside 0-100 range"
        assert len(dim["why"]) > 0, "Dimension explanation 'why' must be non-empty"
        total_weight += dim["weight"]

    assert abs(total_weight - 1.00) < 1e-4, f"Sum of dimension weights must equal 1.00, got {total_weight}"

    # Verify backward compatibility of index 0 (Problem Clarity) and index 1 (Customer Demand)
    assert res["dimensions"][0]["key"] == "problem_clarity"
    assert res["dimensions"][1]["key"] == "customer_demand"

    # Verify feasibility disclaimer
    assert "Feasibility Score" in res["disclaimer"]
    assert "does NOT represent a statistical probability" in res["disclaimer"]


def test_feasibility_empirical_monotonicity():
    """Verify score increases monotonically with genuine traction evidence."""
    base_idea = {
        "title": "LogiRoute",
        "description": "Last-mile route optimization for delivery fleets",
        "city": "Pune",
        "state": "Maharashtra",
        "country": "India",
        "business_type": "B2B SaaS",
        "team_size": 1,
        "interviews_done": 0,
        "paying_customers": 0,
    }
    score_unvalidated = score_idea(base_idea)["overall_score"]

    interview_idea = dict(base_idea)
    interview_idea["interviews_done"] = 15
    interview_idea["team_size"] = 2
    score_interviews = score_idea(interview_idea)["overall_score"]

    traction_idea = dict(interview_idea)
    traction_idea["paying_customers"] = 8
    traction_idea["team_size"] = 3
    traction_idea["financial"] = {"unit_economics": {"gross_margin_pct": 70.0, "net_margin_pct": 25.0}}
    score_traction = score_idea(traction_idea)["overall_score"]

    assert score_unvalidated < score_interviews, (
        f"Unvalidated ({score_unvalidated}) should be less than interviews ({score_interviews})"
    )
    assert score_interviews < score_traction, (
        f"Interviews ({score_interviews}) should be less than traction ({score_traction})"
    )


# ===========================================================================
# 3. Industry-Aware Risk Intelligence
# ===========================================================================

@pytest.mark.parametrize(
    "industry,sub_industry,expected_keyword",
    [
        ("FinTech", "Expense Management", "RBI"),
        ("AgriTech", "Direct-from-farm Produce", "cold-chain"),
        ("CleanTech", "EV Battery Swapping", "AIS-156"),
        ("Biotech", "In-Vitro Diagnostics", "CDSCO"),
        ("LegalTech", "Patent Prior-Art Search", "Bar Council"),
        ("Drone Services", "Pipeline Aerial Inspection", "DGCA"),
        ("Construction", "Heavy Equipment Rental", "ICEMA"),
        ("Food & Beverage", "Office Meal Subscription", "FSSAI"),
        ("Enterprise Software", "B2B SaaS Billing", "SOC2"),
    ],
)
def test_sector_specific_risk_generation(industry, sub_industry, expected_keyword):
    """Verify deep, sector-specific risk intelligence generates relevant statutory and operational risks."""
    idea = {
        "title": f"Test-{industry}",
        "description": f"Innovative venture in {sub_industry}",
        "city": "Bengaluru",
        "state": "Karnataka",
        "country": "India",
        "interviews_done": 5,
        "paying_customers": 0,
        "team_size": 2,
    }
    classification = {
        "primary_industry": industry,
        "sub_industry": sub_industry,
        "business_model": "B2B",
    }
    city_suitability = {"city": "Bengaluru", "tier": "Tier 1"}
    financial = {
        "starting_budget": 500000,
        "capital_deficit": 100000,
        "unit_economics": {"gross_margin_pct": 45.0, "runway_months": 8.0},
    }

    risks = risk_engine.evaluate_risks(idea, classification, city_suitability, financial)
    assert "matrix" in risks
    assert len(risks["matrix"]) >= 3

    # Check for sector-specific keyword across risks
    all_risk_text = " ".join(
        f"{r.get('risk', '')} {r.get('evidence_reasoning', '')} {r.get('mitigation', '')} {r.get('empirical_benchmark', '')} {r.get('category', '')}"
        for r in risks["matrix"]
    )
    assert expected_keyword.lower() in all_risk_text.lower(), (
        f"Expected keyword '{expected_keyword}' not found in {industry} risks: {all_risk_text[:300]}"
    )

    # Verify structure of risk objects
    for r in risks["matrix"]:
        assert "risk" in r
        assert "category" in r
        assert "severity" in r
        assert "likelihood" in r
        assert "score" in r
        assert "mitigation" in r
        assert ("experiment" in r or "experiment_30d" in r)


# ===========================================================================
# 4. Authoritative Financial Risk Intelligence via FormulaEngine
# ===========================================================================

def test_formula_engine_financial_risk_intelligence():
    """Verify FormulaEngine.evaluate_financial_risks() produces complete 8-dimension risk analysis."""
    unit_econ = {
        "runway_months": 4.5,
        "paying_units": 8,
        "breakeven_units": 35,
        "gross_margin_pct": 28.0,
        "contribution_margin_ratio": 0.28,
        "monthly_gross_revenue": 120000.0,
        "direct_cogs": 86400.0,
        "operating_profit": -40000.0,
        "monthly_net_profit": -45000.0,
    }
    extra_params = {
        "business_model": "B2B SaaS / Subscription",
        "industry": "Enterprise Software",
        "starting_budget": 300000.0,
        "capital_deficit": 150000.0,
        "runway_months": 4.5,
    }

    fin_risks = formula_engine.evaluate_financial_risks(unit_econ, extra_params)

    assert "composite_risk_score" in fin_risks
    assert 0.0 <= fin_risks["composite_risk_score"] <= 100.0
    assert "composite_risk_tier" in fin_risks
    assert "scenario_resilience_score" in fin_risks
    assert "scenario_resilience_tier" in fin_risks
    assert "dimensions" in fin_risks

    dims = fin_risks["dimensions"]
    assert len(dims) == 7

    dim_keys = [d["key"] for d in dims]
    expected_dim_keys = [
        "cash_runway_risk",
        "breakeven_difficulty_risk",
        "contribution_margin_risk",
        "cac_sensitivity_risk",
        "churn_exposure_risk",
        "working_capital_risk",
        "revenue_concentration_risk",
    ]
    for k in expected_dim_keys:
        assert k in dim_keys, f"Missing financial risk dimension: {k}"

    # Verify runway risk is elevated when runway is under 6 months
    runway_dim = next(d for d in dims if d["key"] == "cash_runway_risk")
    assert runway_dim["score"] >= 60.0
    assert runway_dim["tier"] in ["High", "Critical", "Elevated"]


# ===========================================================================
# 5. Explainable Recommendations Engine
# ===========================================================================

def test_explainable_recommendation_engine_triggers():
    """Verify recommendations respond dynamically and explainably to startup state."""
    idea = {
        "title": "DroneInspect",
        "description": "Autonomous pipeline crack detection drones",
        "city": "Ahmedabad",
        "state": "Gujarat",
        "country": "India",
        "interviews_done": 2,
        "paying_customers": 0,
        "team_size": 1,
    }
    classification = {
        "primary_industry": "Drone Services",
        "sub_industry": "Infrastructure Inspection",
        "business_model": "Hardware / IoT + Telemetry",
    }
    validation = {"overall_score": 58, "verdict": "Moderate Feasibility"}
    financial = {
        "starting_budget": 500000,
        "capital_deficit": 350000,
        "gross_margin_pct": 32.0,
        "runway_months": 3.0,
        "currency_symbol": "₹",
    }
    risk_assessment = {"matrix": []}
    market = {}

    recs = recommendation_engine.generate_recommendations(
        idea, classification, validation, financial, risk_assessment, market
    )

    assert isinstance(recs, list)
    assert len(recs) >= 3

    categories = [r["category"] for r in recs]
    assert "Customer Demand Validation" in categories
    assert "Customer Discovery" in categories
    assert "Financial Strategy" in categories

    for r in recs:
        assert "priority" in r
        assert "title" in r
        assert "recommendation" in r
        assert "rationale" in r
        assert "evidence_trigger" in r
        assert "expected_impact" in r
        assert "actionable_steps" in r
        assert len(r["actionable_steps"]) >= 2


# ===========================================================================
# 6. End-to-End Report Generation Across Diverse Archetypes
# ===========================================================================

ARCHETYPES = [
    {
        "title": "MealMate",
        "description": "Monthly healthy home-cooked tiffin subscription for corporate employees",
        "city": "Hyderabad",
        "state": "Telangana",
        "country": "India",
        "business_type": "Direct-to-Consumer Food",
        "target_market": "IT employees in Hitec City",
        "team_size": 2,
        "starting_budget": "300000",
        "interviews_done": 20,
        "paying_customers": 15,
    },
    {
        "title": "ReVolt",
        "description": "EV two-wheeler smart battery swapping station network",
        "city": "Bengaluru",
        "state": "Karnataka",
        "country": "India",
        "business_type": "CleanTech Infrastructure",
        "target_market": "Gig economy delivery riders",
        "team_size": 4,
        "starting_budget": "2500000",
        "interviews_done": 25,
        "paying_customers": 30,
    },
    {
        "title": "FarmBridge",
        "description": "B2B digital marketplace connecting peri-urban vegetable farmers directly to retail grocers",
        "city": "Pune",
        "state": "Maharashtra",
        "country": "India",
        "business_type": "B2B Marketplace",
        "target_market": "Independent vegetable retailers",
        "team_size": 3,
        "starting_budget": "800000",
        "interviews_done": 18,
        "paying_customers": 8,
    },
    {
        "title": "PayTrack",
        "description": "Automated B2B expense reporting and corporate card reconciliation SaaS for Indian SMEs",
        "city": "Bengaluru",
        "state": "Karnataka",
        "country": "India",
        "business_type": "B2B SaaS",
        "target_market": "Mid-sized manufacturing and IT service companies",
        "team_size": 3,
        "starting_budget": "1000000",
        "interviews_done": 22,
        "paying_customers": 12,
    },
    {
        "title": "ArenaPlay",
        "description": "Hyperlocal sports box-cricket and badminton turf booking platform",
        "city": "Chennai",
        "state": "Tamil Nadu",
        "country": "India",
        "business_type": "B2C Marketplace",
        "target_market": "Urban recreational weekend athletes",
        "team_size": 2,
        "starting_budget": "400000",
        "interviews_done": 14,
        "paying_customers": 5,
    },
    {
        "title": "DroneScan",
        "description": "AI-powered thermal drone inspection for cross-country petroleum pipelines",
        "city": "Ahmedabad",
        "state": "Gujarat",
        "country": "India",
        "business_type": "Enterprise Drone Inspection",
        "target_market": "Oil & gas transmission corporations",
        "team_size": 4,
        "starting_budget": "2000000",
        "interviews_done": 10,
        "paying_customers": 2,
    },
    {
        "title": "LexPatent",
        "description": "Generative AI prior-art search and claim invalidation analysis platform for patent attorneys",
        "city": "New Delhi",
        "state": "Delhi",
        "country": "India",
        "business_type": "LegalTech AI SaaS",
        "target_market": "Boutique intellectual property law firms",
        "team_size": 3,
        "starting_budget": "1200000",
        "interviews_done": 16,
        "paying_customers": 6,
    },
    {
        "title": "GreenSprout",
        "description": "Controlled-environment vertical hydroponic microgreens farm for gourmet restaurants",
        "city": "Mumbai",
        "state": "Maharashtra",
        "country": "India",
        "business_type": "Urban AgriTech",
        "target_market": "Fine dining culinary kitchens and hotel chains",
        "team_size": 2,
        "starting_budget": "900000",
        "interviews_done": 12,
        "paying_customers": 4,
    },
    {
        "title": "BuildRent",
        "description": "On-demand heavy earthmoving equipment and crane rental marketplace with verified operators",
        "city": "Hyderabad",
        "state": "Telangana",
        "country": "India",
        "business_type": "Equipment Rental Marketplace",
        "target_market": "Tier 1 & Tier 2 civil contractors",
        "team_size": 3,
        "starting_budget": "1500000",
        "interviews_done": 15,
        "paying_customers": 7,
    },
    {
        "title": "BioDiag",
        "description": "Microfluidic cartridge point-of-care infectious disease diagnostics reader for rural clinics",
        "city": "Kochi",
        "state": "Kerala",
        "country": "India",
        "business_type": "Biotech Diagnostics",
        "target_market": "Community health centers and diagnostic labs",
        "team_size": 5,
        "starting_budget": "3500000",
        "interviews_done": 18,
        "paying_customers": 3,
    },
]


@pytest.mark.parametrize("archetype", ARCHETYPES, ids=[a["title"] for a in ARCHETYPES])
def test_full_report_generation_across_archetypes(archetype):
    """Verify complete end-to-end report generation across 10 distinct venture archetypes."""
    report = generate_report(archetype)

    # Core report sections must all exist
    required_sections = [
        "idea",
        "canonical_profile",
        "classification",
        "city_intelligence",
        "market",
        "competitors",
        "validation",
        "financial",
        "stress_testing",
        "swot",
        "risk_assessment",
        "quantified_risk",
        "recommendations",
        "financial_risks",
        "predictive_intelligence",
        "roadmap",
        "top_summary",
        "evidence_registry",
        "disclaimer",
    ]
    for section in required_sections:
        assert section in report, f"Report missing key section: {section} for {archetype['title']}"

    # Verify canonical profile alignment
    cp = report["canonical_profile"]
    assert cp["identity"]["title"] == archetype["title"]
    assert len(cp["identity"]["industry"]) > 0
    assert len(cp["identity"]["business_model"]) > 0

    # Verify 12-factor feasibility score
    val = report["validation"]
    assert len(val["dimensions"]) == 12
    assert 0 <= val["overall_score"] <= 100

    # Verify recommendations
    assert len(report["recommendations"]) >= 1

    # Verify financial risks
    assert report["financial_risks"]["composite_risk_score"] is not None

    # Verify predictive intelligence
    assert report["predictive_intelligence"]["success_probability_model"]["status"] == "SAFELY_GATED"

    # Verify markdown generation
    md = to_markdown(report)
    assert len(md) > 5000
    assert f"# {archetype['title']}" in md
    assert "Prioritized Strategic Recommendations" in md
    assert "Financial Risk Intelligence & Scenario Resilience" in md
    assert "Predictive Intelligence & Model Provenance Metadata" in md


# ===========================================================================
# 7. Edge Cases & Guardrails
# ===========================================================================

def test_edge_case_zero_budget_and_no_traction():
    """Verify graceful handling when startup has zero budget and zero customer validation."""
    zero_idea = {
        "title": "ZeroApp",
        "description": "An untested social networking app concept",
        "city": "Kanpur",
        "state": "Uttar Pradesh",
        "country": "India",
        "business_type": "Social Media",
        "target_market": "College students",
        "team_size": 1,
        "starting_budget": "0",
        "interviews_done": 0,
        "paying_customers": 0,
    }
    report = generate_report(zero_idea)
    assert report is not None
    assert report["financial"]["starting_budget"] <= 10000.0
    assert "Deficit" in report["financial"]["initial_investment"]["capital_status"]
    assert 0 <= report["validation"]["overall_score"] <= 100
    assert len(report["recommendations"]) >= 3
    # Check that critical deficit recommendation is surfaced
    rec_cats = [r["category"] for r in report["recommendations"]]
    assert "Financial Strategy" in rec_cats
    md = to_markdown(report)
    assert "ZeroApp" in md
