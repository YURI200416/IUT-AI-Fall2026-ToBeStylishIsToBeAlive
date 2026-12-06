"""Compare candidate models for warmth and formality, using 5-fold cross-validation.

Run from the repo root:
    python src/compare_models.py

Prints macro-F1 and accuracy for each candidate, and writes the results to
models/comparison.json. Labels come from the rules in src/clean_data.py, so
these scores show how well each model reproduces those rules.
"""

import csv
import json
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import StratifiedKFold
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "clothes.csv"
OUT_PATH = ROOT / "models" / "comparison.json"
TARGETS = ("warmth", "formality")
N_SPLITS = 5


def read_rows(path: Path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def text_features(names_train, names_test):
    vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
    return vec.fit_transform(names_train), vec.transform(names_test)


def price_column(prices):
    logs = np.log10(np.asarray(prices, dtype=float))
    return csr_matrix(((logs - logs.mean()) / logs.std()).reshape(-1, 1))


def make_candidates():
    return {
        "logistic_regression_name": (
            lambda tr, te: text_features(tr["names"], te["names"]),
            lambda: LogisticRegression(max_iter=1000),
        ),
        "linear_svm_name": (
            lambda tr, te: text_features(tr["names"], te["names"]),
            lambda: LinearSVC(),
        ),
        "naive_bayes_name": (
            lambda tr, te: text_features(tr["names"], te["names"]),
            lambda: MultinomialNB(),
        ),
        "logistic_regression_name_and_price": (
            lambda tr, te: _with_price(tr, te),
            lambda: LogisticRegression(max_iter=1000),
        ),
    }


def _with_price(tr, te):
    xtr, xte = text_features(tr["names"], te["names"])
    ptr, pte = price_column(tr["prices"]), price_column(te["prices"])
    return hstack([xtr, ptr]).tocsr(), hstack([xte, pte]).tocsr()


def cross_validate(rows, target, make_features, make_model):
    names = np.array([r["name"] for r in rows], dtype=object)
    prices = np.array([float(r["price"]) for r in rows])
    labels = np.array([r[target] for r in rows])
    skf = StratifiedKFold(n_splits=N_SPLITS, shuffle=True, random_state=0)
    accs, f1s = [], []
    for train_idx, test_idx in skf.split(names, labels):
        tr = {"names": names[train_idx], "prices": prices[train_idx]}
        te = {"names": names[test_idx], "prices": prices[test_idx]}
        xtr, xte = make_features(tr, te)
        model = make_model()
        model.fit(xtr, labels[train_idx])
        pred = model.predict(xte)
        accs.append(accuracy_score(labels[test_idx], pred))
        f1s.append(f1_score(labels[test_idx], pred, average="macro"))
    return {
        "accuracy_mean": round(float(np.mean(accs)), 4),
        "macro_f1_mean": round(float(np.mean(f1s)), 4),
        "macro_f1_std": round(float(np.std(f1s)), 4),
    }


def main():
    rows = read_rows(DATA_PATH)
    results = {}
    for target in TARGETS:
        results[target] = {}
        for name, (make_features, make_model) in make_candidates().items():
            scores = cross_validate(rows, target, make_features, make_model)
            results[target][name] = scores
            print(f"{target:9s} {name:38s} macro-F1 {scores['macro_f1_mean']:.3f} "
                  f"(+/- {scores['macro_f1_std']:.3f})  acc {scores['accuracy_mean']:.3f}")
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"saved {OUT_PATH}")


if __name__ == "__main__":
    main()
