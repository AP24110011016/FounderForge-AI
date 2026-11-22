import { Link } from "react-router-dom";

export default function LandingPage() {
  return (
    <section className="landing">
      <div className="hero-copy">
        <h1>Know why your startup idea scores the way it does</h1>
        <p>
          FounderForge shows the reason behind every score, separates what you have proven from what you
          are guessing, and tells you the next thing to do.
        </p>
        <Link to="/new" className="btn">Validate an idea</Link>
      </div>
      <article className="score-card sample" aria-label="Sample score">
        <header>
          <h3>Revenue viability</h3>
          <span className="score mid">50<small>/100</small></span>
        </header>
        <div className="meter"><div className="fill mid" style={{ width: "50%" }} /></div>
        <p className="why">
          Scenario revenue is 300 × 8 × ₹15 = ₹36,000 per month. No monthly costs were entered, so
          profitability cannot be judged.
        </p>
        <div className="ledger">
          <div className="ledger-col evidence"><h4>Evidence</h4><ul><li>Calculation shown above</li></ul></div>
          <div className="ledger-col assumption"><h4>Assumptions</h4><ul><li>Costs are unknown</li><li>Customers and orders are inputs, not measured</li></ul></div>
        </div>
        <div className="next"><h4>What to do next</h4><ul><li>Enter realistic monthly costs</li></ul></div>
      </article>
    </section>
  );
}
