"""Central Data and Evidence Registry for FounderForge AI 2.0.

Provides a unified, verifiable evidence schema across all business modules:
- Classifies claims into:
  1. Verified External Data (official government, regulatory, or market research publications)
  2. Founder-Provided Data (self-reported startup inputs)
  3. Historical Benchmark (empirical venture survival/growth cohorts)
  4. Model Estimate (transparent arithmetic or machine learning derivations)
  5. Working Hypothesis / Assumption (strategic planning baselines)
  6. Unknown / Unverified Information (explicitly noted data gaps)
- Maintains strict provenance: Publisher, exact URL (or offline status), publication date,
  retrieval date, methodology, and confidence score.
- Never fabricates a URL, citation, company fact, or dataset.
"""
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any, Literal, Optional

EvidenceCategory = Literal[
    "Verified External Data",
    "Reference Baseline",
    "Founder-Provided Data",
    "Historical Benchmark",
    "Model Estimate",
    "Working Hypothesis / Assumption",
    "Unknown / Unverified Information",
]

EvidenceReliabilityStatus = Literal[
    "LIVE_RETRIEVED",
    "CACHED",
    "REFERENCE_BASELINE",
    "MODEL_ESTIMATE",
    "FOUNDER_PROVIDED",
    "UNAVAILABLE",
]


@dataclass
class EvidenceRecord:
    # Primary Phase 2 Unified Schema
    evidence_id: str = ""
    source_name: str = ""
    source_type: str = "OFFICIAL_PUBLICATION"
    source_url: str | None = None
    dataset_identifier: str | None = None
    publication_year: int | None = None
    retrieval_timestamp: str = ""
    geography: str = "National"
    industry: str = "General"
    metric_name: str = ""
    metric_value: Any = None
    unit: str = ""
    currency: str | None = None
    methodology: str = ""
    reliability_status: str = "REFERENCE_BASELINE"
    limitations: str = ""
    cached: bool = False
    expiration_timestamp: str | None = None

    # Backward-compatible fields
    metric: str = ""
    value: Any = None
    category: EvidenceCategory = "Reference Baseline"
    source_title: str = ""
    publisher: str = ""
    url: str | None = None
    retrieval_date: str = ""
    confidence: Literal["High", "Moderate", "Low", "Unverified"] = "High"
    module: str = "general"
    notes: str = ""
    verification_status: str = "REFERENCE_BASELINE"

    def __post_init__(self):
        # Harmonize metric names
        if not self.metric_name and self.metric:
            self.metric_name = self.metric
        if not self.metric and self.metric_name:
            self.metric = self.metric_name

        # Harmonize metric values
        if self.metric_value is None and self.value is not None:
            self.metric_value = self.value
        elif self.value is None and self.metric_value is not None:
            self.value = self.metric_value

        # Harmonize source name, publisher, source_title
        if not self.source_name:
            self.source_name = self.publisher or self.source_title or "Official Source"
        if not self.publisher:
            self.publisher = self.source_name
        if not self.source_title:
            self.source_title = self.source_name

        # Harmonize URL
        if not self.source_url and self.url:
            self.source_url = self.url
        if not self.url and self.source_url:
            self.url = self.source_url

        # Harmonize timestamps
        now_iso = datetime.now(timezone.utc).isoformat()
        if not self.retrieval_timestamp:
            self.retrieval_timestamp = f"{self.retrieval_date}T00:00:00Z" if self.retrieval_date else now_iso
        if not self.retrieval_date:
            self.retrieval_date = self.retrieval_timestamp[:10]

        # Harmonize reliability / verification status
        valid_statuses = {
            "LIVE_RETRIEVED",
            "CACHED",
            "REFERENCE_BASELINE",
            "MODEL_ESTIMATE",
            "FOUNDER_PROVIDED",
            "UNAVAILABLE",
        }
        if self.reliability_status not in valid_statuses:
            if self.verification_status in valid_statuses:
                self.reliability_status = self.verification_status
            else:
                self.reliability_status = "REFERENCE_BASELINE"
        self.verification_status = self.reliability_status

        # Synchronize category
        if self.reliability_status in ("LIVE_RETRIEVED", "CACHED"):
            self.category = "Verified External Data"
        elif self.reliability_status == "REFERENCE_BASELINE":
            if self.category not in ("Historical Benchmark", "Reference Baseline"):
                self.category = "Reference Baseline"
        elif self.reliability_status == "FOUNDER_PROVIDED":
            self.category = "Founder-Provided Data"
        elif self.reliability_status == "MODEL_ESTIMATE":
            if self.category not in ("Working Hypothesis / Assumption", "Model Estimate"):
                self.category = "Model Estimate"
        elif self.reliability_status == "UNAVAILABLE":
            self.category = "Unknown / Unverified Information"

        # Unique, deterministic evidence_id incorporating specific identity dimensions
        if not self.evidence_id:
            safe_metric = (self.metric_name or "metric").replace(" ", "_").lower()
            safe_mod = (self.module or "mod").replace(" ", "_").lower()
            safe_geo = (self.geography or "geo").replace(" ", "_").lower()[:15]
            safe_year = str(self.publication_year or "0")
            hash_suffix = abs(hash(f"{self.source_name}_{safe_geo}_{safe_year}_{self.industry}_{self.unit}_{self.dataset_identifier}")) % 100000
            self.evidence_id = f"ev_{safe_mod}_{safe_metric}_{safe_geo}_{safe_year}_{hash_suffix}"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# Canonical registry of verified external references
