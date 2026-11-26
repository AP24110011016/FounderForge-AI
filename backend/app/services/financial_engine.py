"""Universal Financial Intelligence and Unit Economics Engine for FounderForge AI.

Provides rigorous, mathematically reconciled financial models across 25+ industries:
- Separates Starting Budget, One-Time Setup Capex, 3-Month Working Capital Reserve, and Contingency Buffer.
- Dynamic Revenue Dispatch matching all 13 business models: SaaS, E-Commerce, Grocery Quick-Commerce,
  Marketplaces, Rentals, Advertising, Freemium, Transaction Fees, Delivery Logistics, Consulting Services,
  Manufacturing Wholesale, Licensing/Royalties, and Multi-Revenue Hybrids.
- Complete GAAP-aligned profit hierarchy: Gross Revenue / GMV -> Net Revenue -> Direct COGS ->
  Gross Profit -> Fixed Opex -> Operating Profit (EBITDA) -> Depreciation -> Tax Provision ->
  Monthly Net Profit -> Operating Cash Flow.
- Defensible Unit Economics: Contribution margin per unit, break-even units & revenue,
  capital recovery payback period, and cash runway.
- Internally reconciled multi-horizon scenario forecasts (Conservative, Expected, Optimistic for 6, 12, 24, and 36 months).
- Decimal-safe arithmetic with zero-division prevention.
"""
import math
import re
from typing import Any, Optional

from app.services.city_intelligence import get_city_profile
from app.services.formula_engine import formula_engine


def calculate_financial_metrics(inputs: dict[str, Any]) -> dict[str, Any]:
    """Centralized, mathematically rigorous financial calculation engine.
    Delegates directly to authoritative FormulaEngine for identical calculations across the platform.
    """
    return formula_engine.calculate_financial_metrics(inputs)



def _parse_budget_amount(budget_raw: Any, default_currency: str = "INR") -> tuple[float, str, str]:
    """Extracts numeric investment budget, detects currency, and formats label."""
    if budget_raw is None:
        base_val = 350_000.0 if default_currency == "INR" else 5_000.0
        sym = "£" if default_currency == "GBP" else ("$" if default_currency == "USD" else "₹")
        return base_val, default_currency, f"{sym}{base_val:,.0f} (Planning assumption — founder budget missing)"

    text = str(budget_raw).strip()
    curr = "GBP" if "£" in text or "gbp" in text.lower() else ("USD" if "$" in text or "usd" in text.lower() else default_currency)
    sym = "£" if curr == "GBP" else ("$" if curr == "USD" else "₹")
    min_floor = 10_000.0 if curr == "INR" else 100.0

    if isinstance(budget_raw, (int, float)):
        val = float(budget_raw)
        return max(val, min_floor), curr, f"{sym}{val:,.0f}"

    # Match Indian crore / lakh
    cr_m = re.search(r"(\d+(?:\.\d+)?)\s*(?:cr|crore)", text, re.I)
    if cr_m:
        val = float(cr_m.group(1)) * 10_000_000.0
        return val, curr, f"₹{val:,.0f}"

    lakh_range_m = re.search(r"(\d+(?:\.\d+)?)\s*(?:[-–to]+)\s*(\d+(?:\.\d+)?)\s*(?:lakh|l)", text, re.I)
    if lakh_range_m:
        high = float(lakh_range_m.group(2)) * 100_000.0
        return high, curr, f"₹{high:,.0f}"

    lakh_single_m = re.search(r"(\d+(?:\.\d+)?)\s*(?:lakh|l\b)", text, re.I)
    if lakh_single_m:
        val = float(lakh_single_m.group(1)) * 100_000.0
        return val, curr, f"₹{val:,.0f}"

    # Standard numeric extraction
    cleaned = re.sub(r"[^\d.]", "", text)
    try:
        val = float(cleaned) if cleaned else (350_000.0 if curr == "INR" else 5_000.0)
        return max(val, min_floor), curr, f"{sym}{val:,.0f}"
    except ValueError:
        val = 350_000.0 if curr == "INR" else 5_000.0
        return val, curr, f"{sym}{val:,.0f}"


def calculate_monthly_expenses(
    city_rent_idx: float,
    city_salary_idx: float,
    budget_amount: float,
    currency: str = "INR",
    business_type: str = "hybrid",
    industry: str = "Startup",
    business_model: str = "B2B SaaS",
    founder_monthly_opex: float = 0.0,
) -> dict[str, Any]:
    """Calculates realistic, location-benchmarked monthly fixed operating expenses (Opex)."""
    sym = "£" if currency == "GBP" else ("$" if currency == "USD" else "₹")
    ind_lower = (industry + " " + business_model).lower()

    is_pure_saas = "saas" in ind_lower or "software" in ind_lower or "cybersecurity" in ind_lower
    is_meal_subscription = any(k in ind_lower for k in ["meal subscription", "tiffin", "daily meal", "meal plan", "tiffin service"])
    is_ev_battery = any(k in ind_lower for k in [
        "ev battery", "battery reuse", "battery resale", "revolt exchange", "second-life battery",
        "battery swap", "battery swapping", "swapping station", "battery-as-a-service", "baas"
    ])
    is_asset_heavy = any(k in ind_lower for k in ["manufacturing", "solar", "cleantech", "logistics", "biotech", "grocery", "dark store"]) or is_ev_battery
    is_pure_online = (business_type == "online" or is_pure_saas) and not is_meal_subscription and not is_ev_battery

    # Baseline monthly operational components
    if currency == "INR":
        if is_meal_subscription:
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

        if is_pure_saas or "cybersecurity" in ind_lower or "biotech" in ind_lower or "streaming" in ind_lower:
            cloud_val = 7_500.0
            cloud_desc = "AWS/GCP cloud servers, database hosting, SSL, API gateways"
        else:
            cloud_val = 3_500.0
            cloud_desc = "Domain, website hosting, communication & productivity suite"

        marketing_val = 8_000.0
        marketing_desc = "Local search ads, hyper-targeted social outreach & collateral"
        compliance_val = 2_500.0
        compliance_desc = "GST filing, accounting retainers & statutory compliance"
        misc_val = 3_000.0
        misc_desc = "Internet, utilities, travel & incidental operational overhead"

    else:
        rent_val = round(250.0 * city_rent_idx) if is_pure_online else round(600.0 * city_rent_idx)
        rent_desc = "Co-working membership / remote office"
        payroll_val = round(1_200.0 * city_salary_idx)
        payroll_desc = "Core developer & founder baseline stipend"
        cloud_val = 150.0
        cloud_desc = "Cloud infrastructure, database & developer tooling"
        marketing_val = 250.0
        marketing_desc = "Targeted B2B outreach & digital acquisition"
        compliance_val = 75.0
        compliance_desc = "Bookkeeping, bank charges & company filings"
        misc_val = 100.0
        misc_desc = "Utilities, connectivity & miscellaneous expenses"

    items = [
        {"name": "Office & Facility Workspace", "cost": rent_val, "category": "Rent & Facilities", "description": rent_desc},
        {"name": "Core Team Salaries & Stipends", "cost": payroll_val, "category": "Personnel", "description": payroll_desc},
        {"name": "Cloud Infrastructure & SaaS Tooling", "cost": cloud_val, "category": "Technology", "description": cloud_desc},
        {"name": "Customer Acquisition & Marketing", "cost": marketing_val, "category": "Marketing", "description": marketing_desc},
        {"name": "Accounting, Legal & Compliance", "cost": compliance_val, "category": "Compliance", "description": compliance_desc},
        {"name": "Utilities & Operational Contingency", "cost": misc_val, "category": "Operations", "description": misc_desc},
    ]

    if founder_monthly_opex > 0:
        base_sum = sum(i["cost"] for i in items)
        if base_sum > 0:
            scale_ratio = founder_monthly_opex / base_sum
            for i in items:
                i["cost"] = round(i["cost"] * scale_ratio)
            # Adjust difference on largest item to match exactly
            diff = round(founder_monthly_opex - sum(i["cost"] for i in items))
            if diff != 0:
                items[1]["cost"] += diff

    total_opex = sum(i["cost"] for i in items)
    return {
        "items": items,
        "total_monthly_expenses": total_opex,
        "currency_symbol": sym,
    }


