"""Phase 3.5 — Independent Intelligence Validation & Scoring Calibration Test Suite.

Audits and verifies:
1. Industry Classifier: Pure real Crunchbase holdout evaluation, class distribution, CV metrics.
2. Business Model Classifier: Experimental status labeling, out-of-distribution generalization audit.
3. Feasibility Score Calibration: 12-factor weights (sum=1.00), zero-traction hypothesis labeling,
   removal of length inflation, strict evidence vs assumptions separation, monotonicity.
4. Financial Risk Engine: Boundary zero-input handling, negative input clamping, 8 risk dimensions.
5. Industry Risk Engine: 9 sectors, mandatory vs recommended compliance types, reference years,
   and FinTech licensing distinction.
6. Recommendation Engine: Contextual Go-to-Market wedge (vertical for SaaS vs geographic for physical),
   capital surplus non-contradiction.
7. Full 10-Archetype Report Regression: End-to-end report generation across all 10 canonical ventures.
"""
import json
from pathlib import Path
import pytest

from app.services.formula_engine import FormulaEngine, formula_engine
from app.services.recommendation_engine import recommendation_engine
from app.services.report_generator import generate_report, to_markdown
from app.services.risk_engine import StartupRiskEngine, risk_engine
from app.services.validator import score_idea
from app.utils.ml_loader import predict_business_models, predict_industry, predict_success


# ---------------------------------------------------------------------------
# 1. Industry Classifier Independent Validation
# ---------------------------------------------------------------------------
def test_industry_classifier_pure_real_evaluation():
    """Verify metrics.json documents holdout evaluation on pure real data and achieves >=90% accuracy."""
    metrics_path = Path(__file__).resolve().parent.parent / "ml" / "artifacts" / "metrics.json"
    assert metrics_path.exists(), "metrics.json must be present in ml/artifacts"

    with open(metrics_path, "r", encoding="utf-8") as f:
        metrics = json.load(f)

    ind = metrics["industry_classifier_evaluation"]
    assert ind["accuracy"] >= 0.90, "Pure real holdout accuracy must be >= 0.90"
    assert ind["pure_real_holdout_accuracy"] >= 0.90, "Pure real accuracy must be documented"
    assert ind["pure_real_macro_f1"] >= 0.90, "Pure real Macro F1 must be >= 0.90"
    assert ind["cv_5fold_mean_accuracy"] >= 0.90, "5-Fold CV mean must be >= 0.90"
    assert ind["evaluation_verdict"] == "GENUINELY_TRAINED_AND_VALIDATED"

    # Runtime inference check on clear domain text
    res = predict_industry("Electronic medical records cloud platform and automated patient billing SaaS")
    assert res["label"] in ["healthtech", "saas"]
    assert res["confidence"] > 0.40


def test_industry_classifier_founder_conversational_prompts():
    """Verify classifier classifies natural founder language across different sectors."""
    cases = [
        ("AI copilot that helps corporate lawyers search through patent databases and prior art", ["saas", "other"]),
        ("Farm to table logistics platform connecting tomato and vegetable growers directly to restaurants", ["agritech", "logistics", "foodtech"]),
        ("Second life lithium ion battery packs for commercial solar storage and backup power", ["cleantech", "other"]),
    ]
    for text, expected in cases:
        pred = predict_industry(text)
        assert pred["label"] in expected, f"Failed for text '{text}': got {pred['label']}"


# ---------------------------------------------------------------------------
# 2. Business Model Classifier Audit & Experimental Labeling
# ---------------------------------------------------------------------------
def test_business_model_classifier_experimental_status():
    """Verify Business Model Classifier is properly disclosed as EXPERIMENTAL in metrics and reports."""
    metrics_path = Path(__file__).resolve().parent.parent / "ml" / "artifacts" / "metrics.json"
    with open(metrics_path, "r", encoding="utf-8") as f:
        metrics = json.load(f)

    bm = metrics["business_model_classifier_evaluation"]
    assert bm["status"] == "EXPERIMENTAL", "Business model classifier must be labeled EXPERIMENTAL"
    assert "out_of_distribution_macro_f1" in bm, "Out-of-distribution evaluation must be recorded"
    assert bm["out_of_distribution_macro_f1"] < 0.80, "OOD Macro F1 must honestly reflect generalization limits"

    # Runtime call check
    preds = predict_business_models("Monthly recurring SaaS subscription software for enterprise team analytics")
    assert isinstance(preds, list)


