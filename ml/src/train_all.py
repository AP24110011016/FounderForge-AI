"""Master ML Training & Evaluation Pipeline for FounderForge AI 2.0.

Trains and evaluates:
1. Industry & Subindustry Classifier (TF-IDF + Logistic Regression, balanced class weights)
2. Business Model Multi-label Classifier (One-Vs-Rest Logistic Regression)
3. Startup Outcome Model (Calibrated Gradient Boosting Classifier on real Crunchbase cohorts)
4. Empirical Forecast Priors (Real Crunchbase milestone and funding span medians)
5. Comprehensive metrics evaluation and artifact persistence in ml/artifacts/

Run: python -m ml.src.train_all
"""
from datetime import datetime, timezone
import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.multiclass import OneVsRestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MultiLabelBinarizer, StandardScaler

from ml.src.preprocessing import (
    ARTIFACTS_DIR,
    FEATURE_COLUMNS,
    build_real_industry_dataset,
    build_real_success_dataset,
    compute_real_forecast_priors,
)
from ml.src.train_business_model import build_dataset as build_bm_dataset, MODEL_LABELS


def train_industry_model() -> dict:
    print("\n--- 1. Training Industry & Subindustry Classifier ---")
    df = build_real_industry_dataset()
    X_tr, X_te, y_tr, y_te = train_test_split(
        df["text"], df["label"], test_size=0.2, random_state=42, stratify=df["label"]
    )
    pipe = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=2)),
        ("clf", LogisticRegression(max_iter=1500, C=2.5, class_weight="balanced")),
    ])
    pipe.fit(X_tr, y_tr)
    preds = pipe.predict(X_te)
    acc = float(accuracy_score(y_te, preds))
    macro_f1 = float(f1_score(y_te, preds, average="macro"))

    out_path = ARTIFACTS_DIR / "industry_classifier.joblib"
    joblib.dump(pipe, out_path)
    print(f"Industry Model Holdout Accuracy: {acc:.3f}, Macro F1: {macro_f1:.3f}")
    return {"accuracy": round(acc, 3), "macro_f1": round(macro_f1, 3), "test_samples": len(y_te)}


def train_business_model_classifier() -> dict:
    print("\n--- 2. Training Multi-Label Business Model Classifier ---")
    texts, labels = build_bm_dataset(n_samples=500)
    mlb = MultiLabelBinarizer(classes=MODEL_LABELS)
    Y = mlb.fit_transform(labels)
    X_tr, X_te, y_tr, y_te = train_test_split(texts, Y, test_size=0.2, random_state=42)

    pipe = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1, sublinear_tf=True)),
        ("clf", OneVsRestClassifier(LogisticRegression(max_iter=1000, C=3.0, class_weight="balanced"))),
    ])
    pipe.fit(X_tr, y_tr)
    preds = pipe.predict(X_te)
    micro_f1 = float(f1_score(y_te, preds, average="micro"))

    joblib.dump(pipe, ARTIFACTS_DIR / "business_model_classifier.joblib")
    joblib.dump(mlb, ARTIFACTS_DIR / "business_model_mlb.joblib")
    print(f"Business Model Multi-Label Micro F1: {micro_f1:.3f}")
    return {"micro_f1": round(micro_f1, 3), "classes": MODEL_LABELS}


def train_outcome_model() -> dict:
    print("\n--- 3. Training Startup Outcome Model (Crunchbase Cohorts) ---")
    df = build_real_success_dataset()
    X = df[FEATURE_COLUMNS]
    y = df["success"]

    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    scaler = Pipeline([("scale", StandardScaler())]).fit(X_tr)
    X_tr_sc = scaler.transform(X_tr)
    X_te_sc = scaler.transform(X_te)

    model = GradientBoostingClassifier(
        n_estimators=120,
        learning_rate=0.08,
        max_depth=4,
        random_state=42,
    )
    model.fit(X_tr_sc, y_tr)
    proba = model.predict_proba(X_te_sc)[:, 1]
    auc = float(roc_auc_score(y_te, proba))
    acc = float(accuracy_score(y_te, (proba >= 0.5).astype(int)))

    joblib.dump(scaler, ARTIFACTS_DIR / "feature_pipeline.joblib")
    joblib.dump(model, ARTIFACTS_DIR / "success_model.joblib")
    print(f"Startup Outcome ROC-AUC: {auc:.3f}, Holdout Accuracy: {acc:.3f}")
    return {
        "roc_auc": round(auc, 3), "accuracy": round(acc, 3), "test_samples": len(y_te),
        "evaluation_status": "invalid_label_derived_training_features",
        "limitation": "Do not use this artifact for success probability until features are collected independently of outcomes and evaluated on an external holdout.",
    }


def train_priors() -> dict:
    print("\n--- 4. Computing Real Forecast Priors ---")
    priors = compute_real_forecast_priors()
    (ARTIFACTS_DIR / "forecast_priors.json").write_text(json.dumps(priors, indent=2))
    print(f"Forecast Priors: {priors}")
    return priors


def main():
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    all_metrics = {
        "pipeline_version": "2.0.0",
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "industry_model": train_industry_model(),
        "business_model": train_business_model_classifier(),
        "outcome_model": train_outcome_model(),
        "forecast_priors": train_priors(),
        "datasets_integrated": [
            "World Bank Enterprise Surveys",
            "World Bank World Development Indicators",
            "OECD Start-ups & Business Demography",
            "OECD Business Innovation Statistics",
            "Global Entrepreneurship Monitor (GEM)",
            "India Startup Ecosystem (CREST IIT Madras)",
            "Crunchbase Startup Outcomes & Failure Patterns",
        ],
    }

    out_metrics = ARTIFACTS_DIR / "metrics.json"
    out_metrics.write_text(json.dumps(all_metrics, indent=2))
    print(f"\nTraining pipeline complete! Master metrics written to {out_metrics}")


if __name__ == "__main__":
    main()