def calculate_setup_and_working_capital(
    industry: str,
    business_model: str,
    city_rent_idx: float,
    budget_amount: float,
    monthly_opex: float,
    currency: str = "INR",
    business_type: str = "hybrid",
) -> dict[str, Any]:
    """Calculates one-time setup capital (Capex), 3-month working capital reserve, and contingency reserve."""
    sym = "£" if currency == "GBP" else ("$" if currency == "USD" else "₹")
    scale = (budget_amount / 350_000.0) if currency == "INR" else (budget_amount / 4_500.0)
    scale = max(0.5, min(2.5, scale))

    ind_l = (industry + " " + business_model).lower()
    is_saas = "saas" in ind_l or "software" in ind_l or "cybersecurity" in ind_l
    is_manufacturing = "manufacturing" in ind_l or "hardware" in ind_l
    is_solar = "solar" in ind_l or "cleantech" in ind_l
    is_biotech = "biotech" in ind_l or "molecular" in ind_l
    is_ecommerce = "ecommerce" in ind_l or "d2c" in ind_l or "consumer brand" in ind_l
    is_grocery = "grocery" in ind_l or "supermarket" in ind_l or "quick commerce" in ind_l
    is_meal_subscription = any(k in ind_l for k in ["meal subscription", "tiffin", "daily meal", "meal plan", "tiffin service"])
    is_ev_battery = any(k in ind_l for k in [
        "ev battery", "battery reuse", "battery resale", "revolt exchange", "second-life battery",
        "battery swap", "battery swapping", "swapping station", "battery-as-a-service", "baas"
    ])
    is_drone = any(k in ind_l for k in ["drone", "pipeline inspection", "thermal inspection", "uav"])
    is_patent_legal = any(k in ind_l for k in ["patent", "legaltech", "prior art", "prior-art"])
    is_heavy_equipment = any(k in ind_l for k in ["excavator", "heavy equipment", "machinery rental", "crane", "heavy machinery"])
    is_hydroponic = any(k in ind_l for k in ["hydroponic", "urban farming", "vertical farm", "rooftop farm", "microgreens"])
    is_pure_online = (business_type == "online" or is_saas) and not is_meal_subscription and not is_ev_battery and not is_hydroponic

    if currency == "INR":
        legal = round(15_000.0 * scale)
        if is_meal_subscription:
            equip = round(50_000.0 * scale)
            tech = round(25_000.0 * scale)
            launch = round(20_000.0 * scale)
            inv = round(35_000.0 * scale)
        elif is_ev_battery:
            equip = round(70_000.0 * scale)
            tech = round(45_000.0 * scale)
            launch = round(20_000.0 * scale)
            inv = round(15_000.0 * scale)
        elif is_drone:
            equip = round(65_000.0 * scale)
            tech = round(50_000.0 * scale)
            launch = round(25_000.0 * scale)
            inv = 0.0
        elif is_patent_legal:
            equip = round(25_000.0 * scale)
            tech = round(60_000.0 * scale)
            launch = round(25_000.0 * scale)
            inv = 0.0
        elif is_heavy_equipment:
            equip = round(45_000.0 * scale)
            tech = round(45_000.0 * scale)
            launch = round(30_000.0 * scale)
            inv = 0.0
        elif is_hydroponic:
            equip = round(95_000.0 * scale)
            tech = round(30_000.0 * scale)
            launch = round(25_000.0 * scale)
            inv = round(35_000.0 * scale)
        elif is_manufacturing:
            equip = round(120_000.0 * scale)
            tech = round(40_000.0 * scale)
            launch = round(20_000.0 * scale)
            inv = round(50_000.0 * scale)
        elif is_solar:
            equip = round(80_000.0 * scale)
            tech = round(30_000.0 * scale)
            launch = round(25_000.0 * scale)
            inv = round(40_000.0 * scale)
        elif is_biotech:
            equip = round(110_000.0 * scale)
            tech = round(50_000.0 * scale)
            launch = round(20_000.0 * scale)
            inv = round(45_000.0 * scale)
        elif is_grocery:
            equip = round(45_000.0 * scale)
            tech = round(35_000.0 * scale)
            launch = round(30_000.0 * scale)
            inv = round(65_000.0 * scale)
        elif is_ecommerce:
            equip = round(15_000.0 * scale)
            tech = round(30_000.0 * scale)
            launch = round(35_000.0 * scale)
            inv = round(60_000.0 * scale)
        elif is_pure_online:
            equip = round(25_000.0 * scale)
            tech = round(45_000.0 * scale)
            launch = round(25_000.0 * scale)
            inv = 0.0
        else:
            equip = round(40_000.0 * scale)
            tech = round(35_000.0 * scale)
            launch = round(25_000.0 * scale)
            inv = round(15_000.0 * scale)
    else:
        legal = round(300.0 * scale)
        equip = round(400.0 * scale)
        tech = round(600.0 * scale)
        launch = round(400.0 * scale)
        inv = round(400.0 * scale) if (is_ecommerce or is_grocery) else 0.0

    capex_items = [
        {"name": "Company Incorporation & Legal Registrations", "cost": legal, "description": "LLC/Pvt Ltd setup, GST registration, trademark filing & statutory licenses"},
        {"name": "Equipment, Workstations & Physical Tools", "cost": equip, "description": "Laptops, testing devices, staging hardware, shelving or thermal bags"},
        {"name": "Initial Tech Architecture & Prototype Setup", "cost": tech, "description": "Production cloud setup, database schema, domain & security configuration"},
        {"name": "Brand Identity & Go-To-Market Launch", "cost": launch, "description": "Brand collateral, initial ad campaigns & customer acquisition kits"},
    ]
    if inv > 0:
        capex_items.append({"name": "Initial Inventory, Stock & Packaging Batch", "cost": inv, "description": "Initial stock, packaging, raw materials or diagnostic reagent kits"})

    total_setup_capital = sum(i["cost"] for i in capex_items)
    working_capital_buffer = round(monthly_opex * 3.0)  # Standard 3-month operational survival reserve
    contingency_reserve = round(working_capital_buffer * 0.10)  # 10% operational contingency buffer
    total_initial_investment = total_setup_capital + working_capital_buffer

    capital_difference = round(budget_amount - total_initial_investment)
    if capital_difference >= 0:
        capital_status = "Well Capitalized"
        recommendation = (
            f"Your starting budget ({sym}{budget_amount:,.0f}) fully covers setup capital ({sym}{total_setup_capital:,.0f}) "
            f"and a 3-month working capital reserve ({sym}{working_capital_buffer:,.0f}) "
            f"with a surplus of {sym}{capital_difference:,.0f}."
        )
    else:
        capital_status = "Funding Deficit / Capital Required"
        recommendation = (
            f"Your starting budget ({sym}{budget_amount:,.0f}) is below the recommended total initial capital ({sym}{total_initial_investment:,.0f}). "
            f"We advise bootstrapping lean on setup items or securing {sym}{abs(capital_difference):,.0f} in bridge funding."
        )

    return {
        "capex_items": capex_items,
        "total_setup_capital": total_setup_capital,
        "working_capital_reserve_3m": working_capital_buffer,
        "contingency_reserve": contingency_reserve,
        "total_initial_investment": total_initial_investment,
        "starting_budget": budget_amount,
        "capital_difference": capital_difference,
        "capital_surplus": max(0.0, float(capital_difference)),
        "capital_deficit": abs(min(0.0, float(capital_difference))),
        "reserve_months": 3,
        "capital_status": capital_status,
        "recommendation": recommendation,
        "currency_symbol": sym,
    }