# ---------------------------------------------------------------------------
# 3. Feasibility Score Calibration (12 Factors)
# ---------------------------------------------------------------------------
def test_feasibility_factor_weights_sum_to_one():
    """Verify that all 12 feasibility dimensions sum to 1.00."""
    idea = {
        "title": "TestIdea",
        "industry": "SaaS",
        "problem": "Manual spreadsheets are slow",
        "solution": "Automated SaaS reporting tool",
        "starting_budget": 500000,
        "interviews_done": 0,
        "paying_customers": 0,
        "team_size": 1,
    }
    result = score_idea(idea)
    dims = result["dimensions"]
    assert len(dims) == 12, f"Expected 12 dimensions, got {len(dims)}"

    total_weight = sum(d["weight"] for d in dims)
    assert abs(total_weight - 1.00) < 1e-4, f"Weights must sum to 1.00, got {total_weight}"


def test_feasibility_zero_traction_confidence_and_demand_calibration():
    """Verify an unvalidated idea (0 interviews, 0 paying customers) is labeled Initial Hypothesis."""
    unvalidated_idea = {
        "title": "CloudAI Pro",
        "industry": "SaaS",
        "problem": "Companies waste time doing manual data entry",
        "solution": "AI automation tool",
        "starting_budget": 200000,
        "interviews_done": 0,
        "paying_customers": 0,
        "team_size": 1,
    }
    res = score_idea(unvalidated_idea)

    # Customer demand dimension should be low (unproven demand)
    demand_dim = next(d for d in res["dimensions"] if d["key"] == "customer_demand")
    assert demand_dim["score"] <= 45, f"Unvalidated demand score {demand_dim['score']} must be <= 45"

    # Confidence level must be Initial Hypothesis
    assert res["confidence_level"] == "Initial Hypothesis", f"Expected Initial Hypothesis, got {res['confidence_level']}"

    # Problem clarity should not be artificially inflated
    clarity_dim = next(d for d in res["dimensions"] if d["key"] == "problem_clarity")
    assert clarity_dim["score"] <= 65, f"Unvalidated problem clarity {clarity_dim['score']} must be <= 65"


def test_feasibility_character_length_does_not_inflate_score():
    """Verify that padding a description with repetitive filler does not inflate the feasibility score."""
    short_idea = {
        "title": "Short Pitch",
        "industry": "SaaS",
        "problem": "Manual invoice tracking takes too long.",
        "solution": "Automated invoice software.",
        "starting_budget": 200000,
        "interviews_done": 0,
        "paying_customers": 0,
        "team_size": 1,
    }
    padded_idea = {
        "title": "Padded Pitch",
        "industry": "SaaS",
        "problem": "Manual invoice tracking takes too long. " * 30,  # 1200+ characters of repetition
        "solution": "Automated invoice software. " * 30,
        "starting_budget": 200000,
        "interviews_done": 0,
        "paying_customers": 0,
        "team_size": 1,
    }
    short_res = score_idea(short_idea)
    padded_res = score_idea(padded_idea)

    # Difference in overall score between short and padded should be zero or negligible (<= 3 points)
    score_diff = abs(padded_res["overall_score"] - short_res["overall_score"])
    assert score_diff <= 3, f"Padded description inflated score by {score_diff} points"


def test_feasibility_empirical_monotonicity_calibrated():
    """Verify that adding real customer interviews and paying customers strictly increases score."""
    base = {
        "title": "PayTrack",
        "industry": "FinTech",
        "problem": "Corporate spend management is fragmented.",
        "solution": "Smart corporate cards with automated expense reconciliation.",
        "starting_budget": 500000,
        "interviews_done": 0,
        "paying_customers": 0,
        "team_size": 1,
    }
    with_discovery = dict(base, interviews_done=12)
    with_traction = dict(with_discovery, paying_customers=5, team_size=2)

    score_base = score_idea(base)["overall_score"]
    score_disc = score_idea(with_discovery)["overall_score"]
    score_trac = score_idea(with_traction)["overall_score"]

    assert score_base < score_disc, f"Base {score_base} should be < discovery {score_disc}"
    assert score_disc < score_trac, f"Discovery {score_disc} should be < traction {score_trac}"


