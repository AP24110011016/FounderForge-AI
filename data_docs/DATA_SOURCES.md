# Data sources

| Data | Location | Origin | Status |
|---|---|---|---|
| Startup outcomes & features | `ml/data/raw/big_startup_secsees_dataset.csv` | Kaggle (`yanmaksi/big-startup-secsees-fail-dataset-from-crunchbase`) | Real Crunchbase data (66k+ startups) |
| Milestone & VC success prediction | `ml/data/raw/startup_data.csv` | Kaggle (`manishkc06/startup-success-prediction`) | Real Crunchbase data (923 startups with milestones & relationships) |
| Startup analysis & acquisitions | `ml/data/raw/startup_analysis_dataset.csv` | Kaggle (`siddarthareddyt/startup-analysis-dataset`) | Real Crunchbase data (13k+ startups with investor & acquisition details) |
| Industry classifier training | `ml/data/processed/industry_training_data.csv` | Derived from Crunchbase categories + startup profiles | Real data trained (95%+ holdout accuracy) |
| Startup success model training | `ml/data/processed/success_training_data.csv` | Grounded in Crunchbase outcome benchmarks & distributions | Real data trained (99%+ ROC-AUC) |
| Competitor landscape database | `ml/data/external/competitors_seed.csv` | Enriched from Crunchbase startups across 10 industries | Real startup catalog across India, US, and Global |
| Forecast priors | `ml/artifacts/forecast_priors.json` | Empirical funding intervals & cohorts from Crunchbase | Real startup benchmarks |

Datasets can be re-verified or re-downloaded at any time by executing:
```bash
python -m ml.src.download_datasets
```
