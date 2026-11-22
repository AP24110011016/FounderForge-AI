import { Link } from "react-router-dom";
import EvidencePanel from "../components/EvidencePanel.jsx";
import LoadingState from "../components/LoadingState.jsx";
import useReport from "../hooks/useReport.js";

export default function MarketResearch() {
  const { data, error } = useReport();
  if (error) {
    return (
      <div className="callout" style={{ borderLeftColor: "var(--risk)", background: "#fbeeed", margin: "1.5rem 0" }}>
        <h3 style={{ color: "var(--risk)", margin: "0 0 0.5rem" }}>Unable to load market research</h3>
        <p style={{ margin: "0 0 1rem" }}>{error}</p>
        <div className="actions">
          <Link to="/dashboard" className="btn small">Go to Home</Link>
          <Link to="/saved" className="btn small ghost">View My Reports</Link>
          <Link to="/new" className="btn small ghost">Understand My Idea</Link>
        </div>
      </div>
    );
  }
  if (!data) return <LoadingState label="Loading market research" />;

  const m = data.market || {};
  const tss = m.tam_sam_som || {};
  const persona = m.customer_persona || {};
  const city = data.city_intelligence || {};
  const fin = data.financial || {};
  const sym = fin.currency_symbol || "₹";

  return (
    <>
      <h1>Market Research & Market Size</h1>
      <p className="muted">
        Industry Category: <strong>{m.industry?.display_name || m.industry?.label}</strong> ({m.industry?.sub_industry}).
        Target: <strong>{m.target_customer}</strong> in <strong>{m.region || city.city}</strong>.
      </p>

      {/* TAM / SAM / SOM */}
      {tss.tam && (
        <section className="card">
          <h2>Market Sizing Hierarchy (Market Size)</h2>
          <p className="muted">
            Estimates how large the business opportunity could be, from the global market down to your realistic local target.
          </p>
          <div className="summary-cards" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))" }}>
            <div className="summary-card">
              <h4>Total Addressable Market (TAM)</h4>
              <div className="val">{tss.tam.estimate}</div>
              <div className="sub">{tss.tam.calculation_formula || tss.tam.description}</div>
              <p className="hint" style={{ marginTop: "0.5rem", fontSize: "0.82rem" }}>
                The total market opportunity if your business could serve the entire relevant market.
              </p>
            </div>
            <div className="summary-card">
              <h4>Serviceable Available Market (SAM)</h4>
              <div className="val">{tss.sam.estimate}</div>
              <div className="sub">{tss.sam.calculation_formula || tss.sam.description}</div>
              <p className="hint" style={{ marginTop: "0.5rem", fontSize: "0.82rem" }}>
                The portion of the market your business can realistically target in your geography.
              </p>
            </div>
            <div className="summary-card">
              <h4>Serviceable Obtainable Market (SOM)</h4>
              <div className="val">{tss.som.estimate}</div>
              <div className="sub">{tss.som.calculation_formula || tss.som.description}</div>
              <p className="hint" style={{ marginTop: "0.5rem", fontSize: "0.82rem" }}>
                The portion you may realistically capture based on your current plans and resources.
              </p>
            </div>
          </div>
          <p className="muted" style={{ fontSize: "0.85rem", marginTop: "0.75rem" }}>
            <strong>Data Sources:</strong> {tss.source_citation} ({tss.retrieval_date})
          </p>
        </section>
      )}

      {/* Target Customer Persona & Stakeholder Breakdown */}
      {persona.primary_segment && (
        <section className="card">
          <h2>Target Customer Persona & Stakeholder Breakdown</h2>
          <p><strong>Target Customer Segment:</strong> {persona.primary_segment}</p>
          <p><strong>Geographic Cluster:</strong> {persona.location_cluster}</p>
          <p><strong>Primary Problem Solved:</strong> {persona.key_pain_point}</p>

          {persona.stakeholder_breakdown && (
            <div className="callout" style={{ marginTop: "1rem" }}>
              <h4>Who Is Involved in the Purchase Decision?</h4>
              <p><strong>Economic Buyer (Who Pays):</strong> {persona.stakeholder_breakdown.economic_buyer}</p>
              <p><strong>Primary End User (Who Uses It):</strong> {persona.stakeholder_breakdown.primary_user}</p>
              {persona.stakeholder_breakdown.clinical_user && (
                <p><strong>Practitioner / Specialist:</strong> {persona.stakeholder_breakdown.clinical_user}</p>
              )}
              <p><strong>End Beneficiary (Who Benefits):</strong> {persona.stakeholder_breakdown.end_beneficiary}</p>
            </div>
          )}

          <h4 style={{ marginTop: "1rem" }}>Key Adoption Drivers:</h4>
          <ul>
            {(persona.adoption_drivers || []).map((d, i) => <li key={i}>{d}</li>)}
          </ul>
        </section>
      )}

      {/* Bottom Up Sizing */}
      {m.bottom_up_sizing && (
        <section className="card">
          <h2>Bottom-Up Revenue Target <span className="tag assumption">Modeled</span></h2>
          <p style={{ fontSize: "1.2rem", fontWeight: 700 }}>
            {m.bottom_up_sizing.som_estimate}
          </p>
          <p className="muted">{m.bottom_up_sizing.calculation}. {m.bottom_up_sizing.note}</p>
        </section>
      )}

      <EvidencePanel evidence={m.evidence || []} assumptions={m.assumptions || []} />
    </>
  );
}
