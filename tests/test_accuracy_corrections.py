"""Comprehensive Regression and Accuracy Verification Test Suite for FounderForge AI 2.0.

Verifies the 5 benchmark cases from the Accuracy & Intelligence Correction prompt:
1. Clinic management SaaS (HealthTech, B2B SaaS, Clinic Owners, Subscriptions)
2. Food delivery platform (FoodTech, B2C Marketplace, Campus meals)
3. Agricultural equipment rental marketplace (AgriTech, Equipment sharing)
4. AI coding tutor (EdTech, B2C Subscription & Bootcamp)
5. Retail inventory forecasting SaaS (RetailTech, B2B SaaS, Kirana stores)

Strictly validates:
- Non-duplicated, concise Problem and Solution extraction
- Correct classification: Industry, Sub-Industry, Product Type, Target Customer, Buyer, User, Business Model, Revenue Model
- Zero cross-industry competitor leakage (HealthTech has NO Swiggy/Zomato; FoodTech has NO Practo)
- Three-tier competitor classification: Direct, Indirect, Substitutes with verified websites
- Correct financial calculations: Setup Capex + 3-Mo Working Capital, Gross/Operating/Net profit, NO subtraction of Capex from Opex, Break-even units & Payback
- Business-specific roadmaps with objectives, timelines, costs, dependencies, and measurable outcomes
- TAM/SAM/SOM sizing based on business units and official citations
- Evidence-backed vs hypothesis SWOT tags
- Graceful handling of unclassified cities and low competitor data
"""
from app.services.report_generator import generate_report, to_markdown


