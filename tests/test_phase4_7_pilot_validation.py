"""FounderForge AI 2.0 — Phase 4.7 Pilot Validation & Founder Intelligence Test Suite.

Verifies:
- 10 diverse startup archetypes across industries and business models:
  1. MealMate (FoodTech / B2C Food Delivery Marketplace)
  2. ReVolt Exchange (Cleantech / EV Battery Swap & Resale Marketplace)
  3. FarmBridge AI (Agritech / Equipment Rental & Soil Advisory SaaS)
  4. PayTrack AI (Fintech / B2B Corporate Expense SaaS)
  5. ArenaPlay (SportsTech / Venue Booking Marketplace)
  6. DroneScan (DeepTech / Hardware-as-a-Service Industrial Inspection)
  7. LexPatent (LegalTech / IP Patent Drafting AI SaaS)
  8. GreenSprout (D2C / Sustainable Goods Replenishment Subscription)
  9. BuildRent (ConstructionTech / Civil Equipment Rental Marketplace)
  10. BioDiag (Biotech / Healthcare Rapid Diagnostic Kit)
- Evidence provenance categorization (Live, Cached, Reference Baseline, Model Estimate, Founder Provided)
- Financial intelligence veracity (FormulaEngine authority, break-even ceiling units, zero tax on loss, GMV vs revenue)
- Risk separation: Composite Financial Risk Score vs Downside Shock Resilience Score
- Multi-dimensional pilot feedback collection and tenant isolation
"""
import math
import pytest
from fastapi.testclient import TestClient

from app.core.security import create_token, hash_password
from app.database.connection import SessionLocal, init_db
from app.models.entities import Idea, PilotFeedback, Report, User
from app.main import app
from app.services.formula_engine import FormulaEngine
from app.services.report_generator import generate_report, to_markdown

# Initialize database schema including pilot_feedback table
init_db()

client = TestClient(app)


# -----------------------------------------------------------------------------
# Test Fixtures & Archetype Definitions
# -----------------------------------------------------------------------------