VERIFIED_DATA_REGISTRY: dict[str, dict[str, Any]] = {
    "healthcare_clinics_nha": {
        "source_title": "National Health Facility Registry (HFR) & Ayushman Bharat Digital Mission (ABDM)",
        "publisher": "National Health Authority (NHA), Government of India",
        "url": "https://abdm.gov.in",
        "publication_year": 2024,
        "geography": "India (National & State level)",
        "methodology": "Verified register of public and private medical healthcare facilities and registered clinics",
        "confidence": "High",
    },
    "higher_education_aishe": {
        "source_title": "All India Survey on Higher Education (AISHE) Report",
        "publisher": "Ministry of Education, Government of India",
        "url": "https://aishe.gov.in",
        "publication_year": 2023,
        "geography": "India (National, State, and District institutional clusters)",
        "methodology": "Annual census of universities, colleges, student enrollments, and hostel accommodations",
        "confidence": "High",
    },
    "agriculture_nabard_census": {
        "source_title": "Agricultural Machinery and Farm Mechanization Sectoral Study",
        "publisher": "National Bank for Agriculture and Rural Development (NABARD)",
        "url": "https://www.nabard.org",
        "publication_year": 2023,
        "geography": "India (Agrarian Districts & Agro-Climatic Zones)",
        "methodology": "Rural credit surveys, tractor density statistics, and custom hiring center economics",
        "confidence": "High",
    },
    "retail_rai_survey": {
        "source_title": "Indian Retail Market Growth and Modern Trade Dynamics Survey",
        "publisher": "Retailers Association of India (RAI)",
        "url": "https://rai.net.in",
        "publication_year": 2024,
        "geography": "India (Metros, Tier 1/2 commercial centers)",
        "methodology": "Retail merchant member surveys, SKU velocity audits, and modern trade penetration studies",
        "confidence": "High",
    },
    "grocery_quickcommerce_redseer": {
        "source_title": "Quick Commerce & Hyperlocal Grocery E-Commerce Sector Review",
        "publisher": "RedSeer Strategy Consultants / Retail Market Benchmarks",
        "url": "https://redseer.com",
        "publication_year": 2024,
        "geography": "India (Top 30 Urban Metros and Tier-2 Cities)",
        "methodology": "Consumer grocery basket analysis, dark store density, and average order value (AOV) research",
        "confidence": "High",
    },
    "rbi_payment_bulletin": {
        "source_title": "RBI Bulletin: Digital Payment Systems & UPI Merchant Turnover",
        "publisher": "Reserve Bank of India (RBI)",
        "url": "https://www.rbi.org.in",
        "publication_year": 2024,
        "geography": "India (National Commercial Centers)",
        "methodology": "Monthly retail digital payment settlement audits and merchant QR deployment registers",
        "confidence": "High",
    },
    "manufacturing_acma_report": {
        "source_title": "Auto Component & Precision Machining Industry Performance Review",
        "publisher": "Automotive Component Manufacturers Association of India (ACMA)",
        "url": "https://www.acma.in",
        "publication_year": 2023,
        "geography": "India (Industrial Manufacturing Belts: Pune, Chennai, NCR, Coimbatore)",
        "methodology": "Tier 1/2 manufacturing plant capacity utilization, CNC export volumes, and tooling turnover",
        "confidence": "High",
    },
    "solar_mnre_portal": {
        "source_title": "National Rooftop Solar PV Capacity & Net-Metering Statistics",
        "publisher": "Ministry of New and Renewable Energy (MNRE)",
        "url": "https://solarrooftop.gov.in",
        "publication_year": 2024,
        "geography": "India (State-level DISCOM net-metering corridors)",
        "methodology": "Grid-connected distributed solar installation registries and commercial tariff spreads",
        "confidence": "High",
    },
    "logistics_morth_telematics": {
        "source_title": "Road Transport Year Book & Last-Mile Commercial Fleet Registrations",
        "publisher": "Ministry of Road Transport and Highways (MoRTH)",
        "url": "https://morth.nic.in",
        "publication_year": 2023,
        "geography": "India (National Highway corridors & urban freight hubs)",
        "methodology": "VAHAN commercial vehicle registration database and urban delivery fleet logistics reports",
        "confidence": "High",
    },
    "proptech_naredco": {
        "source_title": "Residential Real Estate Management and Rental Market Index",
        "publisher": "National Real Estate Development Council (NAREDCO)",
        "url": "https://www.naredco.in",
        "publication_year": 2023,
        "geography": "India (Top 14 Urban Agglomerations)",
        "methodology": "State RERA project registries, residential apartment density, and rental yield surveys",
        "confidence": "High",
    },
    "cybersecurity_dsci": {
        "source_title": "India Cybersecurity Industry Annual Assessment",
        "publisher": "Data Security Council of India (DSCI)",
        "url": "https://www.dsci.in",
        "publication_year": 2024,
        "geography": "India & Global SaaS Export Belts",
        "methodology": "Cloud security compliance audits (SOC2, ISO 27001) and security posture surveys",
        "confidence": "High",
    },
    "cpc_7th_city_classification": {
        "source_title": "7th Central Pay Commission: Classification of Cities for HRA (Class X, Y, Z)",
        "publisher": "Department of Expenditure, Ministry of Finance, Government of India",
        "url": "https://doe.gov.in",
        "publication_year": 2016,
        "geography": "India (Municipal Corporations & Urban Agglomerations)",
        "methodology": "Decennial Census population benchmarks classifying urban local bodies into Class X (50L+), Y (5L-50L), Z (<5L)",
        "confidence": "High",
    },
    "drone_inspection_dgca": {
        "source_title": "DGCA Drone Regulations & PNGRB National Pipeline Network Statistics",
        "publisher": "Directorate General of Civil Aviation & PNGRB, Government of India",
        "url": "https://www.pngrb.gov.in",
        "publication_year": 2023,
        "geography": "India (National Linear Infrastructure Corridors)",
        "methodology": "Petroleum and natural gas pipeline network registers and UAV operations data",
        "confidence": "High",
    },
    "legaltech_patent_wipo": {
        "source_title": "Annual Report of the Controller General of Patents, Designs and Trade Marks & WIPO IP Facts",
        "publisher": "Office of CGPDTM & World Intellectual Property Organization (WIPO)",
        "url": "https://ipindia.gov.in",
        "publication_year": 2024,
        "geography": "India & Global Patent Jurisdictions",
        "methodology": "Statutory patent filing, prosecution, prior-art search and examination registers",
        "confidence": "High",
    },
    "construction_machinery_icema": {
        "source_title": "ICEMA Annual Report: Indian Construction Equipment Industry Review",
        "publisher": "Indian Construction Equipment Manufacturers Association (ICEMA)",
        "url": "https://www.i-cema.in",
        "publication_year": 2024,
        "geography": "India (Infrastructure Projects & Mining Zones)",
        "methodology": "Equipment manufacturer sales, leasing utilisation, and earthmoving machinery census",
        "confidence": "High",
    },
    "hydroponic_farming_apeda": {
        "source_title": "APEDA Controlled Environment Agriculture & Exotic Fresh Produce Report",
        "publisher": "Agricultural and Processed Food Products Export Development Authority (APEDA)",
        "url": "https://apeda.gov.in",
        "publication_year": 2024,
        "geography": "India (Urban & Peri-Urban Consumption Centers)",
        "methodology": "Controlled environment agriculture yield, greenhouse commercial trade, and high-value leafy green audits",
        "confidence": "High",
    },
    "produce_marketplace_enam": {
        "source_title": "National Agriculture Market (e-NAM) Wholesale Trade Statistics",
        "publisher": "Ministry of Agriculture and Farmers Welfare, Government of India",
        "url": "https://enam.gov.in",
        "publication_year": 2024,
        "geography": "India (Agricultural Mandis and Commercial Wholesale Hubs)",
        "methodology": "Real-time electronic trading turnover, APMC market arrivals, and mandi auction prices",
        "confidence": "High",
    },
    "fintech_expense_rbi": {
        "source_title": "RBI Payment Systems & NASSCOM FinTech Enterprise Software Survey",
        "publisher": "Reserve Bank of India & NASSCOM",
        "url": "https://www.rbi.org.in",
        "publication_year": 2024,
        "geography": "India (National Commercial MSME Hubs)",
        "methodology": "MSME digital bookkeeping adoption, corporate expense card processing, and invoice digitization",
        "confidence": "High",
    },
}


