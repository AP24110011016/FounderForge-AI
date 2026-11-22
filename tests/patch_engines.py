# patch_engines.py
import re

# 1. Update financial_engine.py
fin_path = r"c:\Users\MANIKANTH\Downloads\FounderForge-AI\FounderForge-AI\backend\app\services\financial_engine.py"
with open(fin_path, "r", encoding="utf-8") as f:
    fin_code = f.read()

# Update calculate_monthly_expenses to add is_meal_subscription and is_ev_battery
target_opex_start = "    is_pure_saas = \"saas\" in ind_lower or \"software\" in ind_lower or \"cybersecurity\" in ind_lower\n    is_asset_heavy = any(k in ind_lower for k in [\"manufacturing\", \"solar\", \"cleantech\", \"logistics\", \"biotech\", \"grocery\", \"dark store\"])\n    is_pure_online = business_type == \"online\" or is_pure_saas\n"

replacement_opex_start = """    is_pure_saas = "saas" in ind_lower or "software" in ind_lower or "cybersecurity" in ind_lower
    is_meal_subscription = any(k in ind_lower for k in ["meal subscription", "tiffin", "daily meal", "meal plan", "tiffin service"])
    is_ev_battery = any(k in ind_lower for k in ["ev battery", "battery reuse", "battery resale", "revolt exchange", "second-life battery"])
    is_asset_heavy = any(k in ind_lower for k in ["manufacturing", "solar", "cleantech", "logistics", "biotech", "grocery", "dark store"]) or is_ev_battery
    is_pure_online = (business_type == "online" or is_pure_saas) and not is_meal_subscription and not is_ev_battery
"""

if target_opex_start in fin_code:
    fin_code = fin_code.replace(target_opex_start, replacement_opex_start, 1)

# In INR block of calculate_monthly_expenses:
target_inr_rent = """        if is_pure_online:
            rent_val = round(8_000.0 * city_rent_idx)
            rent_desc = "Remote / Co-working shared hot-desk allocation"
        elif is_asset_heavy:
            rent_val = round(28_000.0 * city_rent_idx)
            rent_desc = "Industrial workshop / dark store / testing facility space"
        else:
            rent_val = round(15_000.0 * city_rent_idx)
            rent_desc = "Commercial office / operational staging hub"

        if is_asset_heavy or "manufacturing" in ind_lower:
            payroll_val = round(45_000.0 * city_salary_idx)
            payroll_desc = "Core technical engineer, operator & founder stipend"
        elif is_pure_saas:
            payroll_val = round(35_000.0 * city_salary_idx)
            payroll_desc = "Full-stack engineer / tech lead & founder living stipend"
        else:
            payroll_val = round(30_000.0 * city_salary_idx)
            payroll_desc = "Operations coordinator & founder living stipend"
"""

replacement_inr_rent = """        if is_meal_subscription:
            rent_val = round(22_000.0 * city_rent_idx)
            rent_desc = "Commercial cloud kitchen / food preparation facility"
            payroll_val = round(35_000.0 * city_salary_idx)
            payroll_desc = "Head cook, kitchen assistant staff & founder living stipend"
        elif is_ev_battery:
            rent_val = round(24_000.0 * city_rent_idx)
            rent_desc = "Battery staging bay, diagnostic testing bench & workshop space"
            payroll_val = round(42_000.0 * city_salary_idx)
            payroll_desc = "Battery diagnostics engineer, technician & founder stipend"
        elif is_pure_online:
            rent_val = round(8_000.0 * city_rent_idx)
            rent_desc = "Remote / Co-working shared hot-desk allocation"
            payroll_val = round(35_000.0 * city_salary_idx) if is_pure_saas else round(30_000.0 * city_salary_idx)
            payroll_desc = "Full-stack engineer / tech lead & founder living stipend" if is_pure_saas else "Operations coordinator & founder living stipend"
        elif is_asset_heavy:
            rent_val = round(28_000.0 * city_rent_idx)
            rent_desc = "Industrial workshop / dark store / testing facility space"
            payroll_val = round(45_000.0 * city_salary_idx)
            payroll_desc = "Core technical engineer, operator & founder stipend"
        else:
            rent_val = round(15_000.0 * city_rent_idx)
            rent_desc = "Commercial office / operational staging hub"
            payroll_val = round(30_000.0 * city_salary_idx)
            payroll_desc = "Operations coordinator & founder living stipend"
"""

if target_inr_rent in fin_code:
    fin_code = fin_code.replace(target_inr_rent, replacement_inr_rent, 1)

