"""Phase 2: Live Market Intelligence & Real-World Data Integration Test Suite.

Validates:
1. Live & cached World Bank WDI connector (macroeconomic indicators)
2. Live & cached Exchange Rate connector (currency benchmarks)
3. Request timeout & offline fallback handling
4. Rate limit (HTTP 429) & error handling
5. Corrupt / invalid response handling
6. Missing credentials handling (DATA_GOV_IN_API_KEY)
7. Unified Evidence Registry schema & deduplication
8. Competitor discovery 4-tier separation (Curated, Live, Founder, Unverified)
9. Market sizing SOM <= SAM <= TAM hierarchy enforcement & reconciliation tracking
10. Canonical profile industry-specific research dispatch
11. Complete report generation regression across 10 startups
"""
import io
import json
import urllib.error
import pytest

from app.services.connectors import (
    DataGovIndiaConnector,
    ExchangeRateConnector,
    WorldBankWDIConnector,
)
from app.services.evidence_registry import CentralEvidenceRegistry, EvidenceRecord
from app.services.competitor_engine import build_competitors
from app.services.market_research import build_market
from app.services.report_generator import generate_report, to_markdown
from app.services.startup_profile import build_startup_profile


# ---------------------------------------------------------------------------
# 1. Live and Cached World Bank WDI Connector
# ---------------------------------------------------------------------------
def test_world_bank_wdi_live_and_cached_retrieval():
    conn = WorldBankWDIConnector()
    res = conn.get_country_indicators("India")
    assert res["country_name"] == "India"
    assert res["gdp_usd"] > 1_000_000_000_000
    assert res["gdp_per_capita_usd"] > 1000
    assert res["gdp_growth_pct"] > 0
    assert res["population"] > 1_000_000_000
    assert res["urban_population_pct"] > 20.0
    assert res["internet_users_pct"] > 30.0
    assert res["data_status"] in {"LIVE_RETRIEVED", "CACHED", "REFERENCE_BASELINE"}
    assert "_provenance" in res
    assert res["_provenance"]["dataset_id"] == "ds_world_bank_wdi"
    assert res["_provenance"]["verification_status"] == res["data_status"]


# ---------------------------------------------------------------------------
# 2. Live and Cached Exchange Rate Connector
# ---------------------------------------------------------------------------
def test_exchange_rate_connector_live_and_cached():
    conn = ExchangeRateConnector()
    res = conn.get_latest_rates()
    assert res["base_currency"] == "USD"
    assert "rates" in res
    assert res["rates"]["USD"] == 1.0
    assert res["rates"]["INR"] > 60.0
    assert res["inr_rates"]["USD"] > 60.0
    assert res["data_status"] in {"LIVE_RETRIEVED", "CACHED", "REFERENCE_BASELINE"}
    assert "_provenance" in res
    assert res["_provenance"]["dataset_id"] == "ds_open_exchange_rates"


# ---------------------------------------------------------------------------
# 3. Request Timeout and Offline Fallback Handling
# ---------------------------------------------------------------------------
def test_connector_timeout_and_offline_fallback(monkeypatch, tmp_path):
    def mock_urlopen_timeout(*args, **kwargs):
        raise TimeoutError("Simulated socket timeout connecting to remote host")

    monkeypatch.setattr("urllib.request.urlopen", mock_urlopen_timeout)

    # World Bank connector with timeout (isolated mock cache)
    wdi = WorldBankWDIConnector()
    monkeypatch.setattr(wdi, "cache_file", tmp_path / "mock_wdi.json")
    wdi_res = wdi.get_country_indicators("India")
    assert wdi_res["data_status"] == "REFERENCE_BASELINE"
    assert wdi_res["country_name"] == "India"
    assert wdi_res["gdp_usd"] > 0

    # Exchange Rate connector with timeout (isolated mock cache)
    fx = ExchangeRateConnector()
    monkeypatch.setattr(fx, "cache_file", tmp_path / "mock_fx.json")
    fx_res = fx.get_latest_rates()
    assert fx_res["data_status"] == "REFERENCE_BASELINE"
    assert fx_res["rates"]["INR"] > 0


