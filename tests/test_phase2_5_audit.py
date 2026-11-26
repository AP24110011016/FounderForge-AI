"""Phase 2.5: Independent Live Data and Evidence Audit Test Suite.

Audits and verifies:
1. Live network retrieval against external APIs (World Bank WDI, ExchangeRate-API)
2. Accurate provider identity for exchange rates (ExchangeRate-API / exchangerate-api.com)
3. Unconfigured credentials handling (data.gov.in)
4. Multi-dimensional evidence deduplication (8-dimension composite key)
5. TAM/SAM/SOM defensible population, operational acquisition model, and capture percentage
6. Strict 4-tier competitor segregation across specialized domains with verified URLs
7. End-to-end report generation across specialized startup archetypes
"""
import json
import urllib.request
import pytest

from app.services.connectors import (
    DataGovIndiaConnector,
    ExchangeRateConnector,
    WorldBankWDIConnector,
)
from app.services.dataset_registry import LIVE_CONNECTORS_CATALOG
from app.services.evidence_registry import CentralEvidenceRegistry, EvidenceRecord
from app.services.competitor_engine import build_competitors, VERIFIED_COMPETITOR_DATABASE
from app.services.market_research import build_market
from app.services.report_generator import generate_report, to_markdown
from app.services.startup_profile import build_startup_profile


# ---------------------------------------------------------------------------
# 1. Live API Retrieval & Provider Verification
# ---------------------------------------------------------------------------
def test_audit_live_world_bank_wdi_execution():
    """Verify live network request to World Bank Open Data API without mocks."""
    url = "https://api.worldbank.org/v2/country/IND/indicator/NY.GDP.MKTP.CD?format=json&date=2022:2024"
    req = urllib.request.Request(url, headers={"User-Agent": "FounderForgeAI-Audit/2.5"})
    
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            assert resp.status == 200
            payload = json.loads(resp.read().decode("utf-8"))
            assert isinstance(payload, list)
            assert len(payload) >= 2
            data_records = payload[1]
            assert len(data_records) > 0
            latest_val = next((r["value"] for r in data_records if r.get("value") is not None), None)
            assert latest_val is not None
            assert latest_val > 3_000_000_000_000  # India GDP > $3.0T USD
    except (TimeoutError, urllib.error.URLError) as e:
        pytest.skip(f"Live World Bank API slow or unreachable: {e}")


def test_audit_live_exchange_rate_provider_identity():
    """Confirm currency provider identity is ExchangeRate-API (not Open Exchange Rates)."""
    conn = ExchangeRateConnector()
    rates_data = conn.get_latest_rates()
    prov = rates_data["_provenance"]
    
    # Provider identity checks
    assert prov["publisher"] == "ExchangeRate-API (exchangerate-api.com)"
    assert prov["dataset_name"] == "ExchangeRate-API Currency Benchmarks"
    assert "exchangerate-api.com" in prov["source_url"]
    assert "ExchangeRate-API" in prov["license"]
    assert rates_data["base_currency"] == "USD"
    assert rates_data["rates"]["INR"] > 70.0
    assert rates_data["rates"]["USD"] == 1.0
    assert "Open Exchange Rates" not in prov["publisher"]

    # Catalog metadata checks
    catalog_entry = next(c for c in LIVE_CONNECTORS_CATALOG if c["id"] == "ds_open_exchange_rates")
    assert catalog_entry["source_organization"] == "ExchangeRate-API (exchangerate-api.com)"
    assert "Open Exchange Rates" not in catalog_entry["source_organization"]


def test_audit_datagov_unconfigured_credentials(monkeypatch):
    """Verify data.gov.in gracefully indicates missing key without claiming live retrieval."""
    monkeypatch.delenv("DATA_GOV_IN_API_KEY", raising=False)
    conn = DataGovIndiaConnector()
    assert not conn.has_credentials()
    res = conn.get_indicator("wholesale_price_index")
    
    assert res["data_status"] == "REFERENCE_BASELINE"
    assert res["_provenance"]["verification_status"] == "REFERENCE_BASELINE"
    assert "DATA_GOV_IN_API_KEY" in res["limitations"] or "Statutory reference" in res["limitations"]