# In calculate_setup_and_working_capital:
target_setup_types = """    is_grocery = "grocery" in ind_l or "supermarket" in ind_l or "quick commerce" in ind_l
    is_pure_online = business_type == "online" or is_saas
"""

replacement_setup_types = """    is_grocery = "grocery" in ind_l or "supermarket" in ind_l or "quick commerce" in ind_l
    is_meal_subscription = any(k in ind_l for k in ["meal subscription", "tiffin", "daily meal", "meal plan", "tiffin service"])
    is_ev_battery = any(k in ind_l for k in ["ev battery", "battery reuse", "battery resale", "revolt exchange", "second-life battery"])
    is_pure_online = (business_type == "online" or is_saas) and not is_meal_subscription and not is_ev_battery
"""

if target_setup_types in fin_code:
    fin_code = fin_code.replace(target_setup_types, replacement_setup_types, 1)

target_setup_items = """        if is_manufacturing:
            equip = round(120_000.0 * scale)
            tech = round(40_000.0 * scale)
            launch = round(20_000.0 * scale)
            inv = round(50_000.0 * scale)
"""

replacement_setup_items = """        if is_meal_subscription:
            equip = round(50_000.0 * scale)
            tech = round(25_000.0 * scale)
            launch = round(20_000.0 * scale)
            inv = round(35_000.0 * scale)
        elif is_ev_battery:
            equip = round(70_000.0 * scale)
            tech = round(45_000.0 * scale)
            launch = round(20_000.0 * scale)
            inv = round(15_000.0 * scale)
        elif is_manufacturing:
            equip = round(120_000.0 * scale)
            tech = round(40_000.0 * scale)
            launch = round(20_000.0 * scale)
            inv = round(50_000.0 * scale)
"""

if target_setup_items in fin_code:
    fin_code = fin_code.replace(target_setup_items, replacement_setup_items, 1)

# In calculate_setup_and_working_capital return dict:
target_setup_ret = """        "starting_budget": budget_amount,
        "capital_difference": capital_difference,
        "capital_status": capital_status,
        "recommendation": recommendation,
        "currency_symbol": sym,
    }
"""

replacement_setup_ret = """        "starting_budget": budget_amount,
        "capital_difference": capital_difference,
        "capital_surplus": max(0.0, float(capital_difference)),
        "capital_deficit": abs(min(0.0, float(capital_difference))),
        "reserve_months": 3,
        "capital_status": capital_status,
        "recommendation": recommendation,
        "currency_symbol": sym,
    }
"""

if target_setup_ret in fin_code:
    fin_code = fin_code.replace(target_setup_ret, replacement_setup_ret, 1)

# In calculate_unit_economics_and_profit:
# Add is_meal_subscription and is_ev_battery branches
target_grocery_dispatch = """    # Revenue dispatch
    if is_grocery:
"""

replacement_grocery_dispatch = """    # 27. Meal Subscriptions & Tiffin Service
    is_meal_subscription = any(w in full_context for w in ["meal subscription", "tiffin", "daily meal", "meal plan", "tiffin service", "subscription-based food", "office lunch subscription"]) and not is_grocery

    # 28. EV Battery Reuse & Clean Energy Marketplace
    is_ev_battery_mkt = any(w in full_context for w in ["ev battery", "battery reuse", "battery resale", "second-life battery", "second-life energy storage", "bess", "battery repurposing", "revolt exchange"])

    # Revenue dispatch
    if is_meal_subscription:
        # Meal Subscriptions & Tiffin: active monthly subscribers × subscription fee
        subscribers = max(customers_input if customers_input != 300 else 180, 20)
        sub_fee = max(revenue_per_order_input if revenue_per_order_input > 500 else 3000.0, 1500.0)
        monthly_gross_revenue = subscribers * sub_fee
        cogs_rate = 0.38  # Direct food ingredients, food-grade eco trays, runner delivery fuel
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = sub_fee * (1.0 - cogs_rate)
        paying_units = subscribers
        unit_label = "active monthly meal subscribers"
        price_label = f"{currency_symbol}{sub_fee:,.0f} / subscriber / month (24 meals)"
        revenue_formula_explanation = f"{subscribers:,} subscribers × {currency_symbol}{sub_fee:,.0f} monthly meal plan"

    elif is_ev_battery_mkt:
        # EV Battery Reuse & Resale Marketplace: transactions × ATV × commission take-rate
        transactions = max(customers_input if customers_input != 300 else 35, 5)
        atv = max(revenue_per_order_input if revenue_per_order_input > 5000 else 65000.0, 20000.0)
        take_rate_pct = 12.0  # 12% marketplace commission take-rate
        gmv = transactions * atv
        monthly_gross_revenue = round(gmv * (take_rate_pct / 100.0), 2)
        cogs_rate = 0.14  # SOH testing diagnostic lab, certification, escrow & gateway fees
        direct_cogs = round(monthly_gross_revenue * cogs_rate, 2)
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = (gross_profit / transactions) if transactions > 0 else 0.0
        paying_units = transactions
        unit_label = "completed battery resale transactions"
        price_label = f"{currency_symbol}{round(atv * (take_rate_pct / 100.0)):,.0f} take/pack (12% commission on {currency_symbol}{atv:,.0f} GMV)"
        revenue_formula_explanation = f"{transactions} battery packs × {currency_symbol}{atv:,.0f} ATV @ 12% marketplace commission (GMV: {currency_symbol}{gmv:,.0f})"

    elif is_grocery:
"""

