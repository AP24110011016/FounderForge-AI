"""Download and verify the three Kaggle Crunchbase datasets.

Datasets:
1. yanmaksi/big-startup-secsees-fail-dataset-from-crunchbase
2. manishkc06/startup-success-prediction
3. siddarthareddyt/startup-analysis-dataset
"""
from pathlib import Path
import urllib.request

DATA_SOURCES = {
    "big_startup_secsees_dataset.csv": {
        "url": "https://raw.githubusercontent.com/AnayShekhar/startup-success-prediction/main/big_startup_secsees_dataset.csv",
        "description": "Yan Maksi: Big Startup Success/Fail Dataset from Crunchbase (66k+ startups)",
        "min_size_bytes": 10_000_000,
    },
    "startup_data.csv": {
        "url": "https://raw.githubusercontent.com/herdinsurya/Startup-Success-Prediction/master/startup%20data.csv",
        "description": "Manish KC: Startup Success Prediction (923 startups with milestones, relationships, VC rounds)",
        "min_size_bytes": 150_000,
    },
    "startup_analysis_dataset.csv": {
        "url": "https://raw.githubusercontent.com/siddarthareddyt/Startup_Analysis/master/final_data1.csv",
        "description": "Siddartha Reddy: Startup Analysis Dataset (13k+ startups with investor & acquisition details)",
        "min_size_bytes": 2_000_000,
    },
}

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "ml" / "data" / "raw"


def download_all(force: bool = False) -> dict[str, Path]:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    downloaded = {}

    for filename, info in DATA_SOURCES.items():
        dest = RAW_DIR / filename
        if dest.exists() and dest.stat().st_size >= info["min_size_bytes"] and not force:
            print(f"[OK] {filename} exists ({dest.stat().st_size / 1024 / 1024:.2f} MB)")
            downloaded[filename] = dest
            continue

        print(f"[Downloading] {info['description']} -> {dest}...")
        req = urllib.request.Request(info["url"], headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as resp, open(dest, "wb") as f:
            data = resp.read()
            f.write(data)

        if dest.stat().st_size < info["min_size_bytes"]:
            raise RuntimeError(f"Downloaded file {filename} is too small: {dest.stat().st_size} bytes")

        print(f"[Done] {filename} saved ({dest.stat().st_size / 1024 / 1024:.2f} MB)")
        downloaded[filename] = dest

    return downloaded


if __name__ == "__main__":
    download_all()
