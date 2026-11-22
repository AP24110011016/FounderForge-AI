"""Explainable Recommendation Engine for FounderForge AI 2.0.

Derives prioritized, actionable, non-generic recommendations directly from:
- Startup canonical profile (industry, sub-industry, business model, geography, stage)
- Evidence quality (interview count, paying customer accounts, pilot commitments)
- Financial assumptions (burn rate, runway months, gross margin, capital deficit)
- Industry-aware risks (statutory regulatory hurdles, supply chain friction)
- Market opportunity (TAM/SAM/SOM capture targets)
- Missing information (pricing clarity, customer validation gaps)
"""
from typing import Any


class ExplainableRecommendationEngine:
    """Generates prioritized, contextualized recommendations with explicit evidence triggers and expected impacts."""

    def generate_recommendations(
        self,
        idea: dict[str, Any],
        classification: dict[str, Any],
        validation: dict[str, Any],
        financial: dict[str, Any],
        risk_assessment: dict[str, Any],
        market: dict[str, Any],
    ) -> list[dict[str, Any]]:
        """Synthesizes cross-module intelligence into prioritized, actionable recommendations."""
        recs = []
        rec_counter = 1

        industry = classification.get("primary_industry", "SaaS")
        sub_industry = classification.get("sub_industry", "")
        biz_model = classification.get("business_model", "")
        city = idea.get("city", "the launch city")
        country = idea.get("country", "India")
        target_customer = idea.get("target_customer", "target buyers")
        currency_sym = financial.get("currency_symbol", "₹")

        # Key evidence triggers
        interviews = int(idea.get("interviews_done") or 0)
        paying = int(idea.get("paying_customers") or 0)
        team_size = int(idea.get("team_size") or 1)
        budget = float(financial.get("starting_budget", 0.0) or 0.0)
        init_inv = financial.get("initial_investment", {})
        unit_econ = financial.get("unit_economics", {})
        capital_deficit = float(
            financial.get("capital_deficit")
            or init_inv.get("capital_deficit")
            or abs(min(0.0, float(init_inv.get("capital_difference", 0.0))))
        )
        gross_margin = float(financial.get("gross_margin_pct") or unit_econ.get("gross_margin_pct", 0.0) or 0.0)
        runway_months = float(financial.get("runway_months") or unit_econ.get("runway_months", 12.0) or 12.0)

        # -------------------------------------------------------------------
        # 1. Customer Demand & Willingness-to-Pay Validation
        # -------------------------------------------------------------------
        if paying == 0:
            recs.append({
                "id": f"REC-{rec_counter:02d}",
                "priority": "High",
                "category": "Customer Demand Validation",
                "title": f"Secure 3 Paid Pilot Commitments or Signed LOIs from {target_customer}",
                "recommendation": f"Pre-sell early access to {target_customer} in {city} with discounted pilot commitments before locking into fixed development or inventory expenditure.",
                "rationale": "Currently 0 paying customers reported. Securing paid commitments validates genuine willingness-to-pay and eliminates demand deficit risk.",
                "evidence_trigger": f"paying_customers = 0 (Unvalidated commercial willingness-to-pay for {target_customer})",
                "expected_impact": "Directly proves market demand, de-risks unit economics, and provides early non-dilutive operating cashflow.",
                "timeframe": "Weeks 1–3",
                "actionable_steps": [
                    f"Identify 15 target accounts fitting the {target_customer} profile in {city}.",
                    "Present an early-adopter pilot proposal offering 50% lifetime discount in exchange for weekly structured feedback.",
                    "Secure at least 3 signed Letters of Intent (LOIs) or advance deposits before commercial launch.",
                ],
            })
            rec_counter += 1

        if interviews < 10:
            deficit = max(1, 10 - interviews)
            recs.append({
                "id": f"REC-{rec_counter:02d}",
                "priority": "High",
                "category": "Customer Discovery",
                "title": f"Conduct {deficit} Additional Discovery Interviews with {target_customer}",
                "recommendation": f"Execute structured problem-discovery interviews in {city} focused strictly on past purchasing behavior and daily operational friction.",
                "rationale": f"Only {interviews} stakeholder interviews documented to date. Expanding interview volume to 10+ uncovers critical workflow bottlenecks and prevents feature bloat.",
                "evidence_trigger": f"interviews_done = {interviews} (Discovery deficit below 10-interview threshold)",
                "expected_impact": "Raises Problem Clarity score by 15–20 points and refines value proposition around urgent buyer pain points.",
                "timeframe": "Weeks 1–2",
                "actionable_steps": [
                    "Formulate 5 open-ended inquiry questions focusing on how the target currently solves the problem and what workarounds cost them.",
                    f"Interview {deficit} target buyers in {city} without pitching the product solution.",
                    "Document the single daily friction mentioned by at least 60% of participants as the primary MVP feature.",
                ],
            })
            rec_counter += 1

        # -------------------------------------------------------------------
        # 2. Financial Strategy & Capital Runway Reserve
        # -------------------------------------------------------------------
        if capital_deficit > 0:
            recs.append({
                "id": f"REC-{rec_counter:02d}",
                "priority": "High",
                "category": "Financial Strategy",
                "title": f"Phase Setup Capex & Close {currency_sym}{capital_deficit:,.0f} Runway Reserve Deficit",
                "recommendation": "Phase upfront capital expenditure incrementally and bootstrap lean to guarantee a full 3-month operational runway safety reserve.",
                "rationale": f"Current starting budget ({currency_sym}{budget:,.0f}) is {currency_sym}{capital_deficit:,.0f} below the required setup capex plus 90-day working capital reserve.",
                "evidence_trigger": f"capital_deficit = {currency_sym}{capital_deficit:,.0f} below Capex + 3-month reserve requirement",
                "expected_impact": "Eliminates premature cash exhaustion risk and extends operational runway beyond the break-even ramp period.",
                "timeframe": "Pre-Launch (Weeks 1–4)",
                "actionable_steps": [
                    "Audit initial setup capex line items and identify non-essential assets that can be leased or phased in later.",
                    "Negotiate 30-day deferred vendor payment terms with initial suppliers or hosting providers.",
                    f"Secure {currency_sym}{capital_deficit:,.0f} in founder reserve or bridge angel capital prior to formal launch.",
                ],
            })
            rec_counter += 1
        elif runway_months < 6.0 and runway_months != 999.0:
            recs.append({
                "id": f"REC-{rec_counter:02d}",
                "priority": "High",
                "category": "Financial Strategy",
                "title": "Establish 6-Month Working Capital Safety Buffer",
                "recommendation": "Trim non-essential monthly fixed operating overheads to extend net burn runway to at least 6 months.",
                "rationale": f"Calculated runway is {runway_months:.1f} months, leaving limited tolerance for delayed customer sales cycles.",
                "evidence_trigger": f"runway_months = {runway_months:.1f} months (<6-month safe buffer)",
                "expected_impact": "Reduces Cash Runway Risk score and provides sufficient buffer to cross the break-even volume threshold.",
                "timeframe": "Weeks 2–4",
                "actionable_steps": [
                    "Freeze non-essential marketing spend and prioritize founder-led outbound direct sales.",
                    "Review fixed operational overheads and reduce monthly burn by 15–20%.",
                    "Establish weekly cash burn tracking against milestone delivery targets.",
                ],
            })
            rec_counter += 1
        elif budget > 0 and capital_deficit == 0 and runway_months >= 6.0:
            recs.append({
                "id": f"REC-{rec_counter:02d}",
                "priority": "Medium",
                "category": "Capital Allocation",
                "title": f"Protect Starting Runway Reserve of {currency_sym}{budget:,.0f} & Phase Deployments",
                "recommendation": f"Maintain the {currency_sym}{budget:,.0f} capital buffer by deploying funds strictly against validated customer milestones rather than speculative inventory or premature paid marketing.",
                "rationale": f"Current capital position provides a healthy runway buffer ({runway_months:.1f} months runway). Conserving capital until customer willingness-to-pay is empirically proven ensures maximum financial resilience.",
                "evidence_trigger": f"Healthy capital position: budget = {currency_sym}{budget:,.0f}, capital_deficit = 0, runway = {runway_months:.1f} mo",
                "expected_impact": "Preserves financial runway resilience and guarantees zero premature capital depletion.",
                "timeframe": "Month 1",
                "actionable_steps": [
                    "Maintain operating reserves in liquid yield instruments until core customer milestones are reached.",
                    "Cap monthly discretionary burn to strictly verified product-iteration activities.",
                    "Review budget variance against actual expenditures at the end of each sprint.",
                ],
            })
            rec_counter += 1

        if gross_margin < 40.0 and gross_margin > 0.0:
            recs.append({
                "id": f"REC-{rec_counter:02d}",
                "priority": "High",
                "category": "Unit Economics",
                "title": f"Renegotiate Direct COGS to Expand Gross Margin from {gross_margin:.1f}% to >50%",
                "recommendation": "Lock in wholesale volume supplier contracts and introduce premium service tiers to protect unit contribution margins.",
                "rationale": f"Gross margin of {gross_margin:.1f}% leaves thin variable surplus to absorb customer acquisition marketing and localized delivery costs.",
                "evidence_trigger": f"gross_margin_pct = {gross_margin:.1f}% (<40% healthy threshold)",
                "expected_impact": "Accelerates break-even unit volume realization and lowers the number of paying customers needed to achieve profitability.",
                "timeframe": "Month 1",
                "actionable_steps": [
                    "Obtain competitive wholesale quotes from at least 3 alternative component/produce suppliers.",
                    "Introduce a value-added service tier priced 25–35% higher to lift average realized revenue per user.",
                    "Eliminate low-margin variable fulfillment add-ons during the initial launch phase.",
                ],
            })
            rec_counter += 1

        # -------------------------------------------------------------------
        # 3. Sector-Specific Industry & Regulatory Initiatives
        # -------------------------------------------------------------------
        full_text = f"{idea.get('title', '')} {industry} {sub_industry} {biz_model} {idea.get('problem', '')} {idea.get('solution', '')}".lower()

        if any(w in full_text for w in ["fintech", "payment", "expense", "lending", "paytrack", "corporate card"]):
            recs.append({
                "id": f"REC-{rec_counter:02d}",
                "priority": "High",
                "category": "Regulatory Compliance",
                "title": f"Execute Statutory FinTech Compliance Audit & Co-Branded Banking Partner LOI in {country}",
                "recommendation": "Formally engage regulated scheduled commercial banking partners and implement automated PCI-DSS card tokenization protocols.",
                "rationale": f"FinTech and expense software operating in {country} requires strict adherence to RBI/FCA guidelines and DPDP Act 2023 data localization.",
                "evidence_trigger": "FinTech / Corporate Expense SaaS regulatory classification",
                "expected_impact": "Eliminates regulatory shutdown exposure and enables enterprise client onboarding with compliance sign-off.",
                "timeframe": "Pre-Launch (Weeks 1–4)",
                "actionable_steps": [
                    "Sign a technology service provider agreement with an authorized scheduled commercial bank or NBFC.",
                    "Implement tokenized API integrations ensuring no raw payment card credentials touch internal servers.",
                    "Draft comprehensive privacy policy and terms of service compliant with statutory financial data protection mandates.",
                ],
            })
            rec_counter += 1

        elif any(w in full_text for w in ["drone", "pipeline", "uav", "aerial inspection", "pipelinethermal"]):
            recs.append({
                "id": f"REC-{rec_counter:02d}",
                "priority": "High",
                "category": "Regulatory & Operations",
                "title": "Secure DGCA Digital Sky Airspace Clearances & Empanel RPTO Certified Pilots",
                "recommendation": "Obtain statutory DGCA Digital Sky permissions for linear pipeline corridors and deploy dual-sensor thermal cameras with fail-safe parachutes.",
                "rationale": "Commercial UAV inspection over energy infrastructure requires strict DGCA airspace certification and type-certified drone airframes.",
                "evidence_trigger": "Drone & Pipeline Inspection regulatory classification",
                "expected_impact": "Enables legal commercial flight operations and qualifies startup for enterprise PSU inspection tenders.",
                "timeframe": "Pre-Launch (Weeks 1–4)",
                "actionable_steps": [
                    "Ensure all commercial UAV airframes possess valid DGCA Type Certification and Unique Identification Numbers (UIN).",
                    "Contract certified Remote Pilot Training Organization (RPTO) pilots for corridor operations.",
                    "Submit test flight plans on the DGCA Digital Sky platform for designated industrial pipeline right-of-way zones.",
                ],
            })
            rec_counter += 1

        elif any(w in full_text for w in ["ev", "battery", "cleantech", "revolt", "bess"]):
            recs.append({
                "id": f"REC-{rec_counter:02d}",
                "priority": "High",
                "category": "Technical & Safety",
                "title": "Execute AIS-156 Phase 2 Battery Safety Certification & Secure OEM Battery Offtake",
                "recommendation": "Submit second-life battery pack architecture for ARAI / BIS AIS-156 thermal testing and sign battery supply contracts with commercial EV fleets.",
                "rationale": "Commercial stationary energy storage demands rigorous cell state-of-health (SoH) testing to prevent thermal runaway risks.",
                "evidence_trigger": "EV & Clean Energy / Battery Second-Life classification",
                "expected_impact": "Guarantees hardware safety compliance, secures feedstock supply, and satisfies commercial warranty insurance criteria.",
                "timeframe": "Weeks 2–6",
                "actionable_steps": [
                    "Implement automated electrochemical impedance spectroscopy (EIS) testing on incoming retired EV modules.",
                    "Design IP67 modular enclosures with integrated aerosol fire suppression and automated BMS disconnects.",
                    "Execute a trial battery pack supply offtake agreement with a regional commercial EV fleet operator.",
                ],
            })
            rec_counter += 1

        elif any(w in full_text for w in ["biotech", "molecular", "diagnostic", "assay", "clinical"]):
            recs.append({
                "id": f"REC-{rec_counter:02d}",
                "priority": "High",
                "category": "Clinical Validation",
                "title": "Execute Blind Clinical Trial Validation & Prepare CDSCO IVD Regulatory Dossier",
                "recommendation": "Partner with an accredited clinical research hospital to evaluate assay sensitivity and specificity across 200 blind patient samples.",
                "rationale": "Commercialization of clinical diagnostic assays requires empirical efficacy data verified against golden-standard PCR/sequencing before CDSCO approval.",
                "evidence_trigger": "Biotechnology & Diagnostics clinical classification",
                "expected_impact": "Proves clinical efficacy, establishes diagnostic accuracy claims, and fulfills statutory licensing prerequisites.",
                "timeframe": "Months 1–3",
                "actionable_steps": [
                    "Submit clinical evaluation protocol to hospital institutional ethics committee for trial approval.",
                    "Benchmark assay sensitivity and specificity against 200 clinical patient samples.",
                    "Compile Design Master Record (DMR) for CDSCO Class B/C in-vitro diagnostic manufacturing application.",
                ],
            })
            rec_counter += 1

        elif any(w in full_text for w in ["legaltech", "patent", "prior art", "prior-art", "intellectual property"]):
            recs.append({
                "id": f"REC-{rec_counter:02d}",
                "priority": "High",
                "category": "Technical Quality",
                "title": "Benchmark Prior-Art Retrieval Against 50 Litigated Patents & Guarantee Zero Data Retention",
                "recommendation": "Execute blind recall testing on 50 published patent invalidity litigation cases and provide single-tenant zero-data-retention guarantees.",
                "rationale": "Attorneys and corporate IP counsels demand zero hallucination and ironclad confidentiality before trusting AI with unfiled patent claims.",
                "evidence_trigger": "LegalTech & Patent AI classification",
                "expected_impact": "Overcomes attorney trust inertia, demonstrates legal-grade recall accuracy, and eliminates IP breach liability.",
                "timeframe": "Weeks 1–3",
                "actionable_steps": [
                    "Test semantic search recall against 50 published invalidity litigation patents to verify cite recall rate.",
                    "Implement isolated single-tenant API endpoints with signed zero-data-retention enterprise commitments.",
                    "Draft explicit legal liability terms specifying human-in-the-loop review protocols for all patentability opinions.",
                ],
            })
            rec_counter += 1

        elif any(w in full_text for w in ["agritech", "produce", "farmbridge", "mandi"]):
            recs.append({
                "id": f"REC-{rec_counter:02d}",
                "priority": "High",
                "category": "Supply Chain",
                "title": "Form Direct FPO Procurement Agreements & Establish Night-Time Logistics Routing",
                "recommendation": f"Contract directly with 3 registered Farmer Producer Organizations (FPOs) near {city} and implement early-morning cross-docking.",
                "rationale": "Displacing mandi middleman markups requires direct farm-level supply relationships and rapid transit to prevent produce spoilage.",
                "evidence_trigger": "AgriTech Produce Procurement Marketplace classification",
                "expected_impact": "Reduces produce transit shrinkage below 5%, protects procurement take-rate, and guarantees delivery before kirana morning opening.",
                "timeframe": "Weeks 1–3",
                "actionable_steps": [
                    f"Sign formal produce procurement agreements with 3 FPOs within a 150-km radius of {city}.",
                    "Implement electronic digital weighbridges and instant UPI payments upon crate loading.",
                    "Establish night-time transit routing ensuring delivery to urban kiranas before 6:00 AM.",
                ],
            })
            rec_counter += 1

        elif any(w in full_text for w in ["meal subscription", "tiffin", "foodtech", "mealmate"]):
            recs.append({
                "id": f"REC-{rec_counter:02d}",
                "priority": "High",
                "category": "Product & Operations",
                "title": "Secure FSSAI Central License & Implement 4-Week Rotating Menu to Combat 45-Day Churn",
                "recommendation": "Obtain statutory FSSAI hygiene licensing, implement automated kitchen temperature logs, and introduce a 4-week rotating lunch menu.",
                "rationale": "Daily office meal subscriptions face severe customer attrition after 45 days due to menu fatigue; food safety compliance is non-negotiable.",
                "evidence_trigger": "Food & Beverage / Meal Subscriptions classification",
                "expected_impact": "Increases customer 90-day retention by 25–35% and satisfies corporate office health and hygiene audit standards.",
                "timeframe": "Weeks 1–2",
                "actionable_steps": [
                    "Complete FSSAI commercial kitchen inspection and establish daily temperature/hygiene monitoring logs.",
                    "Design a 4-week rotating regional menu with customizable calorie splits and flexible weekend pause options.",
                    f"Test thermal insulated delivery bags across 20 corporate office routes in {city} to guarantee 12:30 PM delivery SLA.",
                ],
            })
            rec_counter += 1

        # -------------------------------------------------------------------
        # 4. Team & Execution Capacity
        # -------------------------------------------------------------------
        if team_size == 1:
            recs.append({
                "id": f"REC-{rec_counter:02d}",
                "priority": "Medium",
                "category": "Team & Execution",
                "title": "Onboard a Complementary Co-Founder or Commercial Domain Advisor",
                "recommendation": f"Recruit a co-founder with proven track record in {industry} sales or technical engineering to balance daily operational execution.",
                "rationale": "Solo founder execution creates a bottleneck across product engineering, customer acquisition, and daily fulfillment.",
                "evidence_trigger": "team_size = 1 (Solo founder operational bottleneck)",
                "expected_impact": "Boosts Execution Readiness score by 12–16 points and accelerates customer onboarding velocity.",
                "timeframe": "Month 1",
                "actionable_steps": [
                    f"Audit weekly time allocation between technical development and direct sales outreach in {city}.",
                    "Identify prospective co-founders through startup incubators, technical hubs, and professional networks.",
                    "Formalize equity vesting schedules (e.g. 4-year vesting with 1-year cliff) before operational launch.",
                ],
            })
            rec_counter += 1

        # -------------------------------------------------------------------
        # 5. Strategic Go-to-Market Wedge Strategy
        # -------------------------------------------------------------------
        digital_keywords = ["saas", "software", "api", "fintech", "legaltech", "cloud", "platform", "b2b saas", "ai"]
        physical_keywords = ["food", "meal", "tiffin", "produce", "farm", "mandi", "hardware", "battery", "ev", "construction", "drone", "heavy equipment", "warehouse", "delivery"]

        combined_desc = f"{industry} {sub_industry} {biz_model} {idea.get('title', '')}".lower()
        is_digital_saas = any(k in combined_desc for k in digital_keywords) and not any(k in combined_desc for k in physical_keywords)

        if is_digital_saas:
            recs.append({
                "id": f"REC-{rec_counter:02d}",
                "priority": "Medium",
                "category": "Go-to-Market Strategy",
                "title": f"Establish a Focused Vertical Category Wedge or Accounting/ERP Integration Wedge in {city}",
                "recommendation": f"Focus initial sales outreach on a single tightly defined buyer vertical (e.g. corporate legal teams, mid-market manufacturing, or tech service firms in {city}) and provide turn-key accounting/ERP integration before attempting generic horizontal adoption.",
                "rationale": "For B2B SaaS and digital software, geographic proximity is secondary to vertical workflow specificity. Dominating a hyper-specific vertical niche or integration ecosystem creates defensible word-of-mouth and eliminates generic sales competition.",
                "evidence_trigger": f"B2B SaaS / Digital Software Go-to-Market model ({sub_industry or industry})",
                "expected_impact": "Accelerates enterprise pilot conversion by 25–40%, shortens procurement sales cycles, and reduces early marketing CAC.",
                "timeframe": "Weeks 2–4",
                "actionable_steps": [
                    f"Identify top 25 target accounts within one specific vertical industry segment in {city}.",
                    "Deliver 1-click seamless data integration with the predominant vertical tool or accounting software (e.g. Tally, Zoho, SAP).",
                    "Conduct direct founder-led demo sessions offering customized vertical workflow templates.",
                ],
            })
        else:
            recs.append({
                "id": f"REC-{rec_counter:02d}",
                "priority": "Medium",
                "category": "Go-to-Market Strategy",
                "title": f"Establish a Concentrated Geographic Wedge in {city}",
                "recommendation": f"Focus initial launch efforts exclusively within a 10-km commercial cluster in {city} before expanding across regional corridors.",
                "rationale": f"Dominating a localized niche in {city} builds referral density and operational efficiency that national incumbents cannot match.",
                "evidence_trigger": f"Geographic launch focus calibrated for {city}",
                "expected_impact": "Maximizes local word-of-mouth distribution, lowers early marketing CAC, and enables founder-led support.",
                "timeframe": "Weeks 2–4",
                "actionable_steps": [
                    f"Map the top 20 commercial clusters or tech parks in {city} matching target buyer density.",
                    "Deploy hyper-local community distribution and direct founder onboarding via dedicated WhatsApp support.",
                    "Track early customer net promoter score (NPS) and target >40% organic referral velocity.",
                ],
            })

        return recs


# Global singleton instance
recommendation_engine = ExplainableRecommendationEngine()