# ---------------------------------------------------------------------------
# 4. Financial Risk Engine Boundary & Downside Shock Validation
# ---------------------------------------------------------------------------
def test_financial_risk_boundary_zero_and_negative_inputs():
    """Verify zero and negative inputs are safely clamped and zero-rev ideas are evaluated as Fragile."""
    engine = FormulaEngine()

    # Zero revenue, zero budget boundary
    zero_inputs = {
        "monthly_revenue": 0.0,
        "monthly_cogs": 0.0,
        "monthly_fixed_opex": 0.0,
        "starting_budget": 0.0,
        "paying_customers": 0,
    }
    result = engine.evaluate_financial_risks(zero_inputs)
    assert result["scenario_resilience_tier"] == "Fragile"
    assert result["scenario_resilience_score"] == 25.0
    assert result["composite_risk_score"] == 45.5
    assert "Moderate" in result["composite_risk_tier"]

    # Negative inputs boundary (should be clamped non-negative without crashing)
    negative_inputs = {
        "monthly_revenue": -5000.0,
        "monthly_cogs": -2000.0,
        "monthly_fixed_opex": -10000.0,
        "starting_budget": -50000.0,
        "paying_customers": -1,
    }
    neg_result = engine.evaluate_financial_risks(negative_inputs)
    assert neg_result["scenario_resilience_tier"] == "Fragile"
    assert neg_result["scenario_resilience_score"] == 25.0
    assert neg_result["composite_risk_score"] == 45.5
    assert "Moderate" in neg_result["composite_risk_tier"]
    assert len(neg_result["dimensions"]) == 7, "Must contain all 7 operational risk dimensions"
    assert "scenario_resilience_score" in neg_result, "Must contain downside shock resilience score"


def test_financial_risk_dimensions_completeness():
    """Verify all 8 dimensions are evaluated with transparent formulas."""
    normal_inputs = {
        "monthly_revenue": 100000.0,
        "monthly_cogs": 30000.0,
        "monthly_fixed_opex": 50000.0,
        "starting_budget": 500000.0,
        "paying_customers": 20,
    }
    res = formula_engine.evaluate_financial_risks(normal_inputs)

    dim_names = [d["name"] for d in res["dimensions"]]
    assert "Cash Runway & Burn Risk" in dim_names
    assert "Break-Even Volume Scale Difficulty" in dim_names
    assert "Unit Contribution & Gross Margin Risk" in dim_names
    assert "Customer Acquisition Cost Sensitivity" in dim_names
    assert "Customer Churn & Defection Exposure" in dim_names
    assert "Working Capital & Buffer Reserve Risk" in dim_names
    assert "Customer Revenue Concentration Risk" in dim_names
    assert "scenario_resilience_score" in res
    assert res["composite_risk_score"] > 0


# ---------------------------------------------------------------------------
# 5. Industry Risk Engine Validation (9 Sectors & Compliance Types)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "industry,sub_ind,biz_model,keywords,expected_sector_keyword",
    [
        ("FinTech", "Corporate Expense SaaS", "B2B SaaS", "fintech payment corporate card", "RBI"),
        ("AgriTech", "Direct-from-Farm Produce", "Marketplace", "agritech produce farm mandi", "e-NAM"),
        ("CleanTech", "Second-Life EV Battery BESS", "Hardware + SaaS", "ev battery cleantech bess", "AIS-156"),
        ("Biotechnology", "Molecular Diagnostics", "Licensing", "biotech molecular diagnostic assay", "CDSCO"),
        ("LegalTech", "Patent Prior-Art Search", "B2B SaaS", "legaltech patent prior art", "Bar Council"),
        ("Drone Services", "Pipeline Aerial Inspection", "Enterprise Service", "drone pipeline uav aerial", "DGCA"),
        ("Construction", "Heavy Equipment Rental", "Equipment Rental", "construction machinery rental excavator", "ICEMA"),
        ("Food & Beverage", "Office Meal Subscription", "Subscription", "food beverage meal subscription tiffin", "FSSAI"),
        ("Enterprise Software", "B2B Billing SaaS", "B2B SaaS", "saas enterprise software billing", "SOC2"),
    ],
)
def test_sector_specific_risks_compliance_type_and_year(industry, sub_ind, biz_model, keywords, expected_sector_keyword):
    """Verify each sector's risks have compliance_type and reference_year and ground in statutory benchmarks."""
    idea = {
        "title": f"Test {industry} Venture",
        "industry": industry,
        "sub_industry": sub_ind,
        "business_model": biz_model,
        "description": keywords,
        "starting_budget": 500000,
        "team_size": 2,
    }
    classification = {"primary_industry": industry, "sub_industry": sub_ind, "business_model": biz_model}
    city_suitability = {"city": "Bengaluru", "country": "India"}
    financial = {"starting_budget": 500000, "unit_economics": {"gross_margin_pct": 65.0, "monthly_net_profit": 10000.0}}

    eval_res = risk_engine.evaluate_risks(idea, classification, city_suitability, financial)
    ind_risks = eval_res["industry_specific_risks"]
    assert len(ind_risks) >= 2, f"Expected sector risks for {industry}"

    # Verify compliance_type and reference_year on every item
    for item in ind_risks:
        assert item["compliance_type"] in ["MANDATORY_STATUTORY", "RECOMMENDED_INDUSTRY_STANDARD"], (
            f"Invalid compliance_type {item.get('compliance_type')} in {item['risk']}"
        )
        assert isinstance(item["reference_year"], int) and item["reference_year"] >= 2017, (
            f"Invalid reference_year {item.get('reference_year')} in {item['risk']}"
        )

    # Verify benchmark keyword in risk text or empirical benchmark
    combined_benchmarks = " ".join(item.get("risk", "") + " " + item.get("empirical_benchmark", "") for item in ind_risks)
    assert expected_sector_keyword.lower() in combined_benchmarks.lower(), (
        f"Expected benchmark containing '{expected_sector_keyword}' in {industry} risks"
    )