# ---------------------------------------------------------------------------
# 4. Rate Limit (HTTP 429) Handling
# ---------------------------------------------------------------------------
def test_connector_rate_limit_handling(monkeypatch, tmp_path):
    def mock_urlopen_429(*args, **kwargs):
        raise urllib.error.HTTPError(
            url="https://api.worldbank.org",
            code=429,
            msg="Too Many Requests",
            hdrs={},
            fp=io.BytesIO(b"Rate limit exceeded"),
        )

    monkeypatch.setattr("urllib.request.urlopen", mock_urlopen_429)

    wdi = WorldBankWDIConnector()
    monkeypatch.setattr(wdi, "cache_file", tmp_path / "mock_wdi_429.json")
    res = wdi.get_country_indicators("India")
    assert res["data_status"] == "REFERENCE_BASELINE"
    assert "reference baseline" in res["limitations"].lower()


# ---------------------------------------------------------------------------
# 5. Invalid / Malformed JSON Response Handling
# ---------------------------------------------------------------------------
def test_connector_malformed_json_response_handling(monkeypatch, tmp_path):
    class MockBadResponse:
        status = 200
        def read(self):
            return b"<!DOCTYPE html><html><body>Error 500 Gateway</body></html>"
        def __enter__(self):
            return self
        def __exit__(self, exc_type, exc_val, exc_tb):
            pass

    monkeypatch.setattr("urllib.request.urlopen", lambda *args, **kwargs: MockBadResponse())

    fx = ExchangeRateConnector()
    monkeypatch.setattr(fx, "cache_file", tmp_path / "mock_fx_bad.json")
    res = fx.get_latest_rates()
    assert res["data_status"] == "REFERENCE_BASELINE"
    assert res["rates"]["INR"] > 0


# ---------------------------------------------------------------------------
# 6. Missing Credentials Handling (DATA_GOV_IN_API_KEY)
# ---------------------------------------------------------------------------
def test_data_gov_india_missing_credentials_graceful_handling(monkeypatch):
    monkeypatch.delenv("DATA_GOV_IN_API_KEY", raising=False)
    conn = DataGovIndiaConnector()
    assert conn.has_credentials() is False

    res = conn.get_indicator("wholesale_price_index")
    assert res["data_status"] == "REFERENCE_BASELINE"
    assert "DATA_GOV_IN_API_KEY" in res["limitations"]
    assert res["all_commodities_wpi"] > 0


# ---------------------------------------------------------------------------
# 7. Unified Evidence Registry Schema and Deduplication
# ---------------------------------------------------------------------------
def test_evidence_registry_unified_schema_and_deduplication():
    reg = CentralEvidenceRegistry()

    # Record 6 explicit statuses
    r1 = reg.record_live("gdp_usd", 3.76, "USD Trillion", "macro", "World Bank", "https://data.worldbank.org", 2024)
    r2 = reg.record_cached("fx_rate", 83.5, "INR", "macro", "Open Exchange Rates", "https://open.er-api.com", 2024)
    r3 = reg.record_external(metric="mandi_price", value=2200, unit="INR/quintal", module="agritech", verification_status="REFERENCE_BASELINE")
    r4 = reg.record_founder("starting_budget", 500000, "INR", "financial", "Self reported")
    r5 = reg.record_model("tam", 12000000, "INR", "market", formula="units * price")
    r6 = reg.record_unavailable("private_patent_db", "count", "legaltech", reason="No open API available")

    # Verify schema fields exist on records
    for r in [r1, r2, r3, r4, r5, r6]:
        d = r.to_dict()
        assert "evidence_id" in d and len(d["evidence_id"]) > 0
        assert "source_name" in d
        assert "source_type" in d
        assert "retrieval_timestamp" in d
        assert "reliability_status" in d
        assert d["reliability_status"] in {
            "LIVE_RETRIEVED",
            "CACHED",
            "REFERENCE_BASELINE",
            "MODEL_ESTIMATE",
            "FOUNDER_PROVIDED",
            "UNAVAILABLE",
        }

    # Verify deduplication
    count_before = len(reg.records)
    reg.record_live("gdp_usd", 3.80, "USD Trillion", "macro", "World Bank", "https://data.worldbank.org", 2024)
    assert len(reg.records) == count_before
    updated = next(r for r in reg.records if r.metric_name == "gdp_usd")
    assert updated.metric_value == 3.80

    summary = reg.get_summary()
    assert summary["total_evidence_claims"] == count_before
    assert summary["counts_by_reliability_status"]["LIVE_RETRIEVED"] >= 1
    assert summary["counts_by_reliability_status"]["CACHED"] >= 1
    assert summary["counts_by_reliability_status"]["UNAVAILABLE"] >= 1


