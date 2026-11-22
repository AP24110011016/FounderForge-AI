import { Link } from "react-router-dom";

export default function Navbar() {
  return (
    <header className="navbar">
      <Link to="/" className="brand">
        <img src="/logo.svg" alt="" width="26" height="26" />
        FounderForge
      </Link>
      <nav>
        <Link to="/dashboard">Dashboard</Link>
        <Link to="/new" className="btn small">Validate an idea</Link>
      </nav>
    </header>
  );
}
