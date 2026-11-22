# patch_classifier_20.py
import re

cls_path = r"c:\Users\MANIKANTH\Downloads\FounderForge-AI\FounderForge-AI\backend\app\services\classification_engine.py"
with open(cls_path, "r", encoding="utf-8") as f:
    code = f.read()

# 1. Replace OFFICIAL_INDUSTRY_CATEGORIES
target_cats = """OFFICIAL_INDUSTRY_CATEGORIES = [
    "FinTech & Financial Services",
    "Food & Beverage",
    "Healthcare & HealthTech",
    "Education & EdTech",
    "E-commerce & Retail",
    "SaaS & Software",
    "AI & Machine Learning",
    "Mobility & Transportation",
    "EV & Clean Energy",
    "Logistics & Supply Chain",
    "Agriculture & AgriTech",
    "Social Networking & Community",
    "Entertainment & Media",
    "Travel & Tourism",
    "Real Estate & PropTech",
    "Manufacturing & Hardware",
    "Marketplace & Platform",
    "Cybersecurity",
    "Sustainability & Recycling",
    "Other / General Business",
]"""

replacement_cats = """OFFICIAL_INDUSTRY_CATEGORIES = [
    "FinTech",
    "Food & Beverage",
    "Healthcare",
    "Education",
    "E-commerce",
    "SaaS",
    "AI",
    "Mobility",
    "EV & Clean Energy",
    "Logistics",
    "AgriTech",
    "Social",
    "Entertainment",
    "Travel",
    "PropTech",
    "Manufacturing",
    "Marketplace",
    "Cybersecurity",
    "Sustainability",
    "Other",
]"""

if target_cats in code:
    code = code.replace(target_cats, replacement_cats, 1)

# 2. Update CATEGORY_COMPATIBILITY_MAP with exact 20 keys and aliases
target_compat = """CATEGORY_COMPATIBILITY_MAP = {
    "FinTech & Financial Services": ["fintech_payments"],
    "Food & Beverage": ["food_meal_subscription", "foodtech_campus", "foodtech_restaurant", "foodtech_grocery", "restaurant_marketplace"],
    "Healthcare & HealthTech": ["healthtech_care_coordination", "healthtech_clinic_saas", "healthtech_general", "biotech_diagnostics"],
    "Education & EdTech": ["edtech_coding"],
    "E-commerce & Retail": ["ecommerce_d2c", "foodtech_grocery", "retailtech_inventory"],
    "SaaS & Software": ["saas_startup_intelligence", "cybersecurity_compliance", "retailtech_inventory", "realestate_proptech"],
    "AI & Machine Learning": ["saas_startup_intelligence", "cybersecurity_compliance"],
    "Mobility & Transportation": ["logistics_delivery"],
    "EV & Clean Energy": ["cleantech_ev_battery_marketplace", "cleantech_solar", "hardware_iot"],
    "Logistics & Supply Chain": ["logistics_delivery", "foodtech_grocery"],
    "Agriculture & AgriTech": ["agritech_equipment"],
    "Social Networking & Community": ["ad_supported_apps"],
    "Entertainment & Media": ["media_streaming", "ad_supported_apps"],
    "Travel & Tourism": ["traveltech_tours", "restaurant_marketplace"],
    "Real Estate & PropTech": ["realestate_proptech"],
    "Manufacturing & Hardware": ["manufacturing_industrial", "hardware_iot"],
    "Marketplace & Platform": ["cleantech_ev_battery_marketplace", "traveltech_tours", "restaurant_marketplace", "agritech_equipment", "ecommerce_d2c"],
    "Cybersecurity": ["cybersecurity_compliance"],
    "Sustainability & Recycling": ["cleantech_ev_battery_marketplace", "cleantech_solar", "ecommerce_d2c"],
    "Other / General Business": ["professional_services_home", "consulting_services"],
}"""