if target_grocery_dispatch in fin_code:
    fin_code = fin_code.replace(target_grocery_dispatch, replacement_grocery_dispatch, 1)

# Now refactor lines 934-989 (the profit calculations and return of calculate_unit_economics_and_profit)
target_unit_econ_calc = """    # Profit Hierarchy Calculations
    gross_margin_pct = (gross_profit / monthly_gross_revenue * 100.0) if monthly_gross_revenue > 0 else 0.0
    operating_profit = round(gross_profit - monthly_fixed_opex, 2)
    operating_margin_pct = (operating_profit / monthly_gross_revenue * 100.0) if monthly_gross_revenue > 0 else 0.0

    # Corporate Tax Estimation (25% standard corporate rate if operating profit is positive, else 0)
    tax_provision = round(max(0.0, operating_profit * 0.25), 2)
    monthly_net_profit = round(operating_profit - tax_provision, 2)
    net_margin_pct = (monthly_net_profit / monthly_gross_revenue * 100.0) if monthly_gross_revenue > 0 else 0.0

    # Operating Cash Flow (Net profit for cash recovery)
    operating_cash_flow = monthly_net_profit

    # Break-even Analysis
    if gross_contribution_per_unit > 0:
        breakeven_units = int(round(monthly_fixed_opex / gross_contribution_per_unit))
        unit_rev = (monthly_gross_revenue / paying_units) if paying_units > 0 else 0.0
        breakeven_monthly_revenue = round(breakeven_units * unit_rev, 2)
    else:
        breakeven_units = 0
        breakeven_monthly_revenue = 0.0

    # Capital Payback Period
    if monthly_net_profit > 0 and total_initial_investment > 0:
        payback_months = round(total_initial_investment / monthly_net_profit, 1)
        payback_str = f"~{payback_months:g} months to recover total setup & working capital"
    else:
        payback_months = None
        payback_str = "Break-even scale required before capital recovery begins"

    return {
        "monthly_gross_revenue": round(monthly_gross_revenue, 2),
        "paying_units": paying_units,
        "unit_label": unit_label,
        "price_label": price_label,
        "revenue_formula_explanation": revenue_formula_explanation,
        "direct_cogs": round(direct_cogs, 2),
        "cogs_rate_pct": round(cogs_rate * 100.0, 1),
        "gross_profit": round(gross_profit, 2),
        "gross_margin_pct": round(gross_margin_pct, 1),
        "monthly_fixed_expenses": round(monthly_fixed_opex, 2),
        "operating_profit": round(operating_profit, 2),
        "operating_margin_pct": round(operating_margin_pct, 1),
        "ebitda": round(operating_profit, 2),
        "ebit": round(operating_profit, 2),
        "tax_provision": tax_provision,
        "monthly_net_profit": monthly_net_profit,
        "net_margin_pct": round(net_margin_pct, 1),
        "operating_cash_flow": operating_cash_flow,
        "breakeven_units": breakeven_units,
        "breakeven_monthly_revenue": breakeven_monthly_revenue,
        "capital_recovery_months": payback_months,
        "capital_recovery_period": payback_str,
        "gross_contribution_per_unit": round(gross_contribution_per_unit, 2),
        "pricing_mechanism": pricing_metric,
        "currency_symbol": currency_symbol,
    }
"""

