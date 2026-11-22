import re

# Read current financial_engine.py
path = r"c:\Users\MANIKANTH\Downloads\FounderForge-AI\FounderForge-AI\backend\app\services\financial_engine.py"
with open(path, "r", encoding="utf-8") as f:
    code = f.read()

# 1. Add import math if not present
if "import math" not in code:
    code = code.replace("import re\n", "import math\nimport re\n")

# 2. Check if calculate_financial_metrics already present
if "def calculate_financial_metrics(" not in code:
    calc_func = '''
def calculate_financial_metrics(inputs: dict[str, Any]) -> dict[str, Any]:
    """Centralized, mathematically rigorous financial calculation engine.
    Single source of truth across baseline, scenarios, sensitivity, break-even, runway, and payback.
    """
    curr_sym = inputs.get("currency_symbol", "₹")
    unit_label = inputs.get("unit_label", "units")

    # 1. Revenue
    gmv = float(inputs.get("gmv", 0.0) or 0.0)
    take_rate_pct = float(inputs.get("take_rate_pct", 0.0) or 0.0)
    paying_units = float(inputs.get("paying_units", 0.0) or 0.0)
    price_per_unit = float(inputs.get("price_per_unit", 0.0) or 0.0)
    monthly_gross_revenue = float(inputs.get("monthly_gross_revenue", 0.0) or 0.0)

    if gmv > 0 and take_rate_pct > 0:
        take_rate_dec = take_rate_pct / 100.0 if take_rate_pct > 1.0 else take_rate_pct
        monthly_gross_revenue = round(gmv * take_rate_dec, 2)
        if paying_units > 0 and price_per_unit <= 0:
            price_per_unit = round(monthly_gross_revenue / paying_units, 2)
    elif monthly_gross_revenue <= 0 and paying_units > 0 and price_per_unit > 0:
        monthly_gross_revenue = round(paying_units * price_per_unit, 2)
    elif paying_units > 0 and price_per_unit <= 0 and monthly_gross_revenue > 0:
        price_per_unit = round(monthly_gross_revenue / paying_units, 2)

    monthly_gross_revenue = max(0.0, monthly_gross_revenue)

    # 2. COGS & Variable Costs
    direct_cogs = float(inputs.get("direct_cogs", inputs.get("cogs", 0.0)) or 0.0)
    cogs_rate_pct = float(inputs.get("cogs_rate_pct", 0.0) or 0.0)
    variable_cost_per_unit = float(inputs.get("variable_cost_per_unit", 0.0) or 0.0)

    if direct_cogs > 0:
        cogs = direct_cogs
        cogs_rate_pct = (cogs / monthly_gross_revenue * 100.0) if monthly_gross_revenue > 0 else 0.0
        if paying_units > 0 and variable_cost_per_unit <= 0:
            variable_cost_per_unit = cogs / paying_units
    elif variable_cost_per_unit > 0 and paying_units > 0:
        cogs = round(variable_cost_per_unit * paying_units, 2)
        cogs_rate_pct = (cogs / monthly_gross_revenue * 100.0) if monthly_gross_revenue > 0 else 0.0
    elif cogs_rate_pct > 0:
        cogs_rate_dec = cogs_rate_pct / 100.0 if cogs_rate_pct > 1.0 else cogs_rate_pct
        cogs = round(monthly_gross_revenue * cogs_rate_dec, 2)
        cogs_rate_pct = cogs_rate_dec * 100.0
        if paying_units > 0:
            variable_cost_per_unit = cogs / paying_units
    else:
        cogs = 0.0
        cogs_rate_pct = 0.0
        variable_cost_per_unit = 0.0

    cogs = round(cogs, 2)
    variable_cost_per_unit = round(variable_cost_per_unit, 2)
    cogs_rate_pct = round(cogs_rate_pct, 1)

    # 3. Gross Profit & Margins
    gross_profit = round(monthly_gross_revenue - cogs, 2)
    gross_margin_pct = round((gross_profit / monthly_gross_revenue * 100.0), 1) if monthly_gross_revenue > 0 else 0.0

    if variable_cost_per_unit > 0 and price_per_unit > 0:
        contribution_per_unit = round(price_per_unit - variable_cost_per_unit, 2)
    elif paying_units > 0:
        contribution_per_unit = round(gross_profit / paying_units, 2)
    else:
        contribution_per_unit = 0.0

    contribution_margin_ratio = round(gross_profit / monthly_gross_revenue, 4) if monthly_gross_revenue > 0 else 0.0

    # 4. Fixed OPEX & EBITDA
    monthly_fixed_opex = float(inputs.get("monthly_fixed_opex", inputs.get("monthly_opex", inputs.get("monthly_costs", 0.0))) or 0.0)
    monthly_fixed_opex = round(max(0.0, monthly_fixed_opex), 2)
    operating_profit = round(gross_profit - monthly_fixed_opex, 2)
    ebitda = operating_profit
    ebit = operating_profit
    operating_margin_pct = round((operating_profit / monthly_gross_revenue * 100.0), 1) if monthly_gross_revenue > 0 else 0.0

    # 5. Tax & Net Profit
    tax_rate = float(inputs.get("tax_rate", 0.25) or 0.25)
    tax_rate_dec = tax_rate if tax_rate <= 1.0 else (tax_rate / 100.0)
    # Strictly zero tax on operating losses
    tax_provision = round(max(0.0, operating_profit * tax_rate_dec), 2)
    monthly_net_profit = round(operating_profit - tax_provision, 2)
    net_margin_pct = round((monthly_net_profit / monthly_gross_revenue * 100.0), 1) if monthly_gross_revenue > 0 else 0.0
    operating_cash_flow = monthly_net_profit

    # 6. Break-Even Volume (strictly using math.ceil)
    if contribution_per_unit > 0 and monthly_fixed_opex > 0:
        breakeven_units = math.ceil(monthly_fixed_opex / contribution_per_unit)
        if price_per_unit > 0:
            breakeven_monthly_revenue = round(breakeven_units * price_per_unit, 2)
        elif paying_units > 0:
            breakeven_monthly_revenue = round(breakeven_units * (monthly_gross_revenue / paying_units), 2)
        elif contribution_margin_ratio > 0:
            breakeven_monthly_revenue = round(monthly_fixed_opex / contribution_margin_ratio, 2)
        else:
            breakeven_monthly_revenue = 0.0
    else:
        breakeven_units = 0
        breakeven_monthly_revenue = 0.0

    # 7. Initial Capital Architecture & Reserves
    reserve_months = int(inputs.get("reserve_months", 3) or 3)
    working_capital_reserve = round(monthly_fixed_opex * reserve_months, 2)
    setup_capex = float(inputs.get("setup_capex", inputs.get("total_setup_capital", 0.0)) or 0.0)
    setup_capex = round(max(0.0, setup_capex), 2)
    total_initial_investment = round(setup_capex + working_capital_reserve, 2)

    starting_budget = float(inputs.get("starting_budget", 0.0) or 0.0)
    starting_budget = round(max(0.0, starting_budget), 2)
    capital_difference = round(starting_budget - total_initial_investment, 2)

    if capital_difference >= 0:
        capital_surplus = capital_difference
        capital_deficit = 0.0
        capital_status = "Well Capitalized"
        recommendation = (
            f"Your starting budget ({curr_sym}{starting_budget:,.0f}) fully covers setup capital ({curr_sym}{setup_capex:,.0f}) "
            f"and a {reserve_months}-month working capital reserve ({curr_sym}{working_capital_reserve:,.0f}) "
            f"with a surplus of {curr_sym}{capital_surplus:,.0f}."
        )
    else:
        capital_surplus = 0.0
        capital_deficit = round(abs(capital_difference), 2)
        capital_status = "Funding Deficit / Capital Required"
        recommendation = (
            f"Your starting budget ({curr_sym}{starting_budget:,.0f}) is below the recommended total initial capital ({curr_sym}{total_initial_investment:,.0f}). "
            f"We advise bootstrapping lean on setup items or securing {curr_sym}{capital_deficit:,.0f} in bridge funding."
        )

    # 8. Runway
    available_cash = max(0.0, starting_budget - setup_capex)
    monthly_net_burn = max(0.0, monthly_fixed_opex - gross_profit)
    if monthly_net_profit >= 0:
        runway_months = 999.0
        runway_display = "Profitable / Self-Sustaining"
    elif monthly_net_burn > 0:
        calc_months = round(available_cash / monthly_net_burn, 1)
        runway_months = calc_months
        runway_display = f"{calc_months:g} months"
    else:
        runway_months = 24.0
        runway_display = ">24 months"

    # 9. Payback Period
    if monthly_net_profit > 0 and total_initial_investment > 0:
        payback_months = round(total_initial_investment / monthly_net_profit, 1)
        payback_display = f"~{payback_months:g} months to recover total setup & working capital"
    else:
        payback_months = None
        payback_display = "Break-even scale required before capital recovery begins"

    return {
        "monthly_gross_revenue": monthly_gross_revenue,
        "paying_units": int(round(paying_units)) if paying_units == int(paying_units) else paying_units,
        "price_per_unit": price_per_unit,
        "unit_label": unit_label,
        "gmv": gmv,
        "take_rate_pct": take_rate_pct,
        "direct_cogs": cogs,
        "cogs_rate_pct": cogs_rate_pct,
        "variable_cost_per_unit": variable_cost_per_unit,
        "gross_profit": gross_profit,
        "gross_margin_pct": gross_margin_pct,
        "gross_contribution_per_unit": contribution_per_unit,
        "contribution_per_unit": contribution_per_unit,
        "contribution_margin_ratio": contribution_margin_ratio,
        "monthly_fixed_opex": monthly_fixed_opex,
        "monthly_fixed_expenses": monthly_fixed_opex,
        "operating_profit": operating_profit,
        "operating_margin_pct": operating_margin_pct,
        "ebitda": ebitda,
        "ebit": ebit,
        "tax_provision": tax_provision,
        "monthly_net_profit": monthly_net_profit,
        "net_margin_pct": net_margin_pct,
        "operating_cash_flow": operating_cash_flow,
        "breakeven_units": breakeven_units,
        "breakeven_monthly_revenue": breakeven_monthly_revenue,
        "reserve_months": reserve_months,
        "working_capital_reserve_3m": working_capital_reserve,
        "setup_capex": setup_capex,
        "total_setup_capital": setup_capex,
        "total_initial_investment": total_initial_investment,
        "starting_budget": starting_budget,
        "capital_difference": capital_difference,
        "capital_surplus": capital_surplus,
        "capital_deficit": capital_deficit,
        "capital_status": capital_status,
        "recommendation": recommendation,
        "runway_months": runway_months,
        "runway_display": runway_display,
        "capital_recovery_months": payback_months,
        "capital_recovery_period": payback_display,
        "simple_payback_months": payback_months,
        "simple_payback_display": payback_display,
        "currency_symbol": curr_sym,
    }
'''
    insert_point = "from app.services.city_intelligence import get_city_profile\n"
    code = code.replace(insert_point, insert_point + "\n" + calc_func + "\n")

with open(path, "w", encoding="utf-8") as f:
    f.write(code)

print("Inserted calculate_financial_metrics into financial_engine.py successfully.")
