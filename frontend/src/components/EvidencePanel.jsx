export default function EvidencePanel({ evidence = [], assumptions = [] }) {
  return (
    <div className="ledger">
      <div className="ledger-col evidence">
        <h4>Evidence</h4>
        {evidence.length ? (
          <ul>{evidence.map((e, i) => <li key={i}>{e}</li>)}</ul>
        ) : (
          <p className="empty">Nothing verified yet.</p>
        )}
      </div>
      <div className="ledger-col assumption">
        <h4>Assumptions</h4>
        {assumptions.length ? (
          <ul>{assumptions.map((a, i) => <li key={i}>{a}</li>)}</ul>
        ) : (
          <p className="empty">None flagged.</p>
        )}
      </div>
    </div>
  );
}
