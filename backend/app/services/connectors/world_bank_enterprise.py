"""World Bank Enterprise Surveys Connector for FounderForge AI 2.0.

Provides empirical business operational conditions and obstacles:
- Access to finance constraints (% of firms constrained)
- Electrical and infrastructure reliability (monthly outage frequency)
- Inadequately educated workforce obstacles (% identifying skill gap)
- Regulatory, tax, and licensing compliance burdens
- Competition from informal/unregistered operators

License: Creative Commons Attribution 4.0 (CC BY 4.0) Open Data.
"""
from typing import Any
from app.services.connectors.base_connector import BaseDatasetConnector

ENTERPRISE_SURVEYS_BASELINE = {
    "India": {
        "access_to_finance_obstacle_pct": 14.8,
        "firms_with_bank_credit_pct": 21.2,
        "monthly_electrical_outages": 3.4,
        "loss_due_to_power_outages_pct_sales": 1.9,
        "inadequate_workforce_obstacle_pct": 10.4,
        "tax_rates_as_major_obstacle_pct": 18.2,
        "informal_competition_obstacle_pct": 24.6,
        "customs_and_trade_obstacle_pct": 11.5,
        "overall_business_environment_friction_score": 38.5,  # 0 (no friction) to 100 (extreme friction)
        "survey_year": 2022,
        "sample_size_firms": 9281,
    },
    "United States": {
        "access_to_finance_obstacle_pct": 8.2,
        "firms_with_bank_credit_pct": 52.4,
        "monthly_electrical_outages": 0.1,
        "loss_due_to_power_outages_pct_sales": 0.1,
        "inadequate_workforce_obstacle_pct": 22.8,
        "tax_rates_as_major_obstacle_pct": 15.6,
        "informal_competition_obstacle_pct": 7.4,
        "customs_and_trade_obstacle_pct": 4.2,
        "overall_business_environment_friction_score": 18.2,
        "survey_year": 2022,
        "sample_size_firms": 4500,
    },
    "United Kingdom": {
        "access_to_finance_obstacle_pct": 9.5,
        "firms_with_bank_credit_pct": 48.1,
        "monthly_electrical_outages": 0.2,
        "loss_due_to_power_outages_pct_sales": 0.1,
        "inadequate_workforce_obstacle_pct": 19.1,
        "tax_rates_as_major_obstacle_pct": 17.0,
        "informal_competition_obstacle_pct": 8.6,
        "customs_and_trade_obstacle_pct": 14.5,
        "overall_business_environment_friction_score": 21.0,
        "survey_year": 2022,
        "sample_size_firms": 3800,
    },
}


class WorldBankEnterpriseSurveysConnector(BaseDatasetConnector):
    """Connector for World Bank Enterprise Surveys."""

    def __init__(self):
        super().__init__(
            dataset_id="ds_world_bank_enterprise",
            name="World Bank Enterprise Surveys",
            organization="World Bank Group",
            source_url="https://www.enterprisesurveys.org/",
            license_name="Creative Commons Attribution 4.0 (CC BY 4.0)",
            commercial_usage="Allowed with attribution",
            cache_ttl_hours=72,
        )

    def get_country_obstacles(self, country: str = "India") -> dict[str, Any]:
        """Returns business obstacles and operational friction indicators."""
        country_norm = country.strip().lower()
        key = "India"
        if "united kingdom" in country_norm or "uk" in country_norm or "london" in country_norm:
            key = "United Kingdom"
        elif "united states" in country_norm or "usa" in country_norm or "us" in country_norm:
            key = "United States"

        cached = self._get_cached_data()
        if cached and key in cached:
            return self.annotate(cached[key], "REFERENCE_BASELINE", "Cached reference survey table; this connector does not currently retrieve a live survey extract.", cached[key].get("survey_year"))

        data = ENTERPRISE_SURVEYS_BASELINE.get(key, ENTERPRISE_SURVEYS_BASELINE["India"])
        all_data = cached or ENTERPRISE_SURVEYS_BASELINE.copy()
        all_data[key] = data
        self._save_cache(all_data)
        return self.annotate(data, "REFERENCE_BASELINE", "Reference survey table embedded with the application; not a live retrieval.", data.get("survey_year"))

    def fetch_data(self) -> dict[str, Any]:
        """Returns all enterprise survey records."""
        cached = self._get_cached_data()
        return cached if cached else ENTERPRISE_SURVEYS_BASELINE
