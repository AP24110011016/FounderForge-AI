"""Unit tests for Central Mathematical Formula Engine in FounderForge AI 2.0."""
import pytest
from app.services.formula_engine import formula_engine


def test_revenue_and_profit_hierarchy():
    # 1. Single stream revenue
    r = formula_engine.calculate_revenue(customers=100, price_per_unit=1500, frequency_per_month=1)
    assert r["value"] == 150000.0
    assert "×" in r["formula"]

    # 2. Gross profit
    gp = formula_engine.calculate_gross_profit(revenue=150000, cogs=45000)
    assert gp["value"] == 105000.0

    # 3. Gross margin %
    gm = formula_engine.calculate_gross_margin(gross_profit=105000, revenue=150000)
    assert gm["value"] == 70.0

    # 4. Operating profit
    ebitda = formula_engine.calculate_operating_profit(gross_profit=105000, fixed_opex=35000)
    assert ebitda["value"] == 70000.0

    # 5. Net profit
    np = formula_engine.calculate_net_profit(operating_profit=70000, tax_rate_pct=20.0)
    assert np["value"] == 56000.0

    # 6. Net margin %
    nm = formula_engine.calculate_net_margin(net_profit=56000, revenue=150000)
    assert nm["value"] == 37.33


def test_multi_stream_revenue():
    streams = [
        {"name": "SaaS Subscriptions", "volume": 50, "price": 2000},
        {"name": "Add-on API Telemetry", "volume": 200, "price": 150},
    ]
    ms = formula_engine.calculate_multi_stream_revenue(streams)
    assert ms["value"] == 130000.0
    assert len(ms["inputs"]["breakdown"]) == 2


def test_unit_economics_and_breakeven():
    cm = formula_engine.calculate_contribution_margin(selling_price=500, variable_cost=150)
    assert cm["value"] == 350.0

    cmr = formula_engine.calculate_contribution_margin_ratio(contribution_margin=350, selling_price=500)
    assert cmr["value"] == 0.70

    be_units = formula_engine.calculate_breakeven_units(fixed_costs=70000, contribution_margin=350)
    assert be_units["value"] == 200.0

    be_rev = formula_engine.calculate_breakeven_revenue(fixed_costs=70000, contribution_margin_ratio=0.70)
    assert be_rev["value"] == 100000.0


def test_runway_and_burn_rate():
    burn = formula_engine.calculate_burn_rate(total_cash_outlays=100000, cash_inflows=40000)
    assert burn["value"] == 60000.0

    # Runway with positive burn
    runway = formula_engine.calculate_runway(available_cash=300000, net_burn=60000)
    assert runway["value"] == 5.0

    # Runway with zero or negative burn (cashflow positive)
    runway_pos = formula_engine.calculate_runway(available_cash=300000, net_burn=-10000)
    assert runway_pos["value"] == 999.0
    assert "Sustainable" in runway_pos["interpretation"]


def test_ltv_cac():
    cac = formula_engine.calculate_cac(total_sales_marketing_cost=50000, new_customers_acquired=25)
    assert cac["value"] == 2000.0

    ltv = formula_engine.calculate_ltv(arpu_monthly=1000, gross_margin_pct=75.0, avg_lifetime_months=12)
    assert ltv["value"] == 9000.0

    ratio = formula_engine.calculate_ltv_cac_ratio(ltv=9000, cac=2000)
    assert ratio["value"] == 4.5
    assert ratio["interpretation"] == "Healthy unit scalability (>3.0x threshold achieved)."


def test_market_sizing():
    ms = formula_engine.calculate_market_sizing(
        total_potential_customers=100000,
        annual_spend_per_customer=5000,
        sam_pct=10.0,
        som_pct=4.0,
    )
    assert ms["tam"]["value"] == 500000000.0
    assert ms["sam"]["value"] == 50000000.0
    assert ms["som"]["value"] == 2000000.0


def test_weighted_scoring_and_risk():
    dims = [
        {"name": "problem", "score": 80, "weight": 0.20},
        {"name": "demand", "score": 75, "weight": 0.25},
        {"name": "competition", "score": 70, "weight": 0.15},
        {"name": "revenue", "score": 85, "weight": 0.20},
        {"name": "execution", "score": 80, "weight": 0.10},
        {"name": "ml", "score": 75, "weight": 0.10},
    ]
    res = formula_engine.calculate_weighted_score(dims)
    assert res["value"] == 77.8

    risks = [
        {"category": "Market Risk", "score": 30, "weight": 0.25},
        {"category": "Financial Risk", "score": 40, "weight": 0.25},
        {"category": "Execution Risk", "score": 35, "weight": 0.25},
        {"category": "Regulatory Risk", "score": 20, "weight": 0.25},
    ]
    rk = formula_engine.calculate_risk_score(risks)
    assert rk["value"] == 31.2


def test_working_capital_and_initial_capital():
    wc = formula_engine.calculate_working_capital_reserve(monthly_fixed_opex=50000, reserve_months=3)
    assert wc["value"] == 150000.0
    assert "3-Month" in wc["metric"]

    ic = formula_engine.calculate_initial_capital(setup_capex=200000, working_capital_reserve=150000)
    assert ic["value"] == 350000.0

    metrics = formula_engine.calculate_financial_metrics({
        "monthly_fixed_opex": 50000.0,
        "price_per_unit": 500.0,
        "variable_cost_per_unit": 100.0,
        "paying_units": 200,
        "setup_capex": 200000.0,
        "starting_budget": 500000.0,
    })
    assert metrics["monthly_gross_revenue"] == 100000.0
    assert metrics["gross_profit"] == 80000.0
    assert metrics["operating_profit"] == 30000.0
    assert metrics["tax_provision"] == 7500.0
    assert metrics["monthly_net_profit"] == 22500.0
    assert metrics["breakeven_units"] == 125  # 50000 / 400 = 125
    assert metrics["total_initial_investment"] == 350000.0
    assert metrics["capital_surplus"] == 150000.0
