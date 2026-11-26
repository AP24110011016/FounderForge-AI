"""Comprehensive Semantic Regression Test Suite for FounderForge AI.

Guarantees:
1. Deep semantic classification across all 10 distinct AgriTech archetypes.
2. Adversarial pair disambiguation (zero cross-category leakage).
3. FarmConnect AI regression benchmark:
   - Sub-industry: Agricultural Produce Marketplace & Procurement
   - Financial: B2B produce commission GMV take rate (₹1,25,000 baseline; ₹5,00,000 full)
   - Market sizing: NCAER / e-NAM produce transactions (not tractor rental hours or dark stores)
   - Competitors: Ninjacart, DeHaat, Bijak (not EM3 or Blinkit)
   - Roadmap: FPO discovery, grading protocols, buyer interviews (zero dark stores, runners, gate passes)
4. Semantic consistency guard enforcement across modules.
"""
import pytest
from app.services.classification_engine import classify_startup_idea, clear_classification_cache
from app.services.report_generator import generate_report
from app.services.financial_engine import calculate_unit_economics_and_profit
from app.services.market_research import build_market
from app.services.competitor_engine import build_competitors
from app.services.roadmap_generator import build_roadmap
from app.services.consistency_guard import validate_report_semantic_consistency


@pytest.fixture(autouse=True)
def reset_cache():
    clear_classification_cache()
    yield
    clear_classification_cache()


# =====================================================================
# 1. PRIMARY BENCHMARK: FarmConnect AI Regression Benchmark
# =====================================================================

def test_farmconnect_ai_complete_pipeline_regression():
    """Validates that FarmConnect AI produces an end-to-end coherent B2B produce marketplace report."""
    idea = {
        "title": "FarmConnect AI",
        "industry": "AgriTech",
        "city": "Vijayawada",
        "starting_budget": 1500000.0,
        "problem": (
            "Smallholder farmers in Andhra Pradesh face high post-harvest losses and lack direct market access, "
            "relying on intermediaries who take large cuts. Meanwhile, urban restaurants and supermarkets struggle "
            "with inconsistent produce quality and volatile pricing."
        ),
        "solution": (
            "A digital B2B marketplace connecting farmers directly with commercial buyers (restaurants, supermarkets, "
            "food processors) in Vijayawada. Provides demand aggregation, quality grading, and transparent pricing."
        ),
        "target_customer": "Farmers, FPOs, restaurants, supermarkets, food processors",
        "business_model": "B2B Marketplace with 5% transaction commission",
        "registered_farmers": 500,
        "bulk_buyers": 50,
        "avg_monthly_tx_per_farmer": 20000.0,
        "commission_pct": 0.05,
        "monthly_expenses": 300000.0,
    }

    report = generate_report(idea)

    # 1. Classification Verification
    cls = report["classification"]
    assert cls["primary_industry"] == "AgriTech"
    assert cls["sub_industry"] == "Agricultural Produce Marketplace & Procurement"
    assert "Marketplace" in cls["business_model"]
    assert cls["confidence"] >= 0.80

    # 2. Financial Intelligence Verification
    fin = report["financial"]
    ue = fin["unit_economics"]
    assert ue["monthly_gross_revenue"] == 125000.0  # 125 active × ₹20,000 GMV × 5%
    assert ue["take_rate_pct"] == 5.0
    assert ue["gmv"] == 2500000.0
    assert "active transacting farmers" in ue["unit_label"]
    assert "₹500,000" in ue["revenue_formula_explanation"]  # Documents full potential
    # Zero equipment rental references
    assert "booking" not in ue["unit_label"].lower()
    assert "machine" not in ue["unit_label"].lower()

    # 3. Market Sizing Verification
    mkt = report["market"]
    assert "Produce" in mkt["unit_type"] or "Buyers" in mkt["unit_type"]
    assert "Machinery" not in mkt["unit_type"]
    assert "Hours" not in mkt["unit_type"]
    assert mkt["tam_raw"] >= mkt["sam_raw"] >= mkt["som_raw"]

    # 4. Competitor Intelligence Verification
    comp = report["competitors"]
    direct_list = comp.get("direct_competitors") or comp.get("direct") or []
    direct_names = [c["name"].lower() for c in direct_list]
    direct_text = " ".join(direct_names)
    assert any(c in direct_text for c in ["ninjacart", "dehaat", "bijak"])
    assert "em3" not in direct_text
    assert "blinkit" not in direct_text
    assert "zepto" not in direct_text

    # 5. Roadmap Verification
    roadmap = report["roadmap"]
    all_tasks = []
    for phase in roadmap:
        for t in phase.get("detailed_tasks", []):
            all_tasks.append(t["task_name"].lower())
        for tn in phase.get("tasks", []):
            all_tasks.append(str(tn).lower())
    roadmap_str = " ".join(all_tasks)

    # Prohibited leaked tasks
    assert "dark store" not in roadmap_str
    assert "delivery runner" not in roadmap_str
    assert "apartment" not in roadmap_str
    assert "gate pass" not in roadmap_str
    assert "tractor maintenance" not in roadmap_str

    # Required produce procurement tasks
    assert any(k in roadmap_str for k in ["farmer", "fpo", "mandi", "restaurant", "grading", "wholesale", "produce"])

    # 6. Consistency Guard Verification
    audit = report.get("semantic_consistency_audit", {})
    assert audit.get("status") in ("PASSED", "HEALED")
    assert audit.get("verified_sub_industry") == "Agricultural Produce Marketplace & Procurement"


