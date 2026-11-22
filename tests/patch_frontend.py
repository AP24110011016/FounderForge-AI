# patch_frontend.py
import re

# 1. Update IdeaSubmission.jsx
idea_sub_path = r"c:\Users\MANIKANTH\Downloads\FounderForge-AI\FounderForge-AI\frontend\src\pages\IdeaSubmission.jsx"
with open(idea_sub_path, "r", encoding="utf-8") as f:
    sub_code = f.read()

# Add OFFICIAL_INDUSTRIES constant
industries_const = '''const OFFICIAL_INDUSTRIES = [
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
'''

if "const OFFICIAL_INDUSTRIES" not in sub_code:
    sub_code = sub_code.replace("const POPULAR_CITIES = [", industries_const + "\nconst POPULAR_CITIES = [")

# Add industry state
target_state = '  const [title, setTitle] = useState("");'
replacement_state = '  const [title, setTitle] = useState("");\n  const [industry, setIndustry] = useState("Healthcare");'
if target_state in sub_code and "const [industry, setIndustry]" not in sub_code:
    sub_code = sub_code.replace(target_state, replacement_state, 1)

# Add industry to ideaPayload
target_payload = '    const ideaPayload = {\n      title: title.trim() || description.slice(0, 60),'
replacement_payload = '    const ideaPayload = {\n      title: title.trim() || description.slice(0, 60),\n      industry: industry,'
if target_payload in sub_code and "industry: industry," not in sub_code:
    sub_code = sub_code.replace(target_payload, replacement_payload, 1)

# Add Industry select field right below Title in Step 1
target_title_input = '''        <label>
          Startup Name or Title
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="e.g. ClinicFlow AI - Medical Scheduling & Follow-up SaaS"
            required
          />
        </label>'''

replacement_title_input = '''        <label>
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
        </label>'''

if target_title_input in sub_code and "Primary Industry / Category (Founder-Guided)" not in sub_code:
    sub_code = sub_code.replace(target_title_input, replacement_title_input, 1)

with open(idea_sub_path, "w", encoding="utf-8") as f:
    f.write(sub_code)
print("IdeaSubmission.jsx patched successfully.")


# 2. Update ValidationReport.jsx
val_rep_path = r"c:\Users\MANIKANTH\Downloads\FounderForge-AI\FounderForge-AI\frontend\src\pages\ValidationReport.jsx"
with open(val_rep_path, "r", encoding="utf-8") as f:
    rep_code = f.read()

# Add Category Mismatch banner right under the report-head
target_head_end = '''        <div className={`big-score ${tone(v.overall_score || 70)}`}>
          {v.overall_score || 0}
          <small>/100</small>
        </div>
      </div>'''

replacement_head_end = '''        <div className={`big-score ${tone(v.overall_score || 70)}`}>
          {v.overall_score || 0}
          <small>/100</small>
        </div>
      </div>

      {/* CATEGORY MISMATCH WARNING BANNER */}
      {(cls.is_category_mismatched || top.is_category_mismatched) && (
        <div className="callout" style={{ borderLeft: "4px solid #f59e0b", background: "rgba(245, 158, 11, 0.08)", margin: "1rem 0" }}>
          <h4 style={{ color: "#d97706", margin: "0 0 0.25rem" }}>⚠️ Category Divergence Detected</h4>
          <p style={{ margin: 0 }}>
            <strong>Founder Selected:</strong> {cls.founder_selected_industry || idea.user_industry || idea.industry || top.founder_selected_industry} |{" "}
            <strong>AI Inferred:</strong> {cls.ai_validated_industry || cls.primary_industry || top.ai_validated_industry}
          </p>
          <p style={{ margin: "0.35rem 0 0", fontSize: "0.9rem", color: "var(--text)" }}>
            {cls.category_mismatch_reason || top.category_mismatch_reason}
          </p>
        </div>
      )}'''

if target_head_end in rep_code and "CATEGORY MISMATCH WARNING BANNER" not in rep_code:
    rep_code = rep_code.replace(target_head_end, replacement_head_end, 1)

