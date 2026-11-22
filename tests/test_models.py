from ml.src.preprocessing import FEATURE_COLUMNS, build_features, generate_synthetic_startups, keyword_industry
from app.utils.ml_loader import predict_industry, predict_success, forecast_priors, find_similar


def test_build_features_has_all_columns():
    f = build_features({"customers": 100, "orders_per_customer": 2, "revenue_per_order": 10, "monthly_costs": 500})
    assert set(FEATURE_COLUMNS) <= set(f)
    assert f["margin_ratio"] == 0.75


def test_synthetic_data_shape():
    df = generate_synthetic_startups(200)
    assert set(FEATURE_COLUMNS + ["success"]) <= set(df.columns)


def test_keyword_industry():
    assert keyword_industry("online learning courses for students")["label"] == "edtech"


def test_real_industry_classifier():
    res = predict_industry("A mobile app for ordering hostel dinners and late night meals")
    assert res["label"] == "foodtech"
    assert res["source"] == "model"
    assert 0.0 <= res["confidence"] <= 1.0


def test_real_success_model():
    prob = predict_success({
        "customers": 200, "orders_per_customer": 4, "revenue_per_order": 25,
        "monthly_costs": 1500, "interviews_done": 8, "paying_customers": 12, "team_size": 3,
        "problem": "Students lack late night healthy meals",
        "solution": "App to order food delivery from hostel kitchens",
        "revenue_model": "Commission per meal order"
    })
    # The bundled outcome artifact is intentionally disabled until a
    # leakage-free external evaluation is available.
    assert prob is None


def test_real_forecast_priors():
    priors = forecast_priors()
    assert "monthly_growth" in priors
    assert "data_source" in priors or "Crunchbase" in str(priors)


def test_enriched_competitors():
    matches = find_similar("restaurant food delivery and meal kits", k=3)
    assert len(matches) > 0
    assert any("name" in m for m in matches)