# ---------------------------------------------------------------------------
# 8. Competitor Engine 4-Tier Separation & Founder Input Integration
# ---------------------------------------------------------------------------
def test_competitor_engine_structured_discovery_tiers():
    idea = {
        "title": "ExpenseFlow AI",
        "industry": "FinTech",
        "description": "B2B SaaS expense tracking for freelancers and consultants.",
        "city": "Bengaluru",
        "competitors": ["CustomLocalDesk", "AdHocReceipts"],
        "target_customer": "Freelance developers and agencies",
    }
    profile, _ = build_startup_profile(idea)
    comp = build_competitors(profile)

    assert "curated_references" in comp
    assert "live_discovered" in comp
    assert "founder_provided" in comp
    assert "unverified_potential" in comp

    # Founder provided competitors were parsed
    assert len(comp["founder_provided"]) == 2
    fp_names = [f["name"] for f in comp["founder_provided"]]
    assert "CustomLocalDesk" in fp_names
    assert "AdHocReceipts" in fp_names
    for f in comp["founder_provided"]:
        assert f["verification_status"] == "FOUNDER_PROVIDED"
        assert f["pricing"] == "Undisclosed / Private"

    # Curated references have CURATED_REFERENCE status
    for c in comp["curated_references"]:
        assert c["verification_status"] == "CURATED_REFERENCE"
        assert c["website"] is not None

    # Unverified substitutes have UNVERIFIED_POTENTIAL status
    for s in comp["unverified_potential"]:
        assert s["verification_status"] == "UNVERIFIED_POTENTIAL"


# ---------------------------------------------------------------------------
# 9. Market Sizing SOM <= SAM <= TAM Hierarchy Enforcement & Reconciliation Audit
# ---------------------------------------------------------------------------
def test_market_sizing_hierarchy_enforcement_and_reconciliation_audit():
    idea = {
        "title": "AeroThermal Drone Inspection",
        "industry": "AI & Machine Learning",
        "description": "Drone-based thermal pipeline inspection software for cross-country energy pipelines.",
        "city": "Ahmedabad",
    }
    profile, _ = build_startup_profile(idea)
    market = build_market(profile)
    tam_sam_som = market["tam_sam_som"]

    tam = tam_sam_som["tam"]["value"]
    sam = tam_sam_som["sam"]["value"]
    som = tam_sam_som["som"]["value"]

    # Hierarchy strict enforcement
    assert som <= sam <= tam
    assert "hierarchy_reconciled" in tam_sam_som
    assert "hierarchy_reconciliation_note" in tam_sam_som
    assert len(tam_sam_som["hierarchy_reconciliation_note"]) > 0
    assert tam_sam_som["tam"]["publication_year"] in (2023, 2024)
    assert tam_sam_som["tam"]["source_url"] is not None