# =====================================================================
# 2. THE 10 AGRITECH ARCHETYPES
# =====================================================================

ARCHETYPES = [
    (
        "FarmConnect AI",
        "AgriTech",
        "A digital marketplace connecting farmers directly with restaurants and bulk buyers for produce procurement.",
        "Agricultural Produce Marketplace & Procurement",
        "B2B Agricultural Marketplace (Transaction Commission)",
    ),
    (
        "AgriRent Services",
        "AgriTech",
        "A custom hiring center platform offering tractor rental, rotavator, and combine harvester equipment sharing.",
        "Farm Equipment Rental & Mechanization",
        "Equipment Sharing & Custom Hiring",
    ),
    (
        "TractorBazaar India",
        "AgriTech",
        "Authorized dealership showroom selling new and certified tractors, disc harrows, and heavy farm machinery.",
        "Agricultural Machinery Sales & Dealership",
        "Dealership & Machinery Sales",
    ),
    (
        "CropForecast AI",
        "AgriTech",
        "Enterprise agricultural SaaS utilizing satellite Earth observation and weather AI for predictive yield and harvest crop forecasting.",
        "Crop Demand Forecasting & Agronomy SaaS",
        "B2B SaaS (Software-as-a-Service)",
    ),
    (
        "SoilSense Precision",
        "AgriTech",
        "IoT wireless soil moisture sensors and precision agriculture telemetry for automated drip irrigation control.",
        "Precision Agriculture & Farm IoT",
        "Hardware-Enabled SaaS (IoT + Subscription)",
    ),
    (
        "FarmLedger Cloud",
        "AgriTech",
        "Cloud-based farm management software and ERP for farm accounting, field plot logs, and crop harvest ledger.",
        "Farm Management Software & ERP",
        "B2B SaaS (Software-as-a-Service)",
    ),
    (
        "KisanInputs Direct",
        "AgriTech",
        "Digital marketplace delivering certified seeds, crop nutrition, bio-fertilizers, and farm inputs directly to villages.",
        "Agricultural Input Sourcing & E-Commerce",
        "B2B/B2C Marketplace & Direct Supply",
    ),
    (
        "FreshDirect Organic",
        "AgriTech",
        "Direct-to-consumer farm produce delivery delivering weekly fresh vegetable boxes directly from our farm to urban households.",
        "Farm-to-Consumer (D2C) Fresh Produce",
        "D2C Subscription & Delivery",
    ),
    (
        "KisanColdChain Logistics",
        "AgriTech",
        "Refrigerated reefer truck fleet and multi-commodity solar cold storage facilities preventing perishable produce spoilage.",
        "Agricultural Logistics & Cold Chain Infrastructure",
        "Asset-Backed Logistics & Cold Chain Infrastructure",
    ),
    (
        "UrbanGreens Hydroponics",
        "AgriTech",
        "Controlled environment vertical hydroponic farm cultivating pesticide-free baby spinach and gourmet herbs on commercial rooftop towers.",
        "Urban Hydroponic & Vertical Indoor Farming",
        "Urban Agriculture & Direct Commercial Supply",
    ),
]


