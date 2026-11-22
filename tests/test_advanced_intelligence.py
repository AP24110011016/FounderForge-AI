"""Tests for Advanced ML Models, Risk Engine, and Canonical Schema in FounderForge AI 2.0."""
import pytest
from app.utils.ml_loader import predict_business_models, predict_industry
from app.services.risk_engine import risk_engine
from app.services.report_generator import generate_report, to_markdown
from app.schemas.canonical_startup import CanonicalStartupProfile, StartupIdentity, ProblemAndProduct, CustomerProfile, MarketProfile, FounderAndTeam, ValidationTraction, FinancialProfile, ExecutionProfile, ExternalEvidenceProfile


def test_multi_label_business_model_classifier():
    # 1. B2B SaaS
    saas_text = "Monthly cloud subscription SaaS platform with per-seat billing and automated workflow API"
    models_saas = predict_business_models(saas_text)
    assert any("SaaS" in m for m in models_saas)

    # 2. Marketplace
    marketplace_text = "Mobile tractor and farming equipment rental marketplace connecting smallholder farmers with equipment owners taking 10% commission"
    models_mkt = predict_business_models(marketplace_text)
    assert any("Marketplace" in m for m in models_mkt)

    # 3. Hardware Hybrid
    hardware_text = "Commercial fleet GPS tracking OBD-II hardware telematics devices sold upfront with monthly cloud monitoring fee"
    models_hw = predict_business_models(hardware_text)
    assert any("Hardware" in m or "Hybrid" in m or "SaaS" in m for m in models_hw)


def test_risk_classification_engine():
    idea = {
        "title": "Test Deficit Venture",
        "team_size": 1,
        "interviews_done": 0,
        "paying_customers": 0,
    }
    classification = {"primary_industry": "FinTech", "business_model": "Transactional"}
    city_suitability = {"city": "Vijayawada", "country": "India"}
    financial = {
        "initial_investment": {"capital_difference": -200000.0},
        "unit_economics": {"monthly_net_profit": -15000.0, "gross_margin_pct": 25.0},
    }

    res = risk_engine.evaluate_risks(idea, classification, city_suitability, financial)
    assert "overall_risk_score" in res
    assert 0 <= res["overall_risk_score"] <= 100
    assert res["risk_tier"] in ["Substantial Operational Risk", "Critical Strategic Risk", "Moderate Operational Risk"]
    assert len(res["matrix"]) >= 4

    # Financial risk should be elevated due to capital shortfall and negative net profit
    fin_factor = next(f for f in res["factors"] if "Financial" in f["category"])
    assert fin_factor["score"] >= 70.0


def test_canonical_startup_schema_validation():
    canonical = CanonicalStartupProfile(
        identity=StartupIdentity(title="CloudForge AI", industry="SaaS", sub_industry="DevTools", business_model="B2B SaaS"),
        problem_and_product=ProblemAndProduct(problem_statement="Slow cloud deployments", proposed_solution="AI workflow agent"),
        customer=CustomerProfile(target_customer="DevOps engineers", city="Bengaluru", country="India"),
        market=MarketProfile(tam_estimate=50000000.0, sam_estimate=5000000.0, som_estimate=500000.0),
        team=FounderAndTeam(team_size=2),
        validation=ValidationTraction(interviews_done=10, paying_customers=3),
        financial=FinancialProfile(currency="INR", starting_budget=500000.0, monthly_gross_revenue=75000.0),
        execution=ExecutionProfile(launch_timeline_days=60),
        evidence=ExternalEvidenceProfile(evidence_coverage_pct=50),
    )
    assert canonical.identity.title == "CloudForge AI"
    assert canonical.financial.monthly_gross_revenue == 75000.0
    assert canonical.validation.paying_customers == 3


def test_report_includes_formula_breakdown_and_seven_datasets():
    idea = {
        "title": "ClinicPulse AI",
        "description": "AI clinic scheduling and digital prescriptions for outpatient medical clinics.",
        "city": "Bengaluru",
        "budget": "₹5–10 lakh",
    }
    rep = generate_report(idea)

    # 1. Formula breakdown present in financial module
    assert "formula_breakdown" in rep["financial"]
    fb = rep["financial"]["formula_breakdown"]
    assert len(fb) >= 10
    metric_names = [row["metric"] for row in fb]
    assert "Monthly Gross Revenue" in metric_names
    assert "Gross Profit" in metric_names
    assert "Operating Profit (EBITDA)" in metric_names
    assert "Monthly Net Profit" in metric_names
    assert "Break-Even Delivered Volume" in metric_names

    # 2. Evidence registry has records from the 7 integrated datasets
    ev = rep["evidence_registry"]
    assert ev["total_evidence_claims"] >= 10
    source_titles = " ".join([r["source_title"] for r in ev["records"]])
    assert "World Bank" in source_titles
    assert "OECD" in source_titles
    assert "Global Entrepreneurship Monitor" in source_titles or "GEM" in source_titles
    assert "CREST IIT Madras" in source_titles or "Startup India" in source_titles
    assert "Crunchbase" in source_titles

    # 3. Markdown output contains formula table
    md = to_markdown(rep)
    assert "Analytical Calculation Formulas & Mathematical Transparency" in md
    assert "Gross Profit" in md
    assert "Operating Profit" in md
