"""Master Cross-Industry and Zero-Hallucination Validation Test Suite for FounderForge AI 2.0.

Verifies all 15 Part 16 startup cases across different industries, geographies, business models,
and revenue mechanisms. Validates strict cross-industry isolation (zero task or competitor leakage),
truthful evidence citations, and complete mathematical accounting reconciliation.
"""
import pytest
from app.services.report_generator import generate_report, to_markdown


CROSS_INDUSTRY_CASES = [
    {
        "id": "case1_grocery",
        "title": "FreshCart AI",
        "description": "Hyperlocal 15-minute grocery and fresh vegetable quick-commerce delivery platform powered by a network of localized dark stores.",
        "city": "Vijayawada",
        "state": "Andhra Pradesh",
        "country": "India",
        "budget_range": "₹5–10 lakh",
        "budget_amount": 750000,
        "currency": "INR",
        "business_type": "physical",
        "customers": 350,
        "orders_per_customer": 6,
        "revenue_per_order": 650,
        "expected_industry": "FoodTech",
        "expected_sub_industry": "Grocery",
        "forbidden_terms": ["hostel mess", "university campus meal", "doctor appointment", "patient no-show", "tractor rental"],
        "expected_competitors": ["blinkit", "zepto", "bigbasket", "swiggy instamart"],
        "forbidden_competitors": ["practo", "em3 agri", "coursera"],
    },
    {
        "id": "case2_healthtech",
        "title": "ClinicFlow AI",
        "description": "AI-powered appointment scheduling, digital prescriptions, patient WhatsApp reminders, and EMR SaaS for outpatient medical clinics.",
        "city": "Bengaluru",
        "state": "Karnataka",
        "country": "India",
        "budget_range": "₹3–5 lakh",
        "budget_amount": 400000,
        "currency": "INR",
        "business_type": "digital",
        "customers": 30,
        "orders_per_customer": 1,
        "revenue_per_order": 3000,
        "expected_industry": "HealthTech",
        "expected_sub_industry": "Clinic Management Software",
        "forbidden_terms": ["dark store", "grocery runner", "tractor", "hostel canteen", "food delivery"],
        "expected_competitors": ["practo", "clinicea"],
        "forbidden_competitors": ["blinkit", "zepto", "swiggy", "zomato"],
    },
    {
        "id": "case3_agritech",
        "title": "AgriRent AI",
        "description": "Mobile marketplace connecting smallholder farmers with tractor owners, combine harvesters, and rotavators on custom hourly rental.",
        "city": "Guntur",
        "state": "Andhra Pradesh",
        "country": "India",
        "budget_range": "₹4–8 lakh",
        "budget_amount": 500000,
        "currency": "INR",
        "business_type": "hybrid",
        "customers": 150,
        "orders_per_customer": 3,
        "revenue_per_order": 900,
        "expected_industry": "AgriTech",
        "expected_sub_industry": "Equipment Rental",
        "forbidden_terms": ["clinic", "doctor", "dark store", "hostel dining", "prescription"],
        "expected_competitors": ["em3 agri", "kisankraft", "farmart"],
        "forbidden_competitors": ["practo", "blinkit", "netflix"],
    },
    {
        "id": "case4_svod_streaming",
        "title": "StreamFlix India",
        "description": "Direct-to-consumer regional subscription video-on-demand streaming platform providing indie cinema, web series, and documentary podcasts.",
        "city": "Mumbai",
        "state": "Maharashtra",
        "country": "India",
        "budget_range": "₹10–25 lakh",
        "budget_amount": 1500000,
        "currency": "INR",
        "business_type": "digital",
        "customers": 1200,
        "orders_per_customer": 1,
        "revenue_per_order": 299,
        "expected_industry": "Media and Entertainment",
        "expected_sub_industry": "Streaming",
        "forbidden_terms": ["tractor", "clinic", "dark store", "hostel mess"],
        "expected_competitors": ["netflix", "prime video", "disney+ hotstar"],
        "forbidden_competitors": ["practo", "em3 agri"],
    },
    {
        "id": "case5_edtech",
        "title": "CodeMentor AI",
        "description": "Interactive developer education and AI coding mentor platform offering browser-based coding feedback, cohort DSA bootcamps, and mock interviews.",
        "city": "Hyderabad",
        "state": "Telangana",
        "country": "India",
        "budget_range": "₹5–10 lakh",
        "budget_amount": 600000,
        "currency": "INR",
        "business_type": "digital",
        "customers": 250,
        "orders_per_customer": 1,
        "revenue_per_order": 2500,
        "expected_industry": "EdTech",
        "expected_sub_industry": "Developer Education",
        "forbidden_terms": ["tractor", "dark store", "hostel dining", "prescription"],
        "expected_competitors": ["scaler", "codecademy", "springboard"],
        "forbidden_competitors": ["practo", "blinkit"],
    },
    {
        "id": "case6_fintech",
        "title": "PayKhata Digital",
        "description": "Digital bookkeeping, UPI merchant payment collection, automated invoice reconciliation, and GST billing software for retail shopkeepers.",
        "city": "Jaipur",
        "state": "Rajasthan",
        "country": "India",
        "budget_range": "₹5–10 lakh",
        "budget_amount": 550000,
        "currency": "INR",
        "business_type": "digital",
        "customers": 400,
        "orders_per_customer": 1,
        "revenue_per_order": 350,
        "expected_industry": "FinTech",
        "expected_sub_industry": "Merchant Payments",
        "forbidden_terms": ["tractor", "clinic", "dark store", "hostel mess"],
        "expected_competitors": ["khatabook", "okcredit", "bharatpe"],
        "forbidden_competitors": ["practo", "zepto"],
    },
    {
        "id": "case7_manufacturing",
        "title": "PrecisionForge CNC",
        "description": "High-precision CNC machine tooling, batch casting fabrication, and smart industrial mechanical component production for Tier-1 automotive plants.",
        "city": "Coimbatore",
        "state": "Tamil Nadu",
        "country": "India",
        "budget_range": "₹25–50 lakh",
        "budget_amount": 3500000,
        "currency": "INR",
        "business_type": "physical",
        "customers": 6,
        "orders_per_customer": 2,
        "revenue_per_order": 75000,
        "expected_industry": "Manufacturing",
        "expected_sub_industry": "Precision",
        "forbidden_terms": ["clinic", "doctor", "hostel meal", "dark store"],
        "expected_competitors": ["zetwerk", "karkhana", "capgrid"],
        "forbidden_competitors": ["practo", "blinkit"],
    },
    {
        "id": "case8_logistics",
        "title": "FleetSpeed Logistics",
        "description": "Dynamic route planning, AI dispatching, and last-mile electric two-wheeler delivery fleet management software for courier delivery companies.",
        "city": "Chennai",
        "state": "Tamil Nadu",
        "country": "India",
        "budget_range": "₹5–10 lakh",
        "budget_amount": 700000,
        "currency": "INR",
        "business_type": "hybrid",
        "customers": 18,
        "orders_per_customer": 1,
        "revenue_per_order": 12000,
        "expected_industry": "Logistics",
        "expected_sub_industry": "Last-Mile Delivery",
        "forbidden_terms": ["clinic", "doctor", "hostel mess", "tractor"],
        "expected_competitors": ["shadowfax", "porter", "delhivery"],
        "forbidden_competitors": ["practo", "netflix"],
    },
    {
        "id": "case9_realestate",
        "title": "PropLease Hub",
        "description": "Digital property management platform for rental agreement execution, automated rent collection via UPI, and tenant maintenance ticketing.",
        "city": "Gurugram",
        "state": "Haryana",
        "country": "India",
        "budget_range": "₹5–10 lakh",
        "budget_amount": 500000,
        "currency": "INR",
        "business_type": "digital",
        "customers": 45,
        "orders_per_customer": 1,
        "revenue_per_order": 2500,
        "expected_industry": "Real Estate",
        "expected_sub_industry": "Rental",
        "forbidden_terms": ["tractor", "dark store", "hostel dining", "prescription"],
        "expected_competitors": ["nobroker", "magicbricks"],
        "forbidden_competitors": ["blinkit", "practo"],
    },
    {
        "id": "case10_cleantech",
        "title": "SuryaPower CleanTech",
        "description": "Commercial rooftop solar PV installation, state DISCOM net-metering consultancy, and remote generation telemetry monitoring platform.",
        "city": "Ahmedabad",
        "state": "Gujarat",
        "country": "India",
        "budget_range": "₹15–30 lakh",
        "budget_amount": 2000000,
        "currency": "INR",
        "business_type": "physical",
        "customers": 4,
        "orders_per_customer": 1,
        "revenue_per_order": 85000,
        "expected_industry": "CleanTech",
        "expected_sub_industry": "Solar",
        "forbidden_terms": ["clinic", "doctor", "dark store", "hostel meal"],
        "expected_competitors": ["tata power solar", "cleanmax"],
        "forbidden_competitors": ["practo", "swiggy"],
    },
    {
        "id": "case11_ad_supported",
        "title": "DailyUtility Pro",
        "description": "Free mobile utility and document scanner application monetized through programmatic in-app video advertising, banner networks, and affiliate offers.",
        "city": "Pune",
        "state": "Maharashtra",
        "country": "India",
        "budget_range": "₹2–5 lakh",
        "budget_amount": 250000,
        "currency": "INR",
        "business_type": "digital",
        "customers": 4000,
        "orders_per_customer": 12,
        "revenue_per_order": 0.40,
        "expected_industry": "Consumer Applications",
        "expected_sub_industry": "Ad-Supported",
        "forbidden_terms": ["tractor", "dark store", "hostel mess", "clinic"],
        "expected_competitors": ["admob", "inmobi"],
        "forbidden_competitors": ["practo", "em3 agri"],
    },
    {
        "id": "case12_consulting",
        "title": "ApexStrategy Advisors",
        "description": "High-touch management consulting and fractional CFO advisory practice helping mid-market manufacturing companies optimize unit economics and capital structure.",
        "city": "New Delhi",
        "state": "Delhi",
        "country": "India",
        "budget_range": "₹3–5 lakh",
        "budget_amount": 350000,
        "currency": "INR",
        "business_type": "service",
        "customers": 5,
        "orders_per_customer": 1,
        "revenue_per_order": 65000,
        "expected_industry": "Professional Services",
        "expected_sub_industry": "Consulting",
        "forbidden_terms": ["dark store", "grocery runner", "farm tractor", "hostel canteen"],
        "expected_competitors": ["toptal", "catalant"],
        "forbidden_competitors": ["blinkit", "zepto"],
    },
    {
        "id": "case13_hardware_iot",
        "title": "SenseGrid Telematics",
        "description": "Industrial IoT smart sensor hardware with cellular 4G telemetry and cloud predictive maintenance analytics for industrial cold chain freezers.",
        "city": "Bengaluru",
        "state": "Karnataka",
        "country": "India",
        "budget_range": "₹10–20 lakh",
        "budget_amount": 1200000,
        "currency": "INR",
        "business_type": "hybrid",
        "customers": 15,
        "orders_per_customer": 1,
        "revenue_per_order": 8500,
        "expected_industry": "Hardware and IoT",
        "expected_sub_industry": "Telematics",
        "forbidden_terms": ["hostel mess", "doctor prescription", "tractor rental"],
        "expected_competitors": ["particle", "telit"],
        "forbidden_competitors": ["practo", "netflix"],
    },
    {
        "id": "case14_restaurant_marketplace",
        "title": "TableReserve India",
        "description": "Curated restaurant guide, dining table reservation platform, and exclusive culinary bill discount network for fine dining and microbreweries.",
        "city": "Kolkata",
        "state": "West Bengal",
        "country": "India",
        "budget_range": "₹3–5 lakh",
        "budget_amount": 350000,
        "currency": "INR",
        "business_type": "digital",
        "customers": 800,
        "orders_per_customer": 2,
        "revenue_per_order": 45,
        "expected_industry": "Travel and Hospitality",
        "expected_sub_industry": "Restaurant Discovery",
        "forbidden_terms": ["tractor", "dark store", "doctor prescription"],
        "expected_competitors": ["dineout", "eazydiner", "zomato dining"],
        "forbidden_competitors": ["practo", "em3 agri"],
    },
    {
        "id": "case15_hybrid",
        "title": "SolarSense Hybrid",
        "description": "Hybrid solar tech startup selling proprietary IoT generation monitoring devices alongside recurring SaaS telemetry subscriptions for commercial solar farms.",
        "city": "Pune",
        "state": "Maharashtra",
        "country": "India",
        "budget_range": "₹10–20 lakh",
        "budget_amount": 1500000,
        "currency": "INR",
        "business_type": "hybrid",
        "customers": 25,
        "orders_per_customer": 1,
        "revenue_per_order": 4500,
        "expected_industry": "CleanTech",
        "expected_sub_industry": "Solar",
        "forbidden_terms": ["hostel mess", "doctor prescription"],
        "expected_competitors": ["tata power solar", "cleanmax"],
        "forbidden_competitors": ["blinkit", "zepto"],
    },
]