@pytest.mark.parametrize("title,industry,desc,expected_sub,expected_bm", ARCHETYPES)
def test_all_agritech_archetypes_classification(title, industry, desc, expected_sub, expected_bm):
    """Verifies that all 10 distinct AgriTech archetypes classify accurately without cross-contamination."""
    res = classify_startup_idea({
        "title": title,
        "industry": industry,
        "description": desc,
        "problem": desc,
        "solution": desc,
    })
    assert res["sub_industry"] == expected_sub, f"Expected {expected_sub}, got {res['sub_industry']} for {title}"
    assert res["primary_industry"] == "AgriTech"


# =====================================================================
# 3. ADVERSARIAL CONFUSION TESTS (Strict Disambiguation)
# =====================================================================

def test_adversarial_produce_marketplace_vs_grocery_quick_commerce():
    """Verifies that a wholesale produce marketplace is NEVER misclassified as retail grocery quick commerce."""
    produce_idea = {
        "title": "KisanProcure B2B",
        "industry": "AgriTech",
        "problem": "Restaurants struggle to procure fresh vegetables at mandi prices.",
        "solution": "Wholesale agricultural produce marketplace connecting commercial buyers directly with farmer FPOs.",
    }
    grocery_idea = {
        "title": "QuickBlink Grocery",
        "industry": "FoodTech",
        "problem": "Urban apartment residents need groceries delivered in 10 minutes.",
        "solution": "Hyperlocal quick commerce dark stores delivering milk, vegetables, and pantry essentials to consumers.",
    }

    res_produce = classify_startup_idea(produce_idea)
    res_grocery = classify_startup_idea(grocery_idea)

    assert res_produce["sub_industry"] == "Agricultural Produce Marketplace & Procurement"
    assert res_produce["primary_industry"] == "AgriTech"

    assert res_grocery["sub_industry"] == "Grocery E-Commerce & Quick Commerce"
    assert res_grocery["primary_industry"] in ("FoodTech", "Food & Beverage")


def test_adversarial_equipment_rental_vs_machinery_sales():
    """Verifies that equipment rental custom hiring is distinguished from machinery sales."""
    rental_idea = {
        "title": "TractorShare",
        "industry": "AgriTech",
        "problem": "Marginal farmers cannot afford to buy a tractor.",
        "solution": "Pay-per-hour tractor rental and custom hiring center sharing platform for agricultural implements.",
    }
    sales_idea = {
        "title": "TractorDealership Direct",
        "industry": "AgriTech",
        "problem": "Commercial farms need modern mechanized machinery with financing.",
        "solution": "Authorized multi-brand showroom selling brand new tractors, harvesters, and commercial rotavators.",
    }

    res_rental = classify_startup_idea(rental_idea)
    res_sales = classify_startup_idea(sales_idea)

    assert res_rental["sub_industry"] == "Farm Equipment Rental & Mechanization"
    assert res_sales["sub_industry"] == "Agricultural Machinery Sales & Dealership"


def test_adversarial_crop_forecasting_saas_vs_farm_equipment():
    """Verifies that agricultural SaaS is never routed to equipment rental or custom hiring."""
    saas_idea = {
        "title": "AgriSat Forecast",
        "industry": "AgriTech",
        "problem": "Agri-businesses face uncertainty in seasonal crop yields.",
        "solution": "Satellite-powered enterprise SaaS predicting crop demand, harvest timing, and disease vulnerability.",
    }

    res = classify_startup_idea(saas_idea)
    assert res["sub_industry"] == "Crop Demand Forecasting & Agronomy SaaS"
    assert "SaaS" in res["business_model"]

    # Verify competitor selection
    comps = build_competitors(saas_idea)
    direct_list = comps.get("direct_competitors") or comps.get("direct") or []
    direct = [c["name"].lower() for c in direct_list]
    direct_str = " ".join(direct)
    assert any(c in direct_str for c in ["cropin", "fasal", "satsure"])
    assert "em3" not in direct_str


