"""Load a trained model and score items with it.

Contract the app relies on:
- load_model(path) returns a bundle, or None if the file is missing.
- model_score_item(item, weather, occasion, budget, bundle) returns
  (score, reasons), where score is a float from 0 to 3, like score_item.

The baseline bundle comes from src/train_baseline.py. The AI/ML model should
either be saved in the same bundle format or get its own loader that returns
the same score contract.
"""

from pathlib import Path

import joblib

ROOT = Path(__file__).resolve().parent.parent
BASELINE_PATH = ROOT / "models" / "baseline.joblib"


def load_model(path: Path = BASELINE_PATH):
    if not Path(path).exists():
        return None
    return joblib.load(path)


def precompute_probabilities(items, bundle) -> dict:
    """Return {name: (warmth_proba, formality_proba)} for all items, in two batch calls.

    Much faster than calling the model once per item, which is slow on a small server.
    """
    names = [item.name for item in items]
    warmth_model = bundle["models"]["warmth"]
    formality_model = bundle["models"]["formality"]
    warm = warmth_model.predict_proba(names)
    form = formality_model.predict_proba(names)
    result = {}
    for k, name in enumerate(names):
        result[name] = (
            dict(zip(warmth_model.classes_, warm[k])),
            dict(zip(formality_model.classes_, form[k])),
        )
    return result


def model_score_item_precomputed(item, weather: str, occasion: str, budget: float, probs: dict):
    """Same score as model_score_item, using probabilities from precompute_probabilities."""
    warm_proba, form_proba = probs[item.name]
    p_weather = float(warm_proba.get(weather, 0.0))
    p_occasion = float(form_proba.get(occasion, 0.0))
    score = p_weather + p_occasion
    reasons = [f"{p_weather:.0%} likely {weather} weather", f"{p_occasion:.0%} likely {occasion}"]
    if item.price <= budget:
        score += 1.0
        reasons.append("within budget")
    return score, reasons


def model_score_item(item, weather: str, occasion: str, budget: float, bundle):
    """Score an item using the model's probabilities for weather and occasion."""
    score = 0.0
    reasons = []

    warmth_model = bundle["models"]["warmth"]
    proba = dict(zip(warmth_model.classes_, warmth_model.predict_proba([item.name])[0]))
    p_weather = float(proba.get(weather, 0.0))
    score += p_weather
    reasons.append(f"{p_weather:.0%} likely {weather} weather")

    formality_model = bundle["models"]["formality"]
    proba = dict(zip(formality_model.classes_, formality_model.predict_proba([item.name])[0]))
    p_occasion = float(proba.get(occasion, 0.0))
    score += p_occasion
    reasons.append(f"{p_occasion:.0%} likely {occasion}")

    if item.price <= budget:
        score += 1.0
        reasons.append("within budget")
    return score, reasons