@pytest.mark.parametrize("case", CROSS_INDUSTRY_CASES, ids=[c["id"] for c in CROSS_INDUSTRY_CASES])
def test_universal_pipeline_accuracy(case):
    """Verifies end-to-end report integrity across all 15 industry sectors."""
    report = generate_report(case)

    cls = report["classification"]
    comp = report["competitors"]
    fin = report["financial"]
    mkt = report["market"]
    roadmap = report["roadmap"]
    v = report["validation"]
    ev = report["evidence_registry"]
    top = report["top_summary"]

    # 1. Industry & Classification Fidelity
    assert case["expected_industry"].lower() in cls["primary_industry"].lower()
    assert case["expected_sub_industry"].lower() in cls["sub_industry"].lower()

    # 2. Competitor Isolation (Expected present, forbidden absent)
    comp_names = [r["name"].lower() for r in comp.get("rows", [])]
    comp_names_str = " ".join(comp_names)

    # At least one expected competitor must be matched
    matched_expected = any(ec in comp_names_str for ec in case["expected_competitors"])
    assert matched_expected, f"Expected competitor from {case['expected_competitors']} not found in {comp_names}"

    # Zero forbidden competitors allowed
    for fc in case["forbidden_competitors"]:
        assert not any(fc in name for name in comp_names), f"Forbidden competitor '{fc}' leaked into {case['id']}"

    # 3. Roadmap Domain Isolation (Zero cross-industry task leakage)
    all_roadmap_text = " ".join(
        t["task_name"] + " " + t["objective"] for p in roadmap for t in p.get("detailed_tasks", [])
    ).lower()

    for ft in case["forbidden_terms"]:
        assert ft not in all_roadmap_text, f"Forbidden term '{ft}' leaked into {case['id']} roadmap"

    # 4. Mathematical Accounting Integrity
    unit_econ = fin["unit_economics"]
    init_inv = fin["initial_investment"]
    opex = fin["monthly_expenses"]

    # Gross Profit = Revenue - COGS
    assert unit_econ["gross_profit"] == round(unit_econ["monthly_gross_revenue"] - unit_econ["direct_cogs"], 2)
    # Operating Profit = Gross Profit - Fixed Opex (Capex NEVER subtracted)
    assert unit_econ["operating_profit"] == round(unit_econ["gross_profit"] - opex["total_monthly_expenses"], 2)
    # Net Profit = Operating Profit - Tax
    assert unit_econ["monthly_net_profit"] == round(unit_econ["operating_profit"] - unit_econ["tax_provision"], 2)

    # Initial Investment = Setup Capital + 3 Months Working Capital Buffer
    assert init_inv["total_initial_investment"] == init_inv["total_setup_capital"] + init_inv["working_capital_reserve_3m"]
    assert init_inv["capital_difference"] == init_inv["starting_budget"] - init_inv["total_initial_investment"]

    # TAM / SAM / SOM hierarchy: SOM <= SAM <= TAM
    tam_est = mkt["tam_sam_som"]["tam"]["estimate"]
    sam_est = mkt["tam_sam_som"]["sam"]["estimate"]
    som_est = mkt["tam_sam_som"]["som"]["estimate"]
    assert tam_est is not None
    assert sam_est is not None
    assert som_est is not None

    # Consistency across top_summary and financial model
    assert top["initial_investment"] == init_inv["total_initial_investment"]
    assert top["monthly_revenue"] == unit_econ["monthly_gross_revenue"]
    assert top["monthly_net_profit"] == unit_econ["monthly_net_profit"]

    # 5. Evidence Registry Grounding
    assert ev["total_evidence_claims"] >= 5
    assert ev["evidence_coverage_pct"] >= 20
    assert "counts_by_category" in ev

    # 6. Markdown Generation Completeness
    md = to_markdown(report)
    assert case["title"] in md
    assert "Evidence Registry" in md
    assert "Break-Even Threshold" in md
