import { Link } from "react-router-dom";
import CompetitorTable from "../components/CompetitorTable.jsx";
import EvidencePanel from "../components/EvidencePanel.jsx";
import LoadingState from "../components/LoadingState.jsx";
import useReport from "../hooks/useReport.js";

export default function Competitors() {
  const { data, error } = useReport();
  if (error) {
    return (
      <div className="callout" style={{ borderLeftColor: "var(--risk)", background: "#fbeeed", margin: "1.5rem 0" }}>
        <h3 style={{ color: "var(--risk)", margin: "0 0 0.5rem" }}>Unable to load competitors</h3>
        <p style={{ margin: "0 0 1rem" }}>{error}</p>
        <div className="actions">
          <Link to="/dashboard" className="btn small">Go to Home</Link>
          <Link to="/saved" className="btn small ghost">View My Reports</Link>
          <Link to="/new" className="btn small ghost">Understand My Idea</Link>
        </div>
      </div>
    );
  }
  if (!data) return <LoadingState label="Loading competitors" />;

  const c = data.competitors || {};
  const comparison = c.comparison_table || [];
  const historical = c.historical_startups || [];

  return (
    <>
      <h1>Competitors</h1>
      <p className="muted">
        Who else is solving this problem? Discover existing alternatives, compare key differences, and explore how your startup can stand out.
      </p>

      {/* Primary Competitor Rows */}
      <CompetitorTable rows={c.rows || []} />

      {/* Comparison Matrix */}
      {comparison.length > 0 && (
        <section className="card" style={{ marginTop: "1.5rem" }}>
          <h2>How Your Startup Stands Out (Differentiation Matrix)</h2>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Dimension</th>
                  <th>Your Startup</th>
                  <th>Key Competitors</th>
                  <th>Strategic Advantage</th>
                </tr>
              </thead>
              <tbody>
                {comparison.map((row, idx) => (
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
        </section>
      )}

      {/* Historical Crunchbase Startups */}
      {historical.length > 0 && (
        <section className="card" style={{ marginTop: "1.5rem" }}>
          <h2>Historical Crunchbase Peer Startups</h2>
          <p className="muted">Real startups analyzed from historical Crunchbase dataset records:</p>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Company</th>
                  <th>Industry / Tags</th>
                  <th>Location</th>
                  <th>Funding Info</th>
                  <th>Historical Status</th>
                </tr>
              </thead>
              <tbody>
                {historical.map((h, idx) => (
                  <tr key={idx}>
                    <td><strong>{h.company_name}</strong></td>
                    <td>{h.industry}</td>
                    <td>{h.location}</td>
                    <td>{h.funding_info}</td>
                    <td>
                      <span className={`badge ${h.historical_status.toLowerCase() === "acquired" || h.historical_status.toLowerCase() === "operating" ? "good" : "risk"}`}>
                        {h.historical_status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      <section className="callout">
        <h2>Questions to Answer</h2>
        <ul>{(c.differentiation_prompts || []).map((p) => <li key={p}>{p}</li>)}</ul>
      </section>

      <EvidencePanel evidence={c.evidence || []} assumptions={c.assumptions || []} />
    </>
  );
}