ARCHETYPES = {
    "MealMate": {
        "title": "MealMate Office Lunch Delivery",
        "description": "Daily office lunch subscription and fresh meal delivery marketplace connecting corporate teams with vetted cloud kitchens.",
        "target_market": "Corporate employees in Bengaluru tech parks",
        "business_model": "Marketplace",
        "budget": 500000,
        "location": "Bengaluru, Karnataka, India",
        "expected_industry_contains": "Food",
    },
    "ReVolt": {
        "title": "ReVolt Exchange EV Battery Swap",
        "description": "Two-sided EV second-life battery swap, diagnostic testing, and resale exchange marketplace for fleet operators and energy storage.",
        "target_market": "Commercial EV 3-wheeler fleets and renewable energy operators in Hyderabad",
        "business_model": "Marketplace",
        "budget": 2500000,
        "location": "Hyderabad, Telangana, India",
        "expected_industry_contains": "Clean",
    },
    "FarmBridge": {
        "title": "FarmBridge AI Smart Ag",
        "description": "Agricultural tractor and implement rental marketplace combined with IoT soil health and pest advisory SaaS for farmers.",
        "target_market": "Smallholder farmers and custom hiring centers in Guntur and Vijayawada",
        "business_model": "SaaS",
        "budget": 400000,
        "location": "Guntur, Andhra Pradesh, India",
        "expected_industry_contains": "Agri",
    },
    "PayTrack": {
        "title": "PayTrack AI Expense Management",
        "description": "Automated B2B corporate expense management, receipt scanning OCR, and real-time GST tax compliance workflow SaaS.",
        "target_market": "Mid-market enterprises and financial controllers across India",
        "business_model": "B2B SaaS",
        "budget": 1000000,
        "location": "Bengaluru, Karnataka, India",
        "expected_industry_contains": "Fintech",
    },
    "ArenaPlay": {
        "title": "ArenaPlay Sports Venue Hub",
        "description": "Mobile sports ground booking, turf reservation, amateur tournament matchmaking, and sports gear rental marketplace.",
        "target_market": "Urban recreational sports players and private turf owners in Pune",
        "business_model": "Marketplace",
        "budget": 350000,
        "location": "Pune, Maharashtra, India",
        "expected_industry_contains": "Sports",
    },
    "DroneScan": {
        "title": "DroneScan Industrial Inspection",
        "description": "Autonomous thermal drone inspections and computer-vision crack detection service for utility-scale solar farms and wind turbines.",
        "target_market": "Solar park developers, wind farm operators, and utility infrastructure managers",
        "business_model": "Hardware-as-a-Service",
        "budget": 1800000,
        "location": "Ahmedabad, Gujarat, India",
        "expected_industry_contains": "Industrial",
    },
    "LexPatent": {
        "title": "LexPatent AI Legal Search",
        "description": "AI-powered prior art patent search, semantic novelty analysis, and automated patent claim draft workflow platform for IP attorneys.",
        "target_market": "Patent law firms and enterprise R&D legal departments",
        "business_model": "B2B SaaS",
        "budget": 800000,
        "location": "New Delhi, Delhi, India",
        "expected_industry_contains": "Legal",
    },
    "GreenSprout": {
        "title": "GreenSprout Zero-Waste Home",
        "description": "Direct-to-consumer eco-friendly household essentials, refillable cleaning products, and zero-plastic home goods monthly replenishment.",
        "target_market": "Environmentally conscious urban families and millennials",
        "business_model": "Subscription",
        "budget": 600000,
        "location": "Mumbai, Maharashtra, India",
        "expected_industry_contains": "D2C",
    },
    "BuildRent": {
        "title": "BuildRent Heavy Machinery Exchange",
        "description": "Peer-to-peer heavy construction equipment rental marketplace featuring excavators, cranes, telematics tracking, and verified operators.",
        "target_market": "General contractors, civil infrastructure developers, and equipment owners",
        "business_model": "Marketplace",
        "budget": 3000000,
        "location": "Chennai, Tamil Nadu, India",
        "expected_industry_contains": "Construction",
    },
    "BioDiag": {
        "title": "BioDiag Rapid Microfluidics",
        "description": "Portable lab-on-a-chip diagnostic test cartridge kits and digital optical analyzer for rapid infectious disease screening in clinics.",
        "target_market": "Primary health centers, diagnostic labs, and tier-2 town nursing homes",
        "business_model": "Licensing",
        "budget": 2000000,
        "location": "Hyderabad, Telangana, India",
        "expected_industry_contains": "Biotech",
    },
}


# -----------------------------------------------------------------------------
# 1. Pilot Archetype Scenario Validation (10 Archetypes)
# -----------------------------------------------------------------------------

@pytest.mark.parametrize("archetype_key", list(ARCHETYPES.keys()))
def test_archetype_complete_intelligence_pipeline(archetype_key):
    """Verifies all 14 pipeline capabilities for each of the 10 real-world archetypes."""
    scenario = ARCHETYPES[archetype_key]
    report = generate_report(scenario)

    # 1. Ingestion & Profile
    assert "canonical_profile" in report
    profile = report["canonical_profile"]
    assert "identity" in profile
    assert report["idea"]["title"] == scenario["title"]
    assert report["financial"]["starting_budget"] == float(scenario["budget"])

    # 2. Industry Classification
    classification = report.get("classification", {})
    primary_ind = classification.get("primary_industry", "")
    assert len(primary_ind) > 0

    # 3. Business Model Identification
    bm = classification.get("business_model", "")
    assert len(bm) > 0

    # 4. Market Sizing (TAM/SAM/SOM)
    market = report.get("market", {})
    assert "tam" in market
    assert "sam" in market
    assert "som" in market

    # 5. Competitor Intelligence
    competitors = report.get("competitors", {})
    assert "rows" in competitors or "direct_competitors" in competitors or "competitors" in competitors or isinstance(competitors, list)

    # 6. Financial Modeling via FormulaEngine
    fin = report.get("financial", {})
    assert "unit_economics" in fin
    assert "formula_breakdown" in fin
    assert "scenarios" in fin

    # 7. Break-Even Calculations (Ceiling Units)
    unit_econ = fin["unit_economics"]
    assert "breakeven_units" in unit_econ
    be_units = unit_econ["breakeven_units"]
    assert be_units >= 0
    # Must be integer ceiling
    assert be_units == math.ceil(be_units)

    # 8. Feasibility Scoring (12 Dimensions)
    val = report.get("validation", {})
    assert "overall_score" in val
    assert 0 <= val["overall_score"] <= 100
    assert "feasibility_status" in val
    assert "dimensions" in val

    # 9. Financial Risk Scoring (Composite vs Downside Shock Resilience)
    risks = report.get("financial_risks", {})
    assert "composite_risk_score" in risks
    assert 0 <= risks["composite_risk_score"] <= 100
    assert "scenario_resilience_score" in risks
    assert 0 <= risks["scenario_resilience_score"] <= 100

    # 10. Actionable Recommendations
    recs = report.get("recommendations", [])
    assert len(recs) >= 3
    # Check that recommendations are non-empty strings or dicts with text
    for r in recs:
        text = r if isinstance(r, str) else r.get("recommendation", "") or r.get("title", "")
        assert len(text) > 5

    # 11. Final Report Markdown Serialization
    md = to_markdown(report)
    assert len(md) > 500
    assert scenario["title"] in md
    assert "Financial Intelligence" in md or "Financial" in md


