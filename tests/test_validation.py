from app.services.financial_engine import monthly_scenario
from app.services.report_generator import generate_report, to_markdown

IDEA = dict(title="HostelEats", problem="Hostel students struggle to get affordable meals late at night",
            solution="A late-night meal ordering app for hostels", description="", target_customer="Hostel students",
            revenue_model="Fee per order", region="India", customers=300, orders_per_customer=8,
            revenue_per_order=15, monthly_costs=0, interviews_done=4, paying_customers=0, team_size=2)


def test_example_scenario_matches_spec():
    s = monthly_scenario(300, 8, 15)
    assert s["orders_per_month"] == 2400
    assert s["monthly_platform_revenue"] == 36000
    assert s["label"] == "Scenario, not a forecast"
    assert "customer churn" in s["excludes"]


def test_every_score_has_reason_and_evidence_split():
    report = generate_report(IDEA)
    for d in report["validation"]["dimensions"]:
        assert 0 <= d["score"] <= 100
        assert d["why"]
        assert "evidence" in d and "assumptions" in d and "next_steps" in d
    assert 0 <= report["validation"]["overall_score"] <= 100


def test_paying_customers_raise_demand_score():
    base = generate_report(IDEA)["validation"]["dimensions"][1]["score"]
    paid = generate_report({**IDEA, "paying_customers": 10})["validation"]["dimensions"][1]["score"]
    assert paid > base


def test_markdown_contains_calculation():
    assert "₹36,000" in to_markdown(generate_report(IDEA))
