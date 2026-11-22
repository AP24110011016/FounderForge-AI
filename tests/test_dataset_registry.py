"""Tests for Central Dataset Registry and 7 External Data Connectors in FounderForge AI 2.0."""
import pytest
from app.services.dataset_registry import dataset_registry, DATASET_REGISTRY_CATALOG
from app.services.connectors import (
    WorldBankWDIConnector,
    WorldBankEnterpriseSurveysConnector,
    OECDStartupsConnector,
    OECDInnovationConnector,
    GEMConnector,
    IndiaStartupConnector,
    StartupOutcomesConnector,
)


def test_registry_contains_all_seven_sources():
    datasets = dataset_registry.list_datasets()
    assert len(datasets) == 7

    ids = [d["id"] for d in datasets]
    assert "ds_world_bank_wdi" in ids
    assert "ds_world_bank_enterprise" in ids
    assert "ds_oecd_startups" in ids
    assert "ds_oecd_innovation" in ids
    assert "ds_gem_consortium" in ids
    assert "ds_india_startup_ecosystem" in ids
    assert "ds_startup_outcomes" in ids


def test_registry_metadata_integrity():
    for ds in DATASET_REGISTRY_CATALOG:
        assert ds["name"]
        assert ds["source_organization"]
        assert ds["source_url"].startswith("http")
        assert ds["license"]
        assert ds["commercial_usage"]
        assert ds["total_records"] > 0
        assert ds["data_quality_score"] >= 95.0
        # Registry presence is not proof of a live retrieval.  Static sources
        # are intentionally labeled as reference baselines.
        assert ds["sync_status"] in {"SYNCED", "REFERENCE_BASELINE", "CACHED", "UNAVAILABLE", "FAILED"}
        assert "fields" in ds["schema_definition"]


def test_world_bank_wdi_connector():
    conn = WorldBankWDIConnector()
    india = conn.get_country_indicators("India")
    assert india["country_name"] == "India"
    assert india["gdp_usd"] > 1_000_000_000_000
    assert india["gdp_growth_pct"] > 0
    assert india["internet_users_pct"] > 40.0

    usa = conn.get_country_indicators("USA")
    assert usa["country_name"] == "United States"
    assert usa["gdp_per_capita_usd"] > 50000


def test_world_bank_enterprise_surveys_connector():
    conn = WorldBankEnterpriseSurveysConnector()
    obstacles = conn.get_country_obstacles("India")
    assert obstacles["access_to_finance_obstacle_pct"] > 0
    assert obstacles["sample_size_firms"] >= 1000
    assert obstacles["monthly_electrical_outages"] >= 0


def test_oecd_startups_connector():
    conn = OECDStartupsConnector()
    saas_bench = conn.get_industry_survival_benchmark("SaaS")
    assert saas_bench["survival_rate_3_year_pct"] > 50.0
    assert saas_bench["vc_funding_intensity"] == "High"

    food_bench = conn.get_industry_survival_benchmark("FoodTech")
    assert food_bench["survival_rate_3_year_pct"] < 50.0


def test_oecd_innovation_connector():
    conn = OECDInnovationConnector()
    inno = conn.get_industry_innovation_profile("SaaS")
    assert inno["rd_intensity_pct"] > 10.0
    assert inno["tech_adoption_index"] > 80.0


def test_gem_connector():
    conn = GEMConnector()
    gem_ind = conn.get_country_ecosystem_context("India")
    assert gem_ind["tea_rate_pct"] > 10.0
    assert gem_ind["perceived_opportunity_pct"] > 50.0


def test_india_startup_connector():
    conn = IndiaStartupConnector()
    funding = conn.get_sector_funding_benchmark("SaaS")
    assert funding["median_seed_inr"] >= 5000000

    state = conn.get_state_ecosystem_rank("Karnataka")
    assert state["density_rank"] == 1
    assert state["policy_grade"] == "Top Performer"


def test_startup_outcomes_connector():
    conn = StartupOutcomesConnector()
    stats = conn.get_outcome_statistics()
    assert stats["total_records"] > 1000
    assert 0.40 <= stats["resolved_cohort_success_rate"] <= 0.65

    patterns = conn.get_top_failure_patterns()
    assert len(patterns) >= 4
    assert any("Cash Exhaustion" in p["pattern"] for p in patterns)