replacement_compat = """CATEGORY_COMPATIBILITY_MAP = {
    "FinTech": ["fintech_payments"],
    "Food & Beverage": ["food_meal_subscription", "foodtech_campus", "foodtech_restaurant", "foodtech_grocery", "restaurant_marketplace"],
    "Healthcare": ["healthtech_care_coordination", "healthtech_clinic_saas", "healthtech_general", "biotech_diagnostics"],
    "Education": ["edtech_coding"],
    "E-commerce": ["ecommerce_d2c", "foodtech_grocery", "retailtech_inventory"],
    "SaaS": ["saas_startup_intelligence", "cybersecurity_compliance", "retailtech_inventory", "realestate_proptech"],
    "AI": ["saas_startup_intelligence", "cybersecurity_compliance"],
    "Mobility": ["logistics_delivery"],
    "EV & Clean Energy": ["cleantech_ev_battery_marketplace", "cleantech_solar", "hardware_iot"],
    "Logistics": ["logistics_delivery", "foodtech_grocery"],
    "AgriTech": ["agritech_equipment"],
    "Social": ["ad_supported_apps"],
    "Entertainment": ["media_streaming", "ad_supported_apps"],
    "Travel": ["traveltech_tours", "restaurant_marketplace"],
    "PropTech": ["realestate_proptech"],
    "Manufacturing": ["manufacturing_industrial", "hardware_iot"],
    "Marketplace": ["cleantech_ev_battery_marketplace", "traveltech_tours", "restaurant_marketplace", "agritech_equipment", "ecommerce_d2c"],
    "Cybersecurity": ["cybersecurity_compliance"],
    "Sustainability": ["cleantech_ev_battery_marketplace", "cleantech_solar", "ecommerce_d2c"],
    "Other": ["professional_services_home", "consulting_services"],
    # Aliases for backward compatibility
    "FinTech & Financial Services": ["fintech_payments"],
    "Healthcare & HealthTech": ["healthtech_care_coordination", "healthtech_clinic_saas", "healthtech_general", "biotech_diagnostics"],
    "Education & EdTech": ["edtech_coding"],
    "E-commerce & Retail": ["ecommerce_d2c", "foodtech_grocery", "retailtech_inventory"],
    "SaaS & Software": ["saas_startup_intelligence", "cybersecurity_compliance", "retailtech_inventory", "realestate_proptech"],
    "AI & Machine Learning": ["saas_startup_intelligence", "cybersecurity_compliance"],
    "Mobility & Transportation": ["logistics_delivery"],
    "Logistics & Supply Chain": ["logistics_delivery", "foodtech_grocery"],
    "Agriculture & AgriTech": ["agritech_equipment"],
    "Social Networking & Community": ["ad_supported_apps"],
    "Entertainment & Media": ["media_streaming", "ad_supported_apps"],
    "Travel & Tourism": ["traveltech_tours", "restaurant_marketplace"],
    "Real Estate & PropTech": ["realestate_proptech"],
    "Manufacturing & Hardware": ["manufacturing_industrial", "hardware_iot"],
    "Marketplace & Platform": ["cleantech_ev_battery_marketplace", "traveltech_tours", "restaurant_marketplace", "agritech_equipment", "ecommerce_d2c"],
    "Sustainability & Recycling": ["cleantech_ev_battery_marketplace", "cleantech_solar", "ecommerce_d2c"],
    "Other / General Business": ["professional_services_home", "consulting_services"],
}"""

if target_compat in code:
    code = code.replace(target_compat, replacement_compat, 1)

# 3. In foodtech_campus, remove "tiffin" so that "tiffin" exclusively routes to food_meal_subscription
target_campus_kw = '"student food", "midnight canteen", "dormitory", "tiffin", "hostel delivery", "campus dining"'
replacement_campus_kw = '"student food", "midnight canteen", "dormitory", "late night delivery", "hostel delivery", "campus dining"'
if target_campus_kw in code:
    code = code.replace(target_campus_kw, replacement_campus_kw, 1)

# 4. In food_meal_subscription, add "subscription", "daily meal", "tiffin"
target_meal_kw = '''        "keywords": [
            "meal subscription", "meal subscriptions", "tiffin", "tiffin service",
            "daily meals", "meal plans", "lunch box", "dinner delivery", "mealmate",
            "home cooked meals", "dabba service", "weekly meal plan", "monthly tiffin",
            "prepared meals", "home-style meals", "food subscription", "office lunch delivery",
            "student tiffin", "healthy meal plan", "daily tiffin", "mess subscription"
        ],'''

replacement_meal_kw = '''        "keywords": [
            "meal subscription", "meal subscriptions", "tiffin", "tiffin service",
            "daily meal", "daily meals", "meal plan", "meal plans", "lunch box", "dinner delivery", "mealmate",
            "home cooked meals", "dabba service", "weekly meal plan", "monthly tiffin",
            "prepared meals", "home-style meals", "food subscription", "office lunch delivery",
            "student tiffin", "healthy meal plan", "daily tiffin", "mess subscription", "subscription meal"
        ],'''

if target_meal_kw in code:
    code = code.replace(target_meal_kw, replacement_meal_kw, 1)

with open(cls_path, "w", encoding="utf-8") as f:
    f.write(code)

print("classification_engine.py patched with 20 official categories and meal subscription priority.")
