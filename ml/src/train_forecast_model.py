"""Fit growth and milestone priors from real Crunchbase startup datasets.

Run: python -m ml.src.train_forecast_model
"""
import json
from ml.src.preprocessing import ARTIFACTS_DIR, compute_real_forecast_priors


def main():
    print("Computing empirical forecast priors from real Crunchbase cohorts...")
    priors = compute_real_forecast_priors()
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = ARTIFACTS_DIR / "forecast_priors.json"
    out_path.write_text(json.dumps(priors, indent=2))
    print(f"Saved real Crunchbase forecast priors to {out_path}:")
    print(json.dumps(priors, indent=2))


if __name__ == "__main__":
    main()
