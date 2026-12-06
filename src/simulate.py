"""SIMULATED sizes and popularity for the demo. These are NOT real data.

Run from the repo root:
    python src/simulate.py

Writes data/simulated.csv with one row per item in data/clothes.csv:
    name, sizes, sim_rating, sim_likes
- sizes: pipe-separated, e.g. "S|M|L"
- sim_rating: 2.5 to 5.0
- sim_likes: whole number, 0 to about 5000

The random generator is seeded, so the same file is produced every time.
"""

import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLEAN_PATH = ROOT / "data" / "clothes.csv"
OUT_PATH = ROOT / "data" / "simulated.csv"

APPAREL_SIZES = ["S", "M", "L", "XL"]
FOOTWEAR_SIZES = ["7", "8", "9", "10", "11"]
FOOTWEAR_WORDS = ("shoe", "sneaker", "sandal", "heel", "boot", "slip-on", "flip-flop", "pump", "loafer")
SEED = 42


def is_footwear(name: str) -> bool:
    lowered = name.lower()
    return any(word in lowered for word in FOOTWEAR_WORDS)


def simulate_row(name: str, rng: random.Random) -> dict:
    pool = FOOTWEAR_SIZES if is_footwear(name) else APPAREL_SIZES
    count = rng.randint(2, len(pool))
    sizes = sorted(rng.sample(pool, count), key=pool.index)
    return {
        "name": name,
        "sizes": "|".join(sizes),
        "sim_rating": f"{rng.uniform(2.5, 5.0):.1f}",
        "sim_likes": str(int(rng.expovariate(1 / 400))),
    }


def main():
    rng = random.Random(SEED)
    with open(CLEAN_PATH, encoding="utf-8", newline="") as f:
        names = [row["name"] for row in csv.DictReader(f)]
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "sizes", "sim_rating", "sim_likes"])
        writer.writeheader()
        for name in names:
            writer.writerow(simulate_row(name, rng))
    print(f"wrote {len(names)} simulated rows to {OUT_PATH}")


if __name__ == "__main__":
    main()
