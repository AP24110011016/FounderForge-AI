import { useState, useEffect, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../services/api.js";

const STAGES = [
  "Understanding startup idea",
  "Identifying business category",
  "Analyzing selected location",
  "Researching market opportunity",
  "Discovering competitors",
  "Evaluating business feasibility",
  "Calculating investment and profitability",
  "Generating execution roadmap",
  "Preparing final report",
];

const BUDGET_PRESETS = [
  { label: "Below ₹1 lakh", amount: 50000 },
  { label: "₹1–2 lakh", amount: 150000 },
  { label: "₹2–5 lakh", amount: 350000 },
  { label: "₹5–10 lakh", amount: 750000 },
  { label: "₹10–25 lakh", amount: 1500000 },
  { label: "₹25 lakh–₹50 lakh", amount: 3500000 },
  { label: "Above ₹50 lakh", amount: 6000000 },
  { label: "Custom Amount", amount: null },
];

const OFFICIAL_INDUSTRIES = [
  "FinTech",
  "Food & Beverage",
  "Healthcare",
  "Education",
  "E-commerce",
  "SaaS",
  "AI",
  "Mobility",
  "EV & Clean Energy",
  "Logistics",
  "AgriTech",
  "Social",
  "Entertainment",
  "Travel",
  "PropTech",
  "Manufacturing",
  "Marketplace",
  "Cybersecurity",
  "Sustainability",
  "Other",
];

const POPULAR_CITIES = [
  { city: "Vijayawada", state: "Andhra Pradesh", country: "India" },
  { city: "Bengaluru", state: "Karnataka", country: "India" },
  { city: "Hyderabad", state: "Telangana", country: "India" },
  { city: "Guntur", state: "Andhra Pradesh", country: "India" },
  { city: "Pune", state: "Maharashtra", country: "India" },
  { city: "Coimbatore", state: "Tamil Nadu", country: "India" },
  { city: "London", state: "Greater London", country: "United Kingdom" },
  { city: "New York", state: "New York", country: "United States" },
];

export default function IdeaSubmission() {
  const [title, setTitle] = useState("");
  const [industry, setIndustry] = useState("Healthcare");
  const [description, setDescription] = useState("");
  const [problem, setProblem] = useState("");
  const [solution, setSolution] = useState("");
  const [showDetailedFields, setShowDetailedFields] = useState(false);

  const [city, setCity] = useState("Vijayawada");
  const [state, setState] = useState("Andhra Pradesh");
  const [country, setCountry] = useState("India");

  const [selectedBudget, setSelectedBudget] = useState("₹2–5 lakh");
  const [customAmount, setCustomAmount] = useState(350000);
  const [currency, setCurrency] = useState("INR");

  const [targetCustomer, setTargetCustomer] = useState("");
  const [businessType, setBusinessType] = useState("hybrid");
  const [founderExperience, setFounderExperience] = useState("");
  const [availableResources, setAvailableResources] = useState("");
  const [launchTimeline, setLaunchTimeline] = useState("3 months");
  const [showOptional, setShowOptional] = useState(false);

  const [busy, setBusy] = useState(false);
  const [currentStage, setCurrentStage] = useState(0);
  const [error, setError] = useState("");
  const stageTimerRef = useRef(null);
  const navigate = useNavigate();

  // Auto-adapt currency if user selects a foreign country
  const handleCountryChange = (val) => {
    setCountry(val);
    const low = val.toLowerCase();
    if (low.includes("uk") || low.includes("united kingdom") || low.includes("england") || low.includes("britain")) {
      setCurrency("GBP");
    } else if (low.includes("us") || low.includes("united states") || low.includes("america")) {
      setCurrency("USD");
    } else if (low.includes("europe") || low.includes("germany") || low.includes("france")) {
      setCurrency("EUR");
    } else if (low.includes("india")) {
      setCurrency("INR");
    }
  };

  const handleCityPreset = (p) => {
    setCity(p.city);
    setState(p.state);
    handleCountryChange(p.country);
  };

  useEffect(() => {
    return () => {
      if (stageTimerRef.current) clearInterval(stageTimerRef.current);
    };
  }, []);

  const submit = async (e) => {
    e.preventDefault();
    if (!title.trim() && !description.trim() && !problem.trim()) {
      setError("Please describe your startup idea.");
      return;
    }

    setBusy(true);
    setError("");
    setCurrentStage(0);

    // Increment through pipeline stages while backend calculates
    stageTimerRef.current = setInterval(() => {
      setCurrentStage((prev) => {
        if (prev < STAGES.length - 2) {
          return prev + 1;
        }
        return prev;
      });
    }, 450);

    const isCustom = selectedBudget === "Custom Amount";
    const budgetAmount = isCustom ? Number(customAmount) : (
      BUDGET_PRESETS.find((p) => p.label === selectedBudget)?.amount || 350000
    );

    const ideaPayload = {
      title: title.trim() || description.slice(0, 60),
      industry: industry,
      description: description.trim() || `${problem} ${solution}`.trim(),
      problem: problem.trim(),
      solution: solution.trim(),
      city: city.trim() || "India",
      state: state.trim(),
      country: country.trim() || "India",
      region: `${city.trim() || "India"}, ${country.trim() || "India"}`,
      budget_range: isCustom ? `${currency} ${budgetAmount.toLocaleString()}` : selectedBudget,
      budget_amount: budgetAmount,
      currency: currency,
      business_type: businessType,
      target_customer: targetCustomer.trim(),
      founder_experience: founderExperience.trim(),
      available_resources: availableResources.trim(),
      launch_timeline: launchTimeline.trim(),
      // Backward-compatible fields
      customers: 300,
      orders_per_customer: 8,
      revenue_per_order: 15,
      monthly_costs: 0,
      interviews_done: 0,
      paying_customers: 0,
      team_size: 1,
    };

    try {
      const idea = await api.createIdea(ideaPayload);
      const report = await api.validate(idea.id);
      setCurrentStage(STAGES.length - 1);
      if (stageTimerRef.current) clearInterval(stageTimerRef.current);
      setTimeout(() => {
        navigate(`/reports/${report.id}`);
      }, 500);
    } catch (err) {
      if (stageTimerRef.current) clearInterval(stageTimerRef.current);
      setError(err.message || "Failed to analyze startup. Please check details and try again.");
      setBusy(false);
    }
  };

  if (busy) {
    return (
      <div className="stage-box" role="status" aria-live="polite">
        <h2>Analyzing Your Startup Idea</h2>
        <p className="muted">
          Running ML classification, Crunchbase benchmarking, city intelligence, and financial projections...
        </p>
        <div className="stage-list">
          {STAGES.map((s, idx) => {
            let status = "pending";
            if (idx < currentStage) status = "done";
            else if (idx === currentStage) status = "active";

            return (
              <div key={s} className={`stage-item ${status}`}>
                <div className={`stage-icon ${status}`}>
                  {status === "done" ? "✓" : idx + 1}
                </div>
                <span>{s}</span>
              </div>
            );
          })}
        </div>
      </div>
    );
  }

  return (
    <form onSubmit={submit} className="form" style={{ maxWidth: 720 }}>
      <h1>Analyze Your Startup Idea</h1>
      <p className="muted">
        FounderForge AI 2.0 validates business feasibility, city suitability, investment runway,
        profitability, and generates a personalized execution roadmap.
      </p>

      {/* STEP 1: STARTUP IDEA */}
      <fieldset>
        <legend>1. Startup Idea</legend>
        <label>
          Startup Name or Title
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="e.g. ClinicFlow AI - Medical Scheduling & Follow-up SaaS"
            required
          />
        </label>

        <label>
          Primary Industry / Category (Founder-Guided)
          <select
            value={industry}
            onChange={(e) => setIndustry(e.target.value)}
            required
          >
            {OFFICIAL_INDUSTRIES.map((ind) => (
              <option key={ind} value={ind}>
                {ind}
              </option>
            ))}
          </select>
          <span className="hint">Founder-selected primary category. Validation AI will verify sub-industry and business model within this domain.</span>
        </label>

        {!showDetailedFields ? (
          <div>
            <label>
              Describe your idea in detail
              <textarea
                rows="4"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="What problem are you solving? How does your product work? Who is your customer?"
                required={!problem && !solution}
              />
            </label>
            <div style={{ marginTop: "0.25rem" }}>
              <button
                type="button"
                className="btn ghost small"
                onClick={() => setShowDetailedFields(true)}
              >
                + Specify Problem Statement and Proposed Solution Separately
              </button>
            </div>
          </div>
        ) : (
          <div style={{ display: "grid", gap: "0.75rem" }}>
            <label>
              Concise Problem Statement
              <textarea
                rows="2"
                value={problem}
                onChange={(e) => setProblem(e.target.value)}
                placeholder="e.g. Standalone clinics suffer 25% patient no-shows and chaotic reception management."
              />
              <span className="hint">Who struggles with what, and what does it cost them?</span>
            </label>
            <label>
              Concise Proposed Solution
              <textarea
                rows="2"
                value={solution}
                onChange={(e) => setSolution(e.target.value)}
                placeholder="e.g. A WhatsApp-integrated AI receptionist that schedules appointments and automates prescription follow-ups."
              />
              <span className="hint">What is your product, and how does it fix the problem?</span>
            </label>
            <button
              type="button"
              className="btn ghost small"
              onClick={() => setShowDetailedFields(false)}
            >
              Switch back to single description
            </button>
          </div>
        )}
      </fieldset>

      {/* STEP 2: LOCATION */}
      <fieldset>
        <legend>2. Launch Location (Any City in the World)</legend>
        <p className="hint" style={{ marginTop: 0 }}>
          Enter any city manually. The system analyzes local population, purchasing power, competitor density, and operating overheads without maps or GPS.
        </p>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: "0.75rem" }}>
          <label>
            City
            <input
              type="text"
              value={city}
              onChange={(e) => setCity(e.target.value)}
              placeholder="e.g. Vijayawada"
              required
            />
          </label>
          <label>
            State / Region
            <input
              type="text"
              value={state}
              onChange={(e) => setState(e.target.value)}
              placeholder="e.g. Andhra Pradesh"
            />
          </label>
          <label>
            Country
            <input
              type="text"
              value={country}
              onChange={(e) => handleCountryChange(e.target.value)}
              placeholder="e.g. India"
              required
            />
          </label>
        </div>
        <div>
          <span className="hint">Quick select popular hubs:</span>
          <div className="budget-chips" style={{ marginTop: "0.35rem" }}>
            {POPULAR_CITIES.map((p) => (
              <button
                key={p.city}
                type="button"
                className={`budget-chip ${city.toLowerCase() === p.city.toLowerCase() ? "active" : ""}`}
                onClick={() => handleCityPreset(p)}
              >
                {p.city}
              </button>
            ))}
          </div>
        </div>
      </fieldset>

      {/* STEP 3: STARTING BUDGET */}
      <fieldset>
        <legend>3. Starting Investment Budget</legend>
        <div className="budget-chips">
          {BUDGET_PRESETS.map((p) => (
            <button
              key={p.label}
              type="button"
              className={`budget-chip ${selectedBudget === p.label ? "active" : ""}`}
              onClick={() => setSelectedBudget(p.label)}
            >
              {p.label}
            </button>
          ))}
        </div>

        {selectedBudget === "Custom Amount" && (
          <div style={{ display: "grid", gridTemplateColumns: "1fr 120px", gap: "0.75rem", marginTop: "0.5rem" }}>
            <label>
              Custom Budget Amount
              <input
                type="number"
                min="1000"
                step="any"
                value={customAmount}
                onChange={(e) => setCustomAmount(Number(e.target.value))}
                placeholder="Enter amount"
                required
              />
            </label>
            <label>
              Currency
              <select
                value={currency}
                onChange={(e) => setCurrency(e.target.value)}
                style={{ padding: ".55rem .7rem", borderRadius: "6px", border: "1px solid var(--line)" }}
              >
                <option value="INR">INR (₹)</option>
                <option value="USD">USD ($)</option>
                <option value="GBP">GBP (£)</option>
                <option value="EUR">EUR (€)</option>
              </select>
            </label>
          </div>
        )}
      </fieldset>

      {/* STEP 4: OPTIONAL INFORMATION */}
      <fieldset>
        <legend style={{ cursor: "pointer" }} onClick={() => setShowOptional(!showOptional)}>
          4. Optional Preferences {showOptional ? "▲" : "▼"}
        </legend>
        {showOptional ? (
          <div style={{ display: "grid", gap: "0.85rem" }}>
            <label>
              Target Customers
              <input
                type="text"
                value={targetCustomer}
                onChange={(e) => setTargetCustomer(e.target.value)}
                placeholder="e.g. Standalone outpatient clinics, local doctors"
              />
            </label>
            <label>
              Business Delivery Model
              <select
                value={businessType}
                onChange={(e) => setBusinessType(e.target.value)}
                style={{ padding: ".55rem .7rem", borderRadius: "6px", border: "1px solid var(--line)" }}
              >
                <option value="hybrid">Hybrid (Online Platform + Local Ground Operations)</option>
                <option value="online">Online / Pure Digital (Cloud SaaS, Web/Mobile App)</option>
                <option value="offline">Offline / Physical (Retail, Kitchen, Workshop, Clinic)</option>
              </select>
            </label>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "0.75rem" }}>
              <label>
                Founder Experience
                <input
                  type="text"
                  value={founderExperience}
                  onChange={(e) => setFounderExperience(e.target.value)}
                  placeholder="e.g. 3 years software engineering, first-time founder"
                />
              </label>
              <label>
                Expected Launch Timeline
                <input
                  type="text"
                  value={launchTimeline}
                  onChange={(e) => setLaunchTimeline(e.target.value)}
                  placeholder="e.g. 3 months"
                />
              </label>
            </div>
            <label>
              Available Resources / Unfair Advantage
              <input
                type="text"
                value={availableResources}
                onChange={(e) => setAvailableResources(e.target.value)}
                placeholder="e.g. 3 friendly clinics willing to pilot, 2 developer friends"
              />
            </label>
          </div>
        ) : (
          <p className="muted" style={{ margin: 0, fontSize: "0.9rem" }}>
            Click to add target customers, business delivery mode, founder background, and timeline (optional).
          </p>
        )}
      </fieldset>

      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}

      {/* STEP 5: PRIMARY ACTION */}
      <div style={{ marginTop: "1rem" }}>
        <button className="btn" type="submit" style={{ width: "100%", padding: "0.85rem", fontSize: "1.1rem" }}>
          Analyze My Startup
        </button>
      </div>
    </form>
  );
}