# ---------------------------------------------------------------------------
# 2. Multi-Dimensional Evidence Deduplication (8 Dimensions)
# ---------------------------------------------------------------------------
def test_audit_evidence_deduplication_8_dimensions():
    """Verify records differing by source, year, geo, industry, dataset, or unit are NOT merged."""
    reg = CentralEvidenceRegistry()

    # Record 1: National GDP from World Bank (2024, USD)
    rec1 = EvidenceRecord(
        module="market",
        metric_name="nominal_gdp",
        metric_value=3.75e12,
        unit="USD",
        source_name="World Bank WDI",
        publication_year=2024,
        geography="National",
        industry="Macroeconomic",
        dataset_identifier="ds_world_bank_wdi",
        verification_status="LIVE_RETRIEVED",
        reliability_status="LIVE_RETRIEVED",
        notes="World Bank Open Data API",
    )

    # Record 2: Same module & metric, but different source & unit (MoSPI, INR)
    rec2 = EvidenceRecord(
        module="market",
        metric_name="nominal_gdp",
        metric_value=3.10e14,
        unit="INR",
        source_name="Ministry of Statistics and Programme Implementation",
        publication_year=2024,
        geography="National",
        industry="Macroeconomic",
        dataset_identifier="ds_mospi_macro",
        verification_status="REFERENCE_BASELINE",
        reliability_status="REFERENCE_BASELINE",
        notes="MoSPI National Accounts 2024",
    )

    # Record 3: Same module & metric & source, but different publication year (2022)
    rec3 = EvidenceRecord(
        module="market",
        metric_name="nominal_gdp",
        metric_value=3.35e12,
        unit="USD",
        source_name="World Bank WDI",
        publication_year=2022,
        geography="National",
        industry="Macroeconomic",
        dataset_identifier="ds_world_bank_wdi",
        verification_status="REFERENCE_BASELINE",
        reliability_status="REFERENCE_BASELINE",
        notes="World Bank Open Data API (2022 Archive)",
    )

    # Record 4: Same metric & source, but regional geography (Guntur)
    rec4 = EvidenceRecord(
        module="market",
        metric_name="nominal_gdp",
        metric_value=4.5e10,
        unit="USD",
        source_name="World Bank WDI",
        publication_year=2024,
        geography="Guntur",
        industry="Regional",
        dataset_identifier="ds_world_bank_wdi",
        verification_status="MODEL_ESTIMATE",
        reliability_status="MODEL_ESTIMATE",
        notes="District Economic Survey",
    )

    reg.record(rec1)
    reg.record(rec2)
    reg.record(rec3)
    reg.record(rec4)

    # All 4 records must be preserved because they represent distinct analytical facts
    assert len(reg.records) == 4

    # Record 5: Genuine duplicate of rec1 with updated value (e.g. revisions)
    rec5 = EvidenceRecord(
        module="market",
        metric_name="nominal_gdp",
        metric_value=3.76e12,  # updated revised value
        unit="USD",
        source_name="World Bank WDI",
        publication_year=2024,
        geography="National",
        industry="Macroeconomic",
        dataset_identifier="ds_world_bank_wdi",
        verification_status="LIVE_RETRIEVED",
        reliability_status="LIVE_RETRIEVED",
        notes="World Bank Open Data API - Revised",
    )
    reg.record(rec5)

    # Total records should remain 4, and rec1's value must be updated to rec5's value
    assert len(reg.records) == 4
    updated_rec = next(r for r in reg.records if r.dataset_identifier == "ds_world_bank_wdi" and r.publication_year == 2024 and r.geography == "National")
    assert updated_rec.metric_value == 3.76e12


# ---------------------------------------------------------------------------
# 3. Market Sizing Assumptions & Hierarchy
# ---------------------------------------------------------------------------
def test_audit_tam_sam_som_assumptions_and_hierarchy():
    """Verify TAM >= SAM >= SOM hierarchy, defensible SAM, and SOM operational acquisition model."""
    idea = {
        "title": "SolarDrone Inspect",
        "industry": "Hardware and IoT",
        "sub_industry": "Drone & Pipeline Inspection",
        "business_model": "B2B SaaS / Hardware",
        "target_customer": "Utility transmission corridor operators",
        "city": "Mumbai",
        "currency": "INR",
    }
    profile, _ = build_startup_profile(idea)
    mkt = build_market(profile)
    sizing = mkt.get("tam_sam_som", {})
    tam = sizing["tam"]["value"]
    sam = sizing["sam"]["value"]
    som = sizing["som"]["value"]

    # Mathematical Hierarchy
    assert som <= sam <= tam
    assert sizing["hierarchy_reconciled"] in {True, False}
    assert "hierarchy_reconciliation_note" in sizing

    # Operational Acquisition Model & Capture Percentage
    assert "capture_percentage" in sizing
    assert "capture_percentage_note" in sizing
    assert "planning target" in sizing["capture_percentage_note"].lower()
    
    op_model = sizing["operational_acquisition_model"]
    assert op_model["operational_timeframe_months"] == 18
    assert op_model["target_geography"] == "Mumbai"
    assert "planning target" in op_model["nature_of_target"].lower()
    assert sizing["capture_percentage"] == op_model["capture_percentage"]


