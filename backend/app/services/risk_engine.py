"""Startup Risk Classification & Quantified Risk Matrix Engine for FounderForge AI 2.0.

Provides systematic multi-factor, industry-aware risk analysis across:
1. Macro-Operational Risk Vectors (Market, Financial, Execution, Regulatory)
2. Specialized Industry-Aware Risk Vectors (FinTech, AgriTech, EV & CleanTech, Biotech, LegalTech, Drone Inspection, Construction, FoodTech, SaaS)
3. Financial Risk Intelligence (Runway, Break-Even Difficulty, Margin Risk, CAC Sensitivity, Churn, Concentration)
4. Empirical benchmark grounding (World Bank Enterprise Surveys, OECD Demography, Crunchbase Failure Patterns)
"""
import logging
import re
from typing import Any
from app.services.connectors import (
    OECDStartupsConnector,
    StartupOutcomesConnector,
    WorldBankEnterpriseSurveysConnector,
)
from app.services.formula_engine import formula_engine

logger = logging.getLogger(__name__)


class StartupRiskEngine:
    """Analyzes and quantifies multi-vector, industry-aware startup risks with concrete mitigation experiments."""

    def __init__(self):
        self.enterprise_connector = WorldBankEnterpriseSurveysConnector()
        self.oecd_connector = OECDStartupsConnector()
        self.outcomes_connector = StartupOutcomesConnector()

    def _safe_connector_call(self, fetch_fn: Any, fallback: Any, source_name: str) -> Any:
        """Safely executes an external connector call with resilient fallback and logging."""
        try:
            res = fetch_fn()
            return res if res is not None else fallback
        except Exception as e:
            logger.warning(
                f"Resilient isolation: external connector {source_name} failed: {e}. Falling back gracefully."
            )
            return fallback

    def _generate_industry_specific_risks(
        self,
        industry: str,
        sub_industry: str,
        business_model: str,
        idea: dict[str, Any],
        country: str,
        financial: dict[str, Any],
    ) -> list[dict[str, Any]]:
        """Generates concrete, sector-specific risks tailored to the canonical startup profile."""
        full_text = f"{idea.get('title', '')} {industry} {sub_industry} {business_model} {idea.get('description', '')} {idea.get('problem', '')} {idea.get('solution', '')}".lower()
        items = []

        def _has_word(keywords: list[str]) -> bool:
            for kw in keywords:
                if re.search(r"\b" + re.escape(kw) + r"\b", full_text):
                    return True
            return False

        # 1. FinTech & Corporate Expense SaaS
        if _has_word(["fintech", "payment", "expense", "lending", "neobank", "paytrack", "corporate card", "spend management"]):
            items.extend([
                {
                    "category": "Regulatory Compliance Risk",
                    "risk": "Statutory FinTech Compliance & Banking Partner Co-Branding Requirements",
                    "severity": "High",
                    "likelihood": "High",
                    "score": 82,
                    "evidence_reasoning": f"Operating a corporate expense & card SaaS in {country} does not require a direct banking or NBFC license for pure software, but strictly requires bank-partner co-branding compliance, RBI Master Directions on prepaid instruments/outsourcing, and DPDP Act 2023 data governance.",
                    "mitigation": "Partner with licensed scheduled commercial banks and operate under regulated framework as an authorized technology service provider.",
                    "experiment": "Consult statutory fintech legal counsel and secure written NBFC/banking co-branding partnership letter of intent.",
                    "empirical_benchmark": "Reserve Bank of India (RBI) Master Directions on Co-branding & Outsourcing of Financial Services.",
                    "compliance_type": "MANDATORY_STATUTORY",
                    "reference_year": 2023,
                },
                {
                    "category": "Data Privacy & Security Risk",
                    "risk": "Financial Data Privacy, Tokenization & Security Audits",
                    "severity": "High",
                    "likelihood": "Moderate",
                    "score": 75,
                    "evidence_reasoning": "Handling corporate transaction receipts and card telemetry triggers statutory data privacy obligations (DPDP Act 2023, PCI-DSS Level 1).",
                    "mitigation": "Enforce end-to-end tokenization, SOC2 Type II controls, and automated transaction log encryption.",
                    "experiment": "Conduct third-party vulnerability assessment and penetration testing (VAPT) on API endpoints.",
                    "empirical_benchmark": "Data Security Council of India (DSCI) fintech cybersecurity guidelines.",
                    "compliance_type": "MANDATORY_STATUTORY",
                    "reference_year": 2023,
                },
                {
                    "category": "Customer Acquisition Risk",
                    "risk": "High Enterprise FinTech CAC & Prolonged Sales Cycles",
                    "severity": "Moderate",
                    "likelihood": "High",
                    "score": 68,
                    "evidence_reasoning": "Corporate finance teams display high inertia switching spend management software and corporate cards due to accounting ERP friction.",
                    "mitigation": "Deliver frictionless 5-minute integration with Tally, Zoho Books, and SAP with zero manual CSV reformatting.",
                    "experiment": "Run a no-commitment 30-day corporate pilot with 5 mid-market finance teams.",
                    "empirical_benchmark": "NASSCOM FinTech report benchmarks mid-market corporate sales cycles at 45–90 days.",
                    "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                    "reference_year": 2024,
                },
                {
                    "category": "Transaction & Fraud Risk",
                    "risk": "Transaction Disputes, Chargebacks & Payment Gateway Failures",
                    "severity": "Moderate",
                    "likelihood": "Moderate",
                    "score": 62,
                    "evidence_reasoning": "Processing payment volumes introduces exposure to unauthorized card spend, duplicate receipt submission, and gateway drop-offs.",
                    "mitigation": "Implement automated ML duplicate-receipt detection and real-time smart card spend limits.",
                    "experiment": "Simulate receipt edge-cases (blurred photos, altered timestamps) to calibrate OCR matching thresholds.",
                    "empirical_benchmark": "Reserve Bank of India payment fraud monitoring indicators.",
                    "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                    "reference_year": 2023,
                },
            ])

        # 2. AgriTech & Produce Procurement
        elif _has_word(["agritech", "produce", "farm", "crop", "harvest", "mandi", "farmbridge", "tractor", "hydroponic"]):
            if "hydroponic" in full_text or "vertical farm" in full_text:
                items.extend([
                    {
                        "category": "Operational Risk",
                        "risk": "Automation Sensor Failure & Fertigation Microclimate Drift",
                        "severity": "High",
                        "likelihood": "Moderate",
                        "score": 78,
                        "evidence_reasoning": "Hydroponic crops are root-dependent on continuous nutrient circulation; electrical or dosing sensor failure ruins crops within hours.",
                        "mitigation": "Deploy dual-redundant IoT EC/pH sensors and battery-backed automated dosing backups.",
                        "experiment": "Simulate a 4-hour power and nutrient cutoff to measure crop wilt recovery tolerance.",
                        "empirical_benchmark": "Controlled Environment Agriculture (CEA) operational uptime benchmarks.",
                        "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                        "reference_year": 2023,
                    },
                    {
                        "category": "Financial Risk",
                        "risk": "High Upfront Setup Capex & Urban Power Tariff Volatility",
                        "severity": "High",
                        "likelihood": "High",
                        "score": 72,
                        "evidence_reasoning": "Turnkey hydroponic rooftop systems require significant initial setup capital alongside recurring municipal power tariffs for lighting and pumps.",
                        "mitigation": "Utilize energy-efficient solar hybrid pumps and modular vertical stacking to maximize yield per kilowatt.",
                        "experiment": "Audit 30-day electrical consumption on a test bench before scaling cultivation beds.",
                        "empirical_benchmark": "APEDA urban CEA commercial farm operational guidelines.",
                        "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                        "reference_year": 2023,
                    },
                ])
            else:
                items.extend([
                    {
                        "category": "Supply Chain Risk",
                        "risk": "Seasonal Crop Harvest Volatility & Weather Disruptions",
                        "severity": "High",
                        "likelihood": "High",
                        "score": 80,
                        "evidence_reasoning": f"Agricultural output across {country} is subject to unseasonal monsoons, heatwaves, and seasonal crop rotation cycles.",
                        "mitigation": "Diversify procurement clusters across three distinct agro-climatic zones and contract directly with multi-crop FPOs.",
                        "experiment": "Establish supply contracts with FPOs across two different districts with staggered harvest calendars.",
                        "empirical_benchmark": "Ministry of Agriculture and Farmers Welfare seasonal production variability data.",
                        "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                        "reference_year": 2023,
                    },
                    {
                        "category": "Logistics & Spoilage Risk",
                        "risk": "Perishable Produce Transit Loss & Cold-Chain Spoilage",
                        "severity": "High",
                        "likelihood": "High",
                        "score": 76,
                        "evidence_reasoning": "Fresh horticultural produce suffers high post-harvest transit loss without rapid sorted cross-docking.",
                        "mitigation": "Implement predictive night-time logistics routing and refrigerated micro-collection vans.",
                        "experiment": "Track transit temperature and produce shrinkage across 10 test delivery runs.",
                        "empirical_benchmark": "NCAER agricultural marketing studies benchmark horticulture transit loss at 12–18%.",
                        "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                        "reference_year": 2022,
                    },
                    {
                        "category": "Market Adoption Risk",
                        "risk": "Farmer Onboarding Inertia & Informal Middleman Relationships",
                        "severity": "Moderate",
                        "likelihood": "High",
                        "score": 70,
                        "evidence_reasoning": "Farmers have entrenched multi-generational credit relationships with local commission agents (Arhtiyas) in physical APMC mandis.",
                        "mitigation": "Provide transparent daily electronic weighbridge receipts and same-day UPI digital settlement.",
                        "experiment": "Run a direct procurement pilot in 3 village clusters offering immediate spot payment.",
                        "empirical_benchmark": "Ministry of Agriculture APMC mandi field studies.",
                        "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                        "reference_year": 2023,
                    },
                    {
                        "category": "Price Volatility Risk",
                        "risk": "Wholesale Mandi Auction Price Swings & Margin Compression",
                        "severity": "Moderate",
                        "likelihood": "High",
                        "score": 65,
                        "evidence_reasoning": "Wholesale tomato, onion, and vegetable market prices can swing 30–50% in a single week based on mandi arrival volumes.",
                        "mitigation": "Establish dynamic pricing algorithms matching daily mandi arrival indices and fixed-margin buyer contracts.",
                        "experiment": "Stress-test procurement margins against 60-day historical wholesale price volatility.",
                        "empirical_benchmark": "e-NAM agricultural commodity daily auction price indexes.",
                        "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                        "reference_year": 2024,
                    },
                ])

        # 3. EV & CleanTech
        elif _has_word(["ev", "electric vehicle", "battery", "cleantech", "revolt", "solar", "renewable", "bess"]):
            items.extend([
                {
                    "category": "Technical Risk",
                    "risk": "Battery Cell Quality Degradation & Thermal Runaway Hazards",
                    "severity": "High",
                    "likelihood": "Moderate",
                    "score": 85,
                    "evidence_reasoning": "Second-life and commercial EV batteries experience cell-level impedance variance and degradation, risking internal short-circuits.",
                    "mitigation": "Enforce rigorous electrochemical impedance spectroscopy (EIS) and thermal testing before pack certification.",
                    "experiment": "Test 20 retired EV modules under controlled thermal stress to establish safe state-of-health (SoH) baselines.",
                    "empirical_benchmark": "ARAI AIS-156 Phase 2 and UL 1974 second-life battery standards.",
                    "compliance_type": "MANDATORY_STATUTORY",
                    "reference_year": 2023,
                },
                {
                    "category": "Regulatory & Safety Risk",
                    "risk": "Statutory Safety Certification & Fire Safety Compliance",
                    "severity": "High",
                    "likelihood": "High",
                    "score": 80,
                    "evidence_reasoning": "Battery energy storage systems (BESS) require formal BIS, CEA, and local fire department hazardous material approvals.",
                    "mitigation": "Design certified IP67 modular enclosures with integrated aerosol fire suppression and BMS safety disconnects.",
                    "experiment": "Submit prototype pack for third-party AIS-156 safety testing and thermal propagation verification.",
                    "empirical_benchmark": "Central Electricity Authority (CEA) Technical Standards for Connectivity of Distributed Generation.",
                    "compliance_type": "MANDATORY_STATUTORY",
                    "reference_year": 2022,
                },
                {
                    "category": "Supply Chain Risk",
                    "risk": "Core Pack Feedstock Dependency & EV OEM Collection Agreements",
                    "severity": "High",
                    "likelihood": "Moderate",
                    "score": 74,
                    "evidence_reasoning": "Second-life battery repurposing relies on consistent access to decommissioned fleet battery packs from commercial OEMs and ride-hailing fleets.",
                    "mitigation": "Sign formal end-of-life battery offtake agreements with commercial EV fleet operators.",
                    "experiment": "Secure a 50-pack trial offtake agreement with a regional electric commercial fleet operator.",
                    "empirical_benchmark": "Ministry of Environment, Forest and Climate Change Battery Waste Management Rules 2022.",
                    "compliance_type": "MANDATORY_STATUTORY",
                    "reference_year": 2022,
                },
                {
                    "category": "Financial Risk",
                    "risk": "High Capital Intensity & Battery Testing Equipment Capex",
                    "severity": "Moderate",
                    "likelihood": "High",
                    "score": 68,
                    "evidence_reasoning": "Battery testing cyclers, diagnostic load banks, and assembly facilities require substantial upfront setup capital.",
                    "mitigation": "Partner with accredited third-party testing laboratories initially to minimize upfront equipment expenditure.",
                    "experiment": "Execute pack testing on lease-time lab facilities before investing in proprietary cyclers.",
                    "empirical_benchmark": "Indian battery recycling and storage venture capital benchmarks.",
                    "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                    "reference_year": 2023,
                },
            ])

        # 4. Biotechnology & Diagnostics
        elif _has_word(["biotech", "molecular", "diagnostic", "assay", "clinical", "pathogen", "pcr", "healthcare"]):
            items.extend([
                {
                    "category": "Clinical Risk",
                    "risk": "Assay Clinical Sensitivity, Specificity & Diagnostic Efficacy",
                    "severity": "High",
                    "likelihood": "Moderate",
                    "score": 88,
                    "evidence_reasoning": "Clinical diagnostic platforms require statistically significant sensitivity and specificity verified against clinical patient cohorts.",
                    "mitigation": "Conduct multi-site clinical evaluation trials with accredited hospital bio-repositories.",
                    "experiment": "Run a 200-sample blind trial comparing assay performance against golden-standard PCR/sequencing.",
                    "empirical_benchmark": "Indian Council of Medical Research (ICMR) diagnostic kit validation protocols.",
                    "compliance_type": "MANDATORY_STATUTORY",
                    "reference_year": 2022,
                },
                {
                    "category": "Regulatory Approval Risk",
                    "risk": "Statutory CDSCO / FDA Medical Device Manufacturing Licensing",
                    "severity": "High",
                    "likelihood": "High",
                    "score": 84,
                    "evidence_reasoning": "Diagnostic assays are regulated as in-vitro diagnostic (IVD) medical devices requiring formal central licensing before sale.",
                    "mitigation": "Engage certified medical regulatory auditors to document Design Master Records (DMR) and GMP manufacturing.",
                    "experiment": "Prepare and submit investigational diagnostic test protocol to CDSCO for ethics committee approval.",
                    "empirical_benchmark": "CDSCO Medical Device Rules 2017 Class B/C in-vitro diagnostic regulations.",
                    "compliance_type": "MANDATORY_STATUTORY",
                    "reference_year": 2020,
                },
                {
                    "category": "Financial Risk",
                    "risk": "High Wet-Lab R&D Cash Burn Prior to Revenue Commercialization",
                    "severity": "High",
                    "likelihood": "High",
                    "score": 78,
                    "evidence_reasoning": "Reagent consumption, laboratory equipment depreciation, and clinical trial fees create extended pre-revenue cash burn.",
                    "mitigation": "Operate within subsidized academic incubator wet-labs (BIRAC / Bionest) to conserve starting runway.",
                    "experiment": "Apply for BIRAC BIG grant and secure incubator laboratory access.",
                    "empirical_benchmark": "BIRAC biotechnology enterprise benchmark studies.",
                    "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                    "reference_year": 2023,
                },
                {
                    "category": "Commercialization Risk",
                    "risk": "Extended Clinical Adoption Timeline & Pathologist Workflow Resistance",
                    "severity": "Moderate",
                    "likelihood": "High",
                    "score": 70,
                    "evidence_reasoning": "Hospitals and diagnostic laboratory chains maintain rigid multi-year reagent procurement contracts.",
                    "mitigation": "Structure reagent-rental placement agreements where hardware is provided on test-volume commitment.",
                    "experiment": "Present blind clinical data to 5 lead pathologists to establish evaluation parameters.",
                    "empirical_benchmark": "National Accreditation Board for Testing and Calibration Laboratories (NABL) accreditation standards.",
                    "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                    "reference_year": 2023,
                },
            ])

        # 5. LegalTech & Patent AI
        elif _has_word(["legaltech", "patent", "prior art", "prior-art", "intellectual property", "ip analytics", "legal"]):
            items.extend([
                {
                    "category": "Technical & Liability Risk",
                    "risk": "Prior-Art Citation Hallucination & Statutory Invalidity Liability",
                    "severity": "High",
                    "likelihood": "Moderate",
                    "score": 82,
                    "evidence_reasoning": "Inaccurate prior-art invalidation or missed patent citations expose enterprise law firms to severe malpractice claims.",
                    "mitigation": "Deploy deterministic retrieval-augmented grounding (RAG) coupled with exact patent gazette cross-verification.",
                    "experiment": "Benchmark semantic search against 50 published invalidity litigation cases to audit recall completeness.",
                    "empirical_benchmark": "WIPO & Indian Patent Office statutory prior-art examination standards.",
                    "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                    "reference_year": 2023,
                },
                {
                    "category": "Data Privacy Risk",
                    "risk": "Client Patent Disclosure Confidentiality & Attorney-Client Privilege",
                    "severity": "High",
                    "likelihood": "Moderate",
                    "score": 76,
                    "evidence_reasoning": "Attorneys cannot upload confidential unfiled patent claims to public multi-tenant AI systems without risking public disclosure.",
                    "mitigation": "Provide isolated single-tenant private cloud instances with strict zero-data-retention guarantees.",
                    "experiment": "Draft enterprise security whitepaper and third-party penetration audit confirming zero data retention.",
                    "empirical_benchmark": "Bar Council of India professional ethics and data privacy rules.",
                    "compliance_type": "MANDATORY_STATUTORY",
                    "reference_year": 2023,
                },
                {
                    "category": "Market Adoption Risk",
                    "risk": "Traditional Law Firm Billable Hours Disincentive & Inertia",
                    "severity": "Moderate",
                    "likelihood": "High",
                    "score": 72,
                    "evidence_reasoning": "Hourly billing models disincentivize tools that compress a 40-hour prior-art search into 10 minutes without value-based billing.",
                    "mitigation": "Target in-house corporate IP legal counsel and R&D divisions seeking budget predictability over billable hours.",
                    "experiment": "Conduct product demos with 10 corporate tech legal counsels facing patent volume backlogs.",
                    "empirical_benchmark": "Global LegalTech software market adoption surveys.",
                    "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                    "reference_year": 2023,
                },
                {
                    "category": "Intellectual Property Risk",
                    "risk": "International Patent Office API Access & Bulk Gazette Coverage",
                    "severity": "Moderate",
                    "likelihood": "Moderate",
                    "score": 64,
                    "evidence_reasoning": "Maintaining worldwide patent claim synchronization requires bulk data access agreements with USPTO, EPO, JPO, and IPO.",
                    "mitigation": "Aggregate verified open bulk data dumps from Google Patents, Espacenet, and national gazette registries.",
                    "experiment": "Verify daily gazette ingestion pipeline latency across Indian and international patent databases.",
                    "empirical_benchmark": "WIPO IP Statistics Data Center standards.",
                    "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                    "reference_year": 2024,
                },
            ])

        # 6. Drone & Pipeline Inspection
        elif _has_word(["drone", "pipeline", "uav", "aerial inspection", "pipelinethermal"]):
            items.extend([
                {
                    "category": "Regulatory Risk",
                    "risk": "DGCA Digital Sky Airspace Clearances & Beyond-Visual-Line-of-Sight (BVLOS)",
                    "severity": "High",
                    "likelihood": "High",
                    "score": 85,
                    "evidence_reasoning": "Flying commercial inspection drones over cross-country utility and gas corridors requires strict DGCA permissions and zone clearances.",
                    "mitigation": "Maintain certified Remote Pilot Training Organization (RPTO) certified pilots and Type-Certified drones.",
                    "experiment": "File test Digital Sky flight plans for designated linear utility corridors to benchmark approval turnaround.",
                    "empirical_benchmark": "Directorate General of Civil Aviation (DGCA) Drone Rules 2021 & Digital Sky Platform.",
                    "compliance_type": "MANDATORY_STATUTORY",
                    "reference_year": 2021,
                },
                {
                    "category": "Equipment Capex Risk",
                    "risk": "Heavy UAV Airframe & Sensitive Thermal Sensor Payload Damage",
                    "severity": "High",
                    "likelihood": "Moderate",
                    "score": 78,
                    "evidence_reasoning": "High-end thermal and optical inspection cameras (FLIR / dual-sensor) are fragile and cost substantial setup capital.",
                    "mitigation": "Maintain comprehensive hull and third-party payload insurance coupled with redundant fail-safe parachute systems.",
                    "experiment": "Test automated return-to-home (RTH) and geofencing fail-safe triggers under high-interference conditions.",
                    "empirical_benchmark": "Commercial UAV fleet operations insurance benchmarks.",
                    "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                    "reference_year": 2022,
                },
                {
                    "category": "Operational Safety Risk",
                    "risk": "Adverse Weather Interruptions & High-Voltage Transmission Interference",
                    "severity": "Moderate",
                    "likelihood": "High",
                    "score": 72,
                    "evidence_reasoning": "Monsoons, severe wind gusts, and electromagnetic interference near high-voltage corridors disrupt scheduled pipeline inspection flights.",
                    "mitigation": "Establish strict operating weather envelopes (wind <25 knots, zero precipitation) and shielded avionics.",
                    "experiment": "Conduct test flight near 400kV transmission line to verify GPS and compass signal integrity.",
                    "empirical_benchmark": "Petroleum and Natural Gas Regulatory Board (PNGRB) pipeline safety regulations.",
                    "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                    "reference_year": 2022,
                },
                {
                    "category": "Commercial Sales Risk",
                    "risk": "Prolonged Enterprise PSU Procurement Cycles & Tender Requirements",
                    "severity": "Moderate",
                    "likelihood": "High",
                    "score": 68,
                    "evidence_reasoning": "Energy conglomerates and pipeline operators procure inspection via multi-month competitive tenders with strict past-performance criteria.",
                    "mitigation": "Partner as technical sub-contractor with established empanelled industrial inspection service providers.",
                    "experiment": "Engage an empanelled inspection vendor to joint-bid on upcoming pipeline integrity tenders.",
                    "empirical_benchmark": "GeM (Government e-Marketplace) and PSU industrial procurement guidelines.",
                    "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                    "reference_year": 2023,
                },
            ])

        # 7. Construction Equipment Rental
        elif _has_word(["construction", "machinery rental", "equipment rental", "crane", "excavator", "heavy machinery", "heavy equipment"]):
            items.extend([
                {
                    "category": "Asset Protection Risk",
                    "risk": "Heavy Machinery Job-Site Damage & Operator Negligence Disputes",
                    "severity": "High",
                    "likelihood": "Moderate",
                    "score": 80,
                    "evidence_reasoning": "Heavy earthmovers and excavators rented to civil contractors face rough handling, engine strain, and site accidents.",
                    "mitigation": "Install IoT telematics engine monitors, digital pre-rental condition inspection logs, and mandatory contractor deposits.",
                    "experiment": "Equip 3 rental machines with GPS/engine telematics to test automated abuse alert thresholds.",
                    "empirical_benchmark": "Indian Construction Equipment Manufacturers Association (ICEMA) operational guidelines.",
                    "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                    "reference_year": 2023,
                },
                {
                    "category": "Working Capital Risk",
                    "risk": "Contractor Delayed Payment Cycles & Bad Debt Write-offs",
                    "severity": "High",
                    "likelihood": "High",
                    "score": 76,
                    "evidence_reasoning": "Civil infrastructure contractors routinely experience delayed payments (60–120 days) from developers and government agencies.",
                    "mitigation": "Enforce weekly advance escrow billing or instant digital card holds before machine dispatch.",
                    "experiment": "Pilot a 7-day advance booking discount structure to test contractor payment compliance.",
                    "empirical_benchmark": "Construction financial management Association credit risk benchmarks.",
                    "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                    "reference_year": 2023,
                },
                {
                    "category": "Logistics Risk",
                    "risk": "High Mobilization & Low-Bed Heavy Haulage Transport Costs",
                    "severity": "Moderate",
                    "likelihood": "High",
                    "score": 70,
                    "evidence_reasoning": "Transporting 20-ton excavators across city boundaries requires low-bed trailers, transport permits, and expensive freight.",
                    "mitigation": "Cluster rentals strictly within a 40-km project radius to minimize mobilization freight friction.",
                    "experiment": "Map contractor machinery demand density in regional infrastructure hubs.",
                    "empirical_benchmark": "MoRTH commercial freight movement guidelines.",
                    "compliance_type": "MANDATORY_STATUTORY",
                    "reference_year": 2022,
                },
            ])

        # 8. Food & Beverage / Meal Subscriptions
        elif _has_word(["food", "beverage", "meal subscription", "tiffin", "foodtech", "cloud kitchen", "meal prep", "mealmate"]):
            items.extend([
                {
                    "category": "Food Safety & Compliance Risk",
                    "risk": "Commercial Kitchen Hygiene & FSSAI Batch Contamination Exposure",
                    "severity": "High",
                    "likelihood": "Moderate",
                    "score": 78,
                    "evidence_reasoning": "Preparing hundreds of daily meals creates severe health risk if cold storage fails or batch contamination occurs.",
                    "mitigation": "Maintain FSSAI Central License, ISO 22000 HACCP standards, and daily automated cold-room temperature logging.",
                    "experiment": "Implement daily food sample retention protocol for 48-hour microbiological stability testing.",
                    "empirical_benchmark": "Food Safety and Standards Authority of India (FSSAI) cloud kitchen compliance standards.",
                    "compliance_type": "MANDATORY_STATUTORY",
                    "reference_year": 2022,
                },
                {
                    "category": "Customer Retention Risk",
                    "risk": "Subscriber Menu Fatigue & 45-Day Churn Attrition",
                    "severity": "High",
                    "likelihood": "High",
                    "score": 74,
                    "evidence_reasoning": "Daily meal subscription services experience elevated customer churn after 4–6 weeks as users crave dietary variety.",
                    "mitigation": "Introduce weekly rotating regional menus, customizable calorie splits, and flexible subscription pause options.",
                    "experiment": "Test a 2-choice daily lunch menu variant across 50 active subscribers to measure retention uplift.",
                    "empirical_benchmark": "Food service subscription industry cohort retention benchmarks (~45-day median lifecycle).",
                    "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                    "reference_year": 2023,
                },
                {
                    "category": "Delivery Logistics Risk",
                    "risk": "Peak-Hour Transit SLA Failure & Food Temperature Degradation",
                    "severity": "Moderate",
                    "likelihood": "High",
                    "score": 70,
                    "evidence_reasoning": "Office workers expect lunch delivered strictly between 12:30 PM and 1:15 PM; transit delays destroy customer satisfaction.",
                    "mitigation": "Utilize insulated thermal delivery bags and batch deliveries by corporate office clusters.",
                    "experiment": "Run 20 batch lunch deliveries to tech parks to benchmark delivery arrival variance within the 45-minute window.",
                    "empirical_benchmark": "Urban last-mile logistics peak traffic studies.",
                    "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                    "reference_year": 2023,
                },
            ])

        # 9. Generic SaaS & Enterprise Software Fallback
        else:
            items.extend([
                {
                    "category": "Market Acquisition Risk",
                    "risk": "High Digital Customer Acquisition Cost (CAC) & Sales Funnel Friction",
                    "severity": "High",
                    "likelihood": "High",
                    "score": 72,
                    "evidence_reasoning": f"SaaS ventures in {industry} face rising B2B ad costs and crowded organic search channels.",
                    "mitigation": "Focus on founder-led outbound sales and targeted community distribution before running paid ad campaigns.",
                    "experiment": "Execute 50 personalized LinkedIn outbound outreach messages to test messaging response rate.",
                    "empirical_benchmark": "OpenView B2B SaaS marketing benchmarks report rising CAC across vertical software.",
                    "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                    "reference_year": 2023,
                },
                {
                    "category": "Data Security & Compliance Risk",
                    "risk": "Enterprise Cloud Security, SOC2 Compliance & Data Privacy",
                    "severity": "Moderate",
                    "likelihood": "Moderate",
                    "score": 65,
                    "evidence_reasoning": "Enterprise clients require SOC2 Type II compliance and data residency audits before signing software contracts.",
                    "mitigation": "Host infrastructure on AWS/GCP with automated continuous compliance auditing (Sprinto/Vanta).",
                    "experiment": "Complete preliminary vendor security questionnaire based on standard cloud security controls.",
                    "empirical_benchmark": "DSCI cloud security framework standards.",
                    "compliance_type": "MANDATORY_STATUTORY",
                    "reference_year": 2023,
                },
                {
                    "category": "Retention Risk",
                    "risk": "Subscription Churn & Low Net Revenue Retention (NRR)",
                    "severity": "Moderate",
                    "likelihood": "Moderate",
                    "score": 60,
                    "evidence_reasoning": "Software without deep workflow lock-in experiences ongoing user attrition and downgrade pressure.",
                    "mitigation": "Embed deeply into customer daily workflows with automated integrations and real-time reporting.",
                    "experiment": "Track daily active usage (DAU) across early pilot users to verify feature stickiness.",
                    "empirical_benchmark": "SaaS Capital benchmarks vertical software net retention at 102–108%.",
                    "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                    "reference_year": 2023,
                },
            ])

        return items

    def evaluate_risks(
        self,
        idea: dict[str, Any],
        classification: dict[str, Any],
        city_suitability: dict[str, Any],
        financial: dict[str, Any],
    ) -> dict[str, Any]:
        """Calculates multi-dimensional quantified risk scores, industry-aware risks, and financial risk profiles."""
        industry = classification.get("primary_industry", "SaaS")
        sub_industry = classification.get("sub_industry", "")
        business_model = classification.get("business_model", "")
        country = city_suitability.get("country", "India")
        team_size = int(idea.get("team_size") or 1)
        interviews = int(idea.get("interviews_done") or 0)
        paying = int(idea.get("paying_customers") or 0)

        # 1. External evidence benchmarks with resilient isolation
        obstacles = self._safe_connector_call(
            lambda: self.enterprise_connector.get_country_obstacles(country),
            fallback={
                "access_to_finance_obstacle_pct": 14.8,
                "firms_with_bank_credit_pct": 21.2,
                "monthly_electrical_outages": 3.4,
                "loss_due_to_power_outages_pct_sales": 1.9,
                "inadequate_workforce_obstacle_pct": 10.4,
                "tax_rates_as_major_obstacle_pct": 18.2,
                "informal_competition_obstacle_pct": 24.6,
                "customs_and_trade_obstacle_pct": 11.5,
                "overall_business_environment_friction_score": 38.5,
                "data_status": "REFERENCE_BASELINE",
                "survey_year": 2022,
            },
            source_name="WorldBankEnterpriseSurveys",
        )
        survival = self._safe_connector_call(
            lambda: self.oecd_connector.get_industry_survival_benchmark(industry),
            fallback={
                "birth_rate_per_100_firms": 14.0,
                "survival_rate_3_year_pct": 52.0,
                "survival_rate_5_year_pct": 38.0,
                "vc_funding_intensity": "Moderate",
                "data_status": "REFERENCE_BASELINE",
            },
            source_name="OECDStartups",
        )
        failure_patterns = self._safe_connector_call(
            lambda: self.outcomes_connector.get_top_failure_patterns(),
            fallback=[
                {"pattern": "Cash Exhaustion / Runway Depletion", "frequency_pct": 38.0, "rank": 1},
                {"pattern": "No Market Need / Low Customer Urgency", "frequency_pct": 35.0, "rank": 2},
                {"pattern": "Outcompeted by Incumbents / Price Pressure", "frequency_pct": 20.0, "rank": 3},
                {"pattern": "Flawed Business Model / Unit Economics", "frequency_pct": 19.0, "rank": 4},
                {"pattern": "Regulatory or Legal Challenge", "frequency_pct": 18.0, "rank": 5},
            ],
            source_name="StartupOutcomes",
        )
        failure_exhaustion_freq = (
            failure_patterns[0]["frequency_pct"]
            if (
                failure_patterns
                and isinstance(failure_patterns, list)
                and len(failure_patterns) > 0
                and isinstance(failure_patterns[0], dict)
                and "frequency_pct" in failure_patterns[0]
            )
            else 38.0
        )

        # 2. Vector 1: Market & Competitive Risk (0.25 weight)
        market_score = 45.0
        if interviews < 5 and paying == 0:
            market_score += 25.0
        if survival.get("survival_rate_3_year_pct", 50.0) < 45.0:
            market_score += 15.0
        market_score = min(95.0, max(15.0, market_score))

        # 3. Vector 2: Financial & Runway Risk (0.30 weight)
        init_inv = financial.get("initial_investment", {})
        unit_econ = financial.get("unit_economics", {})
        cap_diff = float(init_inv.get("capital_difference") or 0.0)
        net_profit = float(unit_econ.get("monthly_net_profit") or 0.0)
        gross_margin = float(unit_econ.get("gross_margin_pct") or 60.0)

        financial_score = 40.0
        if cap_diff < 0:
            financial_score += 35.0
        if net_profit < 0:
            financial_score += 15.0
        if gross_margin < 30.0:
            financial_score += 10.0
        financial_score = min(95.0, max(10.0, financial_score))

        # 4. Vector 3: Execution & Team Risk (0.25 weight)
        execution_score = 35.0
        if team_size == 1:
            execution_score += 25.0
        elif team_size >= 3:
            execution_score -= 10.0
        if interviews < 3:
            execution_score += 15.0
        execution_score = min(90.0, max(15.0, execution_score))

        # 5. Vector 4: Operational & Regulatory Risk (0.20 weight)
        base_friction = float(obstacles.get("overall_business_environment_friction_score", 30.0))
        regulatory_score = base_friction
        ind_l = (industry + " " + sub_industry).lower()
        if any(k in ind_l for k in ["health", "fintech", "biotech", "drone"]):
            regulatory_score += 20.0
        regulatory_score = min(90.0, max(10.0, regulatory_score))

        # Weighted calculation via Formula Engine
        factors = [
            {"category": "Market & Demand Validation Risk", "score": market_score, "weight": 0.25},
            {"category": "Financial & Runway Reserve Risk", "score": financial_score, "weight": 0.30},
            {"category": "Execution & Team Capacity Risk", "score": execution_score, "weight": 0.25},
            {"category": "Operational & Regulatory Compliance Risk", "score": regulatory_score, "weight": 0.20},
        ]

        composite = formula_engine.calculate_risk_score(factors)
        overall_risk = composite["value"]

        # Risk Tier
        if overall_risk < 35.0:
            risk_tier = "Low Operational Risk"
        elif overall_risk < 55.0:
            risk_tier = "Moderate Operational Risk"
        elif overall_risk < 75.0:
            risk_tier = "Substantial Operational Risk"
        else:
            risk_tier = "Critical Strategic Risk"

        # Authoritative Financial Risk Intelligence via FormulaEngine
        financial_risk_profile = formula_engine.evaluate_financial_risks(
            financial,
            extra_params={"business_model": business_model, "industry": industry},
        )

        # Generate Deep Sector-Specific Risks
        industry_risks = self._generate_industry_specific_risks(
            industry, sub_industry, business_model, idea, country, financial
        )

        # Baseline Macro-Operational Risks
        macro_items = [
            {
                "category": "Financial Risk",
                "risk": "Runway Depletion Prior to Unit Profitability",
                "severity": "High" if financial_score > 60 else "Moderate",
                "likelihood": "High" if cap_diff < 0 else "Moderate",
                "score": int(financial_score),
                "evidence_reasoning": f"Cash burn vs reserve: capital position is {'deficit' if cap_diff < 0 else 'surplus'} relative to 3-month opex buffer.",
                "mitigation": "Maintain a minimum 3-month working capital reserve and phase capital expenditure incrementally.",
                "experiment": "Confirm customer willingness-to-pay with pre-orders or paid pilot commitments before inventory commitments.",
                "empirical_benchmark": f"Crunchbase cohorts identify cash exhaustion in {failure_exhaustion_freq}% of venture shutdowns.",
                "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                "reference_year": 2023,
            },
            {
                "category": "Market Risk",
                "risk": "Customer Churn & Inadequate Problem Urgency",
                "severity": "High" if market_score > 60 else "Moderate",
                "likelihood": "Moderate",
                "score": int(market_score),
                "evidence_reasoning": f"Category discovery: {interviews} interviews and {paying} paying accounts documented in {city_suitability.get('city', 'launch city')}.",
                "mitigation": f"Focus initially on a tight localized niche in {city_suitability.get('city', 'the launch city')} before broadening target segments.",
                "experiment": "Run 10 structured stakeholder discovery interviews documenting weekly operational friction.",
                "empirical_benchmark": f"OECD demography benchmarks 3-year survival at {survival.get('survival_rate_3_year_pct', 51.0)}% for {industry}.",
                "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                "reference_year": 2023,
            },
            {
                "category": "Execution Risk",
                "risk": "Solo Founder Capacity & Bandwidth Bottleneck",
                "severity": "High" if execution_score > 60 else "Low",
                "likelihood": "High" if team_size == 1 else "Low",
                "score": int(execution_score),
                "evidence_reasoning": f"Team capacity: founding team of {team_size} member(s) managing product, sales, and fulfillment.",
                "mitigation": "Add a complementary co-founder or strategic domain advisor to balance product development and sales.",
                "experiment": "Engage a technical or commercial advisor with relevant category track record.",
                "empirical_benchmark": "Teams of 2+ co-founders demonstrate 30% higher survival rates in Crunchbase venture data.",
                "compliance_type": "RECOMMENDED_INDUSTRY_STANDARD",
                "reference_year": 2023,
            },
            {
                "category": "Operational Risk",
                "risk": "Municipal Business & Compliance Friction",
                "severity": "Moderate" if regulatory_score > 40 else "Low",
                "likelihood": "Moderate",
                "score": int(regulatory_score),
                "evidence_reasoning": f"Regional business environment friction score is {base_friction:.1f}/100 in {country}.",
                "mitigation": "Secure municipal trade licenses and establish cloud redundancies to guard against local infrastructure interruptions.",
                "experiment": "Audit local regulatory filing requirements and verify compliance timeline.",
                "empirical_benchmark": f"World Bank Enterprise Surveys report {obstacles.get('tax_rates_as_major_obstacle_pct', 18.0)}% compliance burden in {country}.",
                "compliance_type": "MANDATORY_STATUTORY",
                "reference_year": 2023,
            },
        ]

        # Combined Quantified Risk Matrix
        matrix_items = industry_risks + macro_items

        return {
            "overall_risk_score": int(round(overall_risk)),
            "risk_tier": risk_tier,
            "formula_audit": composite,
            "factors": factors,
            "matrix": matrix_items,
            "industry_specific_risks": industry_risks,
            "financial_risk_profile": financial_risk_profile,
            "empirical_benchmarks": {
                "oecd_3_year_survival_pct": survival.get("survival_rate_3_year_pct"),
                "country_friction_score": obstacles.get("overall_business_environment_friction_score"),
                "primary_failure_frequency": failure_exhaustion_freq,
            },
            "predictive_metadata": {
                "methodology_type": "QUANTIFIED_RISK_ENGINE",
                "model_version": "v3.5.0-industry-aware",
                "authority": "FormulaEngine (Centralized Mathematical Authority)",
                "data_provenance": "World Bank Enterprise Surveys + OECD Demography + Crunchbase Failure Patterns",
                "legal_qualification_notice": (
                    "Regulatory citations, licensing classifications, and statutory compliance frameworks are provided "
                    "for risk-identification and due-diligence planning only. They do not constitute formal legal advice. "
                    "Founders must consult qualified statutory legal counsel and relevant licensing authorities prior to operational launch."
                ),
            },
        }


# Global singleton instance
risk_engine = StartupRiskEngine()
