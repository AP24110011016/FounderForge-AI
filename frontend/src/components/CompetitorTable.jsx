export default function CompetitorTable({ rows }) {
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Company / Alternative</th>
            <th>Type</th>
            <th>Location</th>
            <th>Verified Website</th>
            <th>Relevance & Key Strengths</th>
            <th>Differentiation Opportunity</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              <td>
                <strong>{r.name}</strong><br />
                <span className="muted" style={{ fontSize: "0.85rem" }}>{r.description}</span>
              </td>
              <td>
                <span className={`badge ${r.competitor_type === "Direct Competitor" ? "risk" : (r.competitor_type === "Indirect Competitor" ? "forge" : "good")}`}>
                  {r.competitor_type || r.category}
                </span>
              </td>
              <td>{r.region}</td>
              <td>
                {r.website ? (
                  <a href={r.website} target="_blank" rel="noopener noreferrer" style={{ textDecoration: "underline" }}>
                    {r.website.replace("https://", "").replace("http://", "").split("/")[0]}
                  </a>
                ) : (
                  <span className="muted">Offline / Status Quo</span>
                )}
              </td>
              <td style={{ fontSize: "0.9rem" }}>{r.strengths || (r.shared_terms ? `Matched on: ${r.shared_terms.join(", ")}` : "Category incumbent")}</td>
              <td>
                <strong style={{ color: "var(--evidence)", fontSize: "0.9rem" }}>
                  {r.differentiation_opportunity || "Targeted local execution with lower setup overhead."}
                </strong>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
