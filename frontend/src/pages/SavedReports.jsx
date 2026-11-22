import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import LoadingState from "../components/LoadingState.jsx";
import { api } from "../services/api.js";
import { date, tone } from "../utils/format.js";

export default function SavedReports() {
  const [reports, setReports] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => { api.reports().then(setReports).catch((e) => setError(e.message)); }, []);

  const download = async (r) => {
    const md = await api.markdown(r.id);
    const url = URL.createObjectURL(new Blob([md], { type: "text/markdown" }));
    const a = document.createElement("a");
    a.href = url;
    const title = r.data?.idea?.title || "startup";
    a.download = `${title.replace(/\s+/g, "-").toLowerCase()}-report.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  if (error) return <p className="error" role="alert">{error}</p>;
  if (!reports) return <LoadingState label="Loading saved reports" />;
  return (
    <>
      <h1>Saved reports</h1>
      {reports.length === 0 && <p className="empty-state">Nothing saved yet. <Link to="/new">Validate an idea</Link>.</p>}
      <div className="list">
        {reports.map((r) => (
          <div key={r.id} className="row">
            <Link to={`/reports/${r.id}`}>
              <strong>{r.data?.idea?.title || "Untitled Startup"}</strong><br />
              <span className="muted">{date(r.created_at)} · {r.data?.validation?.verdict || "Evaluated"}</span>
            </Link>
            <span className="row-actions">
              <span className={`score ${tone(r.overall_score)}`}>{Math.round(r.overall_score)}</span>
              <button className="btn small ghost" onClick={() => download(r)}>Download Markdown</button>
            </span>
          </div>
        ))}
      </div>
    </>
  );
}