def test_fintech_licensing_clarification():
    """Verify FinTech risk explicitly notes that pure expense software does not require direct banking license."""
    idea = {
        "title": "PayTrack Pro",
        "industry": "FinTech",
        "sub_industry": "Corporate Expense SaaS",
        "business_model": "B2B SaaS",
        "description": "Corporate expense management and smart virtual cards.",
    }
    classification = {"primary_industry": "FinTech", "sub_industry": "Corporate Expense SaaS", "business_model": "B2B SaaS"}
    city_suitability = {"city": "Bengaluru", "country": "India"}
    financial = {"starting_budget": 500000, "unit_economics": {"gross_margin_pct": 70.0}}

    eval_res = risk_engine.evaluate_risks(idea, classification, city_suitability, financial)
    regulatory_risk = next(r for r in eval_res["industry_specific_risks"] if "Regulatory" in r["category"])
    assert "does not require a direct banking" in regulatory_risk["evidence_reasoning"]
    assert regulatory_risk["compliance_type"] == "MANDATORY_STATUTORY"
    assert regulatory_risk["reference_year"] == 2023


# ---------------------------------------------------------------------------
# 6. Recommendation Engine Go-to-Market Wedge & Financial Consistency
# ---------------------------------------------------------------------------
def test_recommendation_engine_contextual_wedge():
    """Verify SaaS gets a Vertical/Integration wedge and physical business gets a Geographic wedge."""
    # 1. Digital B2B SaaS
    saas_idea = {
        "title": "PayTrack",
        "industry": "FinTech",
        "sub_industry": "Corporate Expense SaaS",
        "business_model": "B2B SaaS",
        "city": "Bengaluru",
        "starting_budget": 500000,
        "team_size": 2,
    }
    saas_recs = recommendation_engine.generate_recommendations(
        idea=saas_idea,
        classification={"primary_industry": "FinTech", "sub_industry": "Corporate Expense SaaS", "business_model": "B2B SaaS"},
        validation=score_idea(saas_idea),
        financial={"starting_budget": 500000, "unit_economics": {"gross_margin_pct": 70.0, "runway_months": 12.0}},
        risk_assessment={"overall_risk_score": 45},
        market={},
    )
    wedge_rec_saas = next(r for r in saas_recs if r["category"] == "Go-to-Market Strategy")
    assert "Vertical Category Wedge" in wedge_rec_saas["title"]
    assert "10-km" not in wedge_rec_saas["recommendation"]

    # 2. Physical / Hyperlocal business
    food_idea = {
        "title": "MealMate",
        "industry": "Food & Beverage",
        "sub_industry": "Office Lunch Subscription",
        "business_model": "Subscription",
        "city": "Hyderabad",
        "starting_budget": 200000,
        "team_size": 2,
    }
    food_recs = recommendation_engine.generate_recommendations(
        idea=food_idea,
        classification={"primary_industry": "Food & Beverage", "sub_industry": "Office Lunch Subscription", "business_model": "Subscription"},
        validation=score_idea(food_idea),
        financial={"starting_budget": 200000, "unit_economics": {"gross_margin_pct": 55.0, "runway_months": 8.0}},
        risk_assessment={"overall_risk_score": 50},
        market={},
    )
    wedge_rec_food = next(r for r in food_recs if r["category"] == "Go-to-Market Strategy")
    assert "Concentrated Geographic Wedge" in wedge_rec_food["title"]
    assert "10-km" in wedge_rec_food["recommendation"]


