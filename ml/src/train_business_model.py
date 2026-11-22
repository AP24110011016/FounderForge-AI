"""Train the multi-label business model classifier for FounderForge AI 2.0.

Outputs multi-label classification across core venture operating models:
- B2B SaaS / Subscription
- Marketplace Commission
- Transactional / Pay-per-use
- E-commerce / D2C
- Enterprise Licensing
- Ad-supported / Media
- Professional Services / Retainer
- Hardware / IoT + Telemetry
- Hybrid Multi-Stream

Run: python -m ml.src.train_business_model
"""
import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, f1_score
from sklearn.multiclass import OneVsRestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MultiLabelBinarizer

from ml.src.preprocessing import ARTIFACTS_DIR

MODEL_LABELS = [
    "B2B SaaS / Subscription",
    "Marketplace Commission",
    "Transactional / Pay-per-use",
    "E-commerce / D2C",
    "Enterprise Licensing",
    "Ad-supported / Media",
    "Professional Services / Retainer",
    "Hardware / IoT + Telemetry",
    "Hybrid",
]

SEED_DATA = [
    # SaaS
    ("Monthly cloud subscription SaaS platform with per-seat pricing and automated workflow API integration.", ["B2B SaaS / Subscription"]),
    ("Enterprise clinic management electronic medical records EHR software billed annually per clinic license.", ["B2B SaaS / Subscription", "Enterprise Licensing"]),
    ("Developer tool and monitoring analytics dashboard billed on monthly active users and seats.", ["B2B SaaS / Subscription"]),
    ("AI contract review copilot for legal teams with annual SaaS subscription seats.", ["B2B SaaS / Subscription"]),
    ("School learning management system billed per student per month as an edtech SaaS.", ["B2B SaaS / Subscription"]),
    
    # Marketplace
    ("Mobile tractor and farming equipment rental marketplace connecting smallholder farmers with equipment owners taking 10% booking commission.", ["Marketplace Commission"]),
    ("On-demand home appliance repair and plumbing service marketplace connecting homeowners with verified technicians taking commission.", ["Marketplace Commission"]),
    ("Late-night hostel food delivery platform connecting students with cloud kitchens charging delivery fee and 15% order commission.", ["Marketplace Commission", "Transactional / Pay-per-use"]),
    ("B2B wholesale marketplace connecting garment manufacturers with retail stores taking transaction percentage.", ["Marketplace Commission"]),
    ("Freelancer creative services marketplace charging milestone commission fees.", ["Marketplace Commission"]),

    # Transactional / Pay-per-use
    ("Payment gateway API charging 1.8% transaction fee per processed checkout volume.", ["Transactional / Pay-per-use"]),
    ("EV charging station network with pay-per-kWh smart metering and mobile payment.", ["Transactional / Pay-per-use"]),
    ("On-demand courier delivery charging fixed fee per kilometer traveled.", ["Transactional / Pay-per-use"]),
    ("Cloud GPU compute rental platform billing per second of compute time.", ["Transactional / Pay-per-use"]),

    # E-commerce / D2C
    ("Direct-to-consumer organic cold-pressed oil and healthy snacks brand selling online via Shopify store.", ["E-commerce / D2C"]),
    ("Sustainable bamboo activewear and athleisure apparel brand selling directly to customers online.", ["E-commerce / D2C"]),
    ("Handcrafted specialty roasted coffee beans direct-to-consumer online subscription box and single bags.", ["E-commerce / D2C", "B2B SaaS / Subscription"]),
    ("Smart ergonomic furniture manufactured and sold directly to consumers online with free shipping.", ["E-commerce / D2C"]),

    # Enterprise Licensing
    ("Proprietary AI computer vision defect detection model licensed on annual multi-facility industrial contracts.", ["Enterprise Licensing"]),
    ("Core banking transaction processing engine licensed on premise with annual support and maintenance contracts.", ["Enterprise Licensing"]),
    ("Molecular diagnostic assay algorithm licensed to pharmaceutical laboratories per test kit run.", ["Enterprise Licensing"]),

    # Ad-supported / Media
    ("Regional vernacular news and hyper-local community app monetized via sponsored programmatic video advertisements.", ["Ad-supported / Media"]),
    ("College student campus social network with brand sponsorships, event ads, and student discount campaigns.", ["Ad-supported / Media"]),
    ("Free mobile gaming application supported by rewarded in-app video ads and banner promotions.", ["Ad-supported / Media"]),

    # Professional Services / Retainer
    ("Corporate intellectual property and patent strategy advisory consulting firm billing monthly retainer fees.", ["Professional Services / Retainer"]),
    ("B2B growth marketing and performance creative agency charging monthly retainer plus performance bonus.", ["Professional Services / Retainer"]),
    ("Cybersecurity penetration testing and compliance audit advisory billing project-based fixed consulting fees.", ["Professional Services / Retainer"]),

    # Hardware / IoT + Telemetry
    ("Commercial fleet GPS tracking OBD-II hardware telematics devices sold upfront with monthly cellular cloud monitoring fee.", ["Hardware / IoT + Telemetry", "B2B SaaS / Subscription", "Hybrid"]),
    ("Industrial smart energy meter sensors deployed on factories with real-time predictive maintenance cloud telemetry.", ["Hardware / IoT + Telemetry", "B2B SaaS / Subscription", "Hybrid"]),
    ("Smart soil moisture and weather sensor hardware for precision farming sold with annual telemetry subscription.", ["Hardware / IoT + Telemetry", "B2B SaaS / Subscription", "Hybrid"]),
]


def build_dataset(n_samples: int = 400, seed: int = 42):
    rng = np.random.default_rng(seed)
    texts, labels = [], []
    for text, labs in SEED_DATA:
        texts.append(text)
        labels.append(labs)

    # Expand dataset with realistic syntactic variations
    prefixes = [
        "A platform offering", "Digital system providing", "Innovative solution featuring",
        "Next-generation venture offering", "Automated service delivering", "High-growth startup building"
    ]
    for _ in range(n_samples - len(SEED_DATA)):
        base_text, base_labs = SEED_DATA[rng.integers(0, len(SEED_DATA))]
        pref = rng.choice(prefixes)
        augmented = f"{pref} {base_text.lower()}"
        texts.append(augmented)
        labels.append(base_labs)

    return texts, labels


def main():
    print("Training Multi-Label Business Model Classifier...")
    texts, labels = build_dataset()
    mlb = MultiLabelBinarizer(classes=MODEL_LABELS)
    Y = mlb.fit_transform(labels)

    pipe = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1, sublinear_tf=True)),
        ("clf", OneVsRestClassifier(LogisticRegression(max_iter=1000, C=3.0, class_weight="balanced"))),
    ])

    pipe.fit(texts, Y)
    preds = pipe.predict(texts)
    micro_f1 = f1_score(Y, preds, average="micro")
    print(f"Training Micro F1-Score: {micro_f1:.3f}")

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    out_model = ARTIFACTS_DIR / "business_model_classifier.joblib"
    out_mlb = ARTIFACTS_DIR / "business_model_mlb.joblib"
    joblib.dump(pipe, out_model)
    joblib.dump(mlb, out_mlb)
    print(f"Saved business model classifier to {out_model} and {out_mlb}")


if __name__ == "__main__":
    main()
