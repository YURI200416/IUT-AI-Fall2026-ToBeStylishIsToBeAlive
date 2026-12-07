"""Rank and filter clothing items.

Filters (colour, brand) narrow the list first. Then items are ranked by a score
built from weather, occasion and budget. Replace `score_item` with the learned
model once the team has one; keep the signature so the app keeps working.

Prices in data/clothes.csv are in Indian rupees (INR). The app converts them
for display only.
"""

import csv
import re
from dataclasses import dataclass
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "clothes.csv"
RAW_PATH = Path(__file__).resolve().parent.parent / "data" / "raw" / "myntra_products_catalog.csv"
SIMULATED_PATH = Path(__file__).resolve().parent.parent / "data" / "simulated.csv"

WARMTH_LEVELS = ("cold", "mild", "warm")
FORMALITY_LEVELS = ("casual", "formal")

# Colours we look for in product names. "grey" and "gray" both map to "grey".
COLOUR_WORDS = {
    "black": "black", "white": "white", "navy": "navy", "blue": "blue",
    "red": "red", "green": "green", "brown": "brown", "grey": "grey",
    "gray": "grey", "pink": "pink", "yellow": "yellow", "orange": "orange",
    "purple": "purple", "maroon": "maroon", "beige": "beige", "olive": "olive",
    "cream": "cream", "mustard": "mustard", "teal": "teal", "silver": "silver",
    "gold": "gold", "peach": "peach", "lavender": "lavender", "turquoise": "turquoise",
}
_COLOUR_RE = re.compile(r"\b(" + "|".join(COLOUR_WORDS) + r")\b", re.IGNORECASE)


@dataclass(frozen=True)
class Item:
    name: str
    warmth: str      # "cold", "mild", or "warm"
    formality: str   # "casual" or "formal"
    price: float     # INR
    colour: str = ""  # taken from the raw file, or the name; "" if none found
    brand: str = ""   # from the raw file, or the first word of the name
    # SIMULATED for the demo, not real data. See data/simulated.csv.
    sizes: tuple = ()
    sim_rating: float = 0.0
    sim_likes: int = 0


# Small hand-written list for tests. Prices here are placeholders, not INR.
SAMPLE_ITEMS = [
    Item("Wool overcoat", "cold", "formal", 180.0),
    Item("Puffer jacket", "cold", "casual", 120.0),
    Item("Denim jacket", "mild", "casual", 60.0),
    Item("Blazer", "mild", "formal", 140.0),
    Item("Linen shirt", "warm", "casual", 35.0),
    Item("Cotton dress shirt", "warm", "formal", 55.0),
    Item("Hoodie", "mild", "casual", 45.0),
    Item("Trench coat", "mild", "formal", 210.0),
]


def detect_colour(name: str) -> str:
    """Return the first colour word in the name, or "" if there is none."""
    match = _COLOUR_RE.search(name)
    return COLOUR_WORDS[match.group(1).lower()] if match else ""


def detect_brand(name: str) -> str:
    """Approximate the brand as the first word of the product name."""
    parts = name.split()
    return parts[0] if parts else ""


def load_raw_attributes(path: Path = RAW_PATH) -> dict[str, tuple[str, str]]:
    """Map product name to (brand, colour) from the raw Myntra file.

    Brand and colour come from the ProductBrand and PrimaryColor columns, which
    the cleaned CSV does not keep. Returns {} if the raw file is missing.
    """
    if not Path(path).exists():
        return {}
    attrs = {}
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            name = row["ProductName"].strip()
            if name not in attrs:  # keep the first, as clean_data.py does
                attrs[name] = (
                    row["ProductBrand"].strip(),
                    row["PrimaryColor"].strip().lower(),
                )
    return attrs


def load_simulated(path: Path = SIMULATED_PATH) -> dict[str, tuple[tuple, float, int]]:
    """SIMULATED sizes and popularity, keyed by product name. {} if the file is missing."""
    if not Path(path).exists():
        return {}
    sim = {}
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            sizes = tuple(s for s in row["sizes"].split("|") if s)
            sim[row["name"]] = (sizes, float(row["sim_rating"]), int(row["sim_likes"]))
    return sim


def load_items(
    path: Path = DATA_PATH, raw_path: Path = RAW_PATH, sim_path: Path = SIMULATED_PATH,
) -> list[Item]:
    """Read the cleaned catalogue CSV into Item objects. Raises ValueError on bad rows.

    Brand and colour come from the raw file when it has them, and fall back to
    the name-based guess otherwise. Sizes and popularity are SIMULATED and come
    from data/simulated.csv when it exists.
    """
    raw_attrs = load_raw_attributes(raw_path)
    sim_attrs = load_simulated(sim_path)
    items = []
    with open(path, encoding="utf-8", newline="") as f:
        for line_no, row in enumerate(csv.DictReader(f), start=2):
            if row["warmth"] not in WARMTH_LEVELS:
                raise ValueError(f"line {line_no}: bad warmth {row['warmth']!r}")
            if row["formality"] not in FORMALITY_LEVELS:
                raise ValueError(f"line {line_no}: bad formality {row['formality']!r}")
            price = float(row["price"])
            if price <= 0:
                raise ValueError(f"line {line_no}: price must be positive")
            name = row["name"]
            raw_brand, raw_colour = raw_attrs.get(name, ("", ""))
            sizes, sim_rating, sim_likes = sim_attrs.get(name, ((), 0.0, 0))
            items.append(Item(
                name, row["warmth"], row["formality"], price,
                colour=raw_colour or detect_colour(name),
                brand=raw_brand or detect_brand(name),
                sizes=sizes, sim_rating=sim_rating, sim_likes=sim_likes,
            ))
    return items


def filter_items(
    items, colour: str | None = None, brand: str | None = None,
    size: str | None = None, max_price: float | None = None,
):
    """Keep items matching the chosen colour, brand, size and budget. None means no filter.

    max_price is in INR. Size uses SIMULATED data.
    """
    out = []
    for item in items:
        if colour and item.colour != colour:
            continue
        if brand and item.brand.lower() != brand.lower():
            continue
        if size and size not in item.sizes:
            continue
        if max_price is not None and item.price > max_price:
            continue
        out.append(item)
    return out


def score_item(item: Item, weather: str, occasion: str, budget: float) -> tuple[int, list[str]]:
    """Return (score, reasons). Each matched criterion adds one point. Budget is in INR."""
    score = 0
    reasons = []
    if item.warmth == weather:
        score += 1
        reasons.append(f"suits {weather} weather")
    if item.formality == occasion:
        score += 1
        reasons.append(f"fits a {occasion} occasion")
    if item.price <= budget:
        score += 1
        reasons.append("within budget")
    return score, reasons


def rank_items(items, weather: str, occasion: str, budget: float, scorer=score_item):
    """Return a list of (item, score, reasons), best first.

    `scorer` defaults to the rule-based score. Pass a different function with
    the same signature (for example a model-based one) to change how items score.
    Ties are broken by higher simulated rating, then by lower price.
    """
    scored = []
    for item in items:
        score, reasons = scorer(item, weather, occasion, budget)
        scored.append((item, score, reasons))
    scored.sort(key=lambda row: (-row[1], -row[0].sim_rating, row[0].price))
    return scored
