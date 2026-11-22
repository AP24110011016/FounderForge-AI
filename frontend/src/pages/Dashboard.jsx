import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import LoadingState from "../components/LoadingState.jsx";
import { api } from "../services/api.js";
import { date, tone } from "../utils/format.js";

export default function Dashboard() {
  const [reports, setReports] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => { api.reports().then(setReports).catch((e) => setError(e.message)); }, []);

  if (error) return <p className="error" role="alert">{error}</p>;
  if (!reports) return <LoadingState label="Loading your reports" />;
  const best = reports.reduce((m, r) => (r.overall_score > (m?.overall_score ?? -1) ? r : m), null);

  return (
    <>
      <h1>Dashboard</h1>
      {reports.length === 0 ? (
        <p className="empty-state">No reports yet. <Link to="/new">Validate your first idea</Link> to see scores with reasons.</p>
      ) : (
        <>
          <p className="muted">{reports.length} report{reports.length > 1 ? "s" : ""}. Highest score: {best?.data?.idea?.title || best?.data?.title || "Top Idea"} ({Math.round(best?.overall_score ?? 0)}).</p>
          <div className="list">
            {reports.slice(0, 5).map((r) => (
              <Link key={r.id} to={`/reports/${r.id}`} className="row">
                <span><strong>{r.data?.idea?.title || r.data?.title || "Untitled Startup"}</strong><br /><span className="muted">{r.data?.validation?.verdict || "Evaluated"} · {date(r.created_at)}</span></span>
                <span className={`score ${tone(r.overall_score)}`}>{Math.round(r.overall_score)}</span>
              </Link>
            ))}
          </div>
        </>
      )}
    </>
  );
}
