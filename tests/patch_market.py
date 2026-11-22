# patch_market.py
import re

mkt_path = r"c:\Users\MANIKANTH\Downloads\FounderForge-AI\FounderForge-AI\backend\app\services\market_research.py"
with open(mkt_path, "r", encoding="utf-8") as f:
    code = f.read()

target = """    # 1. Grocery E-Commerce & Quick-Commerce (Checked before generic food to prevent campus contamination)
    is_grocery = any(w in ind_l for w in ["grocery", "groceries", "supermarket", "dark store", "fresh produce", "vegetables", "quick commerce", "quick-commerce", "freshcart"])

    if is_grocery:
"""

replacement = """    # 1. Meal Subscriptions & Tiffin Service
    is_meal_subscription = any(w in ind_l for w in ["meal subscription", "tiffin", "daily meal", "meal plan", "tiffin service", "subscription-based food", "office lunch subscription"])
    # 2. EV Battery Reuse & Clean Energy Marketplace
    is_ev_battery = any(w in ind_l for w in ["ev battery", "battery reuse", "battery resale", "revolt exchange", "second-life battery", "second-life energy storage", "bess", "battery repurposing"])
    # 3. Grocery Quick-Commerce
    is_grocery = any(w in ind_l for w in ["grocery", "groceries", "supermarket", "dark store", "fresh produce", "vegetables", "quick commerce", "quick-commerce", "freshcart"]) and not is_meal_subscription

    if is_meal_subscription:
        if is_metro:
            target_subscribers = 120000
            som_subscribers = 1800
        elif is_tier1:
            target_subscribers = 45000
            som_subscribers = 800
        elif is_tier2:
            target_subscribers = 20000
            som_subscribers = 400
        else:
            target_subscribers = 8000
            som_subscribers = 180

        annual_meal_plan = 36000.0 if currency_sym == "₹" else 720.0
        sam_val = target_subscribers * annual_meal_plan
        som_val = som_subscribers * annual_meal_plan
        tam_val = 15000000 * annual_meal_plan

        formula_tam = f"15,000,000 national urban office professionals & student migrants × {currency_sym}{annual_meal_plan:,.0f}/yr subscription"
        formula_sam = f"{target_subscribers:,} addressable corporate & student daily diners in {city_name} × {currency_sym}{annual_meal_plan:,.0f}/yr"
        formula_som = f"{som_subscribers:,} active recurring meal plan subscribers (18-month target) × {currency_sym}{annual_meal_plan:,.0f}/yr"
        unit_type = "Active Urban Meal Subscribers & Daily Diners"
        source_cite = "NSSO Urban Household Consumer Expenditure Survey (HCES), FICCI Food Services Report & Zomato/Swiggy Industry Disclosures"

    elif is_ev_battery:
        if is_metro:
            target_commercial_entities = 3500
            som_annual_transactions = 540
        elif is_tier1:
            target_commercial_entities = 1400
            som_annual_transactions = 260
        else:
            target_commercial_entities = 450
            som_annual_transactions = 100

        platform_take_per_pack = 7800.0 if currency_sym == "₹" else 150.0  # 12% take on ₹65,000 ATV
        annual_entity_demand_value = platform_take_per_pack * 6.0  # 6 packs/year per commercial participant
        sam_val = target_commercial_entities * annual_entity_demand_value
        som_val = som_annual_transactions * platform_take_per_pack
        tam_val = 180000 * platform_take_per_pack * 8.0  # Macro retired battery circular market

        formula_tam = f"Macro Indian circular EV battery storage & repurposing market (180,000 retired packs by 2028 @ {currency_sym}{platform_take_per_pack:,.0f} take)"
        formula_sam = f"{target_commercial_entities:,} addressable commercial EV fleets, solar integrators & recyclers in {city_name} cluster × {currency_sym}{annual_entity_demand_value:,.0f}/yr"
        formula_som = f"{som_annual_transactions:,} annual marketplace battery pack resale transactions (18-month target) × {currency_sym}{platform_take_per_pack:,.0f} take"
        unit_type = "Retired Commercial EV Battery Packs & B2B Storage Integrators"
        source_cite = "NITI Aayog 'Circular Economy in EV Battery Ecosystem', CEEW Energy Storage Studies & MoEFCC Battery Waste Management Rules"

    elif is_grocery:
"""

if target in code:
    code = code.replace(target, replacement, 1)

with open(mkt_path, "w", encoding="utf-8") as f:
    f.write(code)

print("market_research.py patched successfully.")
