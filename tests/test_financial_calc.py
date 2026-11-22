from app.services.financial_engine import calculate_financial_metrics

# Test 1: CEIL break-even
test_1 = calculate_financial_metrics({
    "monthly_fixed_opex": 100000.0,
    "price_per_unit": 1000.0,
    "variable_cost_per_unit": 70.0, # contrib = 930 -> 100000/930 = 107.526 -> must be 108
    "paying_units": 150,
})
assert test_1["breakeven_units"] == 108, f"Expected 108, got {test_1['breakeven_units']}"
print("Test 1 Passed: Break-even Ceiling:", test_1["breakeven_units"])

# Test 2: 0 Tax on Loss
test_2 = calculate_financial_metrics({
    "monthly_gross_revenue": 50000.0,
    "direct_cogs": 30000.0,
    "monthly_fixed_opex": 40000.0, # operating_profit = -20000.0
})
assert test_2["tax_provision"] == 0.0, f"Expected 0.0 tax, got {test_2['tax_provision']}"
assert test_2["monthly_net_profit"] == -20000.0, f"Expected -20000.0, got {test_2['monthly_net_profit']}"
print("Test 2 Passed: Zero Tax on Loss:", test_2["tax_provision"])

# Test 3: Marketplace GMV vs Revenue
test_3 = calculate_financial_metrics({
    "gmv": 2275000.0,
    "take_rate_pct": 12.0,
    "paying_units": 35,
    "cogs_rate_pct": 14.0,
    "monthly_fixed_opex": 90000.0,
    "starting_budget": 500000.0,
    "setup_capex": 150000.0,
})
assert test_3["monthly_gross_revenue"] == 273000.0, f"Expected 273000.0, got {test_3['monthly_gross_revenue']}"
assert test_3["working_capital_reserve_3m"] == 270000.0
assert test_3["total_initial_investment"] == 420000.0
assert test_3["capital_surplus"] == 80000.0
assert test_3["capital_deficit"] == 0.0
print("Test 3 Passed: Marketplace GMV vs Revenue:", test_3["monthly_gross_revenue"])

# Test 4: Div-by-zero edge cases
test_4 = calculate_financial_metrics({
    "monthly_gross_revenue": 0.0,
    "monthly_fixed_opex": 0.0,
    "starting_budget": 0.0,
})
assert test_4["gross_margin_pct"] == 0.0
assert test_4["net_margin_pct"] == 0.0
assert test_4["breakeven_units"] == 0
print("Test 4 Passed: Zero-div safe")