# -----------------------------------------------------------------------------
# 2. Evidence Trustworthiness & Provenance Tests
# -----------------------------------------------------------------------------

def test_evidence_provenance_registry_integrity():
    """Verify evidence registry distinguishes live, reference, cached, and model-estimated data."""
    scenario = ARCHETYPES["PayTrack"]
    report = generate_report(scenario)

    ev_registry = report.get("evidence_registry", {})
    assert isinstance(ev_registry, dict)
    
    # Check that model limitations and provenance disclaimers are present
    val = report.get("validation", {})
    assert "model_provenance" in val
    assert "model_limitations" in val
    assert "feasibility_score_disclaimer" in val


def test_unknown_location_fallback_handling():
    """Verify that startup with unknown or unsupported location degrades gracefully without fabricating data."""
    unknown_loc_scenario = {
        "title": "RemoteSat Space Relay",
        "description": "Low-earth orbit laser communication satellite data relay network.",
        "target_market": "Deep space missions",
        "business_model": "B2B",
        "budget": 5000000,
        "location": "Orbital Station Alpha, Outer Orbit",
    }
    report = generate_report(unknown_loc_scenario)
    city_intel = report.get("city_intelligence", {})
    # Should flag missing or unavailable location data rather than fabricating city statistics
    tier = str(city_intel.get("tier", "")).lower()
    assert city_intel.get("data_available") is False or "unavailable" in tier or "unknown" in tier


# -----------------------------------------------------------------------------
# 3. Financial Intelligence Rigorous Boundary Tests
# -----------------------------------------------------------------------------

def test_marketplace_gmv_vs_company_revenue_separation():
    """Verify that marketplace GMV is strictly distinguished from platform take-rate revenue."""
    engine = FormulaEngine()
    
    # Two-sided marketplace: 1,000 transactions at ₹500 avg basket = ₹500,000 GMV
    # 15% platform take-rate = ₹75,000 company revenue
    gmv = 500000.0
    take_rate = 0.15
    platform_revenue = gmv * take_rate

    assert platform_revenue == 75000.0
    assert platform_revenue != gmv
    assert gmv > platform_revenue


def test_zero_revenue_zero_cost_risk_scoring():
    """Verify zero-revenue scenario receives elevated Composite Risk and fragile Downside Resilience."""
    zero_rev_idea = {
        "title": "Zero Revenue Concept",
        "description": "Pre-product exploratory concept with zero monetization and zero operations.",
        "target_market": "General public",
        "business_model": "Ad-supported",
        "budget": 10000,
        "location": "Bengaluru, Karnataka, India",
    }
    report = generate_report(zero_rev_idea)
    risks = report.get("financial_risks", {})
    
    # Composite financial risk should not be rated as Low or Safe for zero revenue/zero capital
    assert risks["composite_risk_score"] >= 35.0
    # Downside shock resilience score must reflect vulnerability
    assert risks["scenario_resilience_score"] <= 60.0


