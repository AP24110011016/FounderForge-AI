import { useState } from "react";
import { Link } from "react-router-dom";
import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis, Legend } from "recharts";
import LoadingState from "../components/LoadingState.jsx";
import RadarChart from "../components/RadarChart.jsx";
import ScoreCard from "../components/ScoreCard.jsx";
import useReport from "../hooks/useReport.js";
import { api } from "../services/api.js";
import { tone } from "../utils/format.js";

export default function ValidationReport() {
  const { id, data, error } = useReport();
  const [activeTab, setActiveTab] = useState("all");

  if (error) {
    return (
      <div className="callout" style={{ borderLeftColor: "var(--risk)", background: "#fbeeed", margin: "1.5rem 0" }}>
        <h3 style={{ color: "var(--risk)", margin: "0 0 0.5rem" }}>Unable to load startup report</h3>
        <p style={{ margin: "0 0 1rem" }}>{error}</p>
        <div className="actions">
          <Link to="/dashboard" className="btn small">Go to Home</Link>
          <Link to="/saved" className="btn small ghost">View My Reports</Link>
          <Link to="/new" className="btn small ghost">Understand My Idea</Link>
        </div>
      </div>
    );
  }
  if (!data) return <LoadingState label="Loading comprehensive validation report" />;

  const v = data.validation || {};
  const idea = data.idea || {};
  const cls = data.classification || {};
  const city = data.city_intelligence || {};
  const mkt = data.market || {};
  const comp = data.competitors || {};
  const fin = data.financial || {};
  const swot = data.swot || {};
  const risks = data.risk_assessment || [];
  const roadmap = data.roadmap || [];
  const top = data.top_summary || {};
  const evReg = data.evidence_registry || {};
  const stress = data.stress_testing || fin.stress_test || {};
  const sym = fin.currency_symbol || top.currency_symbol || "₹";

  const fmtCurr = (n) => `${sym}${Math.round(n ?? 0).toLocaleString()}`;

  const download = async () => {
    const md = await api.markdown(id);
    const url = URL.createObjectURL(new Blob([md], { type: "text/markdown" }));
    const a = document.createElement("a");
    a.href = url;
    a.download = `${idea.title ? idea.title.replace(/\s+/g, "-").toLowerCase() : "startup"}-validation-report.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handlePrint = () => {
    window.print();
  };

  // Prepare scenario projections chart data
  const scenarioData = [];
  const expProj = fin.scenarios?.expected?.projection || [];
  const conProj = fin.scenarios?.conservative?.projection || [];
  const optProj = fin.scenarios?.optimistic?.projection || [];
  for (let i = 0; i < 12; i++) {
    scenarioData.push({
      month: `M${i + 1}`,
      Conservative: conProj[i]?.revenue || 0,
      Expected: expProj[i]?.revenue || 0,
      Optimistic: optProj[i]?.revenue || 0,
      ExpectedNet: expProj[i]?.net || 0,
    });
  }

  const isTab = (t) => activeTab === "all" || activeTab === t;

  return (
    <>
      {/* 1. REPORT HEADER */}
      <div className="report-head">
        <div>
          <div style={{ display: "flex", gap: "0.5rem", alignItems: "center", marginBottom: "0.25rem", flexWrap: "wrap" }}>
            <span className="badge forge">{cls.primary_industry || "Startup"}</span>
            <span className="badge">{cls.sub_industry || "Vertical"}</span>
            <span className="badge">{city.city || idea.city || "Global"} ({city.tier || "City"})</span>
            {city.is_verified ? (
              <span className="badge good">Verified Municipal Reference</span>
            ) : (
              <span className="badge mid">Documented Baseline</span>
            )}
            {v.feasibility_status && (
              <span className={`badge ${v.feasibility_status.includes("Feasible with current") ? "good" : v.feasibility_status.includes("High-risk") || v.feasibility_status.includes("infeasible") ? "risk" : "mid"}`}>
                {v.feasibility_status}
              </span>
            )}
          </div>
          <h1>{idea.title}</h1>
          <p className="muted">
            <strong>{v.verdict}</strong>. Evidence coverage is <strong>{v.evidence_coverage_pct ?? 30}%</strong> based on verified municipal indices and unit economics modeling.
          </p>
        </div>
        <div className={`big-score ${tone(v.overall_score || 70)}`}>
          {v.overall_score || 0}
          <small>/100</small>
        </div>
      </div>

      {/* CATEGORY MISMATCH HELPFUL BANNER */}
      {(cls.is_category_mismatched || top.is_category_mismatched) && (
        <div className="callout" style={{ borderLeft: "4px solid #f59e0b", background: "rgba(245, 158, 11, 0.08)", margin: "1rem 0" }}>
          <h4 style={{ color: "#d97706", margin: "0 0 0.25rem" }}>💡 Note on Business Category</h4>
          <p style={{ margin: 0 }}>
            <strong>You Selected:</strong> {cls.founder_selected_industry || idea.user_industry || idea.industry || top.founder_selected_industry} |{" "}
            <strong>Analysis Suggests:</strong> {cls.ai_validated_industry || cls.primary_industry || top.ai_validated_industry}
          </p>
          <p style={{ margin: "0.35rem 0 0", fontSize: "0.9rem", color: "var(--text)" }}>
            {cls.category_mismatch_reason || top.category_mismatch_reason}
          </p>
        </div>
      )}

      {/* TOP 5 SUMMARY CARDS WITH PLAIN-LANGUAGE EXPLANATIONS */}
      <div className="summary-cards">
        <div className="summary-card">
          <h4>Feasibility Score</h4>
          <div className={`val ${tone(v.overall_score || 70)}`}>{v.overall_score || 0}/100</div>
          <div className="sub">{v.feasibility_status || v.verdict || "Viable with targeted validation"}</div>
          <p className="hint" style={{ marginTop: "0.35rem", fontSize: "0.8rem" }}>
            How practical your idea appears based on verified facts and assumptions. (Not a probability of success.)
          </p>
        </div>
        <div className="summary-card">
          <h4>Initial Setup & Runway</h4>
          <div className="val">{fmtCurr(top.initial_investment || fin.initial_investment?.total_initial_investment)}</div>
          <div className="sub">{top.budget_status || "Capex + 3-Mo Working Capital"}</div>
          <p className="hint" style={{ marginTop: "0.35rem", fontSize: "0.8rem" }}>
            One-time equipment/setup costs plus 3 months of operating expenses.
          </p>
        </div>
        <div className="summary-card">
          <h4>Est. Monthly Revenue</h4>
          <div className="val">{fmtCurr(top.monthly_revenue || fin.unit_economics?.monthly_gross_revenue)}</div>
          <div className="sub">{fin.unit_economics?.revenue_formula_explanation || "Steady-state volume"}</div>
          <p className="hint" style={{ marginTop: "0.35rem", fontSize: "0.8rem" }}>
            Estimated monthly revenue at targeted customer volume.
          </p>
        </div>
        <div className="summary-card">
          <h4>Est. Monthly Net Profit</h4>
          <div className="val">{fmtCurr(top.monthly_net_profit || fin.unit_economics?.monthly_net_profit)}</div>
          <div className="sub">{top.net_margin_pct ?? fin.unit_economics?.net_margin_pct ?? 25}% net profit margin</div>
          <p className="hint" style={{ marginTop: "0.35rem", fontSize: "0.8rem" }}>
            Estimated money remaining each month after paying all overhead.
          </p>
        </div>
        <div className="summary-card">
          <h4>Break-Even Target</h4>
          <div className="val">{top.breakeven_units || fin.unit_economics?.breakeven_units || 0} {fin.unit_economics?.unit_label || "units"}</div>
          <div className="sub">Payback: {top.breakeven_period || fin.unit_economics?.capital_recovery_period || "6–8 months"}</div>
          <p className="hint" style={{ marginTop: "0.35rem", fontSize: "0.8rem" }}>
            Sales volume needed each month so revenue covers costs.
          </p>
        </div>
      </div>

      {/* NAVIGATION TABS */}
      <div className="tabs">
        <button className={`tab-btn ${activeTab === "all" ? "active" : ""}`} onClick={() => setActiveTab("all")}>All Sections</button>
        <button className={`tab-btn ${activeTab === "overview" ? "active" : ""}`} onClick={() => setActiveTab("overview")}>Startup Overview</button>
        <button className={`tab-btn ${activeTab === "classification" ? "active" : ""}`} onClick={() => setActiveTab("classification")}>Understand My Idea</button>
        <button className={`tab-btn ${activeTab === "city" ? "active" : ""}`} onClick={() => setActiveTab("city")}>Launch City</button>
        <button className={`tab-btn ${activeTab === "market" ? "active" : ""}`} onClick={() => setActiveTab("market")}>Market Research</button>
        <button className={`tab-btn ${activeTab === "competitors" ? "active" : ""}`} onClick={() => setActiveTab("competitors")}>Competitors</button>
        <button className={`tab-btn ${activeTab === "financial" ? "active" : ""}`} onClick={() => setActiveTab("financial")}>Financial Plan</button>
        <button className={`tab-btn ${activeTab === "stress" ? "active" : ""}`} onClick={() => setActiveTab("stress")}>Stress Test</button>
        <button className={`tab-btn ${activeTab === "swot" ? "active" : ""}`} onClick={() => setActiveTab("swot")}>Risks to Consider</button>
        <button className={`tab-btn ${activeTab === "roadmap" ? "active" : ""}`} onClick={() => setActiveTab("roadmap")}>What Should I Do Next?</button>
        <button className={`tab-btn ${activeTab === "evidence" ? "active" : ""}`} onClick={() => setActiveTab("evidence")}>Data Sources</button>
      </div>

      {/* SECTION 1: FEASIBILITY OVERVIEW */}
      {isTab("overview") && (
        <section className="card">
          <h2>1. Is My Idea Possible? (Feasibility Scorecard)</h2>
          <p className="muted">
            An assessment of how practical your startup idea appears based on available evidence and assumptions. It is not a probability of success.
            Evidence coverage: <strong>{v.evidence_coverage_pct}%</strong> | Confidence: <strong>{v.confidence_level}</strong>.
          </p>
          <RadarChart dimensions={v.dimensions || []} />
          <div className="grid">
            {(v.dimensions || []).map((d) => (
              <ScoreCard key={d.key} dim={d} />
            ))}
          </div>

          {v.missing_information?.length > 0 && (
            <div className="callout" style={{ marginTop: "1rem" }}>
              <h4>Recommended Information to Collect Next</h4>
              <ul>
                {v.missing_information.map((m, i) => <li key={i}>{m}</li>)}
              </ul>
            </div>
          )}
        </section>
      )}



      {/* SECTION 2: AI CLASSIFICATION */}
      {isTab("classification") && (
        <section className="card">
          <h2>2. Understand My Idea & Business Model</h2>
          <p className="muted">
            What type of business is this, who pays for it, and how does it make money? Clearly distinguishes between who makes the purchase decision (economic buyer) and who uses the product day-to-day (end user).
          </p>
          <div className="table-wrap">
            <table>
              <tbody>
                <tr>
                  <td><strong>Founder-Selected Industry</strong></td>
                  <td><strong>{cls.founder_selected_industry || idea.user_industry || idea.industry || cls.primary_industry}</strong></td>
                  <td><strong>AI Validated Industry</strong></td>
                  <td><span className="badge forge">{cls.ai_validated_industry || cls.primary_industry}</span></td>
                </tr>
                <tr>
                  <td><strong>Classification Confidence</strong></td>
                  <td>
                    <span className="badge good">
                      {Math.round((cls.classification_confidence || 0.9) * 100)}% ({cls.classification_confidence_label || "High"})
                    </span>
                  </td>
                  <td><strong>Sub-Industry Vertical</strong></td>
                  <td><strong>{cls.sub_industry}</strong></td>
                </tr>
                <tr>
                  <td><strong>Business Model</strong></td>
                  <td><span className="badge good">{cls.business_model}</span></td>
                  <td><strong>Product / Service Type</strong></td>
                  <td>{cls.product_type}</td>
                </tr>
                <tr>
                  <td><strong>Target Customer</strong></td>
                  <td>{cls.target_customer}</td>
                  <td><strong>Economic Buyer</strong></td>
                  <td><strong>{cls.buyer}</strong></td>
                </tr>
                <tr>
                  <td><strong>End User</strong></td>
                  <td>{cls.user}</td>
                  <td><strong>Revenue Model</strong></td>
                  <td>{cls.revenue_model}</td>
                </tr>
                {cls.customer_segment && (
                  <tr>
                    <td><strong>Customer Segment</strong></td>
                    <td>{cls.customer_segment}</td>
                    <td><strong>Distribution Model</strong></td>
                    <td>{cls.distribution_model || "Direct B2B / Digital"}</td>
                  </tr>
                )}
                {cls.market_maturity && (
                  <tr>
                    <td><strong>Market Maturity</strong></td>
                    <td>{cls.market_maturity}</td>
                    <td><strong>Operational Complexity</strong></td>
                    <td>{cls.operational_complexity}</td>
                  </tr>
                )}
                {cls.technology_requirements && (
                  <tr>
                    <td><strong>Technology Architecture</strong></td>
                    <td>{cls.technology_requirements}</td>
                    <td><strong>Regulatory Compliance</strong></td>
                    <td>{cls.regulatory_considerations || "Standard Commercial Guidelines"}</td>
                  </tr>
                )}
                {cls.geographic_dependency && (
                  <tr>
                    <td><strong>Geographic Scope</strong></td>
                    <td>{cls.geographic_dependency}</td>
                    <td><strong>Competitive Landscape</strong></td>
                    <td>{cls.competitive_landscape}</td>
                  </tr>
                )}
                {cls.alternative_classifications?.length > 0 && (
                  <tr>
                    <td><strong>Alternative Classifications</strong></td>
                    <td colSpan="3">
                      <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
                        {cls.alternative_classifications.map((alt, idx) => (
                          <span key={idx} className="badge">
                            {alt.industry} ({alt.sub_industry})
                          </span>
                        ))}
                      </div>
                    </td>
                  </tr>
                )}
                <tr>
                  <td><strong>Concise Problem Statement</strong></td>
                  <td colSpan="3" style={{ color: "var(--risk)", fontWeight: 500 }}>{cls.customer_problem}</td>
                </tr>
                <tr>
                  <td><strong>Concise Proposed Solution</strong></td>
                  <td colSpan="3" style={{ color: "var(--evidence)", fontWeight: 500 }}>{cls.proposed_solution}</td>
                </tr>
                {data.original_idea?.description && (
                  <tr>
                    <td><strong>Original Submitted Description</strong></td>
                    <td colSpan="3" className="muted" style={{ fontStyle: "italic", fontSize: "0.88rem" }}>
                      "{data.original_idea.description}"
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {/* SECTION 6b: STARTUP STRESS-TESTING & SENSITIVITY SIMULATION */}
      {(isTab("financial") || isTab("stress")) && stress.macro_scenarios?.length > 0 && (
        <section className="card">
          <h2>6b. Scenario Testing & Stress Simulation</h2>
          <p className="muted">
            What happens if things go wrong? Tests how well the business can survive negative financial scenarios (like a 25% revenue drop or 15% cost inflation).
            Downside Resilience indicates how well the business may withstand these challenges.
          </p>

          {stress.summary_narrative && (
            <div className="callout" style={{ marginBottom: "1.25rem" }}>
              <p style={{ margin: 0 }}><strong>Macro Scenario Guidance:</strong> {stress.summary_narrative}</p>
            </div>
          )}

          {/* Macro Scenarios Table */}
          <div className="card" style={{ margin: 0, marginBottom: "1.25rem" }}>
            <h4>Macro Scenario Simulation (Baseline, Downside, Severe Downside & Optimistic)</h4>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Scenario</th>
                    <th>Probability</th>
                    <th>Monthly Revenue</th>
                    <th>Fixed Opex</th>
                    <th>Monthly Net / (Burn)</th>
                    <th>Cash Runway</th>
                    <th>Break-Even Target</th>
                    <th>Survival Risk</th>
                    <th>Founder Action Playbook</th>
                  </tr>
                </thead>
                <tbody>
                  {stress.macro_scenarios.map((sc, idx) => (
                    <tr key={idx}>
                      <td><strong>{sc.scenario_name}</strong></td>
                      <td><span className="badge">{sc.probability_pct}%</span></td>
                      <td>{fmtCurr(sc.monthly_gross_revenue)}</td>
                      <td className="muted">{fmtCurr(sc.monthly_fixed_opex)}</td>
                      <td style={{ color: sc.monthly_net_profit >= 0 ? "var(--evidence)" : "var(--risk)", fontWeight: 700 }}>
                        {sc.monthly_net_profit >= 0 ? fmtCurr(sc.monthly_net_profit) : `(${fmtCurr(Math.abs(sc.monthly_net_profit))})`}
                      </td>
                      <td><strong>{sc.cash_runway_display}</strong></td>
                      <td>{sc.breakeven_units} {sc.unit_label}</td>
                      <td>
                        <span className={`badge ${sc.survival_risk === "Low" ? "good" : sc.survival_risk === "Moderate" ? "mid" : "risk"}`}>
                          {sc.survival_risk}
                        </span>
                      </td>
                      <td style={{ fontSize: "0.85rem" }}>{sc.founder_playbook}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Granular Sensitivity Shocks */}
          {stress.sensitivity_shocks?.length > 0 && (
            <div className="card" style={{ margin: 0 }}>
              <h4>Granular Sensitivity Shock Analysis (Single-Parameter Shocks)</h4>
              <p className="muted">
                Measures resilience against sudden external shocks: -30% Demand, -15% Price Compression, +20% Opex Inflation, +25% CAC Spike, -30% Capital Depletion, and +50% Churn.
              </p>
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Shock Event</th>
                      <th>Magnitude</th>
                      <th>Causal Driver</th>
                      <th>Stressed Revenue</th>
                      <th>Stressed Net / (Burn)</th>
                      <th>Cash Runway</th>
                      <th>Survival Risk</th>
                      <th>Recommended Countermeasure</th>
                    </tr>
                  </thead>
                  <tbody>
                    {stress.sensitivity_shocks.map((sh, idx) => (
                      <tr key={idx}>
                        <td><strong>{sh.shock_name}</strong></td>
                        <td><span className="badge mid">{sh.shock_magnitude}</span></td>
                        <td className="muted" style={{ fontSize: "0.82rem" }}>{sh.causal_driver}</td>
                        <td>
                          {fmtCurr(sh.new_revenue)}{" "}
                          <span style={{ fontSize: "0.78rem", color: sh.revenue_delta_pct < 0 ? "var(--risk)" : "var(--evidence)" }}>
                            ({sh.revenue_delta_pct > 0 ? "+" : ""}{sh.revenue_delta_pct}%)
                          </span>
                        </td>
                        <td style={{ color: sh.new_net_profit >= 0 ? "var(--evidence)" : "var(--risk)", fontWeight: 600 }}>
                          {sh.new_net_profit >= 0 ? fmtCurr(sh.new_net_profit) : `(${fmtCurr(Math.abs(sh.new_net_profit))})`}{" "}
                          <span style={{ fontSize: "0.78rem" }}>
                            ({sh.net_delta_pct > 0 ? "+" : ""}{sh.net_delta_pct}%)
                          </span>
                        </td>
                        <td><strong>{sh.cash_runway_display}</strong></td>
                        <td>
                          <span className={`badge ${sh.survival_risk === "Low" ? "good" : sh.survival_risk === "Moderate" ? "mid" : "risk"}`}>
                            {sh.survival_risk}
                          </span>
                        </td>
                        <td style={{ fontSize: "0.82rem" }}>{sh.action_playbook}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </section>
      )}




      {/* SECTION 3: CITY INTELLIGENCE */}
      {isTab("city") && (
        <section className="card">
          <h2>3. Launch City & Local Market Suitability</h2>
          <p className="muted">
            How well-suited is your chosen launch city for this type of business? Analyzes local population, purchasing power, customer demand, and local operating overheads without needing maps or GPS.
          </p>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>City Profile</th>
                  <th>Classification & Source</th>
                  <th>Suitability Score</th>
                  <th>Operating Indices</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>
                    <strong>{city.city}</strong><br />
                    <span className="muted">{city.state ? `${city.state}, ` : ""}{city.country}</span>
                  </td>
                  <td>
                    <span className={`badge ${city.tier === "Metro" ? "forge" : "good"}`}>{city.tier}</span><br />
                    <span className="muted" style={{ fontSize: "0.8rem" }}>{city.classification_source}</span>
                  </td>
                  <td>
                    <strong style={{ fontSize: "1.2rem" }}>{city.suitability_score}/100</strong><br />
                    <span className="badge good">{city.verdict}</span>
                  </td>
                  <td>
                    Rent: <strong>{city.rent_index}x</strong> baseline<br />
                    Labor: <strong>{city.labor_index}x</strong> baseline
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <div className="callout" style={{ marginTop: "1rem" }}>
            <h4>City Assessment Summary</h4>
            <p>{city.summary}</p>
          </div>

          <div className="grid two">
            <div className="card" style={{ margin: 0 }}>
              <h4>Local Market Advantages</h4>
              <ul>
                {(city.positive_factors || []).map((f, i) => <li key={i}>{f}</li>)}
              </ul>
            </div>
            <div className="card" style={{ margin: 0 }}>
              <h4>Local Operational Cautions</h4>
              <ul>
                {(city.challenges || city.negative_factors || []).map((f, i) => <li key={i}>{f}</li>)}
              </ul>
            </div>
          </div>
        </section>
      )}



      {/* SECTION 4: MARKET RESEARCH */}
      {isTab("market") && (
        <section className="card">
          <h2>4. Market Research & Market Size (TAM / SAM / SOM)</h2>
          <p className="muted">
            How large could the business opportunity be? Hierarchical market sizing breaks down the total market potential down to your realistic first-year goals.
          </p>

          <div className="summary-cards" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))" }}>
            <div className="summary-card">
              <h4>Total Addressable Market (TAM)</h4>
              <div className="val">{mkt.tam_sam_som?.tam?.estimate || "N/A"}</div>
              <div className="sub">{mkt.tam_sam_som?.tam?.calculation_formula}</div>
              <p className="hint" style={{ marginTop: "0.5rem", fontSize: "0.82rem" }}>
                The total market opportunity if your business could serve the entire relevant market.
              </p>
            </div>
            <div className="summary-card">
              <h4>Serviceable Available Market (SAM)</h4>
              <div className="val">{mkt.tam_sam_som?.sam?.estimate || "N/A"}</div>
              <div className="sub">{mkt.tam_sam_som?.sam?.calculation_formula}</div>
              <p className="hint" style={{ marginTop: "0.5rem", fontSize: "0.82rem" }}>
                The portion of the market your business can realistically target in your geography.
              </p>
            </div>
            <div className="summary-card">
              <h4>Serviceable Obtainable Market (SOM)</h4>
              <div className="val">{mkt.tam_sam_som?.som?.estimate || "N/A"}</div>
              <div className="sub">{mkt.tam_sam_som?.som?.calculation_formula}</div>
              <p className="hint" style={{ marginTop: "0.5rem", fontSize: "0.82rem" }}>
                The portion you may realistically capture based on your current plans and resources.
              </p>
            </div>
          </div>

          <div style={{ fontSize: "0.85rem", color: "var(--muted)", margin: "0.75rem 0" }}>
            <strong>Data Sources:</strong> {mkt.tam_sam_som?.source_citation} ({mkt.tam_sam_som?.retrieval_date})
          </div>

          {mkt.customer_persona?.stakeholder_breakdown && (
            <div className="callout" style={{ marginTop: "1rem" }}>
              <h4>Who Is Involved in the Purchase Decision?</h4>
              <p><strong>Economic Buyer (Who Pays):</strong> {mkt.customer_persona.stakeholder_breakdown.economic_buyer}</p>
              <p><strong>Primary End User (Who Uses It):</strong> {mkt.customer_persona.stakeholder_breakdown.primary_user}</p>
              {mkt.customer_persona.stakeholder_breakdown.clinical_user && (
                <p><strong>Practitioner / Specialist:</strong> {mkt.customer_persona.stakeholder_breakdown.clinical_user}</p>
              )}
              <p><strong>End Beneficiary (Who Benefits):</strong> {mkt.customer_persona.stakeholder_breakdown.end_beneficiary}</p>
            </div>
          )}
        </section>
      )}



      {/* SECTION 5: COMPETITORS */}
      {isTab("competitors") && (
        <section className="card">
          <h2>5. Competitors & Alternative Solutions</h2>
          <p className="muted">
            Who else is solving this problem? Identifies direct competitors, indirect alternatives, and how your startup can differentiate.
          </p>

          {!comp.has_sufficient_verified_data && (
            <div className="callout" style={{ borderLeftColor: "var(--assume)", marginBottom: "1rem" }}>
              <strong>Notice:</strong> {comp.data_status_note}
            </div>
          )}

          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Competitor / Alternative</th>
                  <th>Classification</th>
                  <th>Location</th>
                  <th>Verified Website</th>
                  <th>Relevance & Strengths</th>
                  <th>Strategic Differentiation</th>
                </tr>
              </thead>
              <tbody>
                {(comp.rows || []).map((r, i) => (
                  <tr key={i}>
                    <td>
                      <strong>{r.name}</strong><br />
                      <span className="muted" style={{ fontSize: "0.85rem" }}>{r.description}</span>
                    </td>
                    <td>
                      <span className={`badge ${r.competitor_type === "Direct Competitor" ? "risk" : (r.competitor_type === "Indirect Competitor" ? "forge" : "good")}`}>
                        {r.competitor_type}
                      </span>
                    </td>
                    <td>{r.region}</td>
                    <td>
                      {r.website ? (
                        <a href={r.website} target="_blank" rel="noopener noreferrer" style={{ textDecoration: "underline" }}>
                          {r.website.replace("https://", "").replace("http://", "").split("/")[0]}
                        </a>
                      ) : (
                        <span className="muted">Offline / Internal</span>
                      )}
                    </td>
                    <td>{r.strengths}</td>
                    <td><strong style={{ color: "var(--evidence)" }}>{r.differentiation_opportunity}</strong></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {comp.comparison_table?.length > 0 && (
            <div style={{ marginTop: "1.5rem" }}>
              <h4>Strategic Differentiation Matrix</h4>
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr><th>Dimension</th><th>Your Startup</th><th>Key Competitors</th><th>Strategic Advantage</th></tr>
                  </thead>
                  <tbody>
                    {comp.comparison_table.map((row, idx) => (
                      <tr key={idx}>
                        <td><strong>{row.dimension}</strong></td>
                        <td style={{ color: "var(--forge)", fontWeight: 600 }}>{row.your_startup}</td>
                        <td className="muted">{row.key_competitors}</td>
                        <td><span className="badge good">{row.advantage}</span></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </section>
      )}



      {/* SECTION 6: FINANCIAL INTELLIGENCE */}
      {isTab("financial") && (
        <section className="card">
          <h2>6. Financial Plan & Projections</h2>
          <p className="muted">
            What might it cost and earn? Clearly separates Starting Budget, One-Time Setup Costs, 3-Month Safety Buffer (Working Capital Reserve), and Ongoing Monthly Expenses.
          </p>

          <div className="grid two">
            {/* Setup & Working Capital */}
            <div className="card" style={{ margin: 0 }}>
              <h4>Initial Startup Capital Architecture</h4>
              <p>Starting Available Budget: <strong>{fmtCurr(fin.starting_budget)}</strong></p>
              <div className="table-wrap">
                <table>
                  <tbody>
                    <tr><td>One-Time Setup Capital (Capex)</td><td><strong>{fmtCurr(fin.initial_investment?.total_setup_capital)}</strong></td></tr>
                    <tr><td>Working Capital Reserve ({fin.initial_investment?.reserve_months || 3} Months)</td><td><strong>{fmtCurr(fin.initial_investment?.working_capital_reserve_3m)}</strong></td></tr>
                    <tr style={{ background: "var(--bg)" }}>
                      <td><strong>Total Initial Capital Required</strong></td>
                      <td><strong>{fmtCurr(fin.initial_investment?.total_initial_investment)}</strong></td>
                    </tr>
                    <tr>
                      <td>Capital Status</td>
                      <td>
                        <span className={`badge ${fin.initial_investment?.capital_difference >= 0 ? "good" : "risk"}`}>
                          {fin.initial_investment?.capital_status} ({fmtCurr(Math.abs(fin.initial_investment?.capital_difference || 0))} {fin.initial_investment?.capital_difference >= 0 ? "surplus" : "shortfall"})
                        </span>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
              <p className="hint" style={{ marginTop: "0.5rem" }}>{fin.initial_investment?.recommendation}</p>
            </div>

            {/* Monthly Operating Expenses */}
            <div className="card" style={{ margin: 0 }}>
              <h4>Monthly Operating Expenses (Opex)</h4>
              <p>Ongoing monthly burn in {city.city || "launch location"}:</p>
              <div className="table-wrap">
                <table>
                  <tbody>
                    {(fin.monthly_expenses?.items || []).map((item, idx) => (
                      <tr key={idx}>
                        <td>{item.item}</td>
                        <td>{fmtCurr(item.amount)}</td>
                      </tr>
                    ))}
                    <tr style={{ background: "var(--bg)" }}>
                      <td><strong>Total Monthly Overhead (Fixed)</strong></td>
                      <td><strong>{fmtCurr(fin.monthly_expenses?.total_monthly_expenses)}</strong></td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          {/* Unit Economics & Profit Hierarchy */}
          <div className="card" style={{ marginTop: "1.25rem" }}>
            <h4>Monthly Unit Economics & Profit Hierarchy</h4>
            <p className="muted">Formula: <strong>{fin.unit_economics?.revenue_formula_explanation}</strong></p>
            {fin.unit_economics?.gmv > 0 && (
              <p className="hint" style={{ marginTop: "0.25rem", color: "var(--forge)", fontWeight: 500 }}>
                Marketplace Model: Gross Merchandise Value (GMV) of {fmtCurr(fin.unit_economics.gmv)} @ {fin.unit_economics.take_rate_pct}% commission = {fmtCurr(fin.unit_economics.monthly_gross_revenue)} platform revenue.
              </p>
            )}
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Gross Platform Revenue</th>
                    <th>Direct Costs (COGS)</th>
                    <th>Gross Profit (Margin %)</th>
                    <th>Monthly Fixed Opex</th>
                    <th>Operating Profit (EBITDA)</th>
                    <th>Net Profit (Margin %)</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td><strong>{fmtCurr(fin.unit_economics?.monthly_gross_revenue)}</strong></td>
                    <td className="muted">{fmtCurr(fin.unit_economics?.direct_cogs)} ({fin.unit_economics?.cogs_rate_pct}%)</td>
                    <td style={{ color: "var(--forge)", fontWeight: 600 }}>{fmtCurr(fin.unit_economics?.gross_profit)} ({fin.unit_economics?.gross_margin_pct}%)</td>
                    <td className="muted">{fmtCurr(fin.unit_economics?.monthly_fixed_expenses)}</td>
                    <td><strong>{fmtCurr(fin.unit_economics?.operating_profit)}</strong> ({fin.unit_economics?.operating_margin_pct}%)</td>
                    <td style={{ color: fin.unit_economics?.monthly_net_profit >= 0 ? "var(--evidence)" : "var(--risk)", fontWeight: 700 }}>
                      {fmtCurr(fin.unit_economics?.monthly_net_profit)} ({fin.unit_economics?.net_margin_pct}%)
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
            <div style={{ display: "flex", gap: "2rem", marginTop: "0.75rem", fontSize: "0.9rem" }}>
              <div>Break-Even Target: <strong>{fin.unit_economics?.breakeven_units} {fin.unit_economics?.unit_label}</strong> ({fmtCurr(fin.unit_economics?.breakeven_monthly_revenue)}/mo) <span className="muted" style={{ fontSize: "0.8rem" }}>[CEIL(Fixed OPEX ÷ Contribution)]</span></div>
              <div>Capital Recovery Payback: <strong>{fin.unit_economics?.capital_recovery_period}</strong></div>
            </div>
          </div>

          {/* Mathematical Formulas & Calculation Transparency */}
          {fin.formula_breakdown?.length > 0 && (
            <div className="card" style={{ marginTop: "1.25rem" }}>
              <h4>Analytical Formulas & Mathematical Transparency</h4>
              <p className="muted">Auditable accounting formulas and verified input parameters used across every financial metric.</p>
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Metric</th>
                      <th>Value</th>
                      <th>Formula</th>
                      <th>Inputs</th>
                      <th>Data Source</th>
                      <th>Interpretation</th>
                    </tr>
                  </thead>
                  <tbody>
                    {fin.formula_breakdown.map((row, idx) => (
                      <tr key={idx}>
                        <td><strong>{row.metric}</strong></td>
                        <td style={{ color: "var(--forge)", fontWeight: 700 }}>{row.value}</td>
                        <td style={{ fontFamily: "monospace", fontSize: "0.82rem" }}>{row.formula}</td>
                        <td className="muted" style={{ fontSize: "0.82rem" }}>{row.inputs}</td>
                        <td><span className="badge mid">{row.data_source}</span></td>
                        <td style={{ fontSize: "0.82rem" }}>{row.interpretation}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* Scenario Chart */}
          <div style={{ marginTop: "1.5rem" }}>
            <h4>12-Month Consistent Scenario Forecast</h4>
            <p className="muted">Shared single source of unit economics across Conservative, Expected, and Optimistic curves.</p>
            <div style={{ height: 280, width: "100%", marginTop: "0.5rem" }}>
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={scenarioData}>
                  <CartesianGrid stroke="#D5DEE4" strokeDasharray="4 4" />
                  <XAxis dataKey="month" />
                  <YAxis tickFormatter={(val) => `${Math.round(val / 1000)}k`} />
                  <Tooltip formatter={(val) => fmtCurr(val)} />
                  <Legend />
                  <Line dataKey="Conservative" stroke="#B3342E" strokeDasharray="3 3" dot={false} strokeWidth={2} />
                  <Line dataKey="Expected" stroke="#1F5F8B" dot={false} strokeWidth={2.5} />
                  <Line dataKey="Optimistic" stroke="#1E7A55" dot={false} strokeWidth={2} />
                  <Line dataKey="ExpectedNet" name="Expected Net Profit" stroke="#B26A00" strokeDasharray="5 4" dot={false} strokeWidth={2} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </section>
      )}



      {/* SECTION 7: SWOT */}
      {isTab("swot") && (
        <section className="card">
          <h2>7. Risks to Consider & Strategic SWOT</h2>
          <p className="muted">
            What could go wrong? Key strengths, weaknesses, opportunities, and quantified risk indicators. Distinguishes between verified evidence and assumptions.
          </p>

          <div className="grid two">
            <div className="score-card" style={{ borderColor: "var(--evidence)" }}>
              <h4 style={{ color: "var(--evidence)" }}>STRENGTHS</h4>
              <ul>
                {(swot.strengths || []).map((s, i) => (
                  <li key={i} style={{ marginBottom: "0.5rem" }}>
                    <strong>{s.point}</strong> <span className={`badge ${s.basis === "Evidence-Backed Fact" ? "good" : "mid"}`}>{s.basis}</span><br />
                    <span style={{ fontSize: "0.9rem" }}>{s.detail}</span><br />
                    <span className="muted" style={{ fontSize: "0.78rem" }}>Source: {s.source}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="score-card" style={{ borderColor: "var(--assume)" }}>
              <h4 style={{ color: "var(--assume)" }}>WEAKNESSES</h4>
              <ul>
                {(swot.weaknesses || []).map((w, i) => (
                  <li key={i} style={{ marginBottom: "0.5rem" }}>
                    <strong>{w.point}</strong> <span className={`badge ${w.basis === "Evidence-Backed Fact" ? "risk" : "mid"}`}>{w.basis}</span><br />
                    <span style={{ fontSize: "0.9rem" }}>{w.detail}</span><br />
                    <span className="muted" style={{ fontSize: "0.78rem" }}>Source: {w.source}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="score-card" style={{ borderColor: "var(--forge)" }}>
              <h4 style={{ color: "var(--forge)" }}>OPPORTUNITIES</h4>
              <ul>
                {(swot.opportunities || []).map((o, i) => (
                  <li key={i} style={{ marginBottom: "0.5rem" }}>
                    <strong>{o.point}</strong> <span className={`badge ${o.basis === "Evidence-Backed Fact" ? "good" : "mid"}`}>{o.basis}</span><br />
                    <span style={{ fontSize: "0.9rem" }}>{o.detail}</span><br />
                    <span className="muted" style={{ fontSize: "0.78rem" }}>Source: {o.source}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="score-card" style={{ borderColor: "var(--risk)" }}>
              <h4 style={{ color: "var(--risk)" }}>THREATS</h4>
              <ul>
                {(swot.threats || []).map((t, i) => (
                  <li key={i} style={{ marginBottom: "0.5rem" }}>
                    <strong>{t.point}</strong> <span className={`badge ${t.basis === "Evidence-Backed Fact" ? "risk" : "mid"}`}>{t.basis}</span><br />
                    <span style={{ fontSize: "0.9rem" }}>{t.detail}</span><br />
                    <span className="muted" style={{ fontSize: "0.78rem" }}>Source: {t.source}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>

          <div style={{ marginTop: "1.5rem" }}>
            <h4>Quantified Business Risk Matrix</h4>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr><th>Category</th><th>Risk Description</th><th>Severity</th><th>Mitigation Strategy</th><th>Validation Experiment</th></tr>
                </thead>
                <tbody>
                  {risks.map((r, i) => (
                    <tr key={i}>
                      <td><span className="badge">{r.category}</span></td>
                      <td><strong>{r.risk}</strong></td>
                      <td><span className={`badge ${r.severity === "High" ? "risk" : "mid"}`}>{r.severity}</span></td>
                      <td>{r.mitigation}</td>
                      <td><span style={{ color: "var(--forge)" }}>{r.experiment}</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </section>
      )}



      {/* SECTION 8: ROADMAP */}
      {isTab("roadmap") && (
        <section className="card">
          <h2>8. What Should I Do Next? (Execution Roadmap)</h2>
          <p className="muted">
            Your personalized step-by-step action plan organized into 30, 60, 90, and 180-day execution milestones. Know exactly what to do, what it will cost, and what outcome to expect.
          </p>
          <ol className="timeline">
            {roadmap.map((phase, pIdx) => (
              <li key={pIdx}>
                <h3>{phase.phase} <span className="muted" style={{ fontSize: "0.9rem" }}>({phase.weeks})</span></h3>
                <p><strong>Phase Goal:</strong> {phase.goal}</p>
                <div style={{ display: "grid", gap: "0.6rem", marginTop: "0.5rem" }}>
                  {(phase.detailed_tasks || []).map((task, idx) => (
                    <div key={idx} className="score-card" style={{ padding: "0.85rem 1rem", margin: 0 }}>
                      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                        <strong style={{ fontSize: "1.05rem" }}>{task.task_name}</strong>
                        <div style={{ display: "flex", gap: "0.4rem" }}>
                          <span className={`badge ${task.priority === "Critical" ? "risk" : (task.priority === "High" ? "forge" : "good")}`}>{task.priority}</span>
                          <span className="badge">{task.timeline}</span>
                        </div>
                      </div>
                      <p style={{ margin: "0.3rem 0", fontSize: "0.92rem" }}><strong>Objective:</strong> {task.objective}</p>
                      <div style={{ display: "flex", gap: "1.5rem", fontSize: "0.82rem", color: "var(--muted)", flexWrap: "wrap" }}>
                        <span>Cost: <strong>{task.estimated_cost}</strong></span>
                        <span>Dependencies: <em>{task.dependency}</em></span>
                        <span>Outcome: <strong style={{ color: "var(--evidence)" }}>{task.measurable_outcome}</strong></span>
                      </div>
                    </div>
                  ))}
                </div>
              </li>
            ))}
          </ol>
        </section>
      )}

      {/* SECTION 9: EVIDENCE REGISTRY */}
      {isTab("evidence") && (
        <section className="card">
          <h2>9. Data Sources & Verified Evidence</h2>
          <p className="muted">
            Where did this information come from? Complete provenance tracking separating Verified External Data, Founder Inputs, Historical Benchmarks, and Model Estimates.
          </p>

          <div className="summary-cards" style={{ margin: "1rem 0" }}>
            <div className="summary-card">
              <h4>Total Tracked Claims</h4>
              <div className="val">{evReg.total_evidence_claims || 0}</div>
              <div className="sub">Audited metrics & assumptions</div>
            </div>
            <div className="summary-card">
              <h4>Evidence Grounding</h4>
              <div className="val" style={{ color: "var(--evidence)" }}>{evReg.evidence_coverage_pct || v.evidence_coverage_pct || 30}%</div>
              <div className="sub">Verified or founder-anchored</div>
            </div>
            <div className="summary-card">
              <h4>External Official Data</h4>
              <div className="val">{evReg.counts_by_category?.["Verified External Data"] || 0}</div>
              <div className="sub">Govt / regulatory publications</div>
            </div>
            <div className="summary-card">
              <h4>Model Calculations</h4>
              <div className="val">{evReg.counts_by_category?.["Model Estimate"] || 0}</div>
              <div className="sub">Transparent arithmetic formulas</div>
            </div>
          </div>

          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Metric / Claim</th>
                  <th>Value</th>
                  <th>Classification Badge</th>
                  <th>Source / Publisher</th>
                  <th>Confidence & Methodology</th>
                </tr>
              </thead>
              <tbody>
                {(evReg.records || []).map((rec, idx) => (
                  <tr key={idx}>
                    <td><strong>{rec.metric}</strong><br /><small className="muted">{rec.module}</small></td>
                    <td><strong style={{ color: "var(--forge)" }}>{String(rec.value)} {rec.unit}</strong></td>
                    <td>
                      <span className={`badge ${
                        rec.category === "Verified External Data" ? "good" :
                        rec.category === "Founder-Provided Data" ? "forge" :
                        rec.category === "Historical Benchmark" ? "mid" :
                        rec.category === "Model Estimate" ? "good" : "risk"
                      }`}>
                        {rec.category}
                      </span>
                    </td>
                    <td>
                      <strong>{rec.source_title}</strong><br />
                      <small className="muted">{rec.publisher}</small>
                    </td>
                    <td>
                      <span className={`badge ${rec.confidence === "High" ? "good" : (rec.confidence === "Moderate" ? "mid" : "risk")}`}>
                        {rec.confidence}
                      </span>
                      {rec.notes && <div style={{ fontSize: "0.8rem", color: "var(--muted)", marginTop: "0.2rem" }}>{rec.notes}</div>}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {/* FOOTER ACTIONS */}
      <p className="muted small-print">{v.method_note} {data.disclaimer}</p>
      <div className="actions">
        <button className="btn" onClick={download}>Download Summary (Markdown)</button>
        <button className="btn ghost" onClick={handlePrint}>Print / Save as PDF</button>
        <Link className="btn ghost" to={`/reports/${id}/market`}>Market Research</Link>
        <Link className="btn ghost" to={`/reports/${id}/competitors`}>Competitors</Link>
        <Link className="btn ghost" to={`/reports/${id}/forecast`}>Financial Plan</Link>
        <Link className="btn ghost" to={`/reports/${id}/roadmap`}>What Should I Do Next?</Link>
      </div>
    </>
  );
}
