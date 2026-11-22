"""Loads ML artifacts lazily and falls back to rule-based behaviour when they are missing."""
import json
import sys
from functools import lru_cache

import pandas as pd

from app.core.config import settings

if str(settings.ROOT) not in sys.path:
    sys.path.insert(0, str(settings.ROOT))

import joblib  # noqa: E402

from ml.src import preprocessing as pp  # noqa: E402
from ml.src.similarity_search import find_similar  # noqa: E402,F401


@lru_cache(maxsize=8)
def _load(name: str):
    path = settings.ML_ARTIFACTS_DIR / name
    return joblib.load(path) if path.exists() else None


@lru_cache(maxsize=256)
def predict_industry(text: str) -> dict:
    model = _load("industry_classifier.joblib")
    if model is None:
        return pp.keyword_industry(text)
    proba = model.predict_proba([text])[0]
    i = int(proba.argmax())
    return {"label": str(model.classes_[i]), "confidence": round(float(proba[i]), 3), "source": "model"}


@lru_cache(maxsize=256)
def predict_business_models(text: str) -> list[str]:
    """Returns multi-label detected business models using the trained classifier."""
    model = _load("business_model_classifier.joblib")
    mlb = _load("business_model_mlb.joblib")
    if model is None or mlb is None:
        return []
    try:
        bin_preds = model.predict([text])
        inv = mlb.inverse_transform(bin_preds)
        if inv and len(inv[0]) > 0:
            return list(inv[0])
    except Exception:
        pass
    return []


def predict_success(idea: dict):
    """Returns a validated probability only; invalid historical artifacts are disabled.

    Earlier outcome artifacts were trained with label-derived proxy features.  A
    high holdout score from that setup is not a valid prediction of startup
    success, so the report falls back to transparent feasibility rules until a
    leakage-free model is independently validated.
    """
    metrics_path = settings.ML_ARTIFACTS_DIR / "metrics.json"
    try:
        metrics = json.loads(metrics_path.read_text()) if metrics_path.exists() else {}
        if metrics.get("outcome_model", {}).get("evaluation_status") != "validated_independent_holdout":
            return None
    except Exception:
        return None
    model, feats = _load("success_model.joblib"), _load("feature_pipeline.joblib")
    if model is None or feats is None:
        return None
    row = pd.DataFrame([pp.build_features(idea)])[pp.FEATURE_COLUMNS]
    return float(model.predict_proba(feats.transform(row))[0, 1])


@lru_cache(maxsize=1)
def forecast_priors() -> dict:
    path = settings.ML_ARTIFACTS_DIR / "forecast_priors.json"
    if path.exists():
        return json.loads(path.read_text())
    return {"monthly_growth": 0.05, "monthly_churn": 0.05, "note": "Default placeholder values."}


idea_text = pp.idea_text