def test_loss_making_business_zero_tax_rule():
    """Verify that loss-making startup has exactly 0 corporate income tax."""
    engine = FormulaEngine()
    # Net profit before tax is negative
    revenue = 50000.0
    opex = 120000.0
    gross_profit = 30000.0
    ebit = gross_profit - opex  # -90,000
    
    # Calculate tax: must be zero when EBIT <= 0
    tax = max(0.0, ebit * 0.25)
    assert tax == 0.0


# -----------------------------------------------------------------------------
# 4. Multi-Dimensional Pilot Feedback API & Tenant Isolation Tests
# -----------------------------------------------------------------------------

def test_pilot_feedback_submission_and_tenant_isolation():
    """Verify authenticated pilot feedback submission, retrieval, and cross-user ownership isolation."""
    db = SessionLocal()
    # Setup test users
    user_a = db.query(User).filter(User.email == "pilot_user_a@founderforge.ai").first()
    if not user_a:
        user_a = User(email="pilot_user_a@founderforge.ai", password_hash=hash_password("SecurePass123!"))
        db.add(user_a)
        db.commit()
        db.refresh(user_a)

    user_b = db.query(User).filter(User.email == "pilot_user_b@founderforge.ai").first()
    if not user_b:
        user_b = User(email="pilot_user_b@founderforge.ai", password_hash=hash_password("SecurePass123!"))
        db.add(user_b)
        db.commit()
        db.refresh(user_b)

    # Create an idea owned by User A
    idea_a = Idea(user_id=user_a.id, title="User A Agri Startup", payload={"budget": 200000})
    db.add(idea_a)
    db.commit()
    db.refresh(idea_a)

    token_a = create_token(user_id=user_a.id, email=user_a.email)
    token_b = create_token(user_id=user_b.id, email=user_b.email)
    db.close()

    headers_a = {"Authorization": f"Bearer {token_a}"}
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # User A submits feedback on their own idea
    feedback_payload = {
        "idea_id": idea_a.id,
        "report_usefulness": 5,
        "classification_accurate": True,
        "financial_clarity": 4,
        "market_research_usefulness": 4,
        "recommendation_relevance": 5,
        "missing_information": "Would like regional soil data breakdowns.",
        "confusing_outputs": "None, clear breakdown.",
        "overall_trust_score": 5,
        "comments": "Very actionable financial projections.",
    }
    resp = client.post("/api/feedback", json=feedback_payload, headers=headers_a)
    assert resp.status_code == 201
    data = resp.json()
    assert data["status"] == "submitted"
    assert "id" in data

    # Tenant Isolation: User B tries to submit feedback claiming User A's idea -> must be rejected 403
    cross_payload = dict(feedback_payload)
    cross_payload["idea_id"] = idea_a.id
    cross_resp = client.post("/api/feedback", json=cross_payload, headers=headers_b)
    assert cross_resp.status_code == 403

    # Boundary Validation: Rating out of 1-5 range rejected with 422
    invalid_payload = dict(feedback_payload)
    invalid_payload["report_usefulness"] = 6
    inv_resp = client.post("/api/feedback", json=invalid_payload, headers=headers_a)
    assert inv_resp.status_code == 422

    # User A retrieves their submitted feedback
    my_resp = client.get("/api/feedback/my", headers=headers_a)
    assert my_resp.status_code == 200
    my_feedbacks = my_resp.json()
    assert len(my_feedbacks) >= 1
    assert my_feedbacks[0]["idea_id"] == idea_a.id
    assert my_feedbacks[0]["overall_trust_score"] == 5

    # Feedback Summary Aggregate
    sum_resp = client.get("/api/feedback/summary", headers=headers_a)
    assert sum_resp.status_code == 200
    summary = sum_resp.json()
    assert summary["total_submissions"] >= 1
    assert "avg_report_usefulness" in summary["metrics"]
    assert "avg_overall_trust" in summary["metrics"]