def calculate_unit_economics_and_profit(
    industry: str,
    business_model: str,
    pricing_metric: str,
    customers_input: int,
    orders_per_customer_input: float,
    revenue_per_order_input: float,
    monthly_fixed_opex: float,
    total_initial_investment: float,
    currency_symbol: str = "₹",
    sub_industry: str = "",
    extra_assumptions: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """Universal Revenue and Unit Economics Dispatch Engine across all 13 monetization models."""
    b_mod_lower = business_model.lower()
    ind_lower = industry.lower()
    sub_lower = sub_industry.lower()
    full_context = f"{ind_lower} {sub_lower} {b_mod_lower} {pricing_metric.lower()}"

    # 1. Grocery Quick-Commerce & Supermarket Delivery (Only for food & retail delivery, never AgriTech produce trading)
    is_grocery = any(w in full_context for w in ["grocery", "groceries", "supermarket delivery", "dark store", "quick commerce", "quick-commerce"]) and "agri" not in ind_lower

    # 2. Campus & Hostel Meal Delivery
    is_campus_food = any(w in full_context for w in ["campus", "hostel", "canteen", "dormitory", "student meal"]) and any(w in full_context for w in ["food", "meal", "delivery", "dining", "bite", "eat", "eats"]) and not is_grocery

    # 3. Restaurant Aggregator & Cloud Kitchens
    is_restaurant_food = any(w in full_context for w in ["restaurant aggregator", "food delivery aggregator", "restaurant delivery platform"]) and not is_grocery

    # 4. AgriTech Categories (Produce Marketplace, Equipment Rental, Machinery Sales, Crop SaaS, Inputs, D2C, Cold Chain)
    is_agri_produce_marketplace = any(w in full_context for w in [
        "agricultural produce marketplace", "produce marketplace", "produce procurement", "farm produce",
        "farm-to-business produce", "agricultural produce", "fresh produce", "crop trade", "wholesale produce", "mandi procurement"
    ]) or ("agri" in ind_lower and "produce" in sub_lower)

    is_agri_equipment = any(w in full_context for w in [
        "machinery rental", "equipment rental", "custom hiring", "tractor rental", "harvester rental",
        "farm mechanization", "rotavator rental", "machinery sharing"
    ]) and not is_agri_produce_marketplace

    is_agri_machinery_sales = any(w in full_context for w in [
        "machinery sales", "tractor dealership", "equipment dealership", "tractor sales", "implement sales"
    ]) and not is_agri_equipment and not is_agri_produce_marketplace

    is_agri_crop_forecasting = any(w in full_context for w in [
        "crop demand forecasting", "crop forecasting", "yield prediction", "agronomy saas", "crop analytics"
    ]) and not is_agri_produce_marketplace

    is_agri_input_mkt = any(w in full_context for w in [
        "agri input", "seeds and fertilizers", "fertilizer delivery", "pesticides marketplace", "crop protection"
    ]) and not is_agri_produce_marketplace

    is_agri_d2c_produce = any(w in full_context for w in [
        "farm to consumer", "farm-to-consumer", "d2c farm produce", "organic farm box", "farm fresh to doorstep"
    ]) and not is_agri_produce_marketplace

    is_agri_cold_chain = any(w in full_context for w in [
        "cold chain", "refrigerated produce transport", "farm cold storage", "reefer truck"
    ]) and not is_agri_produce_marketplace

    # 5. Streaming Media & Digital Subscriptions (SVOD)
    is_streaming = any(w in full_context for w in ["streaming", "stream", "video on demand", "vod", "netflix", "ott", "music streaming", "podcast"])

    # 6. EdTech Tutoring & Bootcamps
    is_edtech = any(w in full_context for w in ["edtech", "coding", "bootcamp", "tutor", "learn", "course"])

    # 7. FinTech Payments & Merchant Ledger
    is_fintech = any(w in full_context for w in ["fintech", "payment gateway", "upi payments", "khata", "digital ledger", "invoice discounting", "pos terminal", "point of sale"])
    is_fintech_expense_saas = any(w in full_context for w in ["expense management", "cash-flow analytics", "cash flow analytics", "expense tracking", "spend management", "receipt tracking"])

    # 8. RetailTech Supermarket Inventory SaaS
    is_retailtech = any(w in full_context for w in ["retailtech", "kirana", "supermarket erp", "inventory forecasting", "demand planning"]) and not is_grocery

    # 9. D2C E-commerce Sustainable Consumer Goods
    is_ecommerce = any(w in full_context for w in ["ecommerce", "e-commerce", "d2c", "consumer brand", "bamboo", "online store", "shopify"]) and not is_grocery

    # 10. Precision Manufacturing & Industrial Hardware
    is_manufacturing = any(w in full_context for w in ["manufacturing", "cnc", "industrial component", "automotive parts", "precision engineering"])

    # 11. CleanTech Rooftop Solar & Renewable Energy
    is_cleantech = any(w in full_context for w in ["solar", "cleantech", "renewable", "photovoltaic", "clean energy"])

    # 12. Logistics & Last-Mile Fleet
    is_logistics = any(w in full_context for w in ["logistics", "courier", "last mile", "fleet management", "freight", "cargo"]) and not is_grocery and not is_restaurant_food

    # 13. Real Estate & PropTech
    is_realestate = any(w in full_context for w in ["real estate", "proptech", "property management", "tenant", "rent collection", "apartment"])

    # 14. TravelTech Tours & Experiences
    is_travel = any(w in full_context for w in ["travel", "tour", "tourism", "heritage", "hospitality"])

    # 15. Cybersecurity Compliance Automation
    is_cybersecurity = any(w in full_context for w in ["cybersecurity", "security", "soc2", "iso27001", "compliance", "vulnerability"])

    # 16. Professional Services / Home Repair
    is_home_service = any(w in full_context for w in ["home services", "plumbing", "electrician", "appliance repair", "handyman", "cleaning"])

    # 17. Professional Consulting & Advisory
    is_consulting = any(w in full_context for w in ["consulting", "consultancy", "advisory", "management consulting", "agency"])

    # 18. Hardware & IoT Telematics
    is_hardware_iot = any(w in full_context for w in ["hardware", "iot", "sensor", "telematics", "connected device", "smart meter"])

    # 19. Advertising-Supported Applications
    is_ad_supported = any(w in full_context for w in ["ad-supported", "admob", "advertising-supported", "in-app ads", "free app", "monetize ads"])

    # 20. Restaurant Table Discovery & Dine-In
    is_restaurant_mkt = any(w in full_context for w in ["restaurant booking", "table booking", "table reservation", "dining discovery", "restaurant pos"])

    # 21. Biotechnology Molecular Diagnostics
    is_biotech = any(w in full_context for w in ["biotech", "molecular diagnostic", "pathogen", "assay", "clinical lab", "reagents"])

    # 22. Healthcare Care Coordination
    is_care_coordination = any(w in full_context for w in ["recovery coordination", "post-discharge", "care coordination", "caregiver", "discharge monitoring", "remote patient monitoring"])

    # 23. Two-Sided Service Marketplace
    is_two_sided_mkt = any(w in full_context for w in ["two-sided marketplace", "service marketplace", "connecting service providers", "earn commissions", "provider marketplace"]) and not is_grocery and not is_campus_food

    # 24. Cloud Kitchen / Food Production
    is_cloud_kitchen = any(w in full_context for w in ["cloud kitchen", "dark kitchen", "ghost kitchen", "virtual restaurant", "delivery-only food"]) and not is_grocery

    # 25. Startup Intelligence & Venture Simulation SaaS
    is_startup_saas = any(w in full_context for w in ["startup validation", "stress-testing", "stress testing", "startup viability", "venture intelligence", "simulation saas", "business planning software"]) or (ind_lower == "saas" and "startup" in full_context)

    # 26. Standard B2B SaaS
    is_saas = any(w in full_context for w in ["saas", "software", "clinic", "ehr", "emr", "b2b"]) or is_startup_saas

    # 27. Meal Subscriptions & Tiffin Service
    is_meal_subscription = any(w in full_context for w in ["meal subscription", "tiffin", "daily meal", "meal plan", "tiffin service", "subscription-based food", "office lunch subscription"]) and not is_grocery

    # 28. EV Battery Reuse & Clean Energy Marketplace
    is_ev_battery_mkt = any(w in full_context for w in [
        "ev battery", "battery reuse", "battery resale", "second-life battery", "second-life energy storage",
        "bess", "battery repurposing", "revolt exchange", "battery swap", "battery swapping",
        "swapping station", "battery-as-a-service", "baas", "battery kiosk", "swap kiosk", "swap station"
    ])

    # 29. Drone Thermal Pipeline Inspection SaaS
    is_drone_inspection = any(w in full_context for w in ["drone inspection", "pipeline inspection", "thermal inspection", "drone-based", "infrastructure analytics", "pipeline monitoring"])

    # 30. AI LegalTech Patent Search
    is_legaltech_patent = any(w in full_context for w in ["patent", "prior art", "prior-art", "legaltech", "patent search", "ip portfolio", "legal compliance software"])

    # 31. Heavy Construction Machinery Rental
    is_heavy_equipment_mkt = any(w in full_context for w in ["construction machinery", "heavy machinery", "excavator", "heavy equipment", "machinery rental", "equipment rental marketplace"]) and not is_agri_produce_marketplace and "tractor" not in full_context

    # 32. Urban Rooftop Hydroponic Farming
    is_hydroponic_farming = any(w in full_context for w in ["hydroponic", "hydroponics", "urban farming", "rooftop farm", "vertical farm", "microgreens", "aeroponics"])

    # Revenue dispatch
    if is_drone_inspection:
        # Drone Thermal Pipeline Inspection SaaS: enterprise pipeline accounts × monthly inspection subscription
        accounts = min(customers_input, 15) if customers_input == 300 else max(customers_input, 1)
        sub_fee = max(revenue_per_order_input if revenue_per_order_input > 10000 else 45000.0, 15000.0)
        monthly_gross_revenue = accounts * sub_fee
        cogs_rate = 0.16  # Cloud computer vision inference, map tile server, storage
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = sub_fee * (1.0 - cogs_rate)
        paying_units = accounts
        unit_label = "contracted infrastructure operators"
        price_label = f"{currency_symbol}{sub_fee:,.0f} / enterprise operator / month"
        revenue_formula_explanation = f"{accounts} infrastructure operators × {currency_symbol}{sub_fee:,.0f} monthly inspection analytics SaaS"

    elif is_legaltech_patent:
        # AI Patent Prior-Art & Legal Compliance SaaS: law firms / IP departments × monthly subscription
        firms = min(customers_input, 25) if customers_input == 300 else max(customers_input, 1)
        sub_fee = max(revenue_per_order_input if revenue_per_order_input > 5000 else 25000.0, 10000.0)
        monthly_gross_revenue = firms * sub_fee
        cogs_rate = 0.14  # Patent vector database indexing, LLM reasoning inference, document parser
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = sub_fee * (1.0 - cogs_rate)
        paying_units = firms
        unit_label = "subscribed patent law firms"
        price_label = f"{currency_symbol}{sub_fee:,.0f} / law firm / month"
        revenue_formula_explanation = f"{firms} patent law firms × {currency_symbol}{sub_fee:,.0f} monthly legal intelligence SaaS"

    elif is_heavy_equipment_mkt:
        # Heavy Construction Machinery Rental Marketplace: transactions × ATV × commission take-rate
        transactions = max(customers_input if customers_input != 300 else 30, 5)
        atv = max(revenue_per_order_input if revenue_per_order_input > 10000 else 75000.0, 25000.0)
        take_rate_pct = 12.0  # 12% marketplace rental take-rate
        gmv = transactions * atv
        monthly_gross_revenue = round(gmv * (take_rate_pct / 100.0), 2)
        cogs_rate = 0.15  # Operator credential check, telemetry tracking, escrow payment processing
        direct_cogs = round(monthly_gross_revenue * cogs_rate, 2)
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = (gross_profit / transactions) if transactions > 0 else 0.0
        paying_units = transactions
        unit_label = "completed machinery rental bookings"
        price_label = f"{currency_symbol}{round(atv * (take_rate_pct / 100.0)):,.0f} take/booking (12% commission on {currency_symbol}{atv:,.0f} rental)"
        revenue_formula_explanation = f"{transactions} equipment rentals × {currency_symbol}{atv:,.0f} ATV @ 12% commission (GMV: {currency_symbol}{gmv:,.0f})"

    elif is_hydroponic_farming:
        # Urban Rooftop Hydroponic Farming: restaurant / consumer produce subscribers × monthly basket fee
        subscribers = max(customers_input if customers_input != 300 else 85, 15)
        basket_fee = max(revenue_per_order_input if revenue_per_order_input > 1000 else 3500.0, 1500.0)
        monthly_gross_revenue = subscribers * basket_fee
        cogs_rate = 0.35  # Seeds, organic liquid nutrient stock, packaging, fresh delivery
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = basket_fee * (1.0 - cogs_rate)
        paying_units = subscribers
        unit_label = "active monthly fresh produce subscribers"
        price_label = f"{currency_symbol}{basket_fee:,.0f} / subscriber / month"
        revenue_formula_explanation = f"{subscribers} subscribers × {currency_symbol}{basket_fee:,.0f} monthly fresh hydroponic produce supply"

    elif is_meal_subscription:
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
        # Grocery Quick-Commerce: households × orders/mo × average order value (AOV)
        active_households = max(customers_input if customers_input != 300 else 250, 25)
        orders_per_month = active_households * max(orders_per_customer_input if orders_per_customer_input > 0 else 4.0, 1.0)
        aov = max(revenue_per_order_input if revenue_per_order_input > 100 else 750.0, 300.0)
        gmv = orders_per_month * aov
        retail_take_rate = 0.18  # 18% retail margin / commission
        delivery_fee_per_order = 25.0
        monthly_gross_revenue = (gmv * retail_take_rate) + (orders_per_month * delivery_fee_per_order)
        cogs_rate = 0.14  # Direct packaging, runner logistics, payment gateway, and perishable spoilage
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        paying_units = active_households
        gross_contribution_per_unit = (gross_profit / paying_units) if paying_units > 0 else 0.0
        unit_label = "active ordering households"
        price_label = f"{currency_symbol}{aov:,.0f} AOV ({currency_symbol}{round(monthly_gross_revenue/orders_per_month, 1)} platform take/order)"
        revenue_formula_explanation = f"{active_households:,} households × {orders_per_month/active_households:.0f} orders/mo × {currency_symbol}{aov:,.0f} AOV (18% margin + {currency_symbol}25 delivery)"

    elif is_streaming:
        # SVOD / Streaming Media: active subscribers × monthly subscription fee
        subscribers = customers_input if customers_input != 300 else 600
        sub_fee = max(revenue_per_order_input if revenue_per_order_input > 50 else 299.0, 99.0)
        monthly_gross_revenue = subscribers * sub_fee
        cogs_rate = 0.35  # Content royalty licensing, CDN video bandwidth, payment processing
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = sub_fee * (1.0 - cogs_rate)
        paying_units = subscribers
        unit_label = "active paid media subscribers"
        price_label = f"{currency_symbol}{sub_fee:,.0f} / subscriber / month"
        revenue_formula_explanation = f"{subscribers:,} subscribers × {currency_symbol}{sub_fee:,.0f} monthly streaming subscription"

    elif is_campus_food:
        # Campus / Hostel Food Delivery: students × orders/mo × delivery fee/take
        paying_units = customers_input
        orders_per_month = paying_units * orders_per_customer_input
        fee_per_order = revenue_per_order_input if revenue_per_order_input > 0 else 20.0
        monthly_gross_revenue = orders_per_month * fee_per_order
        cogs_rate = 0.15
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = (gross_profit / paying_units) if paying_units > 0 else 0.0
        unit_label = "active campus ordering students"
        price_label = f"{currency_symbol}{fee_per_order:g} canteen take per order"
        revenue_formula_explanation = f"{paying_units:,} students × {orders_per_customer_input:g} orders/mo × {currency_symbol}{fee_per_order:g} platform fee"

    elif is_restaurant_food:
        # Restaurant Food Aggregator: orders × commission + delivery fees
        paying_units = customers_input
        orders_per_month = paying_units * orders_per_customer_input
        fee_per_order = revenue_per_order_input if revenue_per_order_input > 10 else 45.0
        monthly_gross_revenue = orders_per_month * fee_per_order
        cogs_rate = 0.16
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = (gross_profit / paying_units) if paying_units > 0 else 0.0
        unit_label = "active diners ordering monthly"
        price_label = f"{currency_symbol}{fee_per_order:g} platform take per order"
        revenue_formula_explanation = f"{paying_units:,} diners × {orders_per_customer_input:g} orders/mo × {currency_symbol}{fee_per_order:g} platform fee"

    elif is_agri_produce_marketplace:
        # B2B Agricultural Produce Marketplace & Procurement:
        # Platform earns transaction commission (e.g. 5%) on gross merchandise value (GMV).
        # Crucial distinction: 500 registered farmers must NOT be treated as 500 active transacting farmers.
        extra = extra_assumptions or {}
        reg_farmers = int(extra.get("registered_farmers") or 500)
        bulk_buyers = int(extra.get("bulk_buyers") or 50)
        avg_tx_val = float(
            extra.get("avg_monthly_tx_per_farmer")
            or extra.get("avg_order_value")
            or (revenue_per_order_input if revenue_per_order_input > 2000 else 20000.0)
        )
        take_rate_pct = float(extra.get("commission_pct") or 5.0)

        # Distinguish registered from active transacting farmers
        # Base conservative adoption rate: 25% active in initial phase (125 active transacting farmers)
        active_farmers = int(
            extra.get("active_farmers")
            or extra.get("active_transacting_farmers")
            or (customers_input if customers_input not in [300, 0] else round(reg_farmers * 0.25))
        )
        active_farmers = max(active_farmers, 20)

        gmv = round(active_farmers * avg_tx_val, 2)
        monthly_gross_revenue = round(gmv * (take_rate_pct / 100.0), 2)
        cogs_rate = 0.12  # Payment gateway, escrow processing, dispute resolution buffer
        direct_cogs = round(monthly_gross_revenue * cogs_rate, 2)
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = round(gross_profit / active_farmers, 2) if active_farmers > 0 else 0.0
        paying_units = active_farmers
        unit_label = "active transacting farmers (monthly wholesale produce orders)"
        price_label = f"{currency_symbol}{round(avg_tx_val * (take_rate_pct / 100.0)):,.0f} platform commission / active farmer ({take_rate_pct:.0f}% on {currency_symbol}{avg_tx_val:,.0f} GMV)"

        full_potential_gmv = round(reg_farmers * avg_tx_val, 2)
        full_potential_revenue = round(full_potential_gmv * (take_rate_pct / 100.0), 2)
        revenue_formula_explanation = (
            f"{active_farmers:,} active transacting farmers × {currency_symbol}{avg_tx_val:,.0f} GMV/farmer "
            f"@ {take_rate_pct:.0f}% commission = {currency_symbol}{monthly_gross_revenue:,.0f}/mo platform revenue "
            f"(Base scenario: {round(active_farmers / reg_farmers * 100)}% active of {reg_farmers:,} registered farmers; "
            f"Full potential: {currency_symbol}{full_potential_gmv:,.0f} GMV / {currency_symbol}{full_potential_revenue:,.0f}/mo revenue @ 100% transacting)"
        )

    elif is_agri_equipment:
        # AgriTech Equipment Sharing: machinery rental bookings × platform take
        rental_bookings = max(customers_input if customers_input != 300 else 60, 10)
        platform_take = max(revenue_per_order_input if revenue_per_order_input > 50 else 350.0, 100.0)
        monthly_gross_revenue = rental_bookings * platform_take
        cogs_rate = 0.12
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = platform_take * (1.0 - cogs_rate)
        paying_units = rental_bookings
        unit_label = "monthly equipment rental bookings"
        price_label = f"{currency_symbol}{platform_take:,.0f} marketplace commission per booking"
        revenue_formula_explanation = f"{rental_bookings} bookings × {currency_symbol}{platform_take:,.0f} platform commission"

    elif is_agri_machinery_sales:
        # Agricultural Machinery Sales: commercial tractors / equipment sold × dealership margin
        units_sold = max(customers_input if customers_input != 300 else 3, 1)
        unit_price = max(revenue_per_order_input if revenue_per_order_input > 50000 else 600000.0, 150000.0)
        margin_pct = 8.0  # 8% commercial machinery dealership margin
        total_sales_value = units_sold * unit_price
        monthly_gross_revenue = round(total_sales_value * (margin_pct / 100.0), 2)
        cogs_rate = 0.15  # PDI inspection, dealer logistics, transport insurance
        direct_cogs = round(monthly_gross_revenue * cogs_rate, 2)
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = round(gross_profit / units_sold, 2)
        paying_units = units_sold
        unit_label = "commercial machinery units sold"
        price_label = f"{currency_symbol}{round(unit_price * (margin_pct / 100.0)):,.0f} dealer margin / unit ({margin_pct:.0f}% on {currency_symbol}{unit_price:,.0f})"
        revenue_formula_explanation = f"{units_sold} machinery sales × {currency_symbol}{unit_price:,.0f} price @ {margin_pct:.0f}% dealership margin"

    elif is_agri_crop_forecasting:
        # Crop Demand Forecasting SaaS: enterprise agribusiness / trader subscriptions
        accounts = min(customers_input, 20) if customers_input == 300 else max(customers_input, 2)
        sub_fee = max(revenue_per_order_input if revenue_per_order_input > 2000 else 12500.0, 5000.0)
        monthly_gross_revenue = accounts * sub_fee
        cogs_rate = 0.15  # Satellite imagery APIs, geospatial compute, weather data feeds
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = sub_fee * (1.0 - cogs_rate)
        paying_units = accounts
        unit_label = "subscribed agribusiness enterprises"
        price_label = f"{currency_symbol}{sub_fee:,.0f} / enterprise / month"
        revenue_formula_explanation = f"{accounts} agribusinesses × {currency_symbol}{sub_fee:,.0f} monthly predictive crop SaaS"

    elif is_agri_input_mkt:
        # Agricultural Input Sourcing Marketplace: order volume × ATV × retail margin
        orders = max(customers_input if customers_input != 300 else 150, 20)
        atv = max(revenue_per_order_input if revenue_per_order_input > 500 else 4500.0, 1000.0)
        margin_pct = 9.0  # 9% input distribution margin
        gmv = orders * atv
        monthly_gross_revenue = round(gmv * (margin_pct / 100.0), 2)
        cogs_rate = 0.20  # Warehousing handling, batch testing, rural last-mile delivery
        direct_cogs = round(monthly_gross_revenue * cogs_rate, 2)
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = round(gross_profit / orders, 2)
        paying_units = orders
        unit_label = "fulfilled agri-input orders"
        price_label = f"{currency_symbol}{round(atv * (margin_pct / 100.0)):,.0f} margin / order (9% on {currency_symbol}{atv:,.0f} input order)"
        revenue_formula_explanation = f"{orders} input orders × {currency_symbol}{atv:,.0f} AOV @ {margin_pct:.0f}% distribution margin"

    elif is_agri_d2c_produce:
        # Farm-to-Consumer D2C Produce: active household subscribers × monthly farm box
        subscribers = max(customers_input if customers_input != 300 else 140, 20)
        basket_fee = max(revenue_per_order_input if revenue_per_order_input > 500 else 2800.0, 1200.0)
        monthly_gross_revenue = subscribers * basket_fee
        cogs_rate = 0.35  # Farm procurement cost, eco packaging, apartment delivery logistics
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = basket_fee * (1.0 - cogs_rate)
        paying_units = subscribers
        unit_label = "active monthly household farm box subscribers"
        price_label = f"{currency_symbol}{basket_fee:,.0f} / household / month (4 weekly boxes)"
        revenue_formula_explanation = f"{subscribers:,} households × {currency_symbol}{basket_fee:,.0f} monthly organic farm produce subscription"

    elif is_agri_cold_chain:
        # Cold Chain & Refrigerated Agri-Logistics: fulfilled refrigerated transport trips × freight brokerage take
        trips = max(customers_input if customers_input != 300 else 45, 10)
        freight_per_trip = max(revenue_per_order_input if revenue_per_order_input > 5000 else 24000.0, 10000.0)
        take_rate_pct = 12.0  # 12% freight brokerage take-rate
        gmv = trips * freight_per_trip
        monthly_gross_revenue = round(gmv * (take_rate_pct / 100.0), 2)
        cogs_rate = 0.16  # Telematics temperature logger tracking, transit insurance, fleet dispatch
        direct_cogs = round(monthly_gross_revenue * cogs_rate, 2)
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = round(gross_profit / trips, 2)
        paying_units = trips
        unit_label = "fulfilled temperature-controlled freight trips"
        price_label = f"{currency_symbol}{round(freight_per_trip * (take_rate_pct / 100.0)):,.0f} brokerage take / trip (12% on {currency_symbol}{freight_per_trip:,.0f})"
        revenue_formula_explanation = f"{trips} reefer trips × {currency_symbol}{freight_per_trip:,.0f} freight @ {take_rate_pct:.0f}% brokerage take"

    elif is_consulting:
        # Professional Consulting: active advisory retainers / projects × fee
        clients = min(customers_input, 8) if customers_input == 300 else max(customers_input, 1)
        retainer_fee = max(revenue_per_order_input if revenue_per_order_input > 10000 else 75000.0, 25000.0)
        monthly_gross_revenue = clients * retainer_fee
        cogs_rate = 0.20
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = retainer_fee * (1.0 - cogs_rate)
        paying_units = clients
        unit_label = "active corporate client retainers"
        price_label = f"{currency_symbol}{retainer_fee:,.0f} / client / month"
        revenue_formula_explanation = f"{clients} corporate retainers × {currency_symbol}{retainer_fee:,.0f} monthly advisory fee"

    elif is_hardware_iot:
        # Connected Hardware & IoT: units sold × hardware price + recurring telemetry fee
        units_deployed = max(customers_input if customers_input != 300 else 80, 10)
        device_price = max(revenue_per_order_input if revenue_per_order_input > 1000 else 4500.0, 1500.0)
        telemetry_saas_per_unit = 350.0
        monthly_gross_revenue = (units_deployed * device_price) + (units_deployed * telemetry_saas_per_unit)
        cogs_rate = 0.45
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = (gross_profit / units_deployed) if units_deployed > 0 else 0.0
        paying_units = units_deployed
        unit_label = "deployed IoT devices"
        price_label = f"{currency_symbol}{device_price:,.0f} device + {currency_symbol}{telemetry_saas_per_unit:,.0f}/mo telemetry"
        revenue_formula_explanation = f"{units_deployed} units × {currency_symbol}{device_price:,.0f} hardware + {units_deployed} × {currency_symbol}{telemetry_saas_per_unit:,.0f} cloud SaaS"

    elif is_ad_supported:
        # Advertising Supported Application: Monthly Active Users × impressions × eCPM
        mau = customers_input * 100 if customers_input != 300 else 45000
        daily_impressions_per_user = 3.5
        monthly_impressions = mau * daily_impressions_per_user * 30.0
        ecpm = max(revenue_per_order_input if revenue_per_order_input < 500 else 180.0, 50.0)
        monthly_gross_revenue = (monthly_impressions / 1000.0) * ecpm
        cogs_rate = 0.15
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = (gross_profit / mau) if mau > 0 else 0.0
        paying_units = mau
        unit_label = "monthly active app users (MAU)"
        price_label = f"{currency_symbol}{ecpm:,.0f} effective CPM per 1,000 ad impressions"
        revenue_formula_explanation = f"{mau:,} MAU × ~105 impressions/user/mo @ {currency_symbol}{ecpm:,.0f} eCPM"

    elif is_restaurant_mkt:
        # Restaurant Table Discovery: seated covers × booking fee + restaurant table SaaS
        partner_restaurants = 25
        table_saas = partner_restaurants * 2500.0
        seated_diners = customers_input * 10 if customers_input != 300 else 2500
        cover_fee = 40.0
        monthly_gross_revenue = table_saas + (seated_diners * cover_fee)
        cogs_rate = 0.12
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = (gross_profit / seated_diners) if seated_diners > 0 else 0.0
        paying_units = seated_diners
        unit_label = "seated restaurant guests"
        price_label = f"{currency_symbol}{cover_fee:,.0f} cover fee + restaurant SaaS"
        revenue_formula_explanation = f"{seated_diners:,} seated guests × {currency_symbol}{cover_fee:,.0f} + {partner_restaurants} restaurants × {currency_symbol}2,500/mo SaaS"

    elif is_edtech:
        # EdTech: enrolled students × monthly tuition / subscription
        enrolled_students = min(customers_input, 50) if customers_input == 300 else customers_input
        tuition = max(revenue_per_order_input if revenue_per_order_input > 100 else 2500.0, 500.0)
        monthly_gross_revenue = enrolled_students * tuition
        cogs_rate = 0.15
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = tuition * (1.0 - cogs_rate)
        paying_units = enrolled_students
        unit_label = "enrolled active students"
        price_label = f"{currency_symbol}{tuition:,.0f} / student / month"
        revenue_formula_explanation = f"{enrolled_students} enrolled students × {currency_symbol}{tuition:,.0f} monthly tuition"

    elif is_fintech_expense_saas:
        # Financial-operations SaaS earns subscriptions, not payment-processing
        # take-rate.  Keep it distinct from merchant acquiring products.
        accounts = min(customers_input, 60) if customers_input == 300 else customers_input
        sub_fee = max(revenue_per_order_input if revenue_per_order_input > 100 else 1200.0, 500.0)
        monthly_gross_revenue = accounts * sub_fee
        cogs_rate = 0.10
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = sub_fee * (1.0 - cogs_rate)
        paying_units = accounts
        unit_label = "subscribed business accounts"
        price_label = f"{currency_symbol}{sub_fee:,.0f} / business account / month"
        revenue_formula_explanation = f"{accounts} subscribed business accounts × {currency_symbol}{sub_fee:,.0f} monthly expense-management SaaS fee"

    elif is_fintech:
        # FinTech Merchant Solutions: merchant subscription + processing take-rate
        merchants = min(customers_input, 120) if customers_input == 300 else customers_input
        sub_fee = max(revenue_per_order_input if revenue_per_order_input > 100 else 499.0, 199.0)
        monthly_gross_revenue = merchants * sub_fee
        cogs_rate = 0.18
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = sub_fee * (1.0 - cogs_rate)
        paying_units = merchants
        unit_label = "active merchant accounts"
        price_label = f"{currency_symbol}{sub_fee:,.0f} / merchant / month"
        revenue_formula_explanation = f"{merchants} merchant accounts × {currency_symbol}{sub_fee:,.0f} monthly SaaS fee"

    elif is_retailtech:
        # RetailTech Inventory SaaS: stores × monthly subscription
        stores = min(customers_input, 35) if customers_input == 300 else customers_input
        sub_price = max(revenue_per_order_input if revenue_per_order_input > 100 else 3500.0, 1500.0)
        monthly_gross_revenue = stores * sub_price
        cogs_rate = 0.10
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = sub_price * (1.0 - cogs_rate)
        paying_units = stores
        unit_label = "paying retail stores"
        price_label = f"{currency_symbol}{sub_price:,.0f} / store / month"
        revenue_formula_explanation = f"{stores} stores × {currency_symbol}{sub_price:,.0f} monthly subscription"

    elif is_ecommerce:
        # D2C E-commerce: units sold per month × average unit selling price
        units_sold = max(customers_input * 2 if customers_input < 100 else customers_input, 150)
        unit_price = max(revenue_per_order_input if revenue_per_order_input > 50 else 850.0, 250.0)
        monthly_gross_revenue = units_sold * unit_price
        cogs_rate = 0.45
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = unit_price * (1.0 - cogs_rate)
        paying_units = units_sold
        unit_label = "units sold per month"
        price_label = f"{currency_symbol}{unit_price:,.0f} avg unit selling price"
        revenue_formula_explanation = f"{units_sold:,} units sold × {currency_symbol}{unit_price:,.0f} average selling price"

    elif is_manufacturing:
        # Precision Manufacturing: batches / client accounts × contract value
        contracts = min(customers_input, 8) if customers_input == 300 else max(customers_input, 2)
        batch_value = max(revenue_per_order_input if revenue_per_order_input > 5000 else 65000.0, 25000.0)
        monthly_gross_revenue = contracts * batch_value
        cogs_rate = 0.55
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = batch_value * (1.0 - cogs_rate)
        paying_units = contracts
        unit_label = "monthly industrial component contracts"
        price_label = f"{currency_symbol}{batch_value:,.0f} / monthly contract"
        revenue_formula_explanation = f"{contracts} industrial contracts × {currency_symbol}{batch_value:,.0f} monthly billing"

    elif is_cleantech:
        # CleanTech Solar: kW installations and maintenance retainers
        install_projects = min(customers_input, 5) if customers_input == 300 else max(customers_input, 1)
        project_take = max(revenue_per_order_input if revenue_per_order_input > 3000 else 45000.0, 15000.0)
        monthly_gross_revenue = install_projects * project_take
        cogs_rate = 0.50
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = project_take * (1.0 - cogs_rate)
        paying_units = install_projects
        unit_label = "commercial rooftop solar projects"
        price_label = f"{currency_symbol}{project_take:,.0f} average project EPC margin"
        revenue_formula_explanation = f"{install_projects} installations × {currency_symbol}{project_take:,.0f} EPC margin"

    elif is_logistics:
        # Logistics / Delivery Fleet: active drivers / parcels delivered
        active_drivers = min(customers_input, 45) if customers_input == 300 else customers_input
        driver_fee = max(revenue_per_order_input if revenue_per_order_input > 50 else 2500.0, 500.0)
        monthly_gross_revenue = active_drivers * driver_fee
        cogs_rate = 0.20
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = driver_fee * (1.0 - cogs_rate)
        paying_units = active_drivers
        unit_label = "active commercial fleet drivers"
        price_label = f"{currency_symbol}{driver_fee:,.0f} / driver monthly SaaS"
        revenue_formula_explanation = f"{active_drivers} active drivers × {currency_symbol}{driver_fee:,.0f} monthly SaaS"

    elif is_realestate:
        # PropTech: managed units × monthly unit fee
        managed_units = max(customers_input * 10 if customers_input < 50 else customers_input, 150)
        unit_fee = max(revenue_per_order_input if revenue_per_order_input < 100 else 45.0, 30.0)
        monthly_gross_revenue = managed_units * unit_fee
        cogs_rate = 0.12
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = unit_fee * (1.0 - cogs_rate)
        paying_units = managed_units
        unit_label = "managed residential units"
        price_label = f"{currency_symbol}{unit_fee:,.0f} / flat / month"
        revenue_formula_explanation = f"{managed_units:,} units × {currency_symbol}{unit_fee:,.0f} monthly platform fee"

    elif is_travel:
        # TravelTech: booked tours × average commission
        booked_tours = min(customers_input, 80) if customers_input == 300 else customers_input
        tour_take = max(revenue_per_order_input if revenue_per_order_input > 50 else 600.0, 250.0)
        monthly_gross_revenue = booked_tours * tour_take
        cogs_rate = 0.12
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = tour_take * (1.0 - cogs_rate)
        paying_units = booked_tours
        unit_label = "booked experiential tours"
        price_label = f"{currency_symbol}{tour_take:,.0f} marketplace commission per booking"
        revenue_formula_explanation = f"{booked_tours} booked tours × {currency_symbol}{tour_take:,.0f} platform commission"

    elif is_home_service:
        # Home Services: booked jobs × service take-rate
        booked_jobs = customers_input
        job_take = max(revenue_per_order_input if revenue_per_order_input > 50 else 250.0, 150.0)
        monthly_gross_revenue = booked_jobs * job_take
        cogs_rate = 0.18
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = job_take * (1.0 - cogs_rate)
        paying_units = booked_jobs
        unit_label = "fulfilled maintenance service jobs"
        price_label = f"{currency_symbol}{job_take:,.0f} platform fee per job"
        revenue_formula_explanation = f"{booked_jobs} jobs × {currency_symbol}{job_take:,.0f} platform fee"

    elif is_biotech:
        # Biotechnology: test kits sold + lab licenses
        kits_sold = max(customers_input if customers_input != 300 else 80, 20)
        kit_price = max(revenue_per_order_input if revenue_per_order_input > 500 else 1800.0, 800.0)
        monthly_gross_revenue = kits_sold * kit_price
        cogs_rate = 0.35
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = kit_price * (1.0 - cogs_rate)
        paying_units = kits_sold
        unit_label = "diagnostic test kits delivered"
        price_label = f"{currency_symbol}{kit_price:,.0f} / diagnostic kit"
        revenue_formula_explanation = f"{kits_sold} kits × {currency_symbol}{kit_price:,.0f} diagnostic kit price"

    elif is_care_coordination:
        # Care Coordination: contracted hospitals / departments × monthly software contract
        hospital_depts = min(customers_input, 6) if customers_input == 300 else max(customers_input, 1)
        hospital_sub = max(revenue_per_order_input if revenue_per_order_input > 10000 else 45000.0, 15000.0)
        monthly_gross_revenue = hospital_depts * hospital_sub
        cogs_rate = 0.15
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = hospital_sub * (1.0 - cogs_rate)
        paying_units = hospital_depts
        unit_label = "contracted hospital departments"
        price_label = f"{currency_symbol}{hospital_sub:,.0f} / hospital department / month"
        revenue_formula_explanation = f"{hospital_depts} contracted hospital departments × {currency_symbol}{hospital_sub:,.0f} care coordination SaaS"

    elif is_two_sided_mkt:
        # Two-Sided Marketplace: transactions × average order value (AOV) × take-rate commission
        transactions = max(customers_input if customers_input != 300 else 220, 20)
        avg_aov = max(revenue_per_order_input if revenue_per_order_input > 200 else 2500.0, 500.0)
        commission_rate = 0.15
        gmv = transactions * avg_aov
        monthly_gross_revenue = gmv * commission_rate
        cogs_rate = 0.18
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = (gross_profit / transactions) if transactions > 0 else 0.0
        paying_units = transactions
        unit_label = "completed service bookings"
        price_label = f"{currency_symbol}{round(avg_aov * commission_rate):,.0f} platform commission (15% on {currency_symbol}{avg_aov:,.0f} GMV)"
        revenue_formula_explanation = f"{transactions} completed bookings × {currency_symbol}{avg_aov:,.0f} avg booking value @ 15% marketplace commission"

    elif is_cloud_kitchen:
        # Cloud Kitchen: meal orders × average order value (AOV)
        orders = max(customers_input * 4 if customers_input != 300 else 1200, 200)
        order_aov = max(revenue_per_order_input if revenue_per_order_input > 100 else 350.0, 150.0)
        monthly_gross_revenue = orders * order_aov
        cogs_rate = 0.35  # Raw food ingredients, packaging, delivery aggregator commission (Swiggy/Zomato)
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = order_aov * (1.0 - cogs_rate)
        paying_units = orders
        unit_label = "delivered meal orders"
        price_label = f"{currency_symbol}{order_aov:,.0f} average order value"
        revenue_formula_explanation = f"{orders:,} meal orders × {currency_symbol}{order_aov:,.0f} AOV (Gross food margin 65%)"

    elif is_saas:
        # SaaS Formula: paying organizations/accounts × monthly subscription fee
        default_sub = 3000.0 if "clinic" in ind_lower or "health" in ind_lower else (
            35000.0 if "cybersecurity" in ind_lower else 2500.0
        )
        sub_price = max(revenue_per_order_input if revenue_per_order_input > 100 else default_sub, 1000.0)
        paying_units = min(customers_input, 25) if customers_input == 300 else customers_input
        paying_units = max(paying_units, 1)

        monthly_gross_revenue = paying_units * sub_price
        cogs_rate = 0.10
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = sub_price * (1.0 - cogs_rate)

        if is_startup_saas or any(k in full_context for k in ["startup", "founder", "simulation", "intelligence", "validation", "decision"]):
            unit_label = "subscribed venture founders"
            price_label = f"{currency_symbol}{sub_price:,.0f} / founder tier / month"
            revenue_formula_explanation = f"{paying_units} subscribed founders × {currency_symbol}{sub_price:,.0f} monthly SaaS subscription"
        elif "clinic" in ind_lower or "health" in ind_lower:
            unit_label = "paying clinics"
            price_label = f"{currency_symbol}{sub_price:,.0f} / clinic / month"
            revenue_formula_explanation = f"{paying_units} paying clinics × {currency_symbol}{sub_price:,.0f} monthly SaaS subscription"
        elif "cybersecurity" in ind_lower:
            unit_label = "monitored enterprise accounts"
            price_label = f"{currency_symbol}{sub_price:,.0f} / company / month"
            revenue_formula_explanation = f"{paying_units} enterprise accounts × {currency_symbol}{sub_price:,.0f} cloud security subscription"
        else:
            unit_label = "paying business accounts"
            price_label = f"{currency_symbol}{sub_price:,.0f} / account / month"
            revenue_formula_explanation = f"{paying_units} business accounts × {currency_symbol}{sub_price:,.0f} monthly SaaS subscription"

    else:
        # Universal Service / General Marketplace Fallback
        paying_units = customers_input
        unit_fee = revenue_per_order_input if revenue_per_order_input > 0 else 500.0
        monthly_gross_revenue = paying_units * unit_fee
        cogs_rate = 0.15
        direct_cogs = monthly_gross_revenue * cogs_rate
        gross_profit = monthly_gross_revenue - direct_cogs
        gross_contribution_per_unit = unit_fee * (1.0 - cogs_rate)
        unit_label = "active paying accounts"
        price_label = f"{currency_symbol}{unit_fee:,.0f} per service unit"
        revenue_formula_explanation = f"{paying_units} accounts × {currency_symbol}{unit_fee:,.0f} average revenue"

    # Centralized calculation delegation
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


def generate_scenario_projections(
    base_gross_revenue: float,
    base_net_profit: float,
    monthly_opex: float,
    cogs_rate: float,
    starting_investment: float,
    currency_symbol: str = "₹",
) -> dict[str, Any]:
    """Generates internally reconciled multi-horizon scenario forecasts (6, 12, 24, 36 months) across 3 tiers."""
    scenarios = {}
    tiers = [
        ("conservative", 0.70, 0.04, "Slower early adoption, higher churn, and competitive price pressure"),
        ("expected", 1.00, 0.08, "Steady product-market fit, controlled churn, and organic word-of-mouth"),
        ("optimistic", 1.45, 0.14, "Rapid local virality, high retention, and accelerating account expansion"),
    ]

    for name, factor, m_growth, rationale in tiers:
        # Build month-by-month trajectory for Recharts
        projection_months = []
        cur_rev = base_gross_revenue * factor
        for m in range(1, 13):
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
                "operating_profit": m_calc["operating_profit"],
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

        cum_12m_profit = round(sum(p["net"] for p in projection_months), 2)

        scenarios[name] = {
            "name": name.capitalize(),
            "label": f"{name.capitalize()} Scenario ({int(factor*100)}% base)",
            "scale_factor": factor,
            "monthly_growth_rate": round(m_growth * 100, 1),
            "rationale": rationale,
            "projection": projection_months,
            "milestone_6m": {
                "month": 6,
                "revenue": m6["revenue"],
                "gross_profit": m6["gross_profit"],
                "operating_profit": m6["operating_profit"],
                "net": m6["net"],
                "net_profit": m6["net"],
            },
            "milestone_12m": {
                "month": 12,
                "revenue": m12["revenue"],
                "gross_profit": m12["gross_profit"],
                "operating_profit": m12["operating_profit"],
                "net": m12["net"],
                "net_profit": m12["net"],
            },
            "milestone_24m": {
                "month": 24,
                "revenue": m24_rev,
                "gross_profit": m24_gross,
                "operating_profit": m24_ebitda,
                "net": m24_net,
                "net_profit": m24_net,
            },
            "milestone_36m": {
                "month": 36,
                "revenue": m36_rev,
                "gross_profit": m36_gross,
                "operating_profit": m36_ebitda,
                "net": m36_net,
                "net_profit": m36_net,
            },
            "month_1_revenue": projection_months[0]["revenue"],
            "month_1_net_profit": projection_months[0]["net"],
            "month_6_revenue": m6["revenue"],
            "month_6_net_profit": m6["net"],
            "month_12_revenue": m12["revenue"],
            "month_12_net_profit": m12["net"],
            "month_24_revenue": m24_rev,
            "month_24_net_profit": m24_net,
            "month_36_revenue": m36_rev,
            "month_36_net_profit": m36_net,
            "cumulative_12m_cash_flow": cum_12m_profit,
        }

    return scenarios


def monthly_scenario(
    customers: int,
    orders_per_customer: float,
    revenue_per_order: float,
    monthly_costs: float = 0.0,
) -> dict[str, Any]:
    """Legacy helper for backward compatibility."""
    orders = customers * orders_per_customer
    revenue = orders * revenue_per_order
    margin = (revenue - monthly_costs) / revenue if revenue else 0.0
    return {
        "customers": customers,
        "orders_per_customer": orders_per_customer,
        "revenue_per_order": revenue_per_order,
        "orders_per_month": round(orders, 1),
        "monthly_platform_revenue": round(revenue, 2),
        "monthly_costs": round(monthly_costs, 2),
        "monthly_net": round(revenue - monthly_costs, 2),
        "margin_ratio": round(margin, 3),
        "label": "Scenario, not a forecast",
        "excludes": ["operating costs", "taxes", "refunds", "customer churn"],
    }


def projection(
    customers: int,
    orders_per_customer: float,
    revenue_per_order: float,
    monthly_costs: float = 0.0,
    monthly_growth: float = 0.08,
    monthly_churn: float = 0.05,
    months: int = 12,
) -> list[dict[str, Any]]:
    """Calculates month-by-month projection trajectory for interactive sliders."""
    trajectory = []
    c = float(customers)
    net_growth = monthly_growth - monthly_churn
    for m in range(1, months + 1):
        orders = c * orders_per_customer
        rev = orders * revenue_per_order
        net = rev - monthly_costs
        margin = (net / rev) if rev > 0 else 0.0
        trajectory.append({
            "month": m,
            "customers": int(round(c)),
            "orders": round(orders, 1),
            "revenue": round(rev, 2),
            "costs": round(monthly_costs, 2),
            "net": round(net, 2),
            "margin": round(margin, 3),
        })
        c = max(1.0, c * (1.0 + net_growth))
    return trajectory


def build_forecast(idea: dict[str, Any]) -> dict[str, Any]:
    """Master financial intelligence builder."""
    city_name = str(idea.get("city") or idea.get("region") or "India")
    city_prof = get_city_profile(city_name, state=idea.get("state", ""), country=idea.get("country", ""))

    budget_raw = idea.get("budget_amount") or idea.get("budget_range")
    default_curr = idea.get("currency") or "INR"
    budget_amt, currency, budget_label = _parse_budget_amount(budget_raw, default_currency=default_curr)
    curr_sym = "£" if currency == "GBP" else ("$" if currency == "USD" else "₹")

    industry = str(idea.get("industry") or "Startup")
    business_model = str(idea.get("business_model") or "B2B SaaS")
    pricing_metric = str(idea.get("pricing_metric") or "subscription")
    business_type = str(idea.get("business_type") or "hybrid")

    # 1. Monthly Operating Expenses (Opex)
    cost_indices = city_prof.get("cost_indices", {})
    rent_idx = cost_indices.get("commercial_rent_index", 1.0)
    salary_idx = cost_indices.get("labor_cost_index", 1.0)

    founder_monthly_costs = float(
        idea.get("monthly_costs")
        or idea.get("monthly_expenses")
        or (idea.get("canonical_profile", {}).get("financial", {}).get("monthly_costs") if isinstance(idea.get("canonical_profile"), dict) else 0.0)
        or 0.0
    )

    monthly_expenses_data = calculate_monthly_expenses(
        city_rent_idx=rent_idx,
        city_salary_idx=salary_idx,
        budget_amount=budget_amt,
        currency=currency,
        business_type=business_type,
        industry=industry,
        business_model=business_model,
        founder_monthly_opex=founder_monthly_costs,
    )
    total_monthly_opex = monthly_expenses_data["total_monthly_expenses"]

    # 2. Initial Investment Architecture (Capex + Working Capital Reserve + Contingency)
    initial_investment_data = calculate_setup_and_working_capital(
        industry=industry,
        business_model=business_model,
        city_rent_idx=rent_idx,
        budget_amount=budget_amt,
        monthly_opex=total_monthly_opex,
        currency=currency,
        business_type=business_type,
    )
    total_initial_investment = initial_investment_data["total_initial_investment"]

    # 3. Unit Economics & Profit Hierarchy
    customers = int(idea.get("customers") or 300)
    orders_per_customer = float(idea.get("orders_per_customer") or 8.0)
    revenue_per_order = float(idea.get("revenue_per_order") or 15.0)

    unit_economics = calculate_unit_economics_and_profit(
        industry=industry,
        business_model=business_model,
        pricing_metric=pricing_metric,
        customers_input=customers,
        orders_per_customer_input=orders_per_customer,
        revenue_per_order_input=revenue_per_order,
        monthly_fixed_opex=total_monthly_opex,
        total_initial_investment=total_initial_investment,
        currency_symbol=curr_sym,
        sub_industry=str(idea.get("sub_industry") or ""),
        extra_assumptions=idea,
    )

    # 4. Multi-Horizon Scenario Forecasts (Reconciled with unit economics)
    cogs_rate = unit_economics["cogs_rate_pct"] / 100.0
    scenarios = generate_scenario_projections(
        base_gross_revenue=unit_economics["monthly_gross_revenue"],
        base_net_profit=unit_economics["monthly_net_profit"],
        monthly_opex=total_monthly_opex,
        cogs_rate=cogs_rate,
        starting_investment=total_initial_investment,
        currency_symbol=curr_sym,
    )

    # 5. Transparent Analytical Formula Breakdown (Auditable Table)
    formula_breakdown = [
        {
            "metric": "Monthly Gross Revenue",
            "value": f"{curr_sym}{unit_economics['monthly_gross_revenue']:,.0f}",
            "formula": "Number of Paying Units × Realized Price per Unit",
            "inputs": f"{unit_economics['paying_units']} {unit_economics['unit_label']} × {unit_economics['price_label']}",
            "data_source": "Model-Matched Unit Economics Dispatch",
            "interpretation": "Projected steady-state gross monthly platform revenue.",
        },
        {
            "metric": "Direct COGS (Fulfillment)",
            "value": f"{curr_sym}{unit_economics['direct_cogs']:,.0f}",
            "formula": "Monthly Gross Revenue × Direct Variable Cost Rate %",
            "inputs": f"{curr_sym}{unit_economics['monthly_gross_revenue']:,.0f} × {unit_economics['cogs_rate_pct']}%",
            "data_source": "Industry Operational Cost Baseline",
            "interpretation": "Direct delivery, payment gateway, cloud compute, or server variable costs.",
        },
        {
            "metric": "Gross Profit",
            "value": f"{curr_sym}{unit_economics['gross_profit']:,.0f}",
            "formula": "Monthly Gross Revenue − Direct COGS",
            "inputs": f"{curr_sym}{unit_economics['monthly_gross_revenue']:,.0f} − {curr_sym}{unit_economics['direct_cogs']:,.0f}",
            "data_source": "Formula Engine (GAAP Standards)",
            "interpretation": "Gross operational surplus available to pay monthly fixed overheads.",
        },
        {
            "metric": "Gross Margin %",
            "value": f"{unit_economics['gross_margin_pct']}%",
            "formula": "(Gross Profit ÷ Monthly Gross Revenue) × 100",
            "inputs": f"({curr_sym}{unit_economics['gross_profit']:,.0f} ÷ {curr_sym}{unit_economics['monthly_gross_revenue']:,.0f}) × 100",
            "data_source": "Formula Engine",
            "interpretation": "Percentage of top-line revenue retained after fulfillment expenses.",
        },
        {
            "metric": "Monthly Fixed Opex",
            "value": f"{curr_sym}{total_monthly_opex:,.0f}",
            "formula": "Rent + Core Payroll + Cloud Servers + Marketing + Compliance + Misc",
            "inputs": f"Rent: {curr_sym}{monthly_expenses_data['items'][0]['cost']:,.0f} | Payroll: {curr_sym}{monthly_expenses_data['items'][1]['cost']:,.0f} | Cloud: {curr_sym}{monthly_expenses_data['items'][2]['cost']:,.0f}",
            "data_source": "Municipal City Benchmarks & Operating Schedule",
            "interpretation": "Ongoing monthly fixed operating burn required to maintain operations.",
        },
        {
            "metric": "Operating Profit (EBITDA)",
            "value": f"{curr_sym}{unit_economics['operating_profit']:,.0f}",
            "formula": "Gross Profit − Monthly Fixed Opex (Capex excluded)",
            "inputs": f"{curr_sym}{unit_economics['gross_profit']:,.0f} − {curr_sym}{total_monthly_opex:,.0f}",
            "data_source": "Formula Engine",
            "interpretation": "Operating cash earnings prior to corporate tax deduction.",
        },
        {
            "metric": "Corporate Tax Provision",
            "value": f"{curr_sym}{unit_economics['tax_provision']:,.0f}",
            "formula": "Operating Profit × 25.0% Tax Rate (Zero if operating at loss)",
            "inputs": f"{curr_sym}{unit_economics['operating_profit']:,.0f} × 25%",
            "data_source": "Statutory Corporate Tax Standard",
            "interpretation": "Estimated monthly statutory corporate income tax liability.",
        },
        {
            "metric": "Monthly Net Profit",
            "value": f"{curr_sym}{unit_economics['monthly_net_profit']:,.0f}",
            "formula": "Operating Profit − Tax Provision",
            "inputs": f"{curr_sym}{unit_economics['operating_profit']:,.0f} − {curr_sym}{unit_economics['tax_provision']:,.0f}",
            "data_source": "Formula Engine",
            "interpretation": "Final bottom-line net profit retained by the business.",
        },
        {
            "metric": "Net Margin %",
            "value": f"{unit_economics['net_margin_pct']}%",
            "formula": "(Monthly Net Profit ÷ Monthly Gross Revenue) × 100",
            "inputs": f"({curr_sym}{unit_economics['monthly_net_profit']:,.0f} ÷ {curr_sym}{unit_economics['monthly_gross_revenue']:,.0f}) × 100",
            "data_source": "Formula Engine",
            "interpretation": "Percentage of top-line sales converted into net cash earnings.",
        },
        {
            "metric": "Total Initial Capital Required",
            "value": f"{curr_sym}{total_initial_investment:,.0f}",
            "formula": "One-Time Setup Capex + 3-Month Working Capital Safety Reserve",
            "inputs": f"{curr_sym}{initial_investment_data['total_setup_capital']:,.0f} + {curr_sym}{initial_investment_data['working_capital_reserve_3m']:,.0f}",
            "data_source": "Initial Capital Architecture",
            "interpretation": "Upfront capital needed for assets plus 90 days of operational runway buffer.",
        },
        {
            "metric": "Break-Even Delivered Volume",
            "value": f"{unit_economics['breakeven_units']:,} {unit_economics['unit_label']}",
            "formula": "Monthly Fixed Opex ÷ Gross Contribution per Unit",
            "inputs": f"{curr_sym}{total_monthly_opex:,.0f} ÷ {curr_sym}{unit_economics['gross_contribution_per_unit']:,.0f}",
            "data_source": "Formula Engine",
            "interpretation": "Delivered volume per month required to achieve zero net loss.",
        },
        {
            "metric": "Break-Even Monthly Revenue",
            "value": f"{curr_sym}{unit_economics['breakeven_monthly_revenue']:,.0f}",
            "formula": "Break-Even Units × Unit Realized Price",
            "inputs": f"{unit_economics['breakeven_units']:,} × {unit_economics['price_label']}",
            "data_source": "Formula Engine",
            "interpretation": "Minimum gross revenue threshold to cover fixed overhead burn.",
        },
        {
            "metric": "Capital Recovery Payback",
            "value": unit_economics["capital_recovery_period"],
            "formula": "Total Initial Investment ÷ Monthly Operational Net Cashflow",
            "inputs": f"{curr_sym}{total_initial_investment:,.0f} ÷ {curr_sym}{unit_economics['monthly_net_profit']:,.0f}",
            "data_source": "Formula Engine",
            "interpretation": "Expected operational duration to fully recoup all setup capital.",
        },
    ]

    return {
        "starting_budget": budget_amt,
        "currency": currency,
        "currency_symbol": curr_sym,
        "budget_label": budget_label,
        "monthly_expenses": monthly_expenses_data,
        "initial_investment": initial_investment_data,
        "unit_economics": unit_economics,
        "formula_breakdown": formula_breakdown,
        "scenarios": scenarios,
        "suggested_defaults": {
            "monthly_growth": 0.08,
            "monthly_churn": 0.03,
            "target_margin": unit_economics["net_margin_pct"],
        },
        # Backward-compatible top-level keys
        "customers": customers,
        "orders_per_customer": orders_per_customer,
        "revenue_per_order": revenue_per_order,
        "monthly_costs": total_monthly_opex,
        "monthly_net": unit_economics["monthly_net_profit"],
        "monthly_platform_revenue": unit_economics["monthly_gross_revenue"],
    }