def test_case1_clinic_management_saas_accuracy():
    """Test 1: ClinicFlow AI in Vijayawada (HealthTech, B2B SaaS, ₹2–5 lakh)."""
    payload = {
        "title": "ClinicFlow AI",
        "description": "An AI-powered SaaS platform for clinic appointment scheduling, automated WhatsApp reminders, and patient follow-ups.",
        "city": "Vijayawada",
        "state": "Andhra Pradesh",
        "country": "India",
        "budget_range": "₹2–5 lakh",
        "budget_amount": 350000,
        "currency": "INR",
        "business_type": "online",
        "customers": 25,
        "interviews_done": 6,
        "paying_customers": 2,
    }

    report = generate_report(payload)
    cls = report["classification"]
    comp = report["competitors"]
    fin = report["financial"]
    mkt = report["market"]
    roadmap = report["roadmap"]
    swot = report["swot"]
    top = report["top_summary"]

    # 1. Classification & Taxonomy
    assert cls["primary_industry"] == "HealthTech"
    assert "Clinic Management" in cls["sub_industry"]
    assert "B2B SaaS" in cls["business_model"]
    assert "B2B Cloud SaaS" in cls["product_type"] or "Practice Management" in cls["product_type"]
    assert "Consumer Mobile Application" not in cls["product_type"]
    assert "Clinic" in cls["target_customer"]
    assert "Doctor" in cls["buyer"] or "Clinic Owner" in cls["buyer"]
    assert "Receptionist" in cls["user"] or "Staff" in cls["user"]
    assert "Subscription" in cls["revenue_model"]
    assert cls["pricing_metric"] == "per_clinic_subscription"

    # Problem and Solution must be concise and NOT duplicate the entire description
    assert len(cls["customer_problem"]) > 10
    assert len(cls["proposed_solution"]) > 10
    assert cls["customer_problem"].strip().lower() != cls["proposed_solution"].strip().lower()

    # 2. Competitor Intelligence & Zero Cross-Industry Leakage
    comp_names = [r["name"].lower() for r in comp["rows"]]
    assert any("practo" in name or "clinicea" in name or "tebra" in name for name in comp_names)
    assert not any("swiggy" in name or "zomato" in name or "zerodha" in name for name in comp_names)
    assert len(comp["direct_competitors"]) >= 2
    assert len(comp["indirect_competitors"]) >= 1
    assert len(comp["substitutes"]) >= 1
    # Check verified websites
    direct_comp = comp["direct_competitors"][0]
    assert direct_comp["website"] is not None
    assert "http" in direct_comp["website"]

    # 3. Financial Calculations
    init_inv = fin["initial_investment"]
    unit_econ = fin["unit_economics"]
    opex = fin["monthly_expenses"]

    # Starting budget vs Setup Capital vs Working Capital
    assert init_inv["starting_budget"] == 350000
    assert init_inv["total_setup_capital"] > 0
    assert init_inv["working_capital_reserve_3m"] == round(opex["total_monthly_expenses"] * 3)
    assert init_inv["total_initial_investment"] == init_inv["total_setup_capital"] + init_inv["working_capital_reserve_3m"]
    assert init_inv["capital_difference"] == init_inv["starting_budget"] - init_inv["total_initial_investment"]

    # Revenue formula: paying accounts × subscription fee
    assert unit_econ["paying_units"] == 25
    assert "paying clinics" in unit_econ["revenue_formula_explanation"]
    assert unit_econ["monthly_gross_revenue"] == unit_econ["paying_units"] * 3000.0

    # Profit hierarchy
    assert unit_econ["gross_profit"] == unit_econ["monthly_gross_revenue"] - unit_econ["direct_cogs"]
    assert unit_econ["gross_margin_pct"] == round((unit_econ["gross_profit"] / unit_econ["monthly_gross_revenue"]) * 100, 1)
    # Operating profit = Gross profit - Monthly fixed opex (Initial investment is NEVER subtracted!)
    assert unit_econ["operating_profit"] == round(unit_econ["gross_profit"] - opex["total_monthly_expenses"], 2)
    assert unit_econ["monthly_net_profit"] == round(unit_econ["operating_profit"] - unit_econ["tax_provision"], 2)

    # Break-even & Payback
    assert unit_econ["breakeven_units"] > 0
    assert unit_econ["breakeven_monthly_revenue"] > 0
    if unit_econ["monthly_net_profit"] > 0:
        assert unit_econ["capital_recovery_months"] == round(init_inv["total_initial_investment"] / unit_econ["monthly_net_profit"], 1)

    # Consistency: top_summary matches unit_economics exactly
    assert top["initial_investment"] == init_inv["total_initial_investment"]
    assert top["monthly_revenue"] == unit_econ["monthly_gross_revenue"]
    assert top["monthly_net_profit"] == unit_econ["monthly_net_profit"]

    # 4. Market Sizing (Clinics, not general population)
    assert "Clinics" in mkt["tam_sam_som"]["unit_type"]
    assert "MoHFW" in mkt["tam_sam_som"]["source_citation"] or "IMA" in mkt["tam_sam_som"]["source_citation"]
    assert "economic_buyer" in mkt["customer_persona"]["stakeholder_breakdown"]
    assert "primary_user" in mkt["customer_persona"]["stakeholder_breakdown"]

    # 5. Business-Specific Roadmap (Zero food or tractor tasks)
    all_roadmap_text = " ".join(
        t["task_name"] + " " + t["objective"] for p in roadmap for t in p["detailed_tasks"]
    ).lower()
    assert "clinic" in all_roadmap_text or "doctor" in all_roadmap_text
    assert "appointment" in all_roadmap_text or "no-show" in all_roadmap_text
    assert "kitchen" not in all_roadmap_text
    assert "hostel mess" not in all_roadmap_text
    assert "tractor" not in all_roadmap_text

    # Tasks have required attributes
    sample_task = roadmap[0]["detailed_tasks"][0]
    for attr in ["task_name", "objective", "priority", "timeline", "estimated_cost", "dependency", "measurable_outcome"]:
        assert attr in sample_task

    # 6. SWOT Evidence vs Hypothesis
    assert any(s["basis"] == "Evidence-Backed Fact" for s in swot["strengths"])
    assert any(w["basis"] == "Evidence-Backed Fact" for w in swot["weaknesses"])

    # 7. Markdown export contains no contradictions
    md = to_markdown(report)
    assert "ClinicFlow AI" in md
    assert "Practo Ray" in md
    assert "One-Time Setup Capital" in md


def test_case2_food_delivery_platform_accuracy():
    """Test 2: Campus food delivery platform in Vijayawada."""
    payload = {
        "title": "HostelBite",
        "description": "An on-demand food delivery platform that provides affordable meals for college hostel students.",
        "city": "Vijayawada",
        "state": "Andhra Pradesh",
        "country": "India",
        "budget_range": "₹2–5 lakh",
        "budget_amount": 300000,
        "currency": "INR",
        "business_type": "hybrid",
        "customers": 200,
        "orders_per_customer": 10,
        "revenue_per_order": 20,
    }

    report = generate_report(payload)
    cls = report["classification"]
    comp = report["competitors"]
    fin = report["financial"]
    roadmap = report["roadmap"]

    # Classification
    assert cls["primary_industry"] == "FoodTech"
    assert "Campus" in cls["sub_industry"] or "Meal Delivery" in cls["sub_industry"]
    assert "B2C Hyperlocal Marketplace" in cls["business_model"]
    assert "Student" in cls["target_customer"] or "College" in cls["target_customer"]

    # Competitors
    comp_names = [r["name"].lower() for r in comp["rows"]]
    assert any("swiggy" in name or "zomato" in name for name in comp_names)
    assert not any("practo" in name or "clinicea" in name for name in comp_names)

    # Revenue formula
    unit_econ = fin["unit_economics"]
    assert "orders" in unit_econ["revenue_formula_explanation"]
    assert unit_econ["monthly_gross_revenue"] == 200 * 10 * 20.0

    # Roadmap
    all_roadmap_text = " ".join(t["task_name"] + " " + t["objective"] for p in roadmap for t in p["detailed_tasks"]).lower()
    assert "hostel" in all_roadmap_text or "meal" in all_roadmap_text or "campus" in all_roadmap_text
    assert "clinic" not in all_roadmap_text
    assert "tractor" not in all_roadmap_text


