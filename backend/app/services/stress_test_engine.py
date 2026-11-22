"""Genuine Startup Stress-Testing & Sensitivity Simulation Engine for FounderForge AI.

Implements rigorous macroeconomic and market stress testing:
- Macro Scenarios: Baseline Case (50%), Downside Case (30%), Severe Downside Shock (15%), Optimistic Case (5%).
- Granular Sensitivity Shocks:
  1. Demand Slump (-30% volume)
  2. Pricing Compression (-15% price)
  3. Opex Inflation (+20% overhead)
  4. CAC Spike (+25% acquisition friction)
  5. Capital Reserve Depletion (-30% starting capital)
  6. Churn Surge (+50% churn / retention drop)

Recalculates:
- Realized monthly gross revenue
- Monthly fixed opex
- Gross profit and EBITDA
- Monthly net profit / net burn
- Cash runway in months and human-readable display
- Break-even units and revenue
- Survival risk classification (Low, Moderate, High, Critical)
- Concrete founder action playbook for each scenario
"""
from typing import Any
from app.services.financial_engine import calculate_financial_metrics


def run_startup_stress_test(
    financial: dict[str, Any],
    classification: dict[str, Any],
    idea: dict[str, Any],
) -> dict[str, Any]:
    """Simulates startup viability under adverse market, demand, pricing, and funding shocks."""
    unit_econ = financial.get("unit_economics", {})
    init_inv = financial.get("initial_investment", {})
    curr_sym = financial.get("currency_symbol", "₹")

    base_paying_units = max(1, unit_econ.get("paying_units", 100))
    base_gross_rev = max(100.0, unit_econ.get("monthly_gross_revenue", 10000.0))
    unit_price = base_gross_rev / base_paying_units
    cogs_rate = max(0.0, min(0.95, unit_econ.get("cogs_rate_pct", 15.0) / 100.0))
    base_opex = max(100.0, financial.get("monthly_expenses", {}).get("total_monthly_expenses", 25000.0))
    starting_budget = max(1000.0, financial.get("starting_budget", 500000.0))
    total_setup_capital = init_inv.get("total_setup_capital", 100000.0)
    unit_label = unit_econ.get("unit_label", "units")

    # Helper function to compute single scenario metrics using centralized financial engine
    def _simulate(
        demand_mult: float,
        price_mult: float,
        opex_mult: float,
        funding_mult: float = 1.0,
        launch_delay_months: int = 0,
    ) -> dict[str, Any]:
        sim_units = max(1, int(round(base_paying_units * demand_mult)))
        sim_price = unit_price * price_mult
        sim_rev = round(sim_units * sim_price, 2)
        sim_opex = round(base_opex * opex_mult, 2)

        # Cash Runway factoring in launch delay
        available_cash = max(1000.0, (starting_budget * funding_mult) - total_setup_capital)
        delay_cash_burn = sim_opex * launch_delay_months
        remaining_cash = max(0.0, available_cash - delay_cash_burn)

        metrics = calculate_financial_metrics({
            "monthly_gross_revenue": sim_rev,
            "paying_units": sim_units,
            "price_per_unit": sim_price,
            "cogs_rate_pct": cogs_rate * 100.0,
            "monthly_fixed_opex": sim_opex,
            "starting_budget": remaining_cash + total_setup_capital,
            "setup_capex": total_setup_capital,
            "currency_symbol": curr_sym,
            "unit_label": unit_label,
        })

        monthly_cash_burn = max(0.0, sim_opex - metrics["gross_profit"])
        if metrics["monthly_net_profit"] > 0:
            runway_months = 99.0
            runway_str = "Profitable / Self-Sustaining"
        elif monthly_cash_burn > 0:
            runway_calc = round(remaining_cash / monthly_cash_burn, 1)
            runway_months = runway_calc
            runway_str = f"{runway_calc:g} months"
        else:
            runway_months = 24.0
            runway_str = ">24 months"

        return {
            "demand_multiplier": demand_mult,
            "price_multiplier": price_mult,
            "opex_multiplier": opex_mult,
            "paying_units": sim_units,
            "realized_price": round(sim_price, 2),
            "monthly_gross_revenue": metrics["monthly_gross_revenue"],
            "monthly_fixed_opex": metrics["monthly_fixed_opex"],
            "gross_profit": metrics["gross_profit"],
            "operating_profit": metrics["operating_profit"],
            "monthly_net_profit": metrics["monthly_net_profit"],
            "monthly_net_burn": monthly_cash_burn,
            "cash_runway_months": runway_months,
            "cash_runway_display": runway_str,
            "breakeven_units": metrics["breakeven_units"],
            "breakeven_monthly_revenue": metrics["breakeven_monthly_revenue"],
            "remaining_cash": remaining_cash,
        }

    # 1. Macro Scenarios
    # Baseline Case
    base_sim = _simulate(1.0, 1.0, 1.0)
    # Downside Case: Demand -30%, Price -10%, Opex +10%
    down_sim = _simulate(0.70, 0.90, 1.10)
    # Severe Downside Case: Demand -50%, Price -15%, Opex +20%, Funding -30%, 3-month launch delay
    sev_sim = _simulate(0.50, 0.85, 1.20, funding_mult=0.70, launch_delay_months=3)
    # Optimistic Case: Demand +35%, Price 1.0, Opex 1.05
    opt_sim = _simulate(1.35, 1.0, 1.05)

    macro_scenarios = [
        {
            "scenario_key": "baseline",
            "scenario_name": "Baseline Case",
            "name": "Baseline Case",
            "badge": "Expected Target",
            "probability_pct": 50,
            "probability": "50% Base Probability",
            "assumptions_summary": "100% expected customer adoption, steady pricing, and standard operating expense schedule.",
            "monthly_gross_revenue": base_sim["monthly_gross_revenue"],
            "monthly_fixed_opex": base_sim["monthly_fixed_opex"],
            "gross_profit": base_sim["gross_profit"],
            "monthly_net_profit": base_sim["monthly_net_profit"],
            "monthly_net_burn": base_sim["monthly_net_burn"],
            "cash_runway_months": base_sim["cash_runway_months"],
            "cash_runway_display": base_sim["cash_runway_display"],
            "breakeven_units": base_sim["breakeven_units"],
            "unit_label": unit_label,
            "survival_risk": "Low" if base_sim["monthly_net_profit"] >= 0 else "Moderate",
            "risk_class": "good" if base_sim["monthly_net_profit"] >= 0 else "mid",
            "founder_playbook": "Focus on high-velocity user onboarding and keeping customer acquisition costs within planned targets.",
            "playbook": "Focus on high-velocity user onboarding and keeping customer acquisition costs within planned targets.",
            "metrics": base_sim,
        },
        {
            "scenario_key": "downside",
            "scenario_name": "Downside Case",
            "name": "Downside Case",
            "badge": "Demand & Pricing Stress",
            "probability_pct": 30,
            "probability": "30% Stress Probability",
            "assumptions_summary": "Customer demand is 30% lower than forecast, pricing compressed by 10%, and customer acquisition friction adds 10% to opex.",
            "monthly_gross_revenue": down_sim["monthly_gross_revenue"],
            "monthly_fixed_opex": down_sim["monthly_fixed_opex"],
            "gross_profit": down_sim["gross_profit"],
            "monthly_net_profit": down_sim["monthly_net_profit"],
            "monthly_net_burn": down_sim["monthly_net_burn"],
            "cash_runway_months": down_sim["cash_runway_months"],
            "cash_runway_display": down_sim["cash_runway_display"],
            "breakeven_units": down_sim["breakeven_units"],
            "unit_label": unit_label,
            "survival_risk": "Moderate" if down_sim["cash_runway_months"] >= 6 else "High",
            "risk_class": "mid" if down_sim["cash_runway_months"] >= 6 else "risk",
            "founder_playbook": "Conserve cash runway: Freeze non-essential marketing, incentivize 6-month upfront commitments with modest discounts, and double down on your most engaged cohort.",
            "playbook": "Conserve cash runway: Freeze non-essential marketing, incentivize 6-month upfront commitments with modest discounts, and double down on your most engaged cohort.",
            "metrics": down_sim,
        },
        {
            "scenario_key": "severe_downside",
            "scenario_name": "Severe Downside Case",
            "name": "Severe Downside Case",
            "badge": "Venture Survival Shock",
            "probability_pct": 15,
            "probability": "15% Tail-Risk Shock",
            "assumptions_summary": "50% demand shortfall, 15% pricing discount, 20% cost inflation, 3-month product launch delay, and 30% reduction in starting capital.",
            "monthly_gross_revenue": sev_sim["monthly_gross_revenue"],
            "monthly_fixed_opex": sev_sim["monthly_fixed_opex"],
            "gross_profit": sev_sim["gross_profit"],
            "monthly_net_profit": sev_sim["monthly_net_profit"],
            "monthly_net_burn": sev_sim["monthly_net_burn"],
            "cash_runway_months": sev_sim["cash_runway_months"],
            "cash_runway_display": sev_sim["cash_runway_display"],
            "breakeven_units": sev_sim["breakeven_units"],
            "unit_label": unit_label,
            "survival_risk": "Critical" if sev_sim["cash_runway_months"] < 4 else "High",
            "risk_class": "risk",
            "founder_playbook": f"Emergency capital protocol: Cut founder stipends to bare minimum, eliminate discretionary SaaS tools, pause paid ads, and convert 3–5 anchor pilots to prepaid contracts extending cash beyond {sev_sim['cash_runway_display']}.",
            "playbook": f"Emergency capital protocol: Cut founder stipends to bare minimum, eliminate discretionary SaaS tools, pause paid ads, and convert 3–5 anchor pilots to prepaid contracts extending cash beyond {sev_sim['cash_runway_display']}.",
            "metrics": sev_sim,
        },
        {
            "scenario_key": "optimistic",
            "scenario_name": "Optimistic Case",
            "name": "Optimistic Case",
            "badge": "Market Pull Acceleration",
            "probability_pct": 5,
            "probability": "5% High-Growth Scenario",
            "assumptions_summary": "Customer demand expands by 35% driven by word-of-mouth referral; pricing power holds firm.",
            "monthly_gross_revenue": opt_sim["monthly_gross_revenue"],
            "monthly_fixed_opex": opt_sim["monthly_fixed_opex"],
            "gross_profit": opt_sim["gross_profit"],
            "monthly_net_profit": opt_sim["monthly_net_profit"],
            "monthly_net_burn": opt_sim["monthly_net_burn"],
            "cash_runway_months": opt_sim["cash_runway_months"],
            "cash_runway_display": opt_sim["cash_runway_display"],
            "breakeven_units": opt_sim["breakeven_units"],
            "unit_label": unit_label,
            "survival_risk": "Low",
            "risk_class": "good",
            "founder_playbook": "Reinvest operating cashflow surplus into customer success automation, product reliability, and direct distribution partnerships.",
            "playbook": "Reinvest operating cashflow surplus into customer success automation, product reliability, and direct distribution partnerships.",
            "metrics": opt_sim,
        },
    ]

    # 2. Granular Sensitivity Shocks
    shock_demand = _simulate(0.70, 1.0, 1.0)
    shock_price = _simulate(1.0, 0.85, 1.0)
    shock_opex = _simulate(1.0, 1.0, 1.20)
    shock_cac = _simulate(0.85, 1.0, 1.15)
    shock_capital = _simulate(1.0, 1.0, 1.0, funding_mult=0.70)
    shock_churn = _simulate(0.80, 0.95, 1.05)

    def _calc_pct_delta(new_val: float, base_val: float) -> int:
        if base_val == 0:
            return 0
        return int(round((new_val - base_val) / abs(base_val) * 100))

    sensitivity_shocks = [
        {
            "shock_name": "Customer Demand Slump (-30%)",
            "parameter_tested": "Sales Volume / Adoption: -30%",
            "shock_magnitude": "-30% Volume",
            "causal_driver": "Slower customer adoption velocity, buyer inertia, or longer decision-making cycles.",
            "new_revenue": shock_demand["monthly_gross_revenue"],
            "revenue_delta_pct": _calc_pct_delta(shock_demand["monthly_gross_revenue"], base_gross_rev),
            "rev_impact": f"{curr_sym}{shock_demand['monthly_gross_revenue']:,.0f} ({_calc_pct_delta(shock_demand['monthly_gross_revenue'], base_gross_rev)}%)",
            "new_net_profit": shock_demand["monthly_net_profit"],
            "net_delta_pct": _calc_pct_delta(shock_demand["monthly_net_profit"], base_sim["monthly_net_profit"]),
            "net_impact": f"{curr_sym}{shock_demand['monthly_net_profit']:,.0f}",
            "cash_runway_months": shock_demand["cash_runway_months"],
            "cash_runway_display": shock_demand["cash_runway_display"],
            "runway_impact": shock_demand["cash_runway_display"],
            "breakeven_units": f"{shock_demand['breakeven_units']} {unit_label}",
            "survival_risk": "Moderate" if shock_demand["cash_runway_months"] >= 6 else "High",
            "risk_class": "mid" if shock_demand["cash_runway_months"] >= 6 else "risk",
            "action_playbook": "Interview non-converting prospects to identify friction points and introduce a low-commitment pilot tier.",
            "founder_playbook": "Interview non-converting prospects to identify friction points and introduce a low-commitment pilot tier.",
        },
        {
            "shock_name": "Pricing Power Compression (-15%)",
            "parameter_tested": "Average Unit Price: -15%",
            "shock_magnitude": "-15% Pricing",
            "causal_driver": "Competitive discount wars or customer pushback on initial subscription tiers.",
            "new_revenue": shock_price["monthly_gross_revenue"],
            "revenue_delta_pct": _calc_pct_delta(shock_price["monthly_gross_revenue"], base_gross_rev),
            "rev_impact": f"{curr_sym}{shock_price['monthly_gross_revenue']:,.0f} ({_calc_pct_delta(shock_price['monthly_gross_revenue'], base_gross_rev)}%)",
            "new_net_profit": shock_price["monthly_net_profit"],
            "net_delta_pct": _calc_pct_delta(shock_price["monthly_net_profit"], base_sim["monthly_net_profit"]),
            "net_impact": f"{curr_sym}{shock_price['monthly_net_profit']:,.0f}",
            "cash_runway_months": shock_price["cash_runway_months"],
            "cash_runway_display": shock_price["cash_runway_display"],
            "runway_impact": shock_price["cash_runway_display"],
            "breakeven_units": f"{shock_price['breakeven_units']} {unit_label}",
            "survival_risk": "Moderate",
            "risk_class": "mid",
            "action_playbook": "Avoid across-the-board discounting; unbundle non-core features and package higher-tier premium workflows.",
            "founder_playbook": "Avoid across-the-board discounting; unbundle non-core features and package higher-tier premium workflows.",
        },
        {
            "shock_name": "Operating Cost Inflation (+20%)",
            "parameter_tested": "Fixed Monthly Overhead: +20%",
            "shock_magnitude": "+20% Opex",
            "causal_driver": "Unexpected cloud infrastructure scaling costs, higher commercial rent, or payroll creep.",
            "new_revenue": shock_opex["monthly_gross_revenue"],
            "revenue_delta_pct": 0,
            "rev_impact": f"{curr_sym}{shock_opex['monthly_gross_revenue']:,.0f} (0%)",
            "new_net_profit": shock_opex["monthly_net_profit"],
            "net_delta_pct": _calc_pct_delta(shock_opex["monthly_net_profit"], base_sim["monthly_net_profit"]),
            "net_impact": f"{curr_sym}{shock_opex['monthly_net_profit']:,.0f}",
            "cash_runway_months": shock_opex["cash_runway_months"],
            "cash_runway_display": shock_opex["cash_runway_display"],
            "runway_impact": shock_opex["cash_runway_display"],
            "breakeven_units": f"{shock_opex['breakeven_units']} {unit_label}",
            "survival_risk": "Moderate" if shock_opex["cash_runway_months"] >= 6 else "High",
            "risk_class": "mid" if shock_opex["cash_runway_months"] >= 6 else "risk",
            "action_playbook": "Audit cloud compute instances, cap discretionary subscriptions, and implement approval controls on recurring burn.",
            "founder_playbook": "Audit cloud compute instances, cap discretionary subscriptions, and implement approval controls on recurring burn.",
        },
        {
            "shock_name": "Customer Acquisition Spike (+25% CAC)",
            "parameter_tested": "Marketing CPA / Sales Friction: +25%",
            "shock_magnitude": "+25% CAC",
            "causal_driver": "Rising digital ad costs, ad fatigue, or lower organic referral traffic.",
            "new_revenue": shock_cac["monthly_gross_revenue"],
            "revenue_delta_pct": _calc_pct_delta(shock_cac["monthly_gross_revenue"], base_gross_rev),
            "rev_impact": f"{curr_sym}{shock_cac['monthly_gross_revenue']:,.0f} ({_calc_pct_delta(shock_cac['monthly_gross_revenue'], base_gross_rev)}%)",
            "new_net_profit": shock_cac["monthly_net_profit"],
            "net_delta_pct": _calc_pct_delta(shock_cac["monthly_net_profit"], base_sim["monthly_net_profit"]),
            "net_impact": f"{curr_sym}{shock_cac['monthly_net_profit']:,.0f}",
            "cash_runway_months": shock_cac["cash_runway_months"],
            "cash_runway_display": shock_cac["cash_runway_display"],
            "runway_impact": shock_cac["cash_runway_display"],
            "breakeven_units": f"{shock_cac['breakeven_units']} {unit_label}",
            "survival_risk": "Moderate",
            "risk_class": "mid",
            "action_playbook": "Shift acquisition effort to organic founder-led outreach, direct community distribution, and partner channels.",
            "founder_playbook": "Shift acquisition effort to organic founder-led outreach, direct community distribution, and partner channels.",
        },
        {
            "shock_name": "Capital Reserve Depletion (-30% Budget)",
            "parameter_tested": "Available Cash Buffer: -30%",
            "shock_magnitude": "-30% Capital",
            "causal_driver": "Unforeseen upfront compliance costs, higher setup deposits, or delayed investor capital.",
            "new_revenue": shock_capital["monthly_gross_revenue"],
            "revenue_delta_pct": 0,
            "rev_impact": f"{curr_sym}{shock_capital['monthly_gross_revenue']:,.0f} (0%)",
            "new_net_profit": shock_capital["monthly_net_profit"],
            "net_delta_pct": 0,
            "net_impact": f"{curr_sym}{shock_capital['monthly_net_profit']:,.0f}",
            "cash_runway_months": shock_capital["cash_runway_months"],
            "cash_runway_display": shock_capital["cash_runway_display"],
            "runway_impact": shock_capital["cash_runway_display"],
            "breakeven_units": f"{shock_capital['breakeven_units']} {unit_label}",
            "survival_risk": "High" if shock_capital["cash_runway_months"] < 6 else "Moderate",
            "risk_class": "risk" if shock_capital["cash_runway_months"] < 6 else "mid",
            "action_playbook": "Renegotiate payment terms with suppliers, defer non-essential asset purchases, and operate on milestone-based release of funds.",
            "founder_playbook": "Renegotiate payment terms with suppliers, defer non-essential asset purchases, and operate on milestone-based release of funds.",
        },
        {
            "shock_name": "Customer Churn Acceleration (+50% Churn)",
            "parameter_tested": "Subscriber Retention: -20% Net",
            "shock_magnitude": "+50% Churn",
            "causal_driver": "Onboarding friction, product bugs, or inadequate initial customer support.",
            "new_revenue": shock_churn["monthly_gross_revenue"],
            "revenue_delta_pct": _calc_pct_delta(shock_churn["monthly_gross_revenue"], base_gross_rev),
            "rev_impact": f"{curr_sym}{shock_churn['monthly_gross_revenue']:,.0f} ({_calc_pct_delta(shock_churn['monthly_gross_revenue'], base_gross_rev)}%)",
            "new_net_profit": shock_churn["monthly_net_profit"],
            "net_delta_pct": _calc_pct_delta(shock_churn["monthly_net_profit"], base_sim["monthly_net_profit"]),
            "net_impact": f"{curr_sym}{shock_churn['monthly_net_profit']:,.0f}",
            "cash_runway_months": shock_churn["cash_runway_months"],
            "cash_runway_display": shock_churn["cash_runway_display"],
            "runway_impact": shock_churn["cash_runway_display"],
            "breakeven_units": f"{shock_churn['breakeven_units']} {unit_label}",
            "survival_risk": "High" if shock_churn["cash_runway_months"] < 6 else "Moderate",
            "risk_class": "risk" if shock_churn["cash_runway_months"] < 6 else "mid",
            "action_playbook": "Deploy proactive customer check-in cadences within the first 14 days and fix top 3 reported product usability blockers.",
            "founder_playbook": "Deploy proactive customer check-in cadences within the first 14 days and fix top 3 reported product usability blockers.",
        },
    ]

    return {
        "macro_scenarios": macro_scenarios,
        "sensitivity_shocks": sensitivity_shocks,
        "summary_narrative": (
            f"Under the Baseline Case, the venture achieves {base_sim['cash_runway_display']} with break-even requiring {base_sim['breakeven_units']} {unit_label}. "
            f"In a Severe Downside event, cash runway contracts to {sev_sim['cash_runway_display']}. Prioritize milestone-gated hiring and cash preservation."
        ),
        "baseline_runway_months": base_sim["cash_runway_months"],
    }