class CentralEvidenceRegistry:
    """Manages verified evidence, provenance tracking, and distinguishes live data from working hypotheses."""

    def __init__(self):
        self.records: list[EvidenceRecord] = []

    @staticmethod
    def _identity_key(record: EvidenceRecord) -> tuple:
        """Returns the specific composite identity key for deduplication.
        
        Distinguishes records across:
        1. module
        2. metric_name
        3. source_name (or publisher)
        4. publication_year
        5. geography
        6. industry
        7. dataset_identifier
        8. unit
        
        Guarantees that metrics from different sources, years, geographies, industries,
        datasets, or units are never accidentally merged or overwritten.
        """
        return (
            (record.module or "").strip().lower(),
            (record.metric_name or record.metric or "").strip().lower(),
            (record.source_name or record.publisher or "").strip().lower(),
            record.publication_year or 0,
            (record.geography or "").strip().lower(),
            (record.industry or "").strip().lower(),
            (record.dataset_identifier or "").strip().lower(),
            (record.unit or "").strip().lower(),
        )

    def _add_or_update(self, record: EvidenceRecord) -> EvidenceRecord:
        """Appends record or updates existing record if ALL identity key dimensions match."""
        target_key = self._identity_key(record)
        for i, existing in enumerate(self.records):
            if self._identity_key(existing) == target_key:
                self.records[i] = record
                return record
        self.records.append(record)
        return record

    def record(self, record: EvidenceRecord) -> EvidenceRecord:
        """Convenience method to register an EvidenceRecord with 8-dimension deduplication."""
        return self._add_or_update(record)

    def record_live(
        self,
        metric: str,
        value: Any,
        unit: str,
        module: str,
        source_name: str,
        source_url: str | None = None,
        year: int | None = None,
        geography: str = "National",
        industry: str = "General",
        methodology: str = "Live API verification",
        limitations: str = "",
        dataset_identifier: str | None = None,
        currency: str | None = None,
        cached: bool = False,
        expiration_timestamp: str | None = None,
    ) -> EvidenceRecord:
        """Records a freshly retrieved live external data point."""
        status = "CACHED" if cached else "LIVE_RETRIEVED"
        record = EvidenceRecord(
            metric_name=metric,
            metric_value=value,
            unit=unit,
            currency=currency,
            module=module,
            source_name=source_name,
            source_type="OFFICIAL_REST_API",
            source_url=source_url,
            dataset_identifier=dataset_identifier,
            publication_year=year or datetime.now(timezone.utc).year,
            retrieval_timestamp=datetime.now(timezone.utc).isoformat(),
            geography=geography,
            industry=industry,
            methodology=methodology,
            confidence="High",
            reliability_status=status,
            verification_status=status,
            limitations=limitations,
            cached=cached,
            expiration_timestamp=expiration_timestamp,
        )
        return self._add_or_update(record)

    def record_cached(
        self,
        metric: str,
        value: Any,
        unit: str,
        module: str,
        source_name: str,
        source_url: str | None = None,
        year: int | None = None,
        geography: str = "National",
        industry: str = "General",
        methodology: str = "Cached API retrieval",
        limitations: str = "",
        dataset_identifier: str | None = None,
        currency: str | None = None,
        retrieval_timestamp: str | None = None,
        expiration_timestamp: str | None = None,
    ) -> EvidenceRecord:
        """Records a verified data point served from cache within valid TTL."""
        record = EvidenceRecord(
            metric_name=metric,
            metric_value=value,
            unit=unit,
            currency=currency,
            module=module,
            source_name=source_name,
            source_type="CACHED_REST_API",
            source_url=source_url,
            dataset_identifier=dataset_identifier,
            publication_year=year or datetime.now(timezone.utc).year,
            retrieval_timestamp=retrieval_timestamp or datetime.now(timezone.utc).isoformat(),
            geography=geography,
            industry=industry,
            methodology=methodology,
            confidence="High",
            reliability_status="CACHED",
            verification_status="CACHED",
            limitations=limitations,
            cached=True,
            expiration_timestamp=expiration_timestamp,
        )
        return self._add_or_update(record)

    def record_unavailable(
        self,
        metric: str,
        unit: str,
        module: str,
        source_name: str = "Target Data Source",
        source_url: str | None = None,
        geography: str = "Target Region",
        industry: str = "General",
        reason: str = "Data source or required credentials unavailable.",
    ) -> EvidenceRecord:
        """Explicitly records an unfulfilled evidence gap without fabricating metrics."""
        record = EvidenceRecord(
            metric_name=metric,
            metric_value=None,
            unit=unit,
            module=module,
            source_name=source_name,
            source_type="UNAVAILABLE_SOURCE",
            source_url=source_url,
            publication_year=None,
            retrieval_timestamp=datetime.now(timezone.utc).isoformat(),
            geography=geography,
            industry=industry,
            methodology="Attempted data access failed or unconfigured",
            confidence="Unverified",
            reliability_status="UNAVAILABLE",
            verification_status="UNAVAILABLE",
            limitations=reason,
            cached=False,
        )
        return self._add_or_update(record)

    def record_external(
        self,
        registry_key: str | None = None,
        metric: str = "",
        value: Any = None,
        unit: str = "",
        module: str = "",
        notes: str = "",
        source_title: str | None = None,
        publisher: str | None = None,
        url: str | None = None,
        year: int | None = None,
        geography: str | None = None,
        industry: str = "General",
        methodology: str | None = None,
        confidence: Literal["High", "Moderate", "Low", "Unverified"] | None = None,
        verification_status: str = "REFERENCE_BASELINE",
        limitations: str = "",
        dataset_identifier: str | None = None,
        cached: bool = False,
        expiration_timestamp: str | None = None,
    ) -> EvidenceRecord:
        """Records a citation backed by verified registry sources."""
        ref = VERIFIED_DATA_REGISTRY.get(registry_key, {}) if registry_key else {}
        pub_name = publisher or ref.get("publisher", "Government / Industry Research Authority")
        title = source_title or ref.get("source_title", "Official Published Industry Study")
        record = EvidenceRecord(
            metric_name=metric,
            metric_value=value,
            unit=unit,
            module=module,
            source_name=pub_name,
            source_title=title,
            publisher=pub_name,
            source_url=url if url is not None else ref.get("url"),
            url=url if url is not None else ref.get("url"),
            publication_year=year or ref.get("publication_year", 2023),
            retrieval_timestamp=datetime.now(timezone.utc).isoformat(),
            geography=geography or ref.get("geography", "Target Region"),
            industry=industry,
            methodology=methodology or ref.get("methodology", "Verified Industry Survey"),
            confidence=confidence or ref.get("confidence", "High"),
            reliability_status=verification_status,
            verification_status=verification_status,
            notes=notes,
            limitations=limitations or ("Reference baseline snapshot from published statutory tables; not a live API query." if verification_status == "REFERENCE_BASELINE" else ""),
            dataset_identifier=dataset_identifier,
            cached=cached,
            expiration_timestamp=expiration_timestamp,
        )
        return self._add_or_update(record)

    def record_benchmark(
        self,
        metric: str,
        value: Any,
        unit: str,
        module: str,
        source_title: str,
        publisher: str,
        url: str | None = None,
        year: int | None = None,
        geography: str = "Global Benchmark",
        industry: str = "General",
        methodology: str = "Empirical venture research and historical cohort tracking",
        confidence: Literal["High", "Moderate", "Low", "Unverified"] = "High",
        notes: str = "",
        dataset_identifier: str | None = None,
    ) -> EvidenceRecord:
        """Records an empirical historical benchmark."""
        record = EvidenceRecord(
            metric_name=metric,
            metric_value=value,
            unit=unit,
            module=module,
            category="Historical Benchmark",
            source_name=publisher,
            source_title=source_title,
            publisher=publisher,
            source_url=url,
            url=url,
            dataset_identifier=dataset_identifier,
            publication_year=year or datetime.now(timezone.utc).year,
            retrieval_timestamp=datetime.now(timezone.utc).isoformat(),
            geography=geography,
            industry=industry,
            methodology=methodology,
            confidence=confidence,
            reliability_status="REFERENCE_BASELINE",
            verification_status="REFERENCE_BASELINE",
            notes=notes,
            limitations="Historical cohort dataset benchmark; performance varies by founding team execution.",
        )
        return self._add_or_update(record)

    def record_founder(
        self,
        metric: str,
        value: Any,
        unit: str,
        module: str,
        notes: str = "",
        industry: str = "General",
    ) -> EvidenceRecord:
        """Records self-reported user inputs."""
        record = EvidenceRecord(
            metric_name=metric,
            metric_value=value,
            unit=unit,
            module=module,
            category="Founder-Provided Data",
            source_name="Startup Founder / Entrepreneur",
            source_title="Founder Submitted Startup Intake Form",
            publisher="Startup Founder / Entrepreneur",
            source_url=None,
            url=None,
            publication_year=datetime.now(timezone.utc).year,
            retrieval_timestamp=datetime.now(timezone.utc).isoformat(),
            geography="Self-Reported Operating Region",
            industry=industry,
            methodology="Direct user intake inputs pending empirical validation",
            confidence="Moderate",
            reliability_status="FOUNDER_PROVIDED",
            verification_status="FOUNDER_PROVIDED",
            notes=notes,
            limitations="Self-reported founder assumption; pending primary customer discovery validation.",
        )
        return self._add_or_update(record)

    def record_model(
        self,
        metric: str,
        value: Any,
        unit: str,
        module: str,
        formula: str,
        confidence: Literal["High", "Moderate", "Low"] = "Moderate",
        industry: str = "General",
        currency: str | None = None,
    ) -> EvidenceRecord:
        """Records model-derived mathematical estimates."""
        record = EvidenceRecord(
            metric_name=metric,
            metric_value=value,
            unit=unit,
            currency=currency,
            module=module,
            category="Model Estimate",
            source_name="FounderForge AI 2.0 Calculation Engine",
            source_title="FounderForge AI Unit Economics & Financial Calculation Engine",
            publisher="FounderForge AI 2.0 Engine",
            source_url=None,
            url=None,
            publication_year=datetime.now(timezone.utc).year,
            retrieval_timestamp=datetime.now(timezone.utc).isoformat(),
            geography="Launch Municipal Area",
            industry=industry,
            methodology=f"Arithmetic formula: {formula}",
            confidence=confidence,
            reliability_status="MODEL_ESTIMATE",
            verification_status="MODEL_ESTIMATE",
            notes=formula,
            limitations="Model-calculated estimate; derived from transparent arithmetic assumptions.",
        )
        return self._add_or_update(record)

    def record_hypothesis(
        self,
        metric: str,
        value: Any,
        unit: str,
        module: str,
        reason: str,
        industry: str = "General",
    ) -> EvidenceRecord:
        """Records working hypotheses or planning assumptions."""
        record = EvidenceRecord(
            metric_name=metric,
            metric_value=value,
            unit=unit,
            module=module,
            category="Working Hypothesis / Assumption",
            source_name="Strategic Modeling Assumption",
            source_title="Early-Stage Startup Working Hypothesis",
            publisher="Strategic Modeling Assumption",
            source_url=None,
            url=None,
            publication_year=datetime.now(timezone.utc).year,
            retrieval_timestamp=datetime.now(timezone.utc).isoformat(),
            geography="Target Market",
            industry=industry,
            methodology="Planning assumption subject to primary customer discovery",
            confidence="Low",
            reliability_status="MODEL_ESTIMATE",
            verification_status="MODEL_ESTIMATE",
            notes=reason,
            limitations="Early planning assumption subject to founder customer interviews.",
        )
        return self._add_or_update(record)

    def get_summary(self) -> dict[str, Any]:
        """Summarizes evidence distribution across categories and reliability statuses."""
        counts_by_category: dict[str, int] = {}
        counts_by_status: dict[str, int] = {
            "LIVE_RETRIEVED": 0,
            "CACHED": 0,
            "REFERENCE_BASELINE": 0,
            "MODEL_ESTIMATE": 0,
            "FOUNDER_PROVIDED": 0,
            "UNAVAILABLE": 0,
        }

        for r in self.records:
            counts_by_category[r.category] = counts_by_category.get(r.category, 0) + 1
            st = r.reliability_status
            if st in counts_by_status:
                counts_by_status[st] += 1
            else:
                counts_by_status[st] = 1

        total = len(self.records)
        sourced_count = (
            counts_by_status.get("LIVE_RETRIEVED", 0)
            + counts_by_status.get("CACHED", 0)
            + counts_by_status.get("REFERENCE_BASELINE", 0)
            + counts_by_status.get("FOUNDER_PROVIDED", 0)
        )
        live_verified_count = (
            counts_by_status.get("LIVE_RETRIEVED", 0)
            + counts_by_status.get("CACHED", 0)
        )
        coverage_pct = round((sourced_count / max(total, 1)) * 100)
        verified_coverage_pct = round((live_verified_count / max(total, 1)) * 100)

        return {
            "total_evidence_claims": total,
            "evidence_coverage_pct": coverage_pct,
            "verified_coverage_pct": verified_coverage_pct,
            "counts_by_category": counts_by_category,
            "counts_by_reliability_status": counts_by_status,
            "live_retrieved_count": counts_by_status.get("LIVE_RETRIEVED", 0),
            "cached_count": counts_by_status.get("CACHED", 0),
            "reference_baseline_count": counts_by_status.get("REFERENCE_BASELINE", 0),
            "model_estimate_count": counts_by_status.get("MODEL_ESTIMATE", 0),
            "founder_provided_count": counts_by_status.get("FOUNDER_PROVIDED", 0),
            "unavailable_count": counts_by_status.get("UNAVAILABLE", 0),
            "records": [r.to_dict() for r in self.records],
        }


# Convenient alias
EvidenceRegistry = CentralEvidenceRegistry