def test_adversarial_b2b_produce_marketplace_vs_d2c_farm_box():
    """Verifies that B2B produce wholesale is distinguished from B2C farm-to-consumer boxes."""
    b2b_idea = {
        "title": "AgriB2B Wholesale",
        "industry": "AgriTech",
        "problem": "Hotels and food processors lack bulk vegetable supply contracts.",
        "solution": "B2B procurement platform linking farmer producer organizations to institutional bulk purchasers.",
    }
    d2c_idea = {
        "title": "FarmToKitchen Box",
        "industry": "AgriTech",
        "problem": "Health-conscious consumers want fresh organic vegetables delivered at home.",
        "solution": "Direct-to-consumer weekly vegetable subscription boxes delivered directly from our family farm.",
    }

    res_b2b = classify_startup_idea(b2b_idea)
    res_d2c = classify_startup_idea(d2c_idea)

    assert res_b2b["sub_industry"] == "Agricultural Produce Marketplace & Procurement"
    assert res_d2c["sub_industry"] == "Farm-to-Consumer (D2C) Fresh Produce"


def test_adversarial_input_marketplace_vs_produce_marketplace():
    """Verifies that input marketplace (seeds, fertilizer) is distinguished from output produce procurement."""
    input_idea = {
        "title": "KisanBeej Inputs",
        "industry": "AgriTech",
        "problem": "Farmers receive adulterated seeds and overpriced chemical fertilizers.",
        "solution": "Digital marketplace delivering certified hybrid seeds, biological fertilizers, and pesticides to farmers.",
    }

    res = classify_startup_idea(input_idea)
    assert res["sub_industry"] == "Agricultural Input Sourcing & E-Commerce"

    comps = build_competitors(input_idea)
    direct_list = comps.get("direct_competitors") or comps.get("direct") or []
    direct = [c["name"].lower() for c in direct_list]
    direct_str = " ".join(direct)
    assert any(c in direct_str for c in ["agrostar", "bighaat", "dehaat"])


# =====================================================================
# 4. CONSISTENCY GUARD TESTS
# =====================================================================

def test_consistency_guard_detects_and_heals_contradictions():
    """Verifies that the consistency guard auto-heals corrupted units, financial models, or tasks."""
    corrupted_report = {
        "classification": {
            "primary_industry": "AgriTech",
            "sub_industry": "Agricultural Produce Marketplace & Procurement",
            "business_model": "B2B Marketplace",
        },
        "market": {
            "unit_type": "Rental Machinery Hours & Farm Parcels",
            "formula_tam": "National agricultural mechanization custom hiring services market",
        },
        "financial": {
            "unit_economics": {
                "monthly_revenue_description": "Custom hiring equipment rental take rate (60 bookings × ₹350)",
            },
        },
        "roadmap": [
            {
                "phase": "Phase 1",
                "tasks": ["Acquire 8 delivery runners", "Lease dark store in residential area", "Society gate pass"],
                "detailed_tasks": [
                    {"task_name": "Acquire 8 delivery runners", "owner": "Operations"},
                    {"task_name": "Lease dark store in residential area", "owner": "Logistics"},
                ],
            }
        ],
        "competitors": {
            "direct": [{"name": "EM3 Agri Services (Samadhan)"}],
        },
    }

    dummy_idea = {
        "title": "FarmTest",
        "industry": "AgriTech",
        "sub_industry": "Agricultural Produce Marketplace & Procurement",
        "city": "Vijayawada",
        "currency": "INR",
    }

    healed = validate_report_semantic_consistency(corrupted_report, dummy_idea)
    audit = healed["semantic_consistency_audit"]

    assert audit["status"] == "HEALED"
    assert audit["contradictions_detected"] >= 3

    # Check that market sizing unit was healed
    assert "Produce" in healed["market"]["unit_type"]
    assert "Machinery" not in healed["market"]["unit_type"]

    # Check that financial revenue description was healed
    assert "produce procurement" in healed["financial"]["unit_economics"]["monthly_revenue_description"].lower()

    # Check that dark stores were evicted from roadmap
    roadmap_str = " ".join(t["task_name"].lower() for p in healed["roadmap"] for t in p.get("detailed_tasks", []))
    assert "dark store" not in roadmap_str
    assert "delivery runner" not in roadmap_str
    assert "fpo" in roadmap_str or "farmer" in roadmap_str
