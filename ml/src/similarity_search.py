from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from ml.src.preprocessing import DATA_DIR

DEFAULT_CSV = DATA_DIR / "external" / "competitors_seed.csv"


@lru_cache(maxsize=4)
def _index(csv_path: str):
    df = pd.read_csv(csv_path)
    docs = (df["category"].fillna("") + " " + df["description"].fillna("")).tolist()
    vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
    return df, vec, vec.fit_transform(docs)


def find_similar(text: str, k: int = 5, csv_path: Path | None = None) -> list[dict]:
    df, vec, matrix = _index(str(csv_path or DEFAULT_CSV))
    q = vec.transform([text])
    sims = cosine_similarity(q, matrix).ravel()
    terms = np.array(vec.get_feature_names_out())
    out = []
    for i in sims.argsort()[::-1][:k]:
        overlap = q.multiply(matrix[i]).toarray().ravel()
        shared = terms[overlap.argsort()[::-1][:3]][overlap[overlap.argsort()[::-1][:3]] > 0].tolist()
        row = df.iloc[i]
        out.append({
            "name": row["name"], "category": row["category"], "region": row["region"],
            "description": row["description"], "similarity": round(float(sims[i]), 3), "shared_terms": shared,
        })
    return out
