"""Regression tests for Phase 1 intelligence reliability contracts."""
from app.services.classification_engine import classify_startup_idea
from app.services.connectors.world_bank_wdi import WorldBankWDIConnector
from app.services.market_research import build_market
from app.services.report_generator import generate_report
from app.services.startup_profile import build_startup_profile


def test_canonical_profile_preserves_input_and_is_used_by_report():
    idea = {
        "title": "PayTrack AI", "industry": "FinTech",
        "description": "Expense management and cash-flow analytics SaaS for freelancers and small businesses.",
        "city": "Bengaluru", "country": "India", "budget_amount": 300000,
    }
    frozen, profile = build_startup_profile(idea)
    report = generate_report(idea)
    assert profile["identity"]["original_description"] == idea["description"]
    assert frozen["classification"] is not None
    assert report["classification"]["primary_industry"] == profile["identity"]["industry"]
    assert report["canonical_profile"]["identity"]["original_description"] == idea["description"]


def test_cross_industry_classification_and_model_extraction():
    cases = [
        ("MealMate", "Meal subscription service connecting office workers to meal providers with recurring plans.", "Food", "Subscription"),
        ("ReVolt Exchange", "EV battery reuse marketplace matching fleet operators and storage buyers; earns transaction commission.", "EV", "Marketplace"),
        ("FarmBridge AI", "Agricultural produce marketplace connecting farmers with commercial produce buyers and taking commission.", "Agri", "Marketplace"),
        ("PayTrack AI", "Expense management SaaS for freelancers with monthly subscriptions.", "FinTech", "SaaS"),
        ("BuildFlow", "Construction workflow software for contractors to manage permits, material orders and site labour.", "Construction", "SaaS"),
        ("ArenaPlay", "Multiplayer mobile game with cosmetic in-app purchases and battle passes.", "Gaming", "In-App"),
        ("GeneSense", "RNA diagnostic assay startup selling pathogen test kits to hospital laboratories.", "Biotechnology", "Licensing"),
    ]
    for title, text, industry_fragment, model_fragment in cases:
        result = classify_startup_idea(text, title)
        assert industry_fragment.lower() in result["primary_industry"].lower()
        assert model_fragment.lower() in result["business_model"].lower() or model_fragment.lower() in result["revenue_model"].lower()
        assert result["classification_evidence"]["method"]


def test_unfamiliar_idea_is_marked_for_review_not_presented_as_verified():
    result = classify_startup_idea("Carbon accounting workflow for ocean freight insurers using satellite data and regulatory reporting.")
    assert result["classification_status"] == "needs_review"
    assert result["confidence"] < 0.60


def test_market_needs_the_canonical_classification_and_labels_estimates():
    frozen, _ = build_startup_profile({"title": "MealMate", "description": "Weekly tiffin subscription for office workers.", "city": "Vijayawada"})
    market = build_market(dict(frozen))
    assert market["data_status"] == "MODEL_ESTIMATE"
    assert "assumption" in market["limitations"].lower()


def test_reference_connector_never_claims_live_data_without_a_retrieval():
    record = WorldBankWDIConnector().get_country_indicators("India")
    assert record["data_status"] in {"LIVE_RETRIEVED", "CACHED", "REFERENCE_BASELINE"}
    assert record["_provenance"]["verification_status"] == record["data_status"]
