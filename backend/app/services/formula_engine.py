"""Central Mathematical Formula Engine for FounderForge AI 2.0.

Provides rigorous, transparent, auditable calculations for:
- Single & Multi-Stream Revenue, MRR, ARR
- GAAP Profit Hierarchy (Gross Profit, Gross Margin, Operating Profit, Net Profit, Net Margin)
- Cashflow Dynamics (Gross Burn, Net Burn, Safety Runway)
- Unit Economics & Break-Even (Contribution Margin, Contribution Ratio, Break-Even Units & Revenue)
- Customer Lifetime Economics (CAC, LTV, LTV/CAC Ratio)
- Market Sizing (Defensible TAM, SAM, SOM)
- SaaS Cohort Dynamics (Growth Rate, Churn Rate, Retention Rate)
- Multi-Factor Weighted Feasibility & Risk Indexing

Rules:
- NEVER uses eval()
- Full division-by-zero protection and zero/negative burn guards
- Returns structured audit objects containing metric, value, formula string, inputs, and interpretation
"""
from datetime import datetime, timezone
import math
from typing import Any, Optional


def _now_iso():
    return datetime.now(timezone.utc).isoformat()


class FormulaEngine:
    """Central calculation engine returning explainable, auditable metric dictionaries."""

    @staticmethod
    def _result(
        metric: str,
        value: float,
        formula: str,
        inputs: dict[str, Any],
        interpretation: str,
        currency: str = "INR",
        period: str = "monthly",
        calculation_type: str = "derived",
        source_type: str = "formula_engine",
        confidence: str = "High",
        assumptions: Optional[list[str]] = None,
    ) -> dict[str, Any]:
        return {
            "metric": metric,
            "value": round(float(value), 2) if isinstance(value, (int, float)) else value,
            "currency": currency,
            "period": period,
            "formula": formula,
            "inputs": inputs,
            "calculation_type": calculation_type,
            "data_source": source_type,
            "interpretation": interpretation,
            "confidence": confidence,
            "assumptions": assumptions or [],
            "calculated_at": _now_iso(),
        }

    # 1. Revenue & MRR / ARR
    def calculate_revenue(
        self,
        customers: float,
        price_per_unit: float,
        frequency_per_month: float = 1.0,
        currency: str = "INR",
    ) -> dict[str, Any]:
        c = max(0.0, float(customers))
        p = max(0.0, float(price_per_unit))
        f = max(0.0, float(frequency_per_month))
        rev = c * p * f
        return self._result(
            metric="Monthly Gross Revenue",
            value=rev,
            formula="Number of Paying Customers × Unit Price × Monthly Frequency",
            inputs={"customers": c, "unit_price": p, "monthly_frequency": f},
            interpretation=f"Projected gross monthly platform revenue from {int(c)} paying units.",
            currency=currency,
            period="monthly",
        )

    def calculate_multi_stream_revenue(
        self,
        streams: list[dict[str, Any]],
        currency: str = "INR",
    ) -> dict[str, Any]:
        total_rev = 0.0
        stream_breakdown = []
        for s in streams:
            name = s.get("name", "Stream")
            vol = max(0.0, float(s.get("volume", s.get("volume_units_per_month", 0))))
            pr = max(0.0, float(s.get("price", s.get("price_per_unit", 0))))
            st_rev = vol * pr
            total_rev += st_rev
            stream_breakdown.append({"stream": name, "volume": vol, "price": pr, "monthly_revenue": round(st_rev, 2)})

        return self._result(
            metric="Total Multi-Stream Monthly Revenue",
            value=total_rev,
            formula="Sum of (Stream Volume × Stream Unit Price) across all revenue streams",
            inputs={"streams_count": len(streams), "breakdown": stream_breakdown},
            interpretation=f"Aggregated monthly gross revenue from {len(streams)} distinct monetization streams.",
            currency=currency,
            period="monthly",
        )

    def calculate_mrr(self, active_subscribers: float, avg_monthly_subscription_price: float, currency: str = "INR") -> dict[str, Any]:
        sub = max(0.0, float(active_subscribers))
        pr = max(0.0, float(avg_monthly_subscription_price))
        mrr = sub * pr
        return self._result(
            metric="Monthly Recurring Revenue (MRR)",
            value=mrr,
            formula="Active Paying Subscribers × Average Monthly Subscription Price",
            inputs={"active_subscribers": sub, "avg_monthly_subscription_price": pr},
            interpretation="Contracted recurring baseline revenue expected each operational month.",
            currency=currency,
            period="monthly",
        )

    def calculate_arr(self, mrr: float, currency: str = "INR") -> dict[str, Any]:
        m = max(0.0, float(mrr))
        arr = m * 12.0
        return self._result(
            metric="Annual Recurring Revenue (ARR)",
            value=arr,
            formula="Monthly Recurring Revenue (MRR) × 12",
            inputs={"monthly_recurring_revenue": m},
            interpretation="Annualized run-rate of recurring subscription software/service contracts.",
            currency=currency,
            period="annual",
        )

    # 2. GAAP Profit Hierarchy
    def calculate_gross_profit(self, revenue: float, cogs: float, currency: str = "INR") -> dict[str, Any]:
        rev = max(0.0, float(revenue))
        cg = max(0.0, float(cogs))
        gp = rev - cg
        return self._result(
            metric="Gross Profit",
            value=gp,
            formula="Revenue − Cost of Goods Sold (Direct COGS)",
            inputs={"revenue": rev, "direct_cogs": cg},
            interpretation="Surplus generated after paying direct variable delivery and server fulfillment costs.",
            currency=currency,
            period="monthly",
        )

    def calculate_gross_margin(self, gross_profit: float, revenue: float) -> dict[str, Any]:
        rev = float(revenue)
        gp = float(gross_profit)
        margin_pct = (gp / rev * 100.0) if rev > 0 else 0.0
        return self._result(
            metric="Gross Margin Percentage",
            value=round(margin_pct, 2),
            formula="(Gross Profit ÷ Revenue) × 100",
            inputs={"gross_profit": gp, "revenue": rev},
            interpretation=f"{margin_pct:.1f}% of revenue retained after direct variable delivery expenses.",
            currency="PERCENT",
            period="monthly",
        )

    def calculate_operating_profit(self, gross_profit: float, fixed_opex: float, currency: str = "INR") -> dict[str, Any]:
        gp = float(gross_profit)
        op = max(0.0, float(fixed_opex))
        ebitda = gp - op
        return self._result(
            metric="Operating Profit (EBITDA)",
            value=ebitda,
            formula="Gross Profit − Monthly Fixed Operating Expenses (Capex excluded)",
            inputs={"gross_profit": gp, "fixed_operating_expenses": op},
            interpretation="Operational earnings before corporate taxes and capital financing deductions.",
            currency=currency,
            period="monthly",
        )

    def calculate_net_profit(self, operating_profit: float, tax_rate_pct: float = 25.0, currency: str = "INR") -> dict[str, Any]:
        op = float(operating_profit)
        tax = max(0.0, round(op * (tax_rate_pct / 100.0), 2)) if op > 0 else 0.0
        net = op - tax
        return self._result(
            metric="Monthly Net Profit",
            value=net,
            formula="Operating Profit − Tax Provision",
            inputs={"operating_profit": op, "tax_rate_pct": tax_rate_pct, "tax_provision": tax},
            interpretation="Final bottom-line earnings retained by the business.",
            currency=currency,
            period="monthly",
        )

    def calculate_working_capital_reserve(
        self, monthly_fixed_opex: float, reserve_months: int = 3, currency: str = "INR"
    ) -> dict[str, Any]:
        opex = max(0.0, float(monthly_fixed_opex))
        months = max(1, int(reserve_months))
        reserve = round(opex * months, 2)
        return self._result(
            metric=f"{months}-Month Working Capital Safety Reserve",
            value=reserve,
            formula=f"Monthly Fixed Operating Expenses × {months} Operational Months",
            inputs={"monthly_fixed_opex": opex, "reserve_months": months},
            interpretation=f"Liquid cash reserve required to survive {months} months of fixed operating burn.",
            currency=currency,
            period="static",
        )

    def calculate_initial_capital(
        self, setup_capex: float, working_capital_reserve: float, currency: str = "INR"
    ) -> dict[str, Any]:
        capex = max(0.0, float(setup_capex))
        reserve = max(0.0, float(working_capital_reserve))
        total = round(capex + reserve, 2)
        return self._result(
            metric="Total Initial Investment Capital Required",
            value=total,
            formula="One-Time Setup Capex + Working Capital Safety Reserve",
            inputs={"setup_capex": capex, "working_capital_reserve": reserve},
            interpretation=f"Total capital required for upfront assets plus operating survival reserve ({currency} {total:,.0f}).",
            currency=currency,
            period="static",
        )

    def calculate_net_margin(self, net_profit: float, revenue: float) -> dict[str, Any]:
        rev = float(revenue)
        net = float(net_profit)
        nm = (net / rev * 100.0) if rev > 0 else 0.0
        return self._result(
            metric="Net Profit Margin Percentage",
            value=round(nm, 2),
            formula="(Net Profit ÷ Revenue) × 100",
            inputs={"net_profit": net, "revenue": rev},
            interpretation=f"{nm:.1f}% of top-line revenue converts directly into retained business net profit.",
            currency="PERCENT",
            period="monthly",
        )

    # 3. Cashflow, Burn & Safety Runway
    def calculate_burn_rate(self, total_cash_outlays: float, cash_inflows: float, currency: str = "INR") -> dict[str, Any]:
        outlays = max(0.0, float(total_cash_outlays))
        inflows = max(0.0, float(cash_inflows))
        net_burn = outlays - inflows
        return self._result(
            metric="Monthly Net Burn Rate",
            value=net_burn,
            formula="Monthly Cash Expenses − Monthly Operating Cash Inflows",
            inputs={"total_cash_outlays": outlays, "cash_inflows": inflows, "gross_burn": outlays},
            interpretation=(
                f"Net monthly cash consumption: {currency} {abs(net_burn):,.0f}" if net_burn > 0 else "Cashflow positive (net cash generative)."
            ),
            currency=currency,
            period="monthly",
        )

    def calculate_runway(self, available_cash: float, net_burn: float) -> dict[str, Any]:
        cash = max(0.0, float(available_cash))
        burn = float(net_burn)
        if burn <= 0:
            runway = 999.0  # Infinite / Cashflow Positive
            interp = "Sustainable / Infinite runway: Business cash inflows fully cover or exceed monthly overhead."
        else:
            runway = round(cash / burn, 1)
            interp = f"Survives {runway:.1f} months at current net monthly cash burn without additional capital injection."

        return self._result(
            metric="Runway Duration (Months)",
            value=runway,
            formula="Available Cash ÷ Monthly Net Burn (Guarded against zero/negative burn)",
            inputs={"available_cash": cash, "net_burn": burn},
            interpretation=interp,
            currency="MONTHS",
            period="static",
        )

    # 4. Unit Economics & Break-Even
    def calculate_contribution_margin(self, selling_price: float, variable_cost: float, currency: str = "INR") -> dict[str, Any]:
        p = max(0.0, float(selling_price))
        v = max(0.0, float(variable_cost))
        cm = p - v
        return self._result(
            metric="Contribution Margin per Unit",
            value=cm,
            formula="Selling Price per Unit − Direct Variable Cost per Unit",
            inputs={"selling_price_per_unit": p, "variable_cost_per_unit": v},
            interpretation="Amount each delivered unit contributes toward paying down fixed monthly overhead.",
            currency=currency,
            period="per_unit",
        )

    def calculate_contribution_margin_ratio(self, contribution_margin: float, selling_price: float) -> dict[str, Any]:
        cm = float(contribution_margin)
        p = float(selling_price)
        ratio = (cm / p) if p > 0 else 0.0
        return self._result(
            metric="Contribution Margin Ratio",
            value=round(ratio, 4),
            formula="Contribution Margin per Unit ÷ Selling Price per Unit",
            inputs={"contribution_margin": cm, "selling_price": p},
            interpretation=f"{ratio * 100:.1f}% of unit transaction value directly funds fixed operating costs.",
            currency="RATIO",
            period="per_unit",
        )

    def calculate_breakeven_units(self, fixed_costs: float, contribution_margin: float) -> dict[str, Any]:
        fc = max(0.0, float(fixed_costs))
        cm = float(contribution_margin)
        # Break-even is the first whole unit that fully covers fixed costs;
        # rounding to nearest could understate the required volume.
        units = math.ceil(fc / cm) if cm > 0 else 0.0
        return self._result(
            metric="Break-Even Units Volume",
            value=units,
            formula="Fixed Monthly Overhead ÷ Contribution Margin per Unit",
            inputs={"monthly_fixed_costs": fc, "unit_contribution_margin": cm},
            interpretation=f"Requires {int(units):,} delivered units each month to achieve operational zero-loss break-even.",
            currency="UNITS",
            period="monthly",
        )

    def calculate_breakeven_revenue(self, fixed_costs: float, contribution_margin_ratio: float, currency: str = "INR") -> dict[str, Any]:
        fc = max(0.0, float(fixed_costs))
        cmr = float(contribution_margin_ratio)
        be_rev = round(fc / cmr, 2) if cmr > 0 else 0.0
        return self._result(
            metric="Break-Even Monthly Revenue",
            value=be_rev,
            formula="Fixed Monthly Overhead ÷ Contribution Margin Ratio",
            inputs={"monthly_fixed_costs": fc, "contribution_margin_ratio": cmr},
            interpretation=f"Monthly gross revenue threshold ({currency} {be_rev:,.0f}) required to fully cover all fixed overheads.",
            currency=currency,
            period="monthly",
        )

    def calculate_payback_period(self, initial_investment: float, monthly_net_cashflow: float) -> dict[str, Any]:
        inv = max(0.0, float(initial_investment))
        cf = float(monthly_net_cashflow)
        if cf <= 0:
            months = 999.0
            interp = "Indeterminate payback: Monthly operational cashflow is currently negative or zero."
        else:
            months = round(inv / cf, 1)
            interp = f"Total initial setup capital fully recovered in {months:.1f} operational months."

        return self._result(
            metric="Capital Recovery Payback (Months)",
            value=months,
            formula="Total Initial Investment ÷ Monthly Operational Net Cashflow",
            inputs={"total_initial_investment": inv, "monthly_net_cashflow": cf},
            interpretation=interp,
            currency="MONTHS",
            period="static",
        )

    # 5. Customer Economics: CAC & LTV
    def calculate_cac(self, total_sales_marketing_cost: float, new_customers_acquired: float, currency: str = "INR") -> dict[str, Any]:
        sm = max(0.0, float(total_sales_marketing_cost))
        nc = max(0.0, float(new_customers_acquired))
        cac = (sm / nc) if nc > 0 else 0.0
        return self._result(
            metric="Customer Acquisition Cost (CAC)",
            value=round(cac, 2),
            formula="Total Sales & Marketing Acquisition Spend ÷ Number of New Customers Acquired",
            inputs={"total_sales_marketing_spend": sm, "new_customers_acquired": nc},
            interpretation=f"Average acquisition cost of {currency} {cac:,.0f} per onboarded paying customer.",
            currency=currency,
            period="per_customer",
        )

    def calculate_ltv(self, arpu_monthly: float, gross_margin_pct: float, avg_lifetime_months: float, currency: str = "INR") -> dict[str, Any]:
        arpu = max(0.0, float(arpu_monthly))
        gm = max(0.0, min(100.0, float(gross_margin_pct))) / 100.0
        life = max(1.0, float(avg_lifetime_months))
        ltv = arpu * gm * life
        return self._result(
            metric="Customer Lifetime Value (LTV)",
            value=round(ltv, 2),
            formula="Average Monthly Revenue per Customer × Gross Margin % × Average Customer Lifetime in Months",
            inputs={"arpu_monthly": arpu, "gross_margin_pct": gross_margin_pct, "avg_lifetime_months": life},
            interpretation=f"Cumulative gross profit of {currency} {ltv:,.0f} generated per retained customer relationship.",
            currency=currency,
            period="per_customer",
        )

    def calculate_ltv_cac_ratio(self, ltv: float, cac: float) -> dict[str, Any]:
        l_val = max(0.0, float(ltv))
        c_val = max(0.0, float(cac))
        ratio = (l_val / c_val) if c_val > 0 else (99.0 if l_val > 0 else 0.0)
        return self._result(
            metric="LTV / CAC Efficiency Ratio",
            value=round(ratio, 2),
            formula="Customer Lifetime Value (LTV) ÷ Customer Acquisition Cost (CAC)",
            inputs={"ltv": l_val, "cac": c_val},
            interpretation=(
                "Healthy unit scalability (>3.0x threshold achieved)." if ratio >= 3.0
                else ("Marginal acquisition economics (1.0x–3.0x range)." if ratio >= 1.0 else "Sub-economic: CAC exceeds total lifetime gross profit.")
            ),
            currency="RATIO",
            period="static",
        )

    # 6. Market Sizing: TAM / SAM / SOM
    def calculate_market_sizing(
        self,
        total_potential_customers: float,
        annual_spend_per_customer: float,
        sam_pct: float = 12.0,
        som_pct: float = 3.5,
        currency: str = "INR",
    ) -> dict[str, Any]:
        tot_c = max(1.0, float(total_potential_customers))
        spend = max(1.0, float(annual_spend_per_customer))
        sam_ratio = max(0.1, min(100.0, float(sam_pct))) / 100.0
        som_ratio = max(0.01, min(100.0, float(som_pct))) / 100.0

        tam = tot_c * spend
        sam = tam * sam_ratio
        som = sam * som_ratio

        return {
            "tam": self._result(
                metric="Total Addressable Market (TAM)",
                value=tam,
                formula="Total Potential Customers in Macro Industry × Annual Spend per Customer",
                inputs={"total_potential_customers": tot_c, "annual_spend_per_customer": spend},
                interpretation=f"Theoretical ceiling if 100% of addressable macro segment is captured ({currency} {tam:,.0f}).",
                currency=currency,
                period="annual",
            ),
            "sam": self._result(
                metric="Serviceable Addressable Market (SAM)",
                value=sam,
                formula="TAM × Serviceable Geographic & Model Penetration Percentage",
                inputs={"tam": tam, "serviceable_percentage": sam_pct},
                interpretation=f"Addressable volume targeted within active geographic and product footprint ({currency} {sam:,.0f}).",
                currency=currency,
                period="annual",
            ),
            "som": self._result(
                metric="Serviceable Obtainable Market (SOM)",
                value=som,
                formula="SAM × Realistic Early Market Share Capture Percentage",
                inputs={"sam": sam, "obtainable_percentage": som_pct},
                interpretation=f"Realistically captureable target within 18–24 months ({currency} {som:,.0f}).",
                currency=currency,
                period="annual",
            ),
        }

    # 7. Cohort Dynamics: Growth, Churn & Retention
    def calculate_growth_rate(self, current_value: float, previous_value: float) -> dict[str, Any]:
        curr = float(current_value)
        prev = float(previous_value)
        growth = ((curr - prev) / prev * 100.0) if prev > 0 else 0.0
        return self._result(
            metric="Period Growth Rate Percentage",
            value=round(growth, 2),
            formula="((Current Period Value − Previous Period Value) ÷ Previous Period Value) × 100",
            inputs={"current_value": curr, "previous_value": prev},
            interpretation=f"{growth:+.1f}% expansion over the baseline period.",
            currency="PERCENT",
            period="period",
        )

    def calculate_churn_rate(self, customers_lost: float, starting_customers: float) -> dict[str, Any]:
        lost = max(0.0, float(customers_lost))
        start = max(1.0, float(starting_customers))
        churn = (lost / start) * 100.0
        return self._result(
            metric="Monthly Customer Churn Rate",
            value=round(churn, 2),
            formula="(Customers Lost During Period ÷ Customers at Start of Period) × 100",
            inputs={"customers_lost": lost, "starting_customers": start},
            interpretation=f"{churn:.1f}% monthly customer attrition rate.",
            currency="PERCENT",
            period="monthly",
        )

    def calculate_retention_rate(self, retained_customers: float, starting_customers: float) -> dict[str, Any]:
        ret = max(0.0, float(retained_customers))
        start = max(1.0, float(starting_customers))
        retention = (ret / start) * 100.0
        return self._result(
            metric="Cohort Retention Rate Percentage",
            value=round(retention, 2),
            formula="(Customers Retained at Period End ÷ Customers at Start of Period) × 100",
            inputs={"retained_customers": ret, "starting_customers": start},
            interpretation=f"{retention:.1f}% of starting accounts successfully retained active.",
            currency="PERCENT",
            period="monthly",
        )

    # 8. Multi-Factor Feasibility & Risk Indexing
    def calculate_weighted_score(self, components: list[dict[str, Any]]) -> dict[str, Any]:
        total_score = 0.0
        total_weight = sum(float(c.get("weight", 0.0)) for c in components)
        normalized_weight = total_weight if total_weight > 0 else 1.0

        breakdown = []
        for c in components:
            name = c.get("name", "Dimension")
            sc = float(c.get("score", 0.0))
            wt = float(c.get("weight", 0.0)) / normalized_weight
            contrib = sc * wt
            total_score += contrib
            breakdown.append({"dimension": name, "score": sc, "weight": round(wt, 3), "weighted_contribution": round(contrib, 2)})

        return self._result(
            metric="Composite Explainable Feasibility Score",
            value=round(total_score, 1),
            formula="Sum of (Component Score × Component Weight) across all audited dimensions",
            inputs={"components": breakdown, "total_dimensions": len(components)},
            interpretation=f"Multi-dimensional explainable feasibility index: {int(round(total_score))}/100.",
            currency="INDEX",
            period="static",
        )

    def calculate_risk_score(self, risk_factors: list[dict[str, Any]]) -> dict[str, Any]:
        total_risk = 0.0
        total_weight = sum(float(f.get("weight", 0.0)) for f in risk_factors)
        norm_wt = total_weight if total_weight > 0 else 1.0

        factor_breakdown = []
        for f in risk_factors:
            category = f.get("category", "Risk Factor")
            sc = float(f.get("score", 50.0))  # 0 (no risk) to 100 (critical risk)
            wt = float(f.get("weight", 0.2)) / norm_wt
            contrib = sc * wt
            total_risk += contrib
            factor_breakdown.append({"category": category, "risk_score": sc, "weight": round(wt, 3), "weighted_risk": round(contrib, 2)})

        tier = "Low" if total_risk < 30 else ("Moderate" if total_risk < 60 else "High")
        return self._result(
            metric="Quantified Composite Risk Score",
            value=round(total_risk, 1),
            formula="Sum of (Risk Factor Score × Factor Weight) across categorized risk vectors",
            inputs={"risk_factors": factor_breakdown, "risk_tier": tier},
            interpretation=f"Overall risk assessment: {tier} ({int(round(total_risk))}/100).",
            currency="INDEX",
            period="static",
        )

    # 9. Authoritative Centralized Financial Metrics Calculation
    def calculate_financial_metrics(self, inputs: dict[str, Any]) -> dict[str, Any]:
        """Centralized, mathematically rigorous financial calculation engine.
        Single source of truth across baseline, scenarios, sensitivity, break-even, runway, and payback.
        """
        curr_sym = inputs.get("currency_symbol", "₹")
        unit_label = inputs.get("unit_label", "units")

        # 1. Revenue & GMV Separation
        gmv = float(inputs.get("gmv", 0.0) or 0.0)
        take_rate_pct = float(inputs.get("take_rate_pct", 0.0) or 0.0)
        paying_units = float(inputs.get("paying_units", 0.0) or 0.0)
        price_per_unit = float(inputs.get("price_per_unit", 0.0) or 0.0)
        monthly_gross_revenue = float(inputs.get("monthly_gross_revenue", 0.0) or 0.0)

        if gmv > 0 and take_rate_pct > 0:
            take_rate_dec = take_rate_pct / 100.0 if take_rate_pct > 1.0 else take_rate_pct
            monthly_gross_revenue = round(gmv * take_rate_dec, 2)
            if paying_units > 0 and price_per_unit <= 0:
                price_per_unit = round(monthly_gross_revenue / paying_units, 2)
        elif monthly_gross_revenue <= 0 and paying_units > 0 and price_per_unit > 0:
            monthly_gross_revenue = round(paying_units * price_per_unit, 2)
        elif paying_units > 0 and price_per_unit <= 0 and monthly_gross_revenue > 0:
            price_per_unit = round(monthly_gross_revenue / paying_units, 2)

        monthly_gross_revenue = max(0.0, monthly_gross_revenue)

        # 2. COGS & Variable Costs
        direct_cogs = float(inputs.get("direct_cogs", inputs.get("cogs", 0.0)) or 0.0)
        cogs_rate_pct = float(inputs.get("cogs_rate_pct", 0.0) or 0.0)
        variable_cost_per_unit = float(inputs.get("variable_cost_per_unit", 0.0) or 0.0)

        if direct_cogs > 0:
            cogs = direct_cogs
            cogs_rate_pct = (cogs / monthly_gross_revenue * 100.0) if monthly_gross_revenue > 0 else 0.0
            if paying_units > 0 and variable_cost_per_unit <= 0:
                variable_cost_per_unit = cogs / paying_units
        elif variable_cost_per_unit > 0 and paying_units > 0:
            cogs = round(variable_cost_per_unit * paying_units, 2)
            cogs_rate_pct = (cogs / monthly_gross_revenue * 100.0) if monthly_gross_revenue > 0 else 0.0
        elif cogs_rate_pct > 0:
            cogs_rate_dec = cogs_rate_pct / 100.0 if cogs_rate_pct > 1.0 else cogs_rate_pct
            cogs = round(monthly_gross_revenue * cogs_rate_dec, 2)
            cogs_rate_pct = cogs_rate_dec * 100.0
            if paying_units > 0:
                variable_cost_per_unit = cogs / paying_units
        else:
            cogs = 0.0
            cogs_rate_pct = 0.0
            variable_cost_per_unit = 0.0

        cogs = round(cogs, 2)
        variable_cost_per_unit = round(variable_cost_per_unit, 2)
        cogs_rate_pct = round(cogs_rate_pct, 1)

        # 3. Gross Profit & Margins
        gross_profit = round(monthly_gross_revenue - cogs, 2)
        gross_margin_pct = round((gross_profit / monthly_gross_revenue * 100.0), 1) if monthly_gross_revenue > 0 else 0.0

        if variable_cost_per_unit > 0 and price_per_unit > 0:
            contribution_per_unit = round(price_per_unit - variable_cost_per_unit, 2)
        elif paying_units > 0:
            contribution_per_unit = round(gross_profit / paying_units, 2)
        else:
            contribution_per_unit = 0.0

        contribution_margin_ratio = round(gross_profit / monthly_gross_revenue, 4) if monthly_gross_revenue > 0 else 0.0

        # 4. Fixed OPEX & EBITDA
        monthly_fixed_opex = float(inputs.get("monthly_fixed_opex", inputs.get("monthly_opex", inputs.get("monthly_costs", 0.0))) or 0.0)
        monthly_fixed_opex = round(max(0.0, monthly_fixed_opex), 2)
        operating_profit = round(gross_profit - monthly_fixed_opex, 2)
        ebitda = operating_profit
        ebit = operating_profit
        operating_margin_pct = round((operating_profit / monthly_gross_revenue * 100.0), 1) if monthly_gross_revenue > 0 else 0.0

        # 5. Tax & Net Profit (Strictly zero tax on operating losses)
        tax_rate = float(inputs.get("tax_rate", 0.25) or 0.25)
        tax_rate_dec = tax_rate if tax_rate <= 1.0 else (tax_rate / 100.0)
        tax_provision = round(max(0.0, operating_profit * tax_rate_dec), 2)
        monthly_net_profit = round(operating_profit - tax_provision, 2)
        net_margin_pct = round((monthly_net_profit / monthly_gross_revenue * 100.0), 1) if monthly_gross_revenue > 0 else 0.0
        operating_cash_flow = monthly_net_profit

        # 6. Break-Even Volume (strictly using math.ceil)
        if contribution_per_unit > 0 and monthly_fixed_opex > 0:
            breakeven_units = math.ceil(monthly_fixed_opex / contribution_per_unit)
            if price_per_unit > 0:
                breakeven_monthly_revenue = round(breakeven_units * price_per_unit, 2)
            elif paying_units > 0:
                breakeven_monthly_revenue = round(breakeven_units * (monthly_gross_revenue / paying_units), 2)
            elif contribution_margin_ratio > 0:
                breakeven_monthly_revenue = round(monthly_fixed_opex / contribution_margin_ratio, 2)
            else:
                breakeven_monthly_revenue = 0.0
        else:
            breakeven_units = 0
            breakeven_monthly_revenue = 0.0

        # 7. Initial Capital Architecture & Reserves
        reserve_months = int(inputs.get("reserve_months", 3) or 3)
        working_capital_reserve = round(monthly_fixed_opex * reserve_months, 2)
        setup_capex = float(inputs.get("setup_capex", inputs.get("total_setup_capital", 0.0)) or 0.0)
        setup_capex = round(max(0.0, setup_capex), 2)
        total_initial_investment = round(setup_capex + working_capital_reserve, 2)

        starting_budget = float(inputs.get("starting_budget", 0.0) or 0.0)
        starting_budget = round(max(0.0, starting_budget), 2)
        capital_difference = round(starting_budget - total_initial_investment, 2)

        if capital_difference >= 0:
            capital_surplus = capital_difference
            capital_deficit = 0.0
            capital_status = "Well Capitalized"
            recommendation = (
                f"Your starting budget ({curr_sym}{starting_budget:,.0f}) fully covers setup capital ({curr_sym}{setup_capex:,.0f}) "
                f"and a {reserve_months}-month working capital reserve ({curr_sym}{working_capital_reserve:,.0f}) "
                f"with a surplus of {curr_sym}{capital_surplus:,.0f}."
            )
        else:
            capital_surplus = 0.0
            capital_deficit = round(abs(capital_difference), 2)
            capital_status = "Funding Deficit / Capital Required"
            recommendation = (
                f"Your starting budget ({curr_sym}{starting_budget:,.0f}) is below the recommended total initial capital ({curr_sym}{total_initial_investment:,.0f}). "
                f"We advise bootstrapping lean on setup items or securing {curr_sym}{capital_deficit:,.0f} in bridge funding."
            )

        # 8. Runway
        available_cash = max(0.0, starting_budget - setup_capex)
        monthly_net_burn = max(0.0, monthly_fixed_opex - gross_profit)
        if monthly_net_profit >= 0:
            runway_months = 999.0
            runway_display = "Profitable / Self-Sustaining"
        elif monthly_net_burn > 0:
            calc_months = round(available_cash / monthly_net_burn, 1)
            runway_months = calc_months
            runway_display = f"{calc_months:g} months"
        else:
            runway_months = 24.0
            runway_display = ">24 months"

        # 9. Payback Period
        if monthly_net_profit > 0 and total_initial_investment > 0:
            payback_months = round(total_initial_investment / monthly_net_profit, 1)
            payback_display = f"~{payback_months:g} months to recover total setup & working capital"
        else:
            payback_months = None
            payback_display = "Break-even scale required before capital recovery begins"

        return {
            "monthly_gross_revenue": monthly_gross_revenue,
            "paying_units": int(round(paying_units)) if paying_units == int(paying_units) else paying_units,
            "price_per_unit": price_per_unit,
            "unit_label": unit_label,
            "gmv": gmv,
            "take_rate_pct": take_rate_pct,
            "direct_cogs": cogs,
            "cogs_rate_pct": cogs_rate_pct,
            "variable_cost_per_unit": variable_cost_per_unit,
            "gross_profit": gross_profit,
            "gross_margin_pct": gross_margin_pct,
            "gross_contribution_per_unit": contribution_per_unit,
            "contribution_per_unit": contribution_per_unit,
            "contribution_margin_ratio": contribution_margin_ratio,
            "monthly_fixed_opex": monthly_fixed_opex,
            "monthly_fixed_expenses": monthly_fixed_opex,
            "operating_profit": operating_profit,
            "operating_margin_pct": operating_margin_pct,
            "ebitda": ebitda,
            "ebit": ebit,
            "tax_provision": tax_provision,
            "monthly_net_profit": monthly_net_profit,
            "net_margin_pct": net_margin_pct,
            "operating_cash_flow": operating_cash_flow,
            "breakeven_units": breakeven_units,
            "breakeven_monthly_revenue": breakeven_monthly_revenue,
            "reserve_months": reserve_months,
            "working_capital_reserve_3m": working_capital_reserve,
            "setup_capex": setup_capex,
            "total_setup_capital": setup_capex,
            "total_initial_investment": total_initial_investment,
            "starting_budget": starting_budget,
            "capital_difference": capital_difference,
            "capital_surplus": capital_surplus,
            "capital_deficit": capital_deficit,
            "capital_status": capital_status,
            "recommendation": recommendation,
            "runway_months": runway_months,
            "runway_display": runway_display,
            "capital_recovery_months": payback_months,
            "capital_recovery_period": payback_display,
            "simple_payback_months": payback_months,
            "simple_payback_display": payback_display,
            "currency_symbol": curr_sym,
        }

    # 10. Financial Risk Intelligence & Scenario Stress Assessment
    def evaluate_financial_risks(
        self,
        financial: dict[str, Any],
        extra_params: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        """Calculates 8 authoritative financial risk dimensions using strict mathematical rules.
        Single source of truth for financial risk assessment across reports and dashboard.
        """
        extra = extra_params or {}
        curr_sym = financial.get("currency_symbol", "₹")

        # Extract base metrics safely with non-negative guardrails and multi-key aliases
        rev = max(0.0, float(financial.get("monthly_gross_revenue", financial.get("monthly_revenue", 0.0)) or 0.0))
        cogs = max(0.0, float(financial.get("direct_cogs", financial.get("cogs", financial.get("monthly_cogs", 0.0))) or 0.0))
        margin_pct = max(-100.0, min(100.0, float(financial.get("gross_margin_pct", 0.0) or 0.0)))
        if margin_pct == 0.0 and rev > 0:
            margin_pct = max(-100.0, min(100.0, ((rev - cogs) / rev) * 100.0))

        fixed_opex = max(0.0, float(financial.get("monthly_fixed_opex", financial.get("monthly_fixed_expenses", financial.get("monthly_opex", financial.get("monthly_costs", 0.0)))) or 0.0))
        net_profit = float(financial.get("monthly_net_profit", 0.0) or 0.0)
        if net_profit == 0.0 and (rev > 0 or fixed_opex > 0 or cogs > 0):
            net_profit = rev - (cogs + fixed_opex)

        runway_months = max(0.0, float(financial.get("runway_months", extra.get("runway_months", 12.0)) or 12.0))
        paying_units = max(0.0, float(financial.get("paying_units", financial.get("paying_customers", 0.0)) or 0.0))
        be_units = max(0.0, float(financial.get("breakeven_units", 0.0) or 0.0))
        starting_budget = max(0.0, float(financial.get("starting_budget", extra.get("starting_budget", 0.0)) or 0.0))
        setup_capex = max(0.0, float(financial.get("setup_capex", financial.get("total_setup_capital", extra.get("setup_capex", 0.0))) or 0.0))
        reserve_3m = max(0.0, float(financial.get("working_capital_reserve_3m", extra.get("working_capital_reserve_3m", fixed_opex * 3.0)) or 0.0))
        capital_deficit = max(0.0, float(financial.get("capital_deficit", extra.get("capital_deficit", 0.0)) or 0.0))
        if capital_deficit == 0.0 and starting_budget > 0 and (setup_capex + reserve_3m) > starting_budget:
            capital_deficit = (setup_capex + reserve_3m) - starting_budget

        price_per_unit = max(0.0, float(financial.get("price_per_unit", 0.0) or 0.0))
        contrib_per_unit = float(financial.get("gross_contribution_per_unit", financial.get("contribution_per_unit", 0.0)) or 0.0)
        if contrib_per_unit == 0.0 and paying_units > 0 and rev > 0:
            contrib_per_unit = (rev - cogs) / paying_units
        biz_model = str(extra.get("business_model", "")).lower()

        # 1. Cash Runway Risk
        if net_profit >= 0:
            runway_score = 15.0
            runway_tier = "Low"
            runway_why = f"Operating cashflow positive ({curr_sym}{net_profit:,.0f}/mo); business is self-sustaining."
        elif runway_months < 2.0 or capital_deficit > 0:
            runway_score = min(95.0, 75.0 + max(0.0, (2.0 - runway_months) * 10.0))
            runway_tier = "Critical"
            runway_why = f"Severe runway shortage ({runway_months:.1f} months) or capital deficit ({curr_sym}{capital_deficit:,.0f}); immediate funding required."
        elif runway_months < 6.0:
            runway_score = 55.0 + (6.0 - runway_months) * 5.0
            runway_tier = "Elevated"
            runway_why = f"Limited operational runway ({runway_months:.1f} months); requires tight cash management."
        else:
            runway_score = 30.0
            runway_tier = "Low"
            runway_why = f"Adequate operational runway ({runway_months:.1f} months) for launch milestone validation."

        # 2. Break-Even Difficulty Risk
        if be_units <= 0:
            be_score = 45.0
            be_tier = "Moderate"
            be_why = "Break-even target undefined or non-positive unit contribution."
        elif paying_units >= be_units and be_units > 0:
            be_score = 15.0
            be_tier = "Low"
            be_why = f"Current paying volume ({int(paying_units)}) exceeds break-even threshold ({int(be_units)} units)."
        else:
            req_multiple = be_units / max(1.0, paying_units)
            if req_multiple > 5.0:
                be_score = min(95.0, 70.0 + (req_multiple - 5.0) * 2.5)
                be_tier = "High"
                be_why = f"Scaling gap: Requires {req_multiple:.1f}x customer volume expansion to {int(be_units)} units to achieve zero net loss."
            elif req_multiple > 2.0:
                be_score = 45.0 + (req_multiple - 2.0) * 8.0
                be_tier = "Moderate"
                be_why = f"Manageable scaling requirement ({req_multiple:.1f}x current units) to reach break-even ({int(be_units)} units)."
            else:
                be_score = 25.0
                be_tier = "Low"
                be_why = f"Near break-even: within {req_multiple:.1f}x of required volume ({int(be_units)} units)."

        # 3. Contribution Margin Risk
        if margin_pct < 25.0:
            margin_score = min(95.0, 75.0 + (25.0 - max(0.0, margin_pct)) * 1.0)
            margin_tier = "Critical"
            margin_why = f"Thin gross margin ({margin_pct:.1f}%); highly vulnerable to minor fulfillment or cost inflation."
        elif margin_pct < 45.0:
            margin_score = 50.0 + (45.0 - margin_pct) * 1.0
            margin_tier = "Elevated"
            margin_why = f"Moderate gross margin ({margin_pct:.1f}%); limited buffer for aggressive price discounting."
        elif margin_pct < 70.0:
            margin_score = 30.0 + (70.0 - margin_pct) * 0.4
            margin_tier = "Moderate"
            margin_why = f"Healthy gross margin ({margin_pct:.1f}%); adequate variable surplus."
        else:
            margin_score = 15.0
            margin_tier = "Low"
            margin_why = f"High software/platform gross margin ({margin_pct:.1f}%); strong unit leverage."

        # 4. CAC Sensitivity Risk
        estimated_cac = float(extra.get("cac", 0.0) or 0.0)
        if estimated_cac <= 0:
            estimated_cac = price_per_unit * 1.5 if "saas" in biz_model else price_per_unit * 0.35
        cac_payback_months = (estimated_cac / max(1.0, contrib_per_unit)) if contrib_per_unit > 0 else 18.0
        if cac_payback_months > 14.0:
            cac_score = 80.0
            cac_tier = "High"
            cac_why = f"Extended CAC payback (~{cac_payback_months:.1f} months); working capital gets tied up in customer acquisition."
        elif cac_payback_months > 6.0:
            cac_score = 50.0
            cac_tier = "Moderate"
            cac_why = f"Normal CAC payback (~{cac_payback_months:.1f} months); requires consistent retention."
        else:
            cac_score = 20.0
            cac_tier = "Low"
            cac_why = f"Rapid CAC recovery (~{cac_payback_months:.1f} months); capital efficient acquisition."

        # 5. Churn Exposure Risk
        is_subscription = any(k in biz_model for k in ["saas", "subscription", "retainer", "membership"])
        monthly_churn = float(extra.get("churn_pct", 4.5) or 4.5)
        if is_subscription:
            if monthly_churn > 6.0:
                churn_score = 80.0
                churn_tier = "High"
                churn_why = f"High monthly churn ({monthly_churn:.1f}% / ~53% annualized); high customer replacement treadmill."
            elif monthly_churn > 3.0:
                churn_score = 50.0
                churn_tier = "Moderate"
                churn_why = f"Standard SaaS churn ({monthly_churn:.1f}%/mo); cohort retention tracking needed."
            else:
                churn_score = 20.0
                churn_tier = "Low"
                churn_why = f"Best-in-class monthly retention ({monthly_churn:.1f}% churn)."
        else:
            # Transactional / Marketplace repeat dependency
            churn_score = 40.0
            churn_tier = "Moderate"
            churn_why = "Transactional model: dependent on ongoing top-of-funnel customer traffic rather than recurring billing."

        # 6. Working Capital Risk
        available_liquidity = max(0.0, starting_budget - setup_capex)
        if capital_deficit > 0:
            wc_score = 85.0
            wc_tier = "Critical"
            wc_why = f"Inadequate working capital reserve; deficit of {curr_sym}{capital_deficit:,.0f} below 3-month safety buffer."
        elif available_liquidity < reserve_3m:
            wc_score = 60.0
            wc_tier = "Elevated"
            wc_why = f"Liquid reserve ({curr_sym}{available_liquidity:,.0f}) covers less than recommended 3-month opex ({curr_sym}{reserve_3m:,.0f})."
        else:
            wc_score = 20.0
            wc_tier = "Low"
            wc_why = f"Solid working capital buffer ({curr_sym}{available_liquidity:,.0f}) exceeding 90-day fixed overheads."

        # 7. Revenue Concentration Risk
        if "enterprise" in biz_model or price_per_unit > 50000:
            if paying_units < 5:
                conc_score = 75.0
                conc_tier = "High"
                conc_why = f"High customer concentration: {int(paying_units)} account(s) account for 100% of revenue; loss of one client causes severe revenue drop."
            elif paying_units < 15:
                conc_score = 50.0
                conc_tier = "Moderate"
                conc_why = f"Moderate enterprise customer concentration across {int(paying_units)} accounts."
            else:
                conc_score = 25.0
                conc_tier = "Low"
                conc_why = f"Well-distributed customer base across {int(paying_units)} enterprise accounts."
        else:
            if paying_units < 20:
                conc_score = 45.0
                conc_tier = "Moderate"
                conc_why = f"Early customer count ({int(paying_units)} units); revenue base still forming."
            else:
                conc_score = 15.0
                conc_tier = "Low"
                conc_why = f"Diversified volume ({int(paying_units)} paying customers); zero single-customer concentration."

        # 8. Scenario Resilience Score (Macro Downside Shock Simulation)
        # Downside shock simulation: 25% revenue contraction + 15% fixed OPEX surge + 10% COGS surge
        stressed_rev = rev * 0.75
        stressed_cogs = cogs * 1.10
        stressed_opex = fixed_opex * 1.15
        stressed_profit = stressed_rev - (stressed_cogs + stressed_opex)

        if rev <= 0 and (stressed_cogs + stressed_opex) <= 0:
            if available_liquidity > 0:
                resilience_score = 50.0
                resilience_tier = "Moderate"
                resilience_why = f"Liquid buffer ({curr_sym}{available_liquidity:,.0f}) available, but operational cost and revenue models remain uncalibrated."
            else:
                resilience_score = 25.0
                resilience_tier = "Fragile"
                resilience_why = "Pre-operational concept with zero cash buffer and zero revenue baseline; vulnerable to immediate execution failure."
        elif rev > 0 and stressed_profit >= 0:
            resilience_score = 92.0
            resilience_tier = "Robust"
            resilience_why = f"Maintains positive cash earnings ({curr_sym}{stressed_profit:,.0f}/mo) even under severe 25% revenue drop and 15% cost surge."
        else:
            stressed_burn = max(1.0, abs(stressed_profit))
            stressed_runway = available_liquidity / stressed_burn
            if stressed_runway >= 6.0:
                resilience_score = 68.0
                resilience_tier = "Moderate"
                resilience_why = f"Under downside stress, liquidity sustains {stressed_runway:.1f} months of burn before capital depletion."
            elif stressed_runway >= 3.0:
                resilience_score = 45.0
                resilience_tier = "Vulnerable"
                resilience_why = f"Downside shock reduces operational runway to {stressed_runway:.1f} months; quick cost cuts needed."
            else:
                resilience_score = 20.0
                resilience_tier = "Fragile"
                resilience_why = f"Downside shock causes near-immediate cash exhaustion ({stressed_runway:.1f} months runway)."

        # Composite Financial Risk Index (Weighted Average of 7 risk vectors)
        weights = {
            "runway": 0.25,
            "breakeven": 0.20,
            "margin": 0.15,
            "cac": 0.10,
            "churn": 0.10,
            "working_capital": 0.10,
            "concentration": 0.10,
        }
        composite_risk = (
            runway_score * weights["runway"]
            + be_score * weights["breakeven"]
            + margin_score * weights["margin"]
            + cac_score * weights["cac"]
            + churn_score * weights["churn"]
            + wc_score * weights["working_capital"]
            + conc_score * weights["concentration"]
        )
        composite_risk = round(composite_risk, 1)

        if composite_risk < 35.0:
            composite_tier = "Low Financial Risk"
        elif composite_risk < 55.0:
            composite_tier = "Moderate Financial Risk"
        elif composite_risk < 75.0:
            composite_tier = "Elevated Financial Risk"
        else:
            composite_tier = "Critical Financial Risk"

        risk_dimensions = [
            {
                "key": "cash_runway_risk",
                "name": "Cash Runway & Burn Risk",
                "score": round(runway_score, 1),
                "tier": runway_tier,
                "why": runway_why,
                "formula": "Available Liquid Buffer ÷ Monthly Net Cash Burn",
                "inputs": {"runway_months": runway_months, "capital_deficit": capital_deficit},
            },
            {
                "key": "breakeven_difficulty_risk",
                "name": "Break-Even Volume Scale Difficulty",
                "score": round(be_score, 1),
                "tier": be_tier,
                "why": be_why,
                "formula": "Monthly Fixed OPEX ÷ Unit Gross Contribution Margin",
                "inputs": {"breakeven_units": be_units, "current_paying_units": paying_units},
            },
            {
                "key": "contribution_margin_risk",
                "name": "Unit Contribution & Gross Margin Risk",
                "score": round(margin_score, 1),
                "tier": margin_tier,
                "why": margin_why,
                "formula": "(Gross Profit ÷ Gross Revenue) × 100",
                "inputs": {"gross_margin_pct": margin_pct},
            },
            {
                "key": "cac_sensitivity_risk",
                "name": "Customer Acquisition Cost Sensitivity",
                "score": round(cac_score, 1),
                "tier": cac_tier,
                "why": cac_why,
                "formula": "Estimated CAC ÷ Monthly Unit Contribution Margin",
                "inputs": {"cac_payback_months": round(cac_payback_months, 1)},
            },
            {
                "key": "churn_exposure_risk",
                "name": "Customer Churn & Defection Exposure",
                "score": round(churn_score, 1),
                "tier": churn_tier,
                "why": churn_why,
                "formula": "Monthly Churn Rate % & Repeat Transaction Model Vulnerability",
                "inputs": {"monthly_churn_pct": monthly_churn, "model_type": biz_model or "Standard"},
            },
            {
                "key": "working_capital_risk",
                "name": "Working Capital & Buffer Reserve Risk",
                "score": round(wc_score, 1),
                "tier": wc_tier,
                "why": wc_why,
                "formula": "Liquid Capital vs 90-Day Operational Opex Buffer",
                "inputs": {"reserve_3m": reserve_3m, "available_liquidity": available_liquidity},
            },
            {
                "key": "revenue_concentration_risk",
                "name": "Customer Revenue Concentration Risk",
                "score": round(conc_score, 1),
                "tier": conc_tier,
                "why": conc_why,
                "formula": "Customer Account Base Density & Single-Client Dependence",
                "inputs": {"paying_units": paying_units},
            },
        ]

        return {
            "composite_risk_score": composite_risk,
            "composite_risk_tier": composite_tier,
            "scenario_resilience_score": round(resilience_score, 1),
            "scenario_resilience_tier": resilience_tier,
            "scenario_resilience_why": resilience_why,
            "dimensions": risk_dimensions,
            "methodology": "Centralized Mathematical Formula Engine (FormulaEngine) — 8 Authoritative Risk Dimensions (7 Core Operational Vectors + 1 Macro Scenario Downside Resilience)",
            "limitations": "Risk scoring assumes stable macroeconomic environment and no catastrophic regulatory revocation.",
        }


# Global singleton instance
formula_engine = FormulaEngine()
