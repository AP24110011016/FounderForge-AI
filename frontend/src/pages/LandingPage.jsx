import { Link } from "react-router-dom";

export default function LandingPage() {
  return (
    <section className="landing">
      <div className="hero-copy">
        <h1>Know why your startup idea scores the way it does</h1>
        <p>
          Start by describing your startup idea. FounderForge helps anyone understand its market size,
          startup costs, potential competitors, and key challenges — with simple explanations anyone can understand.
        </p>
        <div style={{ display: "flex", gap: "0.75rem", marginTop: "1rem" }}>
          <Link to="/new" className="btn">Understand My Idea</Link>
          <Link to="/dashboard" className="btn ghost">Go to Home</Link>
        </div>
      </div>
      <article className="score-card sample" aria-label="Sample score">
        <header>
          <h3>Startup Viability Example</h3>
          <span className="score mid">50<small>/100</small></span>
        </header>
        <div className="meter"><div className="fill mid" style={{ width: "50%" }} /></div>
        <p className="why">
          Scenario revenue is 300 × 8 × ₹15 = ₹36,000 per month. No monthly costs were entered, so
          profitability cannot be judged.
        </p>
        <div className="ledger">
          <div className="ledger-col evidence"><h4>Data Sources & Verified Facts</h4><ul><li>Calculation shown above</li></ul></div>
          <div className="ledger-col assumption"><h4>Assumptions & Estimates</h4><ul><li>Costs are unknown</li><li>Customers and orders are inputs, not measured</li></ul></div>
        </div>
        <div className="next"><h4>What Should I Do Next?</h4><ul><li>Enter realistic monthly costs</li></ul></div>
      </article>
    </section>
  );
}
