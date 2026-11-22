import { Link } from "react-router-dom";

export default function Navbar() {
  return (
    <header className="navbar">
      <Link to="/" className="brand">
        <img src="/logo.svg" alt="" width="26" height="26" />
        FounderForge
      </Link>
      <nav>
        <Link to="/dashboard">Home</Link>
        <Link to="/saved">My Reports</Link>
        <Link to="/feedback">Share Feedback</Link>
        <Link to="/settings">Settings</Link>
        <Link to="/new" className="btn small">Understand My Idea</Link>
      </nav>
    </header>
  );
}
