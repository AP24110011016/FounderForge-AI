import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import LoadingState from "../components/LoadingState.jsx";
import { api } from "../services/api.js";

export default function Settings() {
  const [currentUser, setCurrentUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [authEmail, setAuthEmail] = useState("");
  const [authPassword, setAuthPassword] = useState("");
  const [authMsg, setAuthMsg] = useState("");
  const [authError, setAuthError] = useState("");
  const [busy, setBusy] = useState(false);

  const loadUser = () => {
    setLoading(true);
    api.me()
      .then((u) => {
        setCurrentUser(u);
        setLoading(false);
      })
      .catch(() => {
        setCurrentUser(null);
        setLoading(false);
      });
  };

  useEffect(() => {
    loadUser();
  }, []);

  const handleLogin = async (e) => {
    e.preventDefault();
    if (!authEmail.trim() || !authPassword) {
      setAuthError("Please enter your email and password.");
      return;
    }
    setBusy(true);
    setAuthError("");
    setAuthMsg("");
    try {
      const res = await api.login(authEmail.trim(), authPassword);
      if (res.access_token) {
        localStorage.setItem("ff_token", res.access_token);
        setAuthMsg("Successfully signed in! Your session is now active.");
        setAuthPassword("");
        loadUser();
      }
    } catch (err) {
      setAuthError(err.message || "Sign in failed. Please check your credentials.");
    } finally {
      setBusy(false);
    }
  };

  const handleRegister = async () => {
    if (!authEmail.trim() || !authPassword) {
      setAuthError("Please enter an email and password to create an account.");
      return;
    }
    setBusy(true);
    setAuthError("");
    setAuthMsg("");
    try {
      const res = await api.register(authEmail.trim(), authPassword);
      if (res.access_token) {
        localStorage.setItem("ff_token", res.access_token);
        setAuthMsg("Account created successfully! You are now signed in.");
        setAuthPassword("");
        loadUser();
      }
    } catch (err) {
      setAuthError(err.message || "Registration failed. Ensure password is at least 8 characters with numbers.");
    } finally {
      setBusy(false);
    }
  };

  const handleLogout = async () => {
    setBusy(true);
    try {
      await api.logout();
    } catch {
      // Ignore network failure on logout
    }
    localStorage.removeItem("ff_token");
    setAuthMsg("You have successfully signed out.");
    loadUser();
    setBusy(false);
  };

  if (loading) return <LoadingState label="Loading settings" />;

  const tokenPresent = Boolean(localStorage.getItem("ff_token"));

  return (
    <>
      <h1>Settings</h1>
      <p className="muted">
        Manage your local user account, view system configuration, and inspect platform status.
      </p>

      {authMsg && (
        <div className="callout" style={{ borderLeftColor: "var(--evidence)", background: "#e8f5ee", margin: "1rem 0" }}>
          <strong style={{ color: "var(--evidence)" }}>✓ Success</strong>
          <p style={{ margin: "0.25rem 0 0" }}>{authMsg}</p>
        </div>
      )}

      {authError && (
        <p className="error" role="alert">
          {authError}
        </p>
      )}

      {/* USER ACCOUNT CARD */}
      <section className="card" style={{ maxWidth: 720 }}>
        <h2>User Account & Session</h2>
        {currentUser ? (
          <div>
            <div className="table-wrap" style={{ marginBottom: "1rem" }}>
              <table>
                <tbody>
                  <tr>
                    <td><strong>User Account</strong></td>
                    <td>{currentUser.email}</td>
                  </tr>
                  <tr>
                    <td><strong>Account Status</strong></td>
                    <td><span className="badge good">Active</span></td>
                  </tr>
                  <tr>
                    <td><strong>Session Mode</strong></td>
                    <td>
                      {tokenPresent ? (
                        <span className="badge forge">Authenticated User (JWT Session)</span>
                      ) : (
                        <span className="badge mid">Local Demo Account</span>
                      )}
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>

            {tokenPresent ? (
              <button className="btn ghost small" onClick={handleLogout} disabled={busy}>
                {busy ? "Signing out…" : "Sign Out"}
              </button>
            ) : (
              <p className="muted" style={{ fontSize: "0.9rem" }}>
                You are using the default local demo profile. All features are fully functional. You can sign in below to save ideas to a personal account.
              </p>
            )}
          </div>
        ) : (
          <p className="muted">No user profile active. Sign in below.</p>
        )}

        {/* SIGN IN / REGISTER FORM */}
        {!tokenPresent && (
          <form onSubmit={handleLogin} className="form" style={{ marginTop: "1.25rem", borderTop: "1px solid var(--line)", paddingTop: "1rem" }}>
            <h4>Sign In or Create Account (Optional)</h4>
            <label>
              Email Address
              <input
                type="email"
                value={authEmail}
                onChange={(e) => setAuthEmail(e.target.value)}
                placeholder="founder@example.com"
              />
            </label>
            <label>
              Password
              <input
                type="password"
                value={authPassword}
                onChange={(e) => setAuthPassword(e.target.value)}
                placeholder="At least 8 characters with numbers"
              />
            </label>
            <div className="actions" style={{ marginTop: "0.5rem" }}>
              <button type="submit" className="btn small" disabled={busy}>
                {busy ? "Signing in…" : "Sign In"}
              </button>
              <button type="button" className="btn ghost small" onClick={handleRegister} disabled={busy}>
                Create New Account
              </button>
            </div>
          </form>
        )}
      </section>

      {/* PLATFORM ARCHITECTURE & TRANSPARENCY */}
      <section className="card" style={{ maxWidth: 720, marginTop: "1.5rem" }}>
        <h2>System Architecture & Configuration</h2>
        <p className="muted">
          FounderForge AI 2.0 is an explainable startup intelligence system. All calculations are governed by verifiable, auditable business rules.
        </p>
        <div className="table-wrap">
          <table>
            <tbody>
              <tr>
                <td><strong>Application Version</strong></td>
                <td>FounderForge AI 2.0 (Academic Build)</td>
              </tr>
              <tr>
                <td><strong>Financial Calculation Authority</strong></td>
                <td><span className="badge good">FormulaEngine (Deterministic Mathematical Authority)</span></td>
              </tr>
              <tr>
                <td><strong>Database Storage</strong></td>
                <td>SQLite (WAL Mode with Foreign Key Constraints)</td>
              </tr>
              <tr>
                <td><strong>Outcome Prediction Model</strong></td>
                <td><span className="badge">Permanently Disabled (Strict Evidence Rule)</span></td>
              </tr>
              <tr>
                <td><strong>Supported Currencies</strong></td>
                <td>INR (₹), USD ($), GBP (£), EUR (€)</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </>
  );
}
