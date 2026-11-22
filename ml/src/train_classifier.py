"""Train the industry classifier using real Crunchbase startup data and industry vocabulary.

Run: python -m ml.src.train_classifier
"""
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from ml.src.preprocessing import ARTIFACTS_DIR, build_real_industry_dataset


def main():
    print("Preparing industry training dataset from Crunchbase data...")
    df = build_real_industry_dataset()
    print(f"Dataset shape: {df.shape}, classes: {df['label'].nunique()}")

    X_tr, X_te, y_tr, y_te = train_test_split(
        df["text"], df["label"], test_size=0.2, random_state=42, stratify=df["label"]
    )

    pipe = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=2)),
        ("clf", LogisticRegression(max_iter=1500, C=2.5, class_weight="balanced")),
    ])

    print("Fitting TF-IDF + Logistic Regression pipeline...")
    pipe.fit(X_tr, y_tr)

    preds = pipe.predict(X_te)
    acc = accuracy_score(y_te, preds)
    print(f"\nHoldout Test Accuracy on Real Data: {acc:.3f}\n")
    print("Classification Report:")
    print(classification_report(y_te, preds))

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = ARTIFACTS_DIR / "industry_classifier.joblib"
    joblib.dump(pipe, out_path)
    print(f"Saved real-data industry classifier to {out_path}")

    # Spot check sample founder prompts
    samples = [
        "A late-night meal ordering app for hostels and restaurants",
        "Online learning platform with video courses and tutoring for students",
        "Digital wallet, UPI payments, and lending infrastructure for merchants",
        "Telemedicine diagnostics and clinic management for doctors and patients",
        "Last-mile delivery and warehouse freight tracking logistics",
        "Short-term vacation rentals and travel itinerary booking",
    ]
    print("\nSample Founder Predictions:")
    for s in samples:
        pred_label = pipe.predict([s])[0]
        prob = pipe.predict_proba([s]).max()
        print(f"  '{s[:55]}...' -> {pred_label} ({prob:.1%})")


if __name__ == "__main__":
    main()
