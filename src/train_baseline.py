"""Train the baseline model: predict warmth and formality from the product name.

Run from the repo root:
    python src/train_baseline.py

Writes models/baseline.joblib and prints held-out accuracy. The model is a
calibrated linear SVM on name text; see models/comparison.json for the comparison.

The labels come from the rules in src/clean_data.py, so this model mostly
learns those rules. It is a stand-in until the AI/ML model is delivered.
"""

import csv
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.calibration import CalibratedClassifierCV
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.svm import LinearSVC

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "clothes.csv"
MODEL_PATH = ROOT / "models" / "baseline.joblib"

TARGETS = ("warmth", "formality")


def read_rows(path: Path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def make_model():
    return make_pipeline(
        TfidfVectorizer(ngram_range=(1, 2), lowercase=True, sublinear_tf=True),
        # Linear SVM was the best in src/compare_models.py. It has no
        # predict_proba, so calibrate it to get probabilities for the app.
        CalibratedClassifierCV(LinearSVC(), cv=3),
    )


def main():
    rows = read_rows(DATA_PATH)
    names = [r["name"] for r in rows]

    bundle = {"targets": TARGETS, "models": {}, "source": "data/clothes.csv"}
    for target in TARGETS:
        labels = [r[target] for r in rows]
        x_train, x_test, y_train, y_test = train_test_split(
            names, labels, test_size=0.2, random_state=0, stratify=labels
        )
        model = make_model()
        model.fit(x_train, y_train)
        accuracy = model.score(x_test, y_test)
        print(f"{target}: held-out accuracy {accuracy:.3f} on {len(y_test)} items")

        # Refit on all rows for the shipped model.
        final = make_model()
        final.fit(names, labels)
        bundle["models"][target] = final

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, MODEL_PATH)
    print(f"saved {MODEL_PATH}")


if __name__ == "__main__":
    main()
