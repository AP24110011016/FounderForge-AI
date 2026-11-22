import EvidencePanel from "./EvidencePanel.jsx";
import { tone } from "../utils/format.js";

export default function ScoreCard({ dim }) {
  return (
    <article className="score-card">
      <header>
        <h3>{dim.name}</h3>
        <span className={`score ${tone(dim.score)}`}>{dim.score}<small>/100</small></span>
      </header>
      <div className="meter" role="img" aria-label={`${dim.score} out of 100`}>
        <div className={`fill ${tone(dim.score)}`} style={{ width: `${dim.score}%` }} />
      </div>
      <p className="why">{dim.why}</p>
      <EvidencePanel evidence={dim.evidence} assumptions={dim.assumptions} />
      {dim.next_steps?.length > 0 && (
        <div className="next">
          <h4>What Should I Do Next?</h4>
          <ul>{dim.next_steps.map((s, i) => <li key={i}>{s}</li>)}</ul>
        </div>
      )}
    </article>
  );
}
