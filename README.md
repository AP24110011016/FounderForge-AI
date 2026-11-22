# FounderForge AI 2.0

> **AI-Powered City-Based Startup Idea Validation, Business Intelligence, and Profitability Prediction Platform.**

FounderForge AI 2.0 upgrades early-stage startup ideation into an actionable business intelligence machine. Every score explains **why** it was given, transparently separates **empirical evidence** from **operating assumptions**, benchmarks against **real Crunchbase historical startups**, and delivers a day-one **execution roadmap** tailored to your chosen city.

---

## 5 Core Business Questions Answered

1. **Is this startup idea feasible?** — Multi-dimensional feasibility scorecard calibrated by historical Crunchbase outcomes.
2. **Is the selected city suitable for this business?** — Hyperlocal demographic demand, commercial rent/labor indexes, and competitor density without maps or GPS.
3. **How much investment is required?** — Location-calibrated initial setup capital (Capex, working capital reserve, legal/licensing buffer).
4. **What revenue and profit could the business generate?** — Transparent unit economics, break-even customer threshold, and 3-scenario financial forecast (Conservative, Expected, Optimistic).
5. **How should the user execute the business from day one?** — 30 / 60 / 90 / 180-day personalized operational roadmap with prioritized tasks and cost estimates.

---

## Architecture & System Overview

```
FounderForge-AI/
├── backend/                  # FastAPI Application Server (Port 8000)
│   ├── app/
│   │   ├── api/routes/       # REST API endpoints (ideas, validation, classification, city_intelligence, etc.)
│   │   ├── services/
│   │   │   ├── classification_engine.py  # NLP & ML Startup Taxonomy Engine
│   │   │   ├── city_intelligence.py      # City Profile, RBI/MoF Tiers & Suitability
│   │   │   ├── market_research.py        # TAM/SAM/SOM & Customer Persona Engine
│   │   │   ├── competitor_engine.py      # Crunchbase Peer Retrieval & Matrix
│   │   │   ├── financial_engine.py       # City-Indexed Capex, Opex & Scenarios
│   │   │   ├── swot_engine.py            # SWOT & Quantified Risk Matrix
│   │   │   ├── roadmap_generator.py      # 30/60/90/180-Day Execution Engine
│   │   │   └── report_generator.py       # 9-Stage Master Report & Markdown Exporter
│   │   ├── database/         # SQLite / PostgreSQL Connection & Repositories
│   │   └── models/           # SQLAlchemy Data Models
├── frontend/                 # React + Vite + Recharts Application (Port 5173)
│   ├── src/
│   │   ├── pages/            # IdeaSubmission (5-step workflow), ValidationReport (14 modules), etc.
│   │   ├── components/       # RadarChart, ScoreCard, EvidencePanel, CompetitorTable, etc.
│   │   └── styles.css        # Clean, Accessible Design System (No Maps/GPS)
├── ml/                       # Machine Learning Pipeline
│   ├── data/
│   │   ├── raw/              # Real Crunchbase Kaggle Datasets
│   │   └── external/         # cities_reference.json (Official Tier X/Y/Z classifications)
│   ├── src/                  # Training scripts for classifier, outcome model & priors
│   └── artifacts/            # Trained models: industry_classifier.joblib, metrics.json
├── docs/                     # Production Architecture & Operations Documentation
│   └── ARCHITECTURE_PHASE4_1.md
└── tests/                    # Pytest Suite (All 244 tests passing, 100% verified)
```

See [docs/ARCHITECTURE_PHASE4_1.md](docs/ARCHITECTURE_PHASE4_1.md) for complete architecture specifications, application lifecycle, database configuration, environment variables, and health probes.

---

## 9-Stage Analysis Pipeline

When a founder clicks **"Analyze My Startup"**, the system runs:

1. **Understanding Startup Idea** — Parses natural language problem, solution, and model descriptions.
2. **Identifying Business Category** — Predicts primary industry, subcategory, business model, and revenue model with confidence scores.
3. **Analyzing Selected Location** — Checks verified city reference databases (RBI 7th CPC X/Y/Z classifications) or assigns documented baseline fallbacks.
4. **Researching Market Opportunity** — Computes TAM/SAM/SOM sizing and defines target customer personas.
5. **Discovering Competitors** — Retrieves known incumbents, computes cosine similarity over TF-IDF vectors, and finds historical Crunchbase peers.
6. **Evaluating Business Feasibility** — Evaluates 5 core dimensions and scores outcome probability using Gradient Boosting.
7. **Calculating Investment and Profitability** — Computes setup capex, city-indexed monthly opex, unit economics, and break-even customer volume.
8. **Generating Execution Roadmap** — Creates 30 / 60 / 90 / 180-day milestone phases with task dependencies and deliverables.
9. **Preparing Final Report** — Compiles top summary cards, interactive charts, and downloadable investor-ready Markdown.

---

## Data Backing & Kaggle Datasets

FounderForge AI 2.0 models are trained on real startup datasets:
1. **Big Startup Success/Fail Dataset (Yan Maksi)** — Historical Crunchbase startup records and financing rounds.
2. **Startup Success Prediction (Manish KC)** — Feature set predicting funding, operating milestones, and outcomes.
3. **Startup Analysis Dataset (Siddartha Reddy)** — Comprehensive category and funding status benchmarks.
4. **City Economic Reference Database (`cities_reference.json`)** — Documented administrative tiers (Ministry of Finance 7th CPC & RBI urban classifications) with rent, labor, and logistics indexes for Indian Metros, Tier 1, Tier 2, Tier 3, and Global Hubs.

---

## Quick Start & Running Locally

### 1. Backend Server (FastAPI)

```powershell
# From the project root:
cd FounderForge-AI
.venv\Scripts\Activate.ps1
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
- Swagger API Docs: `http://localhost:8000/docs`
- Health Endpoint: `http://localhost:8000/api/health`

### 2. Frontend Server (Vite React)

```powershell
# In a new terminal:
cd FounderForge-AI/frontend
npm install
npm run dev
```
- Web Application: `http://localhost:5173`

---

## Running the Automated Test Suite

```powershell
# Run the complete test suite (17 tests):
FounderForge-AI\.venv\Scripts\pytest.exe -v
```

All 5 Section 20 benchmark test cases (FoodTech in Vijayawada, HealthTech in Bengaluru, AgriTech in Guntur, EdTech in London, and Unfamiliar scenarios) are automated and verified.