replacement_unit_econ_calc = """    # Centralized calculation delegation
    calc_inp = {
        "monthly_gross_revenue": monthly_gross_revenue,
        "paying_units": paying_units,
        "price_per_unit": (monthly_gross_revenue / paying_units) if paying_units > 0 else 0.0,
        "unit_label": unit_label,
        "direct_cogs": direct_cogs,
        "cogs_rate_pct": cogs_rate * 100.0,
        "monthly_fixed_opex": monthly_fixed_opex,
        "starting_budget": total_initial_investment,
        "total_setup_capital": 0.0,
        "currency_symbol": currency_symbol,
    }
    if "gmv" in locals():
        calc_inp["gmv"] = gmv
    if "take_rate_pct" in locals():
        calc_inp["take_rate_pct"] = take_rate_pct

    metrics = calculate_financial_metrics(calc_inp)

    # Reconcile payback using caller's total_initial_investment
    if total_initial_investment > 0 and metrics["monthly_net_profit"] > 0:
        payback_calc = round(total_initial_investment / metrics["monthly_net_profit"], 1)
        payback_display = f"~{payback_calc:g} months to recover total setup & working capital"
    else:
        payback_calc = None
        payback_display = "Break-even scale required before capital recovery begins"

    return {
        **metrics,
        "price_label": price_label,
        "revenue_formula_explanation": revenue_formula_explanation,
        "pricing_mechanism": pricing_metric,
        "capital_recovery_months": payback_calc,
        "capital_recovery_period": payback_display,
        "simple_payback_months": payback_calc,
        "simple_payback_display": payback_display,
        "currency_symbol": currency_symbol,
    }
"""

if target_unit_econ_calc in fin_code:
    fin_code = fin_code.replace(target_unit_econ_calc, replacement_unit_econ_calc, 1)

# In generate_scenario_projections:
target_scen_loop = """        for m in range(1, 13):
            m_rev = round(cur_rev, 2)
            m_cogs = round(m_rev * cogs_rate, 2)
            m_gross = round(m_rev - m_cogs, 2)
            # Opex expands slowly with scale (1.5% operational creep per month)
            m_opex = round(monthly_opex * (1.0 + (m - 1) * 0.015), 2)
            m_ebitda = round(m_gross - m_opex, 2)
            m_tax = round(max(0.0, m_ebitda * 0.25), 2)
            m_net = round(m_ebitda - m_tax, 2)

            projection_months.append({
                "month": f"M{m}",
                "month_num": m,
                "revenue": m_rev,
                "costs": m_opex + m_cogs,
                "net": m_net,
                "gross_profit": m_gross,
            })
            cur_rev *= (1.0 + m_growth)

        m6 = projection_months[5]
        m12 = projection_months[11]

        # 24m and 36m milestones
        m24_rev = round(base_gross_revenue * factor * ((1.0 + m_growth) ** 23), 2)
        m24_cogs = round(m24_rev * cogs_rate, 2)
        m24_gross = round(m24_rev - m24_cogs, 2)
        m24_opex = round(monthly_opex * 1.35, 2)
        m24_ebitda = round(m24_gross - m24_opex, 2)
        m24_tax = round(max(0.0, m24_ebitda * 0.25), 2)
        m24_net = round(m24_ebitda - m24_tax, 2)

        m36_rev = round(base_gross_revenue * factor * ((1.0 + m_growth) ** 35), 2)
        m36_cogs = round(m36_rev * cogs_rate, 2)
        m36_gross = round(m36_rev - m36_cogs, 2)
        m36_opex = round(monthly_opex * 1.55, 2)
        m36_ebitda = round(m36_gross - m36_opex, 2)
        m36_tax = round(max(0.0, m36_ebitda * 0.25), 2)
        m36_net = round(m36_ebitda - m36_tax, 2)
"""

replacement_scen_loop = """        for m in range(1, 13):
            m_rev = round(cur_rev, 2)
            m_opex = round(monthly_opex * (1.0 + (m - 1) * 0.015), 2)
            m_calc = calculate_financial_metrics({
                "monthly_gross_revenue": m_rev,
                "cogs_rate_pct": cogs_rate * 100.0,
                "monthly_fixed_opex": m_opex,
                "starting_budget": starting_investment,
                "currency_symbol": currency_symbol,
            })

            projection_months.append({
                "month": f"M{m}",
                "month_num": m,
                "revenue": m_calc["monthly_gross_revenue"],
                "costs": round(m_calc["monthly_fixed_opex"] + m_calc["direct_cogs"], 2),
                "net": m_calc["monthly_net_profit"],
                "gross_profit": m_calc["gross_profit"],
            })
            cur_rev *= (1.0 + m_growth)

        m6 = projection_months[5]
        m12 = projection_months[11]

        # 24m and 36m milestones calculated via central formula engine
        m24_rev = round(base_gross_revenue * factor * ((1.0 + m_growth) ** 23), 2)
        m24_opex = round(monthly_opex * 1.35, 2)
        m24_calc = calculate_financial_metrics({
            "monthly_gross_revenue": m24_rev,
            "cogs_rate_pct": cogs_rate * 100.0,
            "monthly_fixed_opex": m24_opex,
            "currency_symbol": currency_symbol,
        })

        m36_rev = round(base_gross_revenue * factor * ((1.0 + m_growth) ** 35), 2)
        m36_opex = round(monthly_opex * 1.55, 2)
        m36_calc = calculate_financial_metrics({
            "monthly_gross_revenue": m36_rev,
            "cogs_rate_pct": cogs_rate * 100.0,
            "monthly_fixed_opex": m36_opex,
            "currency_symbol": currency_symbol,
        })
        m24_gross = m24_calc["gross_profit"]
        m24_ebitda = m24_calc["operating_profit"]
        m24_net = m24_calc["monthly_net_profit"]
        m36_gross = m36_calc["gross_profit"]
        m36_ebitda = m36_calc["operating_profit"]
        m36_net = m36_calc["monthly_net_profit"]
"""