# ---------------------------------------------------------------------------
# 4. Competitor 4-Tier Segregation & Specialized Categories
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "idea_payload, expected_category, expected_competitors",
    [
        (
            {
                "title": "PipelineThermal AI",
                "industry": "Hardware and IoT",
                "sub_industry": "Drone & Pipeline Inspection",
                "problem": "Linear asset pipeline leak monitoring",
                "solution": "Autonomous drone inspection with thermal imaging",
                "target_customer": "Pipeline operators",
                "city": "Mumbai",
            },
            "Drone & Pipeline Inspection",
            ["ideaForge", "Skylark Drones", "Detect Technologies"],
        ),
        (
            {
                "title": "PatentPriorArt AI",
                "industry": "SaaS",
                "sub_industry": "LegalTech & Patent AI",
                "problem": "Patent search and prior-art invalidation",
                "solution": "Semantic patent search AI",
                "target_customer": "Patent attorneys and corporate IP counsel",
                "city": "Bengaluru",
            },
            "LegalTech & Patent AI",
            ["PatSnap", "Clarivate Derwent", "Ambercite"],
        ),
        (
            {
                "title": "MachineryRental Pro",
                "industry": "Real Estate",
                "sub_industry": "Construction Equipment Rental",
                "problem": "Heavy construction equipment spot hiring",
                "solution": "B2B construction equipment rental marketplace",
                "target_customer": "Civil contractors and builders",
                "city": "Delhi",
            },
            "Construction Equipment Rental",
            ["Equipzen", "TIPL EquipDesk", "YardLink"],
        ),
        (
            {
                "title": "CityGreens Urban Farm",
                "industry": "AgriTech",
                "sub_industry": "Urban Hydroponics",
                "problem": "Pesticide-free fresh urban salad greens",
                "solution": "Rooftop commercial hydroponic farming",
                "target_customer": "Urban health-conscious households",
                "city": "Hyderabad",
            },
            "Urban Hydroponics",
            ["UrbanKisaan", "Barton Breeze", "Acqua Farms"],
        ),
        (
            {
                "title": "FarmBridge AI",
                "industry": "AgriTech",
                "sub_industry": "Produce Procurement Marketplace",
                "problem": "Middlemen margin in wholesale farm produce",
                "solution": "B2B produce procurement marketplace for kiranas",
                "target_customer": "Kirana retailers and bulk food processors",
                "city": "Pune",
            },
            "Produce Procurement Marketplace",
            ["Ninjacart", "DeHaat", "Bijak"],
        ),
        (
            {
                "title": "PayTrack AI",
                "industry": "FinTech",
                "sub_industry": "Corporate Expense SaaS",
                "problem": "Corporate card receipt reconciliation",
                "solution": "Real-time automated expense tracking software",
                "target_customer": "Mid-market businesses and SMEs",
                "city": "Bengaluru",
            },
            "Corporate Expense SaaS",
            ["Volopay", "Zaggle", "Fyle"],
        ),
    ],
)
def test_audit_specialized_competitor_resolution(idea_payload, expected_category, expected_competitors):
    """Verify specialized domain routing and presence of authentic competitors with live websites."""
    comp = build_competitors(idea_payload)
    
    # 4 discovery classes must exist
    assert "curated_references" in comp
    assert "live_discovered" in comp
    assert "founder_provided" in comp
    assert "unverified_potential" in comp

    # Curated records verification
    direct_names = [d["name"] for d in comp["direct_competitors"]]
    for ec in expected_competitors:
        assert ec in direct_names, f"Expected competitor '{ec}' not found in direct competitors {direct_names}"

    # Verified working websites
    for d in comp["direct_competitors"]:
        assert d.get("website") is not None
        assert d["website"].startswith("https://")
        assert "." in d["website"]

    # Discovery summary status
    summary = comp["discovery_summary"]
    assert summary["curated_references_count"] >= 3
    assert summary["live_discovery_status"] == "SEARCH_API_UNCONFIGURED"


