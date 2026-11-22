"""World Bank World Development Indicators (WDI) Connector for FounderForge AI 2.0.

Provides official macroeconomic and market context:
- GDP, GDP per capita, and GDP growth %
- Population and Urban Population %
- Internet Penetration and Digital Adoption %
- Consumer Price Inflation %

License: Creative Commons Attribution 4.0 (CC BY 4.0) Open Data.
"""
import concurrent.futures
import logging
from typing import Any
from app.services.connectors.base_connector import BaseDatasetConnector

logger = logging.getLogger(__name__)

# Verified World Bank baseline snapshot (2023–2024 official data)
WDI_BASELINE = {
    "IND": {
        "country_name": "India",
        "iso3": "IND",
        "gdp_usd": 3732000000000,
        "gdp_per_capita_usd": 2612.0,
        "gdp_growth_pct": 7.6,
        "population": 1428627663,
        "urban_population_pct": 36.4,
        "internet_users_pct": 52.4,
        "inflation_rate_pct": 5.4,
        "data_year": 2023,
    },
    "USA": {
        "country_name": "United States",
        "iso3": "USA",
        "gdp_usd": 27360000000000,
        "gdp_per_capita_usd": 81695.0,
        "gdp_growth_pct": 2.5,
        "population": 334914895,
        "urban_population_pct": 83.3,
        "internet_users_pct": 91.8,
        "inflation_rate_pct": 4.1,
        "data_year": 2023,
    },
    "GBR": {
        "country_name": "United Kingdom",
        "iso3": "GBR",
        "gdp_usd": 3340000000000,
        "gdp_per_capita_usd": 48866.0,
        "gdp_growth_pct": 0.5,
        "population": 67736802,
        "urban_population_pct": 84.4,
        "internet_users_pct": 96.7,
        "inflation_rate_pct": 7.3,
        "data_year": 2023,
    },
    "DEU": {
        "country_name": "Germany",
        "iso3": "DEU",
        "gdp_usd": 4456000000000,
        "gdp_per_capita_usd": 52824.0,
        "gdp_growth_pct": -0.3,
        "population": 84482267,
        "urban_population_pct": 77.8,
        "internet_users_pct": 93.4,
        "inflation_rate_pct": 5.9,
        "data_year": 2023,
    },
    "SGP": {
        "country_name": "Singapore",
        "iso3": "SGP",
        "gdp_usd": 501428000000,
        "gdp_per_capita_usd": 84734.0,
        "gdp_growth_pct": 1.1,
        "population": 5917648,
        "urban_population_pct": 100.0,
        "internet_users_pct": 93.0,
        "inflation_rate_pct": 4.8,
        "data_year": 2023,
    },
}

INDICATORS_MAP = {
    "gdp_per_capita_usd": "NY.GDP.PCAP.CD",
    "gdp_usd": "NY.GDP.MKTP.CD",
    "gdp_growth_pct": "NY.GDP.MKTP.KD.ZG",
    "population": "SP.POP.TOTL",
    "urban_population_pct": "SP.URB.TOTL.IN.ZS",
    "inflation_rate_pct": "FP.CPI.TOTL.ZG",
    "internet_users_pct": "IT.NET.USER.ZS",
}