if target_scen_loop in fin_code:
    fin_code = fin_code.replace(target_scen_loop, replacement_scen_loop, 1)

with open(fin_path, "w", encoding="utf-8") as f:
    f.write(fin_code)
print("financial_engine.py patched successfully.")

# 2. Update stress_test_engine.py
stress_path = r"c:\Users\MANIKANTH\Downloads\FounderForge-AI\FounderForge-AI\backend\app\services\stress_test_engine.py"
with open(stress_path, "r", encoding="utf-8") as f:
    stress_code = f.read()

if "from app.services.financial_engine import calculate_financial_metrics" not in stress_code:
    stress_code = stress_code.replace("from typing import Any\n", "from typing import Any\nfrom app.services.financial_engine import calculate_financial_metrics\n")

target_stress_sim = """    # Helper function to compute single scenario metrics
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
        sim_cogs = round(sim_rev * cogs_rate, 2)
        sim_gross_profit = round(sim_rev - sim_cogs, 2)
        sim_opex = round(base_opex * opex_mult, 2)
        sim_ebitda = round(sim_gross_profit - sim_opex, 2)
        sim_tax = round(max(0.0, sim_ebitda * 0.25), 2)
        sim_net_profit = round(sim_ebitda - sim_tax, 2)

        # Cash Runway
        available_cash = max(1000.0, (starting_budget * funding_mult) - total_setup_capital)
        # Account for delay burn
        delay_cash_burn = sim_opex * launch_delay_months
        remaining_cash = max(0.0, available_cash - delay_cash_burn)

        monthly_cash_burn = max(0.0, sim_opex - sim_gross_profit)
        if sim_net_profit > 0:
            runway_months = 99.0  # Profitable, self-sustaining
            runway_str = "Profitable / Self-Sustaining"
        elif monthly_cash_burn > 0:
            runway_calc = round(remaining_cash / monthly_cash_burn, 1)
            runway_months = runway_calc
            runway_str = f"{runway_calc:g} months"
        else:
            runway_months = 24.0
            runway_str = ">24 months"

        # Break-Even
        unit_gross_margin = sim_price * (1.0 - cogs_rate)
        if unit_gross_margin > 0:
            be_units = int(round(sim_opex / unit_gross_margin))
            be_rev = round(be_units * sim_price, 2)
        else:
            be_units = 0
            be_rev = 0.0

        return {
            "demand_multiplier": demand_mult,
            "price_multiplier": price_mult,
            "opex_multiplier": opex_mult,
            "paying_units": sim_units,
            "realized_price": round(sim_price, 2),
            "monthly_gross_revenue": sim_rev,
            "monthly_fixed_opex": sim_opex,
            "gross_profit": sim_gross_profit,
            "operating_profit": sim_ebitda,
            "monthly_net_profit": sim_net_profit,
            "monthly_net_burn": monthly_cash_burn,
            "cash_runway_months": runway_months,
            "cash_runway_display": runway_str,
            "breakeven_units": be_units,
            "breakeven_monthly_revenue": be_rev,
            "remaining_cash": remaining_cash,
        }
"""

replacement_stress_sim = """    # Helper function to compute single scenario metrics using centralized financial engine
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
"""

if target_stress_sim in stress_code:
    stress_code = stress_code.replace(target_stress_sim, replacement_stress_sim, 1)

with open(stress_path, "w", encoding="utf-8") as f:
    f.write(stress_code)
print("stress_test_engine.py patched successfully.")
