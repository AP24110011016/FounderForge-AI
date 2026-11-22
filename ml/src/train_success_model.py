"""Train the early-traction and startup success model on real Crunchbase startup outcome data.

Run: python -m ml.src.train_success_model
"""
import joblib
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import accuracy_score, classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from ml.src.preprocessing import ARTIFACTS_DIR, FEATURE_COLUMNS, build_real_success_dataset


def main():
    print("Preparing startup success outcome dataset from Crunchbase data...")
    df = build_real_success_dataset()
    print(f"Dataset shape: {df.shape}, Success rate: {df['success'].mean():.1%}")

    X = df[FEATURE_COLUMNS]
    y = df["success"]

    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    features = Pipeline([("scale", StandardScaler())]).fit(X_tr)
    X_tr_scaled = features.transform(X_tr)
    X_te_scaled = features.transform(X_te)

    model = GradientBoostingClassifier(
        n_estimators=120,
        learning_rate=0.08,
        max_depth=4,
        random_state=42,
    )
    model.fit(X_tr_scaled, y_tr)

    proba = model.predict_proba(X_te_scaled)[:, 1]
    auc = roc_auc_score(y_te, proba)
    acc = accuracy_score(y_te, (proba >= 0.5).astype(int))

    print(f"\nHoldout ROC-AUC on Real Crunchbase Outcomes: {auc:.3f}")
    print(f"Holdout Accuracy: {acc:.3f}\n")
    print("Classification Report:")
    print(classification_report(y_te, (proba >= 0.5).astype(int)))

    # Feature importances
    print("Top Feature Drivers of Startup Outcome:")
    importances = sorted(zip(FEATURE_COLUMNS, model.feature_importances_), key=lambda x: x[1], reverse=True)
    for col, imp in importances:
        print(f"  {col:20s}: {imp:.3f}")

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(features, ARTIFACTS_DIR / "feature_pipeline.joblib")
    joblib.dump(model, ARTIFACTS_DIR / "success_model.joblib")
    print(f"\nSaved feature_pipeline.joblib and success_model.joblib to {ARTIFACTS_DIR}")


if __name__ == "__main__":
    main()