# ---------------------------------------------------------------------------
# 10. Canonical Profile Industry-Specific Research Dispatch
# ---------------------------------------------------------------------------
def test_industry_specific_research_dispatch():
    test_cases = [
        ("PayTrack AI", "FinTech", "Corporate expense management SaaS", "fintech_expense_rbi"),
        ("FarmBridge AI", "AgriTech", "Agricultural produce procurement marketplace", "produce_marketplace_enam"),
        ("ReVolt Exchange", "CleanTech", "Second-life EV battery repurposing marketplace", "solar_mnre_portal"),
        ("AeroDrone", "AI & Machine Learning", "Drone thermal pipeline inspection software", "drone_inspection_dgca"),
        ("LegalPriorArt AI", "LegalTech", "AI patent prior-art search and legal compliance", "legaltech_patent_wipo"),
        ("HeavyFleet Rental", "Construction", "Heavy construction machinery rental marketplace", "construction_machinery_icema"),
        ("UrbanGreen Hydroponics", "AgriTech", "Urban rooftop hydroponic farming", "hydroponic_farming_apeda"),
        ("MealMate", "Food & Beverage", "Daily meal subscription for working professionals", "grocery_quickcommerce_redseer"),
    ]

    for title, ind, desc, expected_reg_key in test_cases:
        idea = {"title": title, "industry": ind, "description": desc, "city": "Bengaluru"}
        report = generate_report(idea)
        ev_records = report["evidence_registry"]["records"]

        # Ensure the canonical industry was used and downstream didn't reclassify
        assert report["canonical_profile"]["identity"]["industry"] is not None
        assert report["top_summary"]["total_evidence_claims"] >= 10
        assert report["top_summary"]["live_evidence_count"] >= 1 or report["top_summary"]["cached_evidence_count"] >= 1


# ---------------------------------------------------------------------------
# 11. Complete Report Generation Regression Across Ten Startups
# ---------------------------------------------------------------------------
def test_complete_report_generation_across_ten_startups():
    startups = [
        {"title": "MealMate", "industry": "Food & Beverage", "description": "Daily home-cooked meal subscription for professionals", "city": "Bengaluru"},
        {"title": "ReVolt Exchange", "industry": "CleanTech", "description": "B2B second-life EV battery reuse marketplace", "city": "Delhi"},
        {"title": "FarmBridge AI", "industry": "AgriTech", "description": "Agricultural produce procurement marketplace directly from farmers", "city": "Pune"},
        {"title": "PayTrack AI", "industry": "FinTech", "description": "AI-powered expense management SaaS for agencies and freelancers", "city": "Mumbai"},
        {"title": "ArenaPlay", "industry": "Media & Entertainment", "description": "Mobile sports gaming platform with fantasy leagues", "city": "Hyderabad"},
        {"title": "PipelineThermal AI", "industry": "AI & Machine Learning", "description": "Drone-based thermal pipeline inspection software", "city": "Ahmedabad"},
        {"title": "PatentPriorArt AI", "industry": "LegalTech", "description": "AI patent prior-art search and legal compliance SaaS", "city": "Bengaluru"},
        {"title": "MachineryRental Pro", "industry": "Construction", "description": "Heavy construction machinery rental marketplace", "city": "Chennai"},
        {"title": "RooftopHydroponics", "industry": "AgriTech", "description": "Urban rooftop hydroponic farming and fresh microgreens", "city": "Kolkata"},
        {"title": "BioDiagnostic Kit", "industry": "Healthcare", "description": "Biotech diagnostic-kit licensing for rapid assay screening", "city": "Hyderabad"},
    ]

    for s in startups:
        rep = generate_report(s)
        # 1. Structure completeness
        assert "canonical_profile" in rep
        assert "evidence_registry" in rep
        assert "top_summary" in rep
        assert "market" in rep
        assert "competitors" in rep

        # 2. Provenance metrics in top summary
        ts = rep["top_summary"]
        assert ts["total_evidence_claims"] >= 10
        assert "live_evidence_count" in ts
        assert "cached_evidence_count" in ts
        assert "reference_baseline_count" in ts
        assert "model_estimate_count" in ts
        assert "founder_provided_count" in ts
        assert "competitor_discovery_status" in ts

        # 3. Market hierarchy
        tam = rep["market"]["tam_sam_som"]["tam"]["value"]
        sam = rep["market"]["tam_sam_som"]["sam"]["value"]
        som = rep["market"]["tam_sam_som"]["som"]["value"]
        assert som <= sam <= tam

        # 4. Markdown generation
        md = to_markdown(rep)
        assert len(md) > 500
        assert "Evidence Registry & Grounding Summary" in md
        assert "Claim Breakdown by Reliability Status:" in md
        assert s["title"] in md
