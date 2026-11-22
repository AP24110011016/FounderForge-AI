import { useState, useEffect, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../services/api.js";

const STAGES = [
  "Understanding your startup idea",
  "Identifying what type of business this is",
  "Analyzing your launch location",
  "Estimating market size and customer demand",
  "Finding potential competitors",
  "Checking practical feasibility (Is this idea possible?)",
  "Calculating costs, revenue, and break-even point",
  "Creating your step-by-step action plan",
  "Preparing your final startup report",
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
      const msg = err.message || "";
      let userFriendlyMsg = "We couldn't analyze this startup idea. Please check your inputs and try again.";
      if (msg.toLowerCase().includes("classification")) {
        userFriendlyMsg = "We couldn't identify the type of business from this description. Try adding more details about what you are building.";
      } else if (msg.toLowerCase().includes("market")) {
        userFriendlyMsg = "There isn't enough reliable market information to estimate this confidently. Try refining your launch city or category.";
      } else if (msg) {
        userFriendlyMsg = msg;
      }
      setError(userFriendlyMsg);
      setBusy(false);
    }
  };

  if (busy) {
    return (
      <div className="stage-box" role="status" aria-live="polite">
        <h2>Your startup analysis is being prepared</h2>
        <p className="muted">
          Estimating market opportunity, costs, competitors, and practical next steps...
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
      <h1>Understand My Idea</h1>
      <p className="muted">
        Start by describing your startup idea. FounderForge will help you understand its market,
        finances, competitors and potential challenges. You can start with a simple description — no technical or business background needed.
      </p>

      {/* STEP 1: STARTUP IDEA */}
      <fieldset>
        <legend>1. Describe Your Startup Idea</legend>
        <label>
          Startup Name or Working Title
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="e.g. ClinicFlow - Medical Appointment & Reminder System"
            required
          />
        </label>

        <label>
          What type of business is this? (Industry)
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
          <span className="hint">Choose the broad category that best matches your idea. FounderForge will automatically identify the specific sub-category and business model.</span>
        </label>

        {!showDetailedFields ? (
          <div>
            <label>
              Explain your startup idea in simple words
              <textarea
                rows="4"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Explain what problem you want to solve, who your customers are, and how your solution works. You can start with a simple description."
                required={!problem && !solution}
              />
            </label>
            <div style={{ marginTop: "0.25rem" }}>
              <button
                type="button"
                className="btn ghost small"
                onClick={() => setShowDetailedFields(true)}
              >
                + Specify problem and proposed solution separately (optional)
              </button>
            </div>
          </div>
        ) : (
          <div style={{ display: "grid", gap: "0.75rem" }}>
            <label>
              What problem do your customers face?
              <textarea
                rows="2"
                value={problem}
                onChange={(e) => setProblem(e.target.value)}
                placeholder="e.g. Standalone clinics suffer 25% patient no-shows and chaotic reception management."
              />
              <span className="hint">Who struggles with this issue, and what does it cost them in time or money?</span>
            </label>
            <label>
              How does your product or service solve it?
              <textarea
                rows="2"
                value={solution}
                onChange={(e) => setSolution(e.target.value)}
                placeholder="e.g. A WhatsApp-integrated assistant that schedules appointments and automates prescription follow-ups."
              />
              <span className="hint">What is your product or service, and how does it fix the problem?</span>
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
        <legend>2. Where Will You Launch? (City & Region)</legend>
        <p className="hint" style={{ marginTop: 0 }}>
          Enter any city worldwide. FounderForge analyzes local population, purchasing power, customer demand, and operating costs without needing maps or GPS.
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
        <p className="hint" style={{ marginTop: 0 }}>
          How much can you invest to start? This helps determine how long your funds will last (cash runway) and when you could break even.
        </p>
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
          4. Additional Details (Optional) {showOptional ? "▲" : "▼"}
        </legend>
        {showOptional ? (
          <div style={{ display: "grid", gap: "0.85rem" }}>
            <label>
              Who are your target customers?
              <input
                type="text"
                value={targetCustomer}
                onChange={(e) => setTargetCustomer(e.target.value)}
                placeholder="e.g. Standalone outpatient clinics, local doctors"
              />
            </label>
            <label>
              How will this business deliver its product or service?
              <select
                value={businessType}
                onChange={(e) => setBusinessType(e.target.value)}
                style={{ padding: ".55rem .7rem", borderRadius: "6px", border: "1px solid var(--line)" }}
              >
                <option value="hybrid">Hybrid (Online Platform + Local Ground Operations)</option>
                <option value="online">Online / Digital (Cloud Platform, Web/Mobile App)</option>
                <option value="offline">In-Person / Physical (Retail Shop, Kitchen, Workshop, Clinic)</option>
              </select>
            </label>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "0.75rem" }}>
              <label>
                Your background or experience
                <input
                  type="text"
                  value={founderExperience}
                  onChange={(e) => setFounderExperience(e.target.value)}
                  placeholder="e.g. First-time founder, 2 years in retail, student"
                />
              </label>
              <label>
                When do you plan to launch?
                <input
                  type="text"
                  value={launchTimeline}
                  onChange={(e) => setLaunchTimeline(e.target.value)}
                  placeholder="e.g. 3 months"
                />
              </label>
            </div>
            <label>
              Any early advantages or resources?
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
            Click to add target customers, delivery mode, background, and launch timeline (optional).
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
