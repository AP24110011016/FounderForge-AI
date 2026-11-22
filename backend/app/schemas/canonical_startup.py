"""Canonical Startup Feature Schema for FounderForge AI 2.0.

Provides a unified, standardized representation of startup profiles across all industries,
geographies, business models, and intelligence engines.
"""
from typing import Any, Optional
from pydantic import BaseModel, Field


class RevenueStream(BaseModel):
    """Individual revenue stream model for multi-stream and hybrid businesses."""
    name: str = Field(..., description="Revenue stream title (e.g. Software Subscription, Marketplace Commission)")
    stream_type: str = Field("subscription", description="subscription, transaction, commission, licensing, ad, service")
    payer: str = Field("customer", description="Target economic entity paying this stream")
    pricing_unit: str = Field("monthly_seat", description="Unit of measurement (seat, order, hour, transaction)")
    price_per_unit: float = Field(0.0, description="Nominal unit pricing")
    volume_units_per_month: float = Field(0.0, description="Monthly volume of paying units")
    monthly_gross_revenue: float = Field(0.0, description="price_per_unit * volume_units_per_month")
    variable_cost_per_unit: float = Field(0.0, description="Direct fulfillment COGS per unit")
    contribution_margin_pct: float = Field(0.0, description="Unit contribution margin percentage")


class StartupIdentity(BaseModel):
    id: Optional[int] = None
    title: str = Field(..., description="Startup brand name or project title")
    industry: str = Field("Other", description="Primary industry category")
    founder_selected_industry: str = Field("", description="Founder-selected primary industry")
    ai_validated_industry: str = Field("", description="AI-validated primary industry")
    is_category_mismatched: bool = Field(False, description="Flag indicating divergence between founder selection and AI inference")
    category_mismatch_reason: Optional[str] = Field(None, description="Detailed explanation of category mismatch if detected")
    classification_confidence: float = Field(0.85, description="Confidence score from 0.0 to 1.0 based on evidence")
    classification_confidence_label: str = Field("High", description="High, Moderate, Low / Uncertain")
    classification_ambiguity_notes: Optional[str] = Field(None, description="Explanation if classification is uncertain")
    sub_industry: str = Field("General", description="Vertical sub-sector")
    business_type: str = Field("digital", description="digital, physical, hybrid")
    business_model: str = Field("B2B SaaS", description="Primary operating model")
    revenue_models: list[str] = Field(default_factory=list, description="All applicable revenue models")
    product_category: str = Field("Software", description="Platform, hardware, service, D2C")
    stage: str = Field("Idea / Pre-Seed", description="Idea, MVP, Pilot, Early Traction, Scaling")
    original_description: str = Field("", description="Unmodified founder description retained for auditability")
    operating_model: str = Field("", description="How the product or service is delivered")
    classification_status: str = Field("classified", description="classified, tentative, or needs_review")
    validation_warnings: list[str] = Field(default_factory=list)


class ProblemAndProduct(BaseModel):
    problem_statement: str = Field("", description="Concise customer pain point")
    problem_severity: str = Field("High", description="Critical, High, Moderate, Low")
    problem_frequency: str = Field("Daily", description="Daily, Weekly, Monthly, Occasional")
    problem_clarity_score: float = Field(75.0, description="Clarity index from 0 to 100")
    proposed_solution: str = Field("", description="Concise product solution")
    solution_differentiation: str = Field("", description="Unique value proposition against alternatives")
    product_complexity: str = Field("Moderate", description="Low, Moderate, High, Extreme")
    technology_dependency: str = Field("Standard Cloud/AI", description="Tech requirements")
    mvp_feasibility_score: float = Field(80.0, description="0 to 100 operational feasibility")


class CustomerProfile(BaseModel):
    target_customer: str = Field("", description="Target buyer/customer segment")
    customer_segment: str = Field("", description="Market tier or industry segment")
    primary_user: str = Field("", description="Day-to-day product user")
    economic_buyer: str = Field("", description="Payer with budget approval")
    decision_maker: str = Field("", description="Approving authority")
    customer_archetype: str = Field("B2B", description="B2B, B2C, B2B2C, B2G")
    city: str = Field("India", description="Target launch city")
    state: str = Field("", description="State or province")
    country: str = Field("India", description="Country")
    city_tier: str = Field("Tier 2", description="Metro, Tier 1, Tier 2, Tier 3, Global Hub")


class MarketProfile(BaseModel):
    tam_estimate: float = Field(0.0, description="Total Addressable Market in currency units")
    sam_estimate: float = Field(0.0, description="Serviceable Addressable Market in currency units")
    som_estimate: float = Field(0.0, description="Serviceable Obtainable Market in currency units")
    market_growth_pct: float = Field(12.5, description="Annual market compound growth rate %")
    demand_signals: list[str] = Field(default_factory=list, description="Qualitative demand indicators")
    industry_saturation_level: str = Field("Moderate", description="Low, Moderate, High, Saturated")
    competitor_count: int = Field(0, description="Number of identified incumbents and alternatives")
    competitive_intensity_score: float = Field(50.0, description="0 to 100 index")


class FounderAndTeam(BaseModel):
    team_size: int = Field(1, description="Founding team capacity")
    founder_experience_years: float = Field(2.0, description="Cumulative domain experience")
    domain_expertise: str = Field("Moderate", description="Deep, Moderate, Emerging")
    technical_capability: str = Field("Full-Stack", description="Technical readiness")
    business_capability: str = Field("Commercial", description="Sales and operations capacity")
    skill_gaps: list[str] = Field(default_factory=list, description="Identified organizational needs")