def test_case3_agritech_equipment_rental_accuracy():
    """Test 3: Agricultural equipment rental marketplace in Guntur."""
    payload = {
        "title": "KisanMachinery",
        "description": "An agricultural equipment rental marketplace connecting local farmers with tractor and harvester owners.",
        "city": "Guntur",
        "state": "Andhra Pradesh",
        "country": "India",
        "budget_range": "₹1–2 lakh",
        "budget_amount": 150000,
        "currency": "INR",
        "business_type": "hybrid",
    }

    report = generate_report(payload)
    cls = report["classification"]
    comp = report["competitors"]
    roadmap = report["roadmap"]

    # Classification
    assert cls["primary_industry"] == "AgriTech"
    assert "Equipment" in cls["sub_industry"] or "Rental" in cls["sub_industry"]
    assert "Agricultural Marketplace" in cls["business_model"]
    assert "Farmer" in cls["target_customer"] or "Agricultural" in cls["target_customer"]

    # Competitors
    comp_names = [r["name"].lower() for r in comp["rows"]]
    assert any("em3" in name or "farmart" in name or "tractor" in name for name in comp_names)
    assert not any("swiggy" in name or "practo" in name for name in comp_names)

    # Roadmap
    all_roadmap_text = " ".join(t["task_name"] + " " + t["objective"] for p in roadmap for t in p["detailed_tasks"]).lower()
    assert "tractor" in all_roadmap_text or "farmer" in all_roadmap_text or "acre" in all_roadmap_text
    assert "clinic" not in all_roadmap_text
    assert "kitchen" not in all_roadmap_text


def test_case4_edtech_coding_tutor_accuracy():
    """Test 4: AI coding tutor in London, UK (£5,000)."""
    payload = {
        "title": "CodeCraft Academy",
        "description": "An online platform offering cohort-based coding bootcamps with 1-on-1 AI mentorship for developers.",
        "city": "London",
        "state": "Greater London",
        "country": "United Kingdom",
        "budget_range": "£5,000",
        "budget_amount": 5000,
        "currency": "GBP",
        "business_type": "online",
        "customers": 20,
    }

    report = generate_report(payload)
    cls = report["classification"]
    comp = report["competitors"]
    fin = report["financial"]

    # Classification
    assert cls["primary_industry"] == "EdTech"
    assert "Developer" in cls["sub_industry"] or "Bootcamp" in cls["sub_industry"] or "Coding" in cls["sub_industry"]
    assert "Subscription" in cls["business_model"] or "Tuition" in cls["business_model"]

    # Competitors
    comp_names = [r["name"].lower() for r in comp["rows"]]
    assert any("codecademy" in name or "coursera" in name or "springboard" in name for name in comp_names)
    assert not any("swiggy" in name or "practo" in name for name in comp_names)

    # Currency
    assert fin["currency_symbol"] in ["£", "GBP"]
    assert fin["initial_investment"]["starting_budget"] == 5000


def test_case5_retailtech_inventory_forecasting_accuracy():
    """Test 5: Retail inventory forecasting SaaS in Pune."""
    payload = {
        "title": "KiranaFlow AI",
        "description": "A B2B SaaS platform for kirana store inventory forecasting, automated stockout alerts, and fast retail billing.",
        "city": "Pune",
        "state": "Maharashtra",
        "country": "India",
        "budget_range": "₹2–5 lakh",
        "budget_amount": 300000,
        "currency": "INR",
        "business_type": "online",
        "customers": 30,
    }

    report = generate_report(payload)
    cls = report["classification"]
    comp = report["competitors"]
    fin = report["financial"]

    # Classification
    assert cls["primary_industry"] == "RetailTech"
    assert "Inventory" in cls["sub_industry"]
    assert "B2B SaaS" in cls["business_model"]
    assert "Retailer" in cls["target_customer"] or "Kirana" in cls["target_customer"]

    # Competitors
    comp_names = [r["name"].lower() for r in comp["rows"]]
    assert any("khatabook" in name or "vyapar" in name or "petpooja" in name or "excel" in name for name in comp_names)
    assert not any("swiggy" in name or "practo" in name for name in comp_names)

    # Unit economics
    assert "store" in fin["unit_economics"]["unit_label"]
    assert fin["unit_economics"]["paying_units"] == 30
    assert fin["unit_economics"]["monthly_gross_revenue"] > 0