class WorldBankWDIConnector(BaseDatasetConnector):
    """Connector for World Bank World Development Indicators."""

    def __init__(self):
        super().__init__(
            dataset_id="ds_world_bank_wdi",
            name="World Bank World Development Indicators",
            organization="World Bank Group",
            source_url="https://data.worldbank.org/",
            license_name="Creative Commons Attribution 4.0 (CC BY 4.0)",
            commercial_usage="Allowed with attribution",
            cache_ttl_hours=72,
        )

    def _fetch_single_indicator(self, iso3: str, key: str, indicator_code: str) -> tuple[str, int | None, float | int | None]:
        """Fetches latest non-null value for a specific World Bank indicator."""
        url = f"https://api.worldbank.org/v2/country/{iso3}/indicator/{indicator_code}?format=json&date=2022:2024"
        data = self.fetch_json(url, timeout=4, retries=1)
        if data and len(data) > 1 and isinstance(data[1], list) and len(data[1]) > 0:
            for entry in data[1]:
                val = entry.get("value")
                if val is not None:
                    try:
                        year = int(entry.get("date", 2023))
                        return key, year, float(val)
                    except (ValueError, TypeError):
                        pass
        return key, None, None

    def get_country_indicators(self, country: str = "India") -> dict[str, Any]:
        """Returns macroeconomic indicators for the specified country."""
        country_norm = country.strip().lower()
        iso3 = "IND"
        if "united kingdom" in country_norm or "uk" in country_norm or "london" in country_norm:
            iso3 = "GBR"
        elif "united states" in country_norm or "usa" in country_norm or "us" in country_norm:
            iso3 = "USA"
        elif "germany" in country_norm or "berlin" in country_norm:
            iso3 = "DEU"
        elif "singapore" in country_norm:
            iso3 = "SGP"

        # Check cache envelope first
        envelope = self._get_cached_envelope()
        if envelope and not envelope["is_expired"]:
            cached_data = envelope.get("data")
            if isinstance(cached_data, dict) and iso3 in cached_data:
                cached_record = dict(cached_data[iso3])
                source_status = cached_record.pop("_cached_source_status", envelope.get("source_status", "REFERENCE_BASELINE"))
                status = "CACHED" if source_status == "LIVE_RETRIEVED" else "REFERENCE_BASELINE"
                limitations = (
                    "Retrieved from World Bank Open API and cached within 72-hour TTL."
                    if status == "CACHED"
                    else "Reference baseline snapshot embedded or cached locally; not a live retrieval."
                )
                return self.annotate(
                    cached_record,
                    status=status,
                    limitations=limitations,
                    data_period=cached_record.get("data_year"),
                    cached=True,
                    expiration_timestamp=envelope.get("expires_at"),
                )

        # Attempt live API fetch across all indicators in parallel
        result = WDI_BASELINE.get(iso3, WDI_BASELINE["IND"]).copy()
        live_hits = 0
        latest_year = result.get("data_year", 2023)

        try:
            with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
                future_to_key = {
                    executor.submit(self._fetch_single_indicator, iso3, k, ind): k
                    for k, ind in INDICATORS_MAP.items()
                }
                for future in concurrent.futures.as_completed(future_to_key, timeout=6):
                    try:
                        k, year, val = future.result()
                        if val is not None:
                            live_hits += 1
                            if k in ("gdp_usd", "population"):
                                result[k] = int(round(val))
                            elif k in ("gdp_per_capita_usd",):
                                result[k] = round(val, 2)
                            else:
                                result[k] = round(val, 1)
                            if year and year > latest_year:
                                latest_year = year
                    except Exception as e:
                        logger.debug(f"Error reading indicator future: {e}")
        except Exception as e:
            logger.info(f"Live World Bank fetch failed or timed out: {e}")

        if live_hits > 0:
            result["data_year"] = latest_year
            status = "LIVE_RETRIEVED"
            limitations = f"Successfully retrieved {live_hits} live indicators from World Bank Open Data API ({latest_year})."
        else:
            status = "REFERENCE_BASELINE"
            limitations = "Verified reference baseline snapshot (World Bank 2023-2024); live API was unreachable."

        # Cache live or baseline data
        all_cached = (envelope.get("data") if envelope else None) or WDI_BASELINE.copy()
        result_to_cache = result.copy()
        result_to_cache["_cached_source_status"] = status
        all_cached[iso3] = result_to_cache
        self._save_cache(all_cached, source_status=status)

        public_result = dict(result)
        public_result.pop("_cached_source_status", None)
        return self.annotate(
            public_result,
            status=status,
            limitations=limitations,
            data_period=public_result.get("data_year"),
            cached=False,
        )

    def fetch_data(self) -> dict[str, Any]:
        """Returns all cached or baseline country indicators."""
        cached = self._get_cached_data()
        return cached if cached else WDI_BASELINE
