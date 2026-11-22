"""Connectors package for external and empirical datasets in FounderForge AI 2.0."""
from app.services.connectors.base_connector import BaseDatasetConnector
from app.services.connectors.world_bank_wdi import WorldBankWDIConnector
from app.services.connectors.world_bank_enterprise import WorldBankEnterpriseSurveysConnector
from app.services.connectors.oecd_data import OECDStartupsConnector
from app.services.connectors.oecd_innovation import OECDInnovationConnector
from app.services.connectors.gem_data import GEMConnector
from app.services.connectors.india_startup import IndiaStartupConnector
from app.services.connectors.startup_outcomes import StartupOutcomesConnector
from app.services.connectors.exchange_rates import ExchangeRateConnector
from app.services.connectors.data_gov_india import DataGovIndiaConnector

__all__ = [
    "BaseDatasetConnector",
    "WorldBankWDIConnector",
    "WorldBankEnterpriseSurveysConnector",
    "OECDStartupsConnector",
    "OECDInnovationConnector",
    "GEMConnector",
    "IndiaStartupConnector",
    "StartupOutcomesConnector",
    "ExchangeRateConnector",
    "DataGovIndiaConnector",
]
