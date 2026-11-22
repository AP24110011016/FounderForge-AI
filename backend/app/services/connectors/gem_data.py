"""Global Entrepreneurship Monitor (GEM) Connector for FounderForge AI 2.0.

Provides empirical entrepreneurship environment and founder motivation indicators:
- Total Early-Stage Entrepreneurial Activity (TEA) %
- Perceived Opportunity and Market Potential Perception %
- Fear of Failure % (Inhibiting entrepreneurship)
- Entrepreneurial Intentions % (Forward 3-year outlook)
- National Entrepreneurship Context Index (NECI)

License: GEM Consortium Open Access Research Policy.
"""
from typing import Any
from app.services.connectors.base_connector import BaseDatasetConnector

GEM_COUNTRY_BENCHMARKS = {
    "India": {
        "country": "India",
        "tea_rate_pct": 14.4,
        "perceived_opportunity_pct": 76.5,
        "fear_of_failure_pct": 50.1,
        "entrepreneurial_intentions_pct": 24.2,
        "national_entrepreneurship_index": 6.1,  # out of 10
        "commercial_infrastructure_score": 6.4,
        "ease_of_starting_score": 6.2,
        "survey_year": 2023,
    },
    "United States": {
        "country": "United States",
        "tea_rate_pct": 18.2,
        "perceived_opportunity_pct": 62.0,
        "fear_of_failure_pct": 42.5,
        "entrepreneurial_intentions_pct": 16.5,
        "national_entrepreneurship_index": 5.8,
        "commercial_infrastructure_score": 6.8,
        "ease_of_starting_score": 7.1,
        "survey_year": 2023,
    },
    "United Kingdom": {
        "country": "United Kingdom",
        "tea_rate_pct": 11.5,
        "perceived_opportunity_pct": 45.2,
        "fear_of_failure_pct": 47.8,
        "entrepreneurial_intentions_pct": 12.8,
        "national_entrepreneurship_index": 5.0,
        "commercial_infrastructure_score": 6.5,
        "ease_of_starting_score": 6.7,
        "survey_year": 2023,
    },
    "Germany": {
        "country": "Germany",
        "tea_rate_pct": 8.4,
        "perceived_opportunity_pct": 41.5,
        "fear_of_failure_pct": 44.2,
        "entrepreneurial_intentions_pct": 9.2,
        "national_entrepreneurship_index": 5.2,
        "commercial_infrastructure_score": 7.2,
        "ease_of_starting_score": 6.0,
        "survey_year": 2023,
    },
}


class GEMConnector(BaseDatasetConnector):
    """Connector for Global Entrepreneurship Monitor (GEM) data."""

    def __init__(self):
        super().__init__(
            dataset_id="ds_gem_consortium",
            name="Global Entrepreneurship Monitor (GEM)",
            organization="Global Entrepreneurship Research Association (GERA)",
            source_url="https://www.gemconsortium.org/data",
            license_name="GEM Consortium Research Access Policy",
            commercial_usage="Allowed with attribution",
            cache_ttl_hours=72,
        )

    def get_country_ecosystem_context(self, country: str = "India") -> dict[str, Any]:
        """Returns entrepreneurial activity, opportunity perception, and ecosystem index."""
        country_norm = country.strip().lower()
        key = "India"
        if "united kingdom" in country_norm or "uk" in country_norm or "london" in country_norm:
            key = "United Kingdom"
        elif "united states" in country_norm or "usa" in country_norm or "us" in country_norm:
            key = "United States"
        elif "germany" in country_norm:
            key = "Germany"

        cached = self._get_cached_data()
        if cached and key in cached:
            return cached[key]

        data = GEM_COUNTRY_BENCHMARKS.get(key, GEM_COUNTRY_BENCHMARKS["India"])
        all_data = cached or GEM_COUNTRY_BENCHMARKS.copy()
        all_data[key] = data
        self._save_cache(all_data)
        return data

    def fetch_data(self) -> dict[str, Any]:
        """Returns full GEM dataset dictionary."""
        cached = self._get_cached_data()
        return cached if cached else GEM_COUNTRY_BENCHMARKS