class ValidationTraction(BaseModel):
    interviews_done: int = Field(0, description="Target customer discovery interviews conducted")
    waitlist_count: int = Field(0, description="Pre-launch waitlist signups")
    pilot_count: int = Field(0, description="Unpaid or proof-of-concept pilot accounts")
    paying_customers: int = Field(0, description="Committed paying customer accounts")
    active_users: int = Field(0, description="Monthly active users or daily orders")
    signed_lois: int = Field(0, description="Signed Letters of Intent")


class FinancialProfile(BaseModel):
    currency: str = Field("INR", description="INR, USD, GBP, EUR")
    currency_symbol: str = Field("₹", description="Symbol")
    starting_budget: float = Field(0.0, description="Available starting founder capital")
    setup_capex: float = Field(0.0, description="One-time upfront capital expenditure")
    working_capital_reserve_3m: float = Field(0.0, description="3-month fixed burn safety runway")
    total_initial_investment: float = Field(0.0, description="Capex + 3M Working Capital Reserve")
    capital_surplus_or_deficit: float = Field(0.0, description="Starting budget - total initial investment")
    capital_status: str = Field("Adequate", description="Well Capitalized, Balanced, Deficit")
    capital_surplus: float = Field(0.0, description="Starting budget surplus above initial capital")
    capital_deficit: float = Field(0.0, description="Starting budget shortfall below initial capital")
    reserve_months: int = Field(3, description="Working capital reserve buffer in months")
    revenue_streams: list[RevenueStream] = Field(default_factory=list)
    gmv: float = Field(0.0, description="Marketplace Gross Merchandise Value")
    take_rate_pct: float = Field(0.0, description="Marketplace commission rate percentage")
    variable_cost_per_unit: float = Field(0.0, description="Direct variable fulfillment cost per unit")
    contribution_per_unit: float = Field(0.0, description="Selling price minus variable cost per unit")
    contribution_margin_ratio: float = Field(0.0, description="Contribution / Revenue ratio")
    simple_payback_months: Optional[float] = Field(None, description="Initial investment / monthly net cash flow")
    simple_payback_display: str = Field("", description="Human-readable payback status")
    customers_count: int = Field(0, description="Projected paying customers/accounts")
    monthly_gross_revenue: float = Field(0.0, description="Sum of monthly revenue across all streams")
    direct_cogs: float = Field(0.0, description="Direct cost of fulfillment")
    gross_profit: float = Field(0.0, description="Gross revenue - direct cogs")
    gross_margin_pct: float = Field(0.0, description="(Gross profit / revenue) * 100")
    monthly_fixed_opex: float = Field(0.0, description="Fixed monthly overhead")
    operating_profit: float = Field(0.0, description="Gross profit - fixed opex (EBITDA)")
    monthly_net_profit: float = Field(0.0, description="Operating profit - tax")
    net_margin_pct: float = Field(0.0, description="(Net profit / revenue) * 100")
    monthly_gross_burn: float = Field(0.0, description="Total monthly cash outlays")
    monthly_net_burn: float = Field(0.0, description="Gross burn - cash inflows")
    runway_months: float = Field(12.0, description="Available cash / net burn")
    breakeven_units: float = Field(0.0, description="Fixed costs / unit contribution margin")
    breakeven_monthly_revenue: float = Field(0.0, description="Fixed costs / contribution margin ratio")
    cac: float = Field(0.0, description="Customer acquisition cost")
    ltv: float = Field(0.0, description="Customer lifetime value")
    ltv_cac_ratio: float = Field(0.0, description="LTV / CAC")


class ExecutionProfile(BaseModel):
    launch_timeline_days: int = Field(90, description="Target MVP launch window")
    product_stage: str = Field("Prototype", description="Concept, Wireframe, Prototype, Live Beta, V1.0")
    operational_complexity: str = Field("Moderate", description="Low, Moderate, High, Complex")
    distribution_strategy: str = Field("Direct Outbound & Inbound Content", description="GTM channels")
    regulatory_constraints: list[str] = Field(default_factory=list, description="Compliance requirements")


class ExternalEvidenceProfile(BaseModel):
    macro_indicators: dict[str, Any] = Field(default_factory=dict, description="World Bank WDI data")
    business_obstacles: dict[str, Any] = Field(default_factory=dict, description="World Bank Enterprise Surveys")
    industry_survival_benchmark: dict[str, Any] = Field(default_factory=dict, description="OECD Demography")
    industry_innovation_benchmark: dict[str, Any] = Field(default_factory=dict, description="OECD Innovation")
    gem_ecosystem_context: dict[str, Any] = Field(default_factory=dict, description="GEM metrics")
    india_startup_benchmark: dict[str, Any] = Field(default_factory=dict, description="CREST IIT Madras")
    failure_patterns: list[dict[str, Any]] = Field(default_factory=list, description="Crunchbase failure patterns")
    evidence_coverage_pct: int = Field(35, description="Percentage of claims backed by verified data")
    confidence_level: str = Field("Moderate", description="High, Moderate, Initial Hypothesis")


class CanonicalStartupProfile(BaseModel):
    """The canonical startup profile consumed across all FounderForge AI intelligence engines."""
    identity: StartupIdentity
    problem_and_product: ProblemAndProduct
    customer: CustomerProfile
    market: MarketProfile
    team: FounderAndTeam
    validation: ValidationTraction
    financial: FinancialProfile
    execution: ExecutionProfile
    evidence: ExternalEvidenceProfile
    assumptions: list[str] = Field(default_factory=list)
    uncertainty_notes: list[str] = Field(default_factory=list)
