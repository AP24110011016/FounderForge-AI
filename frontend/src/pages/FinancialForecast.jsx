import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis, Legend } from "recharts";
import LoadingState from "../components/LoadingState.jsx";
import useReport from "../hooks/useReport.js";
import { api } from "../services/api.js";
import { num } from "../utils/format.js";

export default function FinancialForecast() {
  const { data, error } = useReport();
  const [inputs, setInputs] = useState(null);
  const [result, setResult] = useState(null);

  useEffect(() => {
    if (!data) return;
    const f = data.financial;
    setInputs({
      customers: f.customers || 300,
      orders_per_customer: f.orders_per_customer || 8,
      revenue_per_order: f.revenue_per_order || 15,
      monthly_costs: f.monthly_costs || 0,
      monthly_growth: f.suggested_defaults?.monthly_growth || 0.09,
      monthly_churn: f.suggested_defaults?.monthly_churn || 0.03,
      months: 12,
    });
  }, [data]);

  useEffect(() => {
    if (!inputs) return;
    const t = setTimeout(() => api.scenario(inputs).then(setResult).catch(() => {}), 200);
    return () => clearTimeout(t);
  }, [inputs]);

  if (error) {
    return (
      <div className="callout" style={{ borderLeftColor: "var(--risk)", background: "#fbeeed", margin: "1.5rem 0" }}>
        <h3 style={{ color: "var(--risk)", margin: "0 0 0.5rem" }}>Unable to load financial plan</h3>
        <p style={{ margin: "0 0 1rem" }}>{error}</p>
        <div className="actions">
          <Link to="/dashboard" className="btn small">Go to Home</Link>
          <Link to="/saved" className="btn small ghost">View My Reports</Link>
          <Link to="/new" className="btn small ghost">Understand My Idea</Link>
        </div>
      </div>
    );
  }
  if (!data || !inputs || !result) return <LoadingState label="Calculating financial projections" />;

  const fin = data.financial || {};
  const sym = fin.currency_symbol || "₹";
  const fmt = (n) => `${sym}${Math.round(n ?? 0).toLocaleString()}`;

  const slider = (k, label, min, max, step) => (
    <label className="slider">
      <span>
        {label}: <strong>{k.includes("growth") || k.includes("churn") ? `${Math.round(inputs[k] * 100)}%` : num(inputs[k])}</strong>
      </span>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={inputs[k]}
        onChange={(e) => setInputs({ ...inputs, [k]: Number(e.target.value) })}
      />
    </label>
  );

  return (
    <>
      <h1>Financial Plan</h1>
      <p className="muted">
        What might it cost and earn? Clearly separates starting investment, one-time setup costs, a 3-month safety buffer (working capital reserve), and ongoing monthly expenses.
      </p>

      {/* Break-Even & Unit Economics Summary */}
      {fin.unit_economics && (
        <div className="summary-cards" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))" }}>
          <div className="summary-card">
            <h4>Break-Even Target</h4>
            <div className="val">{fin.unit_economics.breakeven_units || fin.unit_economics.breakeven_customers} {fin.unit_economics.unit_label || "units"}</div>
            <div className="sub">{fmt(fin.unit_economics.breakeven_monthly_revenue)}/mo revenue</div>
            <p className="hint" style={{ marginTop: "0.5rem", fontSize: "0.82rem" }}>
              The sales volume at which your revenue covers all costs.
            </p>
          </div>
          <div className="summary-card">
            <h4>Capital Recovery Payback</h4>
            <div className="val">{fin.unit_economics.capital_recovery_period}</div>
            <div className="sub">From operational net cashflow</div>
            <p className="hint" style={{ marginTop: "0.5rem", fontSize: "0.82rem" }}>
              Estimated time to recover your setup investment from profits.
            </p>
          </div>
          <div className="summary-card">
            <h4>Gross Margin</h4>
            <div className="val">{fin.unit_economics.gross_margin_pct}%</div>
            <div className="sub">Direct COGS: {fin.unit_economics.cogs_rate_pct}%</div>
            <p className="hint" style={{ marginTop: "0.5rem", fontSize: "0.82rem" }}>
              The amount remaining from each sale after direct product costs.
            </p>
          </div>
          <div className="summary-card">
            <h4>Monthly Net Profit</h4>
            <div className="val">{fmt(fin.unit_economics.monthly_net_profit)}</div>
            <div className="sub">Net Margin: {fin.unit_economics.net_margin_pct}%</div>
            <p className="hint" style={{ marginTop: "0.5rem", fontSize: "0.82rem" }}>
              Estimated profit remaining each month after all overhead.
            </p>
          </div>
        </div>
      )}

      {/* Capital Architecture Overview */}
      {fin.initial_investment && (
        <section className="card">
          <h2>Initial Startup Capital Architecture</h2>
          <p className="muted">
            Shows how much money is needed before opening, plus a 3-month reserve to stay safe.
          </p>
          <div className="grid two">
            <div>
              <p>Starting Available Budget: <strong>{fmt(fin.starting_budget)}</strong></p>
              <p>One-Time Setup Costs (Capex): <strong>{fmt(fin.initial_investment.total_setup_capital)}</strong></p>
              <p>3-Month Safety Buffer (Working Capital): <strong>{fmt(fin.initial_investment.working_capital_reserve_3m)}</strong></p>
              <p>Total Capital Needed to Start: <strong>{fmt(fin.initial_investment.total_initial_investment)}</strong></p>
            </div>
            <div>
              <p>Budget Status: <span className={`badge ${fin.initial_investment.capital_difference >= 0 ? "good" : "risk"}`}>{fin.initial_investment.capital_status}</span></p>
              <p className="hint">{fin.initial_investment.recommendation}</p>
            </div>
          </div>
        </section>
      )}

      {/* Revenue Formula & Unit Economics */}
      {fin.unit_economics && (
        <section className="card">
          <h2>Business Model & Monthly Unit Economics</h2>
          <dl className="facts">
            <div><dt>Pricing Metric</dt><dd>{fin.unit_economics.price_label}</dd></div>
            <div><dt>Paying Volume</dt><dd>{fin.unit_economics.paying_units} {fin.unit_economics.unit_label}</dd></div>
            <div><dt>Estimated Monthly Revenue</dt><dd className="strong">{fmt(fin.unit_economics.monthly_gross_revenue)}</dd></div>
            <div><dt>Monthly Fixed Expenses</dt><dd>{fmt(fin.unit_economics.monthly_fixed_expenses)}</dd></div>
          </dl>
          <p className="muted"><strong>Formula:</strong> {fin.unit_economics.revenue_formula_explanation}</p>
        </section>
      )}

      {/* Interactive Scenario Sliders */}
      <section className="card">
        <h2>Adjust Live Growth Assumptions</h2>
        {slider("monthly_growth", "Monthly customer growth rate", 0, 0.5, 0.01)}
        {slider("monthly_churn", "Monthly customer churn rate", 0, 0.5, 0.01)}
      </section>

      {/* 12-Month Forecast Curve */}
      <section className="card">
        <h2>12-Month Forecast Curve</h2>
        <div style={{ height: 280 }}>
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={result.projection}>
              <CartesianGrid stroke="#D5DEE4" strokeDasharray="4 4" />
              <XAxis dataKey="month" />
              <YAxis tickFormatter={(v) => `${Math.round(v / 1000)}k`} />
              <Tooltip formatter={(v) => fmt(v)} />
              <Legend />
              <Line dataKey="revenue" name="Monthly Gross Revenue" stroke="#1F5F8B" dot={false} strokeWidth={2.5} />
              <Line dataKey="net" name="Net After Costs" stroke="#B26A00" strokeDasharray="5 4" dot={false} strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </div>
        <p className="muted">Single consistent assumptions model calibrated for {data.idea?.industry} in {data.idea?.city}.</p>
      </section>
    </>
  );
}
