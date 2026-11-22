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
      <h1>Home</h1>
      <p className="muted">
        Start by describing your startup idea. FounderForge will help you understand its market,
        finances, competitors and potential challenges.
      </p>

      <div className="actions" style={{ marginBottom: "1.5rem" }}>
        <Link to="/new" className="btn">Understand My Idea</Link>
        <Link to="/saved" className="btn ghost">View My Reports</Link>
        <Link to="/feedback" className="btn ghost">Share Feedback</Link>
      </div>

      {reports.length === 0 ? (
        <p className="empty-state">
          No reports yet. <Link to="/new">Start by describing your startup idea</Link> to see its market research, financial plan, and risks.
        </p>
      ) : (
        <>
          <h2>Recent Reports</h2>
          <p className="muted">
            {reports.length} report{reports.length > 1 ? "s" : ""}. Highest score: {best?.data?.idea?.title || best?.data?.title || "Top Idea"} ({Math.round(best?.overall_score ?? 0)}/100).
          </p>
          <div className="list">
            {reports.slice(0, 5).map((r) => (
              <Link key={r.id} to={`/reports/${r.id}`} className="row">
                <span>
                  <strong>{r.data?.idea?.title || r.data?.title || "Untitled Startup"}</strong>
                  <br />
                  <span className="muted">{r.data?.validation?.verdict || "Evaluated"} · {date(r.created_at)}</span>
                </span>
                <span className={`score ${tone(r.overall_score)}`}>{Math.round(r.overall_score)}</span>
              </Link>
            ))}
          </div>
          {reports.length > 5 && (
            <div style={{ marginTop: "1rem" }}>
              <Link to="/saved" className="btn ghost small">View All Reports ({reports.length}) →</Link>
            </div>
          )}
        </>
      )}
    </>
  );
}