def test_recommendation_engine_surplus_capital_consistency():
    """Verify a startup with healthy capital surplus does not receive false deficit recommendations."""
    surplus_idea = {
        "title": "RichTech",
        "industry": "SaaS",
        "starting_budget": 5000000,  # 50 Lakhs healthy budget
        "team_size": 2,
    }
    recs = recommendation_engine.generate_recommendations(
        idea=surplus_idea,
        classification={"primary_industry": "SaaS", "sub_industry": "B2B SaaS", "business_model": "B2B SaaS"},
        validation=score_idea(surplus_idea),
        financial={
            "starting_budget": 5000000,
            "capital_deficit": 0.0,
            "unit_economics": {"gross_margin_pct": 80.0, "runway_months": 18.0},
        },
        risk_assessment={"overall_risk_score": 35},
        market={},
    )
    # Must NOT contain a deficit warning
    deficit_recs = [r for r in recs if "deficit" in r["title"].lower() or "close" in r["title"].lower()]
    assert len(deficit_recs) == 0, f"Found contradictory deficit recommendations: {deficit_recs}"

    # Should contain a prudent capital allocation recommendation
    capital_recs = [r for r in recs if r["category"] == "Capital Allocation"]
    assert len(capital_recs) >= 1
    assert "Protect Starting Runway Reserve" in capital_recs[0]["title"]


# ---------------------------------------------------------------------------
# 7. End-to-End Report Regression across 10 Canonical Archetypes
# ---------------------------------------------------------------------------
ARCHETYPES = [
    ("MealMate", "Food & Beverage", "Affordable home-style daily lunch tiffin delivery for tech workers", 200000),
    ("ReVolt", "CleanTech", "Second-life lithium battery energy storage systems for commercial solar", 500000),
    ("FarmBridge", "AgriTech", "Direct-from-farm produce procurement marketplace connecting FPOs with restaurants", 350000),
    ("PayTrack", "FinTech", "Corporate smart card and real-time automated expense reconciliation SaaS", 600000),
    ("ArenaPlay", "Consumer Services", "On-demand turf sports booking and community league matchmaking platform", 150000),
    ("DroneScan", "Drone Services", "Autonomous aerial thermal drone inspection for cross-country energy pipelines", 800000),
    ("LexPatent", "LegalTech", "AI patent prior-art semantic search and citation invalidation engine", 400000),
    ("GreenSprout", "AgriTech", "Turnkey automated vertical hydroponic rooftop farm systems for urban grocers", 750000),
    ("BuildRent", "Construction", "Online B2B heavy construction equipment and crane rental marketplace", 900000),
    ("BioDiag", "Biotechnology", "Point-of-care rapid molecular diagnostic assays for infectious pathogens", 1200000),
]


@pytest.mark.parametrize("name,industry,description,budget", ARCHETYPES)
def test_archetype_complete_report_generation(name, industry, description, budget):
    """Verify that complete reports generate cleanly with canonical profiles and predictive metadata."""
    idea_payload = {
        "title": name,
        "industry": industry,
        "description": description,
        "problem": f"Operational inefficiencies in {industry}.",
        "solution": description,
        "starting_budget": budget,
        "city": "Bengaluru",
        "country": "India",
        "team_size": 2,
        "interviews_done": 8,
        "paying_customers": 2,
    }
    report = generate_report(idea_payload)

    # 1. Canonical Profile & Core Sections
    assert "canonical_profile" in report
    assert "market" in report
    assert "financial" in report
    assert "swot" in report
    assert "risk_assessment" in report
    assert "recommendations" in report
    assert "predictive_intelligence" in report

    # 2. Predictive Intelligence Audit
    pred = report["predictive_intelligence"]
    assert pred["industry_classifier"]["status"] == "OPERATIONAL"
    assert pred["business_model_classifier"]["status"] == "EXPERIMENTAL"
    assert pred["success_probability_model"]["status"] == "SAFELY_GATED"
    assert pred["success_probability_model"]["runtime_prediction"] is None

    # 3. Markdown Formatting
    md = to_markdown(report)
    assert f"# {name} — FounderForge AI 2.0 Business Intelligence Report" in md
    assert "## 11. Predictive Intelligence & Model Provenance Metadata" in md
    assert "EXPERIMENTAL" in md
    assert "SAFELY_GATED" in md
