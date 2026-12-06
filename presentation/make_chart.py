"""Make the model comparison chart for the presentation.

Run from the repo root:
    python presentation/make_chart.py

Reads models/comparison.json and adds a majority-class baseline computed over the
same 5-fold split. Writes presentation/model_comparison.png.
"""

import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.dummy import DummyClassifier  # noqa: E402
from sklearn.metrics import f1_score  # noqa: E402
from sklearn.model_selection import StratifiedKFold  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
rows = list(csv.DictReader(open(ROOT / "data" / "clothes.csv", encoding="utf-8", newline="")))
results = json.loads((ROOT / "models" / "comparison.json").read_text(encoding="utf-8"))

NAMES = {
    "naive_bayes_name": "Naive Bayes\n(name)",
    "logistic_regression_name": "Logistic regression\n(name)",
    "logistic_regression_name_and_price": "Logistic regression\n(name + price)",
    "linear_svm_name": "Linear SVM\n(name, used in app)",
}
ORDER = ["majority baseline", "naive_bayes_name", "logistic_regression_name",
         "logistic_regression_name_and_price", "linear_svm_name"]


def majority_macro_f1(target):
    labels = np.array([r[target] for r in rows])
    x = np.zeros((len(labels), 1))
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)
    scores = []
    for tr, te in skf.split(x, labels):
        m = DummyClassifier(strategy="most_frequent").fit(x[tr], labels[tr])
        scores.append(f1_score(labels[te], m.predict(x[te]), average="macro"))
    return float(np.mean(scores))


fig, axes = plt.subplots(1, 2, figsize=(11, 5), sharey=True)
for ax, target, title in zip(axes, ["warmth", "formality"], ["Warmth (cold, mild, warm)", "Formality (casual, formal)"]):
    keys = ORDER
    vals = []
    for k in keys:
        vals.append(majority_macro_f1(target) if k == "majority baseline" else results[target][k]["macro_f1_mean"])
    labels = ["Majority\nbaseline"] + [NAMES[k] for k in keys[1:]]
    colors = ["#B4B2A9"] + ["#378ADD" if k == "linear_svm_name" else "#85B7EB" for k in keys[1:]]
    bars = ax.barh(labels, vals, color=colors)
    ax.set_xlim(0, 1.05)
    ax.set_title(title, fontsize=12)
    ax.set_xlabel("Macro-F1 (5-fold cross-validation)")
    for bar, v in zip(bars, vals):
        ax.text(v + 0.01, bar.get_y() + bar.get_height() / 2, f"{v:.3f}", va="center", fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
fig.suptitle("Model comparison: how well each model reproduces the rule-based labels", fontsize=13)
fig.text(0.5, 0.01, "Labels come from rules in src/clean_data.py, so these scores measure agreement with those rules.",
         ha="center", fontsize=9, color="#555")
fig.tight_layout(rect=(0, 0.04, 1, 0.95))
out = ROOT / "presentation" / "model_comparison.png"
fig.savefig(out, dpi=150)
print("saved", out)
