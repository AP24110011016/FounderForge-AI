import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import LoadingState from "../components/LoadingState.jsx";
import { api } from "../services/api.js";
import { date } from "../utils/format.js";

export default function Feedback() {
  const [reports, setReports] = useState([]);
  const [feedbackList, setFeedbackList] = useState([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [successMsg, setSuccessMsg] = useState("");
  const [errorMsg, setErrorMsg] = useState("");

  const [selectedReportId, setSelectedReportId] = useState("");
  const [reportUsefulness, setReportUsefulness] = useState(5);
  const [classificationAccurate, setClassificationAccurate] = useState(true);
  const [financialClarity, setFinancialClarity] = useState(5);
  const [marketUsefulness, setMarketUsefulness] = useState(5);
  const [recommendationRelevance, setRecommendationRelevance] = useState(5);
  const [overallTrustScore, setOverallTrustScore] = useState(5);
  const [missingInfo, setMissingInfo] = useState("");
  const [confusingOutputs, setConfusingOutputs] = useState("");
  const [comments, setComments] = useState("");

  useEffect(() => {
    Promise.all([
      api.reports().catch(() => []),
      api.myFeedback().catch(() => []),
    ]).then(([reps, fbs]) => {
      setReports(reps || []);
      setFeedbackList(fbs || []);
      setLoading(false);
    });
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setSuccessMsg("");
    setErrorMsg("");

    const reportIdNum = selectedReportId ? Number(selectedReportId) : null;
    const matchedRep = reports.find((r) => r.id === reportIdNum);
    const ideaIdNum = matchedRep?.idea_id || matchedRep?.data?.idea?.id || null;

    const payload = {
      idea_id: ideaIdNum,
      report_id: reportIdNum,
      report_usefulness: Number(reportUsefulness),
      classification_accurate: Boolean(classificationAccurate),
      financial_clarity: Number(financialClarity),
      market_research_usefulness: Number(marketUsefulness),
      recommendation_relevance: Number(recommendationRelevance),
      overall_trust_score: Number(overallTrustScore),
      missing_information: missingInfo.trim() || null,
      confusing_outputs: confusingOutputs.trim() || null,
      comments: comments.trim() || null,
    };

    try {
      const res = await api.submitFeedback(payload);
      setSuccessMsg(res.message || "Thank you! Your feedback has been recorded.");
      setMissingInfo("");
      setConfusingOutputs("");
      setComments("");
      // Refresh list
      api.myFeedback().then((fbs) => setFeedbackList(fbs || [])).catch(() => {});
    } catch (err) {
      setErrorMsg(err.message || "Failed to submit feedback. Please check details and try again.");
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) return <LoadingState label="Loading feedback" />;

  return (
    <>
      <h1>Share Feedback</h1>
      <p className="muted">
        FounderForge AI is an academic project designed to help anyone test startup ideas.
        Your feedback on usability, financial clarity, and report insights helps improve the platform.
      </p>

      {successMsg && (
        <div className="callout" style={{ borderLeftColor: "var(--evidence)", background: "#e8f5ee", margin: "1rem 0" }}>
          <strong style={{ color: "var(--evidence)" }}>✓ Feedback Submitted</strong>
          <p style={{ margin: "0.25rem 0 0" }}>{successMsg}</p>
        </div>
      )}

      {errorMsg && (
        <p className="error" role="alert">
          {errorMsg}
        </p>
      )}

      <form onSubmit={handleSubmit} className="form" style={{ maxWidth: 720 }}>
        {/* REPORT LINKAGE */}
        <fieldset>
          <legend>1. Select Startup Report (Optional)</legend>
          <label>
            Which startup analysis are you reviewing?
            <select
              value={selectedReportId}
              onChange={(e) => setSelectedReportId(e.target.value)}
              style={{ padding: ".55rem .7rem", borderRadius: "6px", border: "1px solid var(--line)" }}
            >
              <option value="">-- General Platform Feedback (No specific report) --</option>
              {reports.map((r) => (
                <option key={r.id} value={r.id}>
                  {r.data?.idea?.title || r.data?.title || `Report #${r.id}`} ({date(r.created_at)})
                </option>
              ))}
            </select>
          </label>
        </fieldset>

        {/* EXPERIENCE RATINGS */}
        <fieldset>
          <legend>2. Rate Your Experience (1 = Poor, 5 = Excellent)</legend>

          <label>
            How useful was the overall report? (1 to 5)
            <select
              value={reportUsefulness}
              onChange={(e) => setReportUsefulness(e.target.value)}
              style={{ padding: ".55rem .7rem", borderRadius: "6px", border: "1px solid var(--line)" }}
            >
              <option value="5">5 — Very clear and highly valuable</option>
              <option value="4">4 — Useful with minor questions</option>
              <option value="3">3 — Moderate utility</option>
              <option value="2">2 — Needs simpler explanations</option>
              <option value="1">1 — Difficult to understand</option>
            </select>
          </label>

          <label>
            Did the AI accurately understand your type of business?
            <select
              value={classificationAccurate ? "yes" : "no"}
              onChange={(e) => setClassificationAccurate(e.target.value === "yes")}
              style={{ padding: ".55rem .7rem", borderRadius: "6px", border: "1px solid var(--line)" }}
            >
              <option value="yes">Yes — Business category and model were accurate</option>
              <option value="no">No — Categorization did not match my expectation</option>
            </select>
          </label>

          <label>
            How easy was it to understand the Financial Plan & Break-even target? (1 to 5)
            <select
              value={financialClarity}
              onChange={(e) => setFinancialClarity(e.target.value)}
              style={{ padding: ".55rem .7rem", borderRadius: "6px", border: "1px solid var(--line)" }}
            >
              <option value="5">5 — Very clear calculations and explanations</option>
              <option value="4">4 — Clear and understandable</option>
              <option value="3">3 — Somewhat clear</option>
              <option value="2">2 — Financial formulas were confusing</option>
              <option value="1">1 — Unclear financial plan</option>
            </select>
          </label>

          <label>
            How helpful was the Market Research & Market Size (TAM / SAM / SOM)? (1 to 5)
            <select
              value={marketUsefulness}
              onChange={(e) => setMarketUsefulness(e.target.value)}
              style={{ padding: ".55rem .7rem", borderRadius: "6px", border: "1px solid var(--line)" }}
            >
              <option value="5">5 — Excellent market sizing and persona breakdown</option>
              <option value="4">4 — Good market context</option>
              <option value="3">3 — Adequate</option>
              <option value="2">2 — Needed more local depth</option>
              <option value="1">1 — Not useful</option>
            </select>
          </label>

          <label>
            How actionable were the recommendations and next steps? (1 to 5)
            <select
              value={recommendationRelevance}
              onChange={(e) => setRecommendationRelevance(e.target.value)}
              style={{ padding: ".55rem .7rem", borderRadius: "6px", border: "1px solid var(--line)" }}
            >
              <option value="5">5 — Very clear and practical action items</option>
              <option value="4">4 — Actionable and relevant</option>
              <option value="3">3 — Somewhat helpful</option>
              <option value="2">2 — Too generic</option>
              <option value="1">1 — Not actionable</option>
            </select>
          </label>

          <label>
            Overall trust in the generated intelligence (1 to 5)
            <select
              value={overallTrustScore}
              onChange={(e) => setOverallTrustScore(e.target.value)}
              style={{ padding: ".55rem .7rem", borderRadius: "6px", border: "1px solid var(--line)" }}
            >
              <option value="5">5 — High trust (evidence-backed math)</option>
              <option value="4">4 — Good confidence</option>
              <option value="3">3 — Moderate trust</option>
              <option value="2">2 — Low confidence</option>
              <option value="1">1 — Skeptical</option>
            </select>
          </label>
        </fieldset>

        {/* QUALITATIVE FEEDBACK */}
        <fieldset>
          <legend>3. Written Suggestions & Clarity</legend>
          <label>
            Were any sections confusing or difficult to interpret?
            <textarea
              rows="3"
              value={confusingOutputs}
              onChange={(e) => setConfusingOutputs(e.target.value)}
              placeholder="e.g. The break-even formula needed a simpler explanation..."
            />
          </label>

          <label>
            What information or features were missing that you expected?
            <textarea
              rows="3"
              value={missingInfo}
              onChange={(e) => setMissingInfo(e.target.value)}
              placeholder="e.g. Wanted to see more local suppliers or license requirements..."
            />
          </label>

          <label>
            General comments or suggestions
            <textarea
              rows="3"
              value={comments}
              onChange={(e) => setComments(e.target.value)}
              placeholder="Share any thoughts on navigation, wording, or usability..."
            />
          </label>
        </fieldset>

        <button type="submit" className="btn" disabled={submitting}>
          {submitting ? "Submitting…" : "Submit Feedback"}
        </button>
      </form>

      {/* PREVIOUS FEEDBACK SUBMISSIONS */}
      {feedbackList.length > 0 && (
        <section className="card" style={{ marginTop: "2rem", maxWidth: 720 }}>
          <h2>Your Previous Feedback</h2>
          <div className="list">
            {feedbackList.map((fb) => (
              <div key={fb.id} className="row">
                <div>
                  <strong>Feedback #{fb.id}</strong> · <span className="muted">{date(fb.created_at)}</span>
                  <p style={{ margin: "0.25rem 0 0", fontSize: "0.9rem" }}>
                    {fb.comments || fb.confusing_outputs || fb.missing_information || "Numerical ratings submitted."}
                  </p>
                </div>
                <span className="badge good">Trust: {fb.overall_trust_score}/5</span>
              </div>
            ))}
          </div>
        </section>
      )}
    </>
  );
}