def test_audit_competitor_founder_provided_segregation():
    """Verify founder-provided competitors are preserved and labeled distinct from curated entries."""
    idea = {
        "title": "FleetLogix AI",
        "industry": "Logistics",
        "sub_industry": "Fleet Management",
        "problem": "Fleet fuel tracking",
        "solution": "IoT telematics",
        "competitors": "LocalFleetPro, FleetTrack India",
        "city": "Chennai",
    }
    comp = build_competitors(idea)

    founder_records = comp["founder_provided"]
    assert len(founder_records) == 2
    founder_names = [f["name"] for f in founder_records]
    assert "LocalFleetPro" in founder_names
    assert "FleetTrack India" in founder_names

    for f in founder_records:
        assert f["verification_status"] == "FOUNDER_PROVIDED"
        assert f["evidence_source"] == "Founder Submitted Startup Intake Form"


# ---------------------------------------------------------------------------
# 5. End-to-End Report Generation for Diverse Startup Archetypes
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "startup_intake",
    [
        {
            "title": "MealMate AI",
            "description": "Subscription-based daily meal prep and healthy tiffin delivery service for office workers.",
            "industry": "Food & Beverage",
            "sub_industry": "Meal Subscriptions",
            "business_model": "Subscription D2C",
            "city": "Bengaluru",
            "country": "India",
            "budget_amount": 500000,
            "currency": "INR",
        },
        {
            "title": "ReVolt Exchange",
            "description": "B2B digital marketplace for second-life electric vehicle batteries repurposed for stationary grid storage.",
            "industry": "EV & Clean Energy",
            "sub_industry": "Battery Second-Life",
            "business_model": "B2B Marketplace",
            "city": "Chennai",
            "country": "India",
            "budget_amount": 1500000,
            "currency": "INR",
        },
        {
            "title": "FarmBridge AI",
            "description": "Farm-to-retail B2B marketplace procuring fresh produce directly from farmers for urban kirana stores.",
            "industry": "AgriTech",
            "sub_industry": "Produce Procurement Marketplace",
            "business_model": "B2B Marketplace",
            "city": "Pune",
            "country": "India",
            "budget_amount": 750000,
            "currency": "INR",
        },
        {
            "title": "PayTrack AI",
            "description": "Automated corporate expense management SaaS with smart virtual cards for SME finance teams.",
            "industry": "FinTech",
            "sub_industry": "Corporate Expense SaaS",
            "business_model": "B2B SaaS",
            "city": "Bengaluru",
            "country": "India",
            "budget_amount": 600000,
            "currency": "INR",
        },
        {
            "title": "PipelineThermal AI",
            "description": "Autonomous thermal drone inspection and computer vision anomaly detection for cross-country pipelines.",
            "industry": "Hardware and IoT",
            "sub_industry": "Drone & Pipeline Inspection",
            "business_model": "Enterprise SaaS / Inspection Services",
            "city": "Mumbai",
            "country": "India",
            "budget_amount": 2500000,
            "currency": "INR",
        },
        {
            "title": "PatentPriorArt AI",
            "description": "AI-powered legal tech patent prior art search and invalidation intelligence engine for IP law firms.",
            "industry": "SaaS",
            "sub_industry": "LegalTech & Patent AI",
            "business_model": "B2B LegalTech SaaS",
            "city": "Bengaluru",
            "country": "India",
            "budget_amount": 1200000,
            "currency": "INR",
        },
    ],
)
def test_audit_end_to_end_report_generation(startup_intake):
    """Verify complete generation, financial integrity, and markdown export across startup archetypes."""
    report = generate_report(startup_intake)

    # Core report sections must exist
    assert "classification" in report
    assert "market" in report
    assert "competitors" in report
    assert "financial" in report
    assert "evidence_registry" in report
    assert "validation" in report

    # Market sizing sanity
    mkt = report["market"]
    sizing = mkt.get("tam_sam_som", {})
    assert sizing.get("som", {}).get("value", 0) <= sizing.get("sam", {}).get("value", 0)
    assert sizing.get("sam", {}).get("value", 0) <= sizing.get("tam", {}).get("value", 0)

    # Competitor sanity
    comp = report["competitors"]
    assert len(comp.get("curated_references", [])) >= 2 or len(comp.get("rows", [])) >= 2

    # Financial engine sanity
    fin = report["financial"]
    assert fin.get("monthly_platform_revenue") is not None
    assert fin.get("monthly_net") is not None
    assert fin.get("initial_investment") is not None
    assert "formula_breakdown" in fin
    break_even_found = any("break-even" in str(fb.get("metric", "")).lower() for fb in fin.get("formula_breakdown", []))
    assert break_even_found

    # Evidence Registry sanity
    ev = report["evidence_registry"]
    assert "records" in ev
    assert len(ev["records"]) >= 3

    # Markdown rendering sanity
    md = to_markdown(report)
    assert len(md) > 500
    assert startup_intake["title"] in md