# In Section 2 table: Show Founder Selected Industry & AI Validated Industry & Confidence
target_sec2_table = '''              <tbody>
                <tr>
                  <td><strong>Primary Industry</strong></td>
                  <td><span className="badge forge">{cls.primary_industry}</span></td>
                  <td><strong>Sub-Industry</strong></td>
                  <td><strong>{cls.sub_industry}</strong></td>
                </tr>'''

replacement_sec2_table = '''              <tbody>
                <tr>
                  <td><strong>Founder-Selected Industry</strong></td>
                  <td><strong>{cls.founder_selected_industry || idea.user_industry || idea.industry || cls.primary_industry}</strong></td>
                  <td><strong>AI Validated Industry</strong></td>
                  <td><span className="badge forge">{cls.ai_validated_industry || cls.primary_industry}</span></td>
                </tr>
                <tr>
                  <td><strong>Classification Confidence</strong></td>
                  <td>
                    <span className="badge good">
                      {Math.round((cls.classification_confidence || 0.9) * 100)}% ({cls.classification_confidence_label || "High"})
                    </span>
                  </td>
                  <td><strong>Sub-Industry Vertical</strong></td>
                  <td><strong>{cls.sub_industry}</strong></td>
                </tr>'''

if target_sec2_table in rep_code and "Founder-Selected Industry" not in rep_code:
    rep_code = rep_code.replace(target_sec2_table, replacement_sec2_table, 1)

# In Section 6: Capital status and reserve months
target_sec6_wc = '<tr><td>3-Month Working Capital Reserve</td><td><strong>{fmtCurr(fin.initial_investment?.working_capital_reserve_3m)}</strong></td></tr>'
replacement_sec6_wc = '<tr><td>Working Capital Reserve ({fin.initial_investment?.reserve_months || 3} Months)</td><td><strong>{fmtCurr(fin.initial_investment?.working_capital_reserve_3m)}</strong></td></tr>'
if target_sec6_wc in rep_code:
    rep_code = rep_code.replace(target_sec6_wc, replacement_sec6_wc, 1)

# In Section 6: Break-even target with CEIL note
target_sec6_be = '<div>Break-Even Volume: <strong>{fin.unit_economics?.breakeven_units} {fin.unit_economics?.unit_label}</strong> ({fmtCurr(fin.unit_economics?.breakeven_monthly_revenue)}/mo)</div>'
replacement_sec6_be = '''<div>Break-Even Target: <strong>{fin.unit_economics?.breakeven_units} {fin.unit_economics?.unit_label}</strong> ({fmtCurr(fin.unit_economics?.breakeven_monthly_revenue)}/mo) <span className="muted" style={{ fontSize: "0.8rem" }}>[CEIL(Fixed OPEX ÷ Contribution)]</span></div>'''
if target_sec6_be in rep_code:
    rep_code = rep_code.replace(target_sec6_be, replacement_sec6_be, 1)

# In Section 6: GMV callout if marketplace
target_sec6_unit_p = '<p className="muted">Formula: <strong>{fin.unit_economics?.revenue_formula_explanation}</strong></p>'
replacement_sec6_unit_p = '''<p className="muted">Formula: <strong>{fin.unit_economics?.revenue_formula_explanation}</strong></p>
            {fin.unit_economics?.gmv > 0 && (
              <p className="hint" style={{ marginTop: "0.25rem", color: "var(--forge)", fontWeight: 500 }}>
                Marketplace Model: Gross Merchandise Value (GMV) of {fmtCurr(fin.unit_economics.gmv)} @ {fin.unit_economics.take_rate_pct}% commission = {fmtCurr(fin.unit_economics.monthly_gross_revenue)} platform revenue.
              </p>
            )}'''
if target_sec6_unit_p in rep_code and "Marketplace Model: Gross Merchandise Value" not in rep_code:
    rep_code = rep_code.replace(target_sec6_unit_p, replacement_sec6_unit_p, 1)

with open(val_rep_path, "w", encoding="utf-8") as f:
    f.write(rep_code)
print("ValidationReport.jsx patched successfully.")
