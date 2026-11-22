import { Link } from "react-router-dom";
import LoadingState from "../components/LoadingState.jsx";
import useReport from "../hooks/useReport.js";

export default function StartupRoadmap() {
  const { data, error } = useReport();
  if (error) {
    return (
      <div className="callout" style={{ borderLeftColor: "var(--risk)", background: "#fbeeed", margin: "1.5rem 0" }}>
        <h3 style={{ color: "var(--risk)", margin: "0 0 0.5rem" }}>Unable to load execution roadmap</h3>
        <p style={{ margin: "0 0 1rem" }}>{error}</p>
        <div className="actions">
          <Link to="/dashboard" className="btn small">Go to Home</Link>
          <Link to="/saved" className="btn small ghost">View My Reports</Link>
          <Link to="/new" className="btn small ghost">Understand My Idea</Link>
        </div>
      </div>
    );
  }
  if (!data) return <LoadingState label="Loading execution roadmap" />;

  const roadmap = data.roadmap || [];

  return (
    <>
      <h1>What Should I Do Next?</h1>
      <p className="muted">
        Your personalized step-by-step action plan organized into 30, 60, 90, and 180-day execution milestones. Know exactly what to do, what it will cost, and what outcome to expect.
      </p>

      <ol className="timeline">
        {roadmap.map((p, pIdx) => (
          <li key={pIdx}>
            <h2>
              {p.phase} <span className="muted">({p.weeks})</span>
            </h2>
            <p><strong>Primary Goal:</strong> {p.goal}</p>

            {p.detailed_tasks ? (
              <div style={{ display: "grid", gap: "0.75rem", marginTop: "0.75rem" }}>
                {p.detailed_tasks.map((task, idx) => (
                  <div key={idx} className="score-card" style={{ padding: "0.85rem 1rem", margin: 0 }}>
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                      <strong style={{ fontSize: "1.05rem" }}>{task.task_name}</strong>
                      <div style={{ display: "flex", gap: "0.4rem" }}>
                        <span className={`badge ${task.priority === "Critical" ? "risk" : (task.priority === "High" ? "forge" : "good")}`}>{task.priority} Priority</span>
                        <span className="badge">{task.timeline}</span>
                      </div>
                    </div>
                    <p style={{ margin: "0.35rem 0", fontSize: "0.92rem" }}>
                      <strong>Objective:</strong> {task.objective || task.description}
                    </p>
                    <div style={{ display: "flex", gap: "1.5rem", fontSize: "0.82rem", color: "var(--muted)", flexWrap: "wrap" }}>
                      <span>Estimated Cost: <strong>{task.estimated_cost}</strong></span>
                      <span>Dependencies: <em>{task.dependency || task.dependencies}</em></span>
                      <span>Key Outcome: <strong style={{ color: "var(--evidence)" }}>{task.measurable_outcome || task.deliverable_outcome || task.expected_outcome}</strong></span>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <ul>
                {(p.tasks || []).map((t, idx) => (
                  <li key={idx}>{typeof t === "string" ? t : t.task_name}</li>
                ))}
              </ul>
            )}
          </li>
        ))}
      </ol>
    </>
  );
}
