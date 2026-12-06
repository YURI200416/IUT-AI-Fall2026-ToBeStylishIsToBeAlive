"""Clean the raw Myntra product catalog into data/clothes.csv.

Input   data/raw/myntra_products_catalog.csv
        Kaggle "Fashion Clothing Products Dataset" by Shivam Bansal (CC0),
        https://www.kaggle.com/datasets/shivamb/fashion-clothing-products-catalog
Output  data/clothes.csv with exactly these columns:
        name       product name as listed on Myntra
        warmth     cold | mild | warm
        formality  casual | formal
        price      number, Indian rupees (INR), as listed on Myntra

What the script does
  1. Keeps clothing and footwear (plus scarves, shawls, caps and gloves).
     Bags, jewellery, cosmetics, home goods, innerwear and socks are dropped.
  2. Works out the item type from the end of the product name
     ("... Slim Fit Casual Shirt" -> shirt), ignoring anything after " with ".
  3. Labels warmth from the item type, then adjusts it with sleeve length
     and fabric words from the name and description.
  4. Labels formality from the words "formal", "party", "casual", ... in the
     name, then the first phrase of the description, then the item type.
  5. Drops rows with a missing or non-positive price and repeated names.
  6. Checks the result and writes it.

Usage (only the Python standard library is needed)
    python src/clean_data.py
    python src/clean_data.py --input data/raw/myntra_products_catalog.csv --output data/clothes.csv
    python src/clean_data.py --show-dropped     # list the most common dropped product types
"""

import argparse
import collections
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INPUT = ROOT / "data" / "raw" / "myntra_products_catalog.csv"
DEFAULT_OUTPUT = ROOT / "data" / "clothes.csv"

OUTPUT_COLUMNS = ["name", "warmth", "formality", "price"]
WARMTH_VALUES = {"cold", "mild", "warm"}
FORMALITY_VALUES = {"casual", "formal"}

DROP = None  # marker for item types that are recognised but not kept

# Item types. Each entry: (regex for the type word(s), warmth, formality, sleeve_sensitive).
# The regex has to match at the END of the product name (before " with ").
# When several match, the longest match wins, so "nehru jacket" beats "jacket".
# warmth/formality are the defaults; keywords can change them (see below).
ITEM_TYPES = [
    # --- outerwear and knits ---
    (r"jackets?|bomber|windcheaters?|anoraks?", "cold", "casual", False),
    (r"denim jackets?|shackets?|gilets?", "mild", "casual", False),
    (r"nehru jackets?|waistcoats?|vest ?coats?", "mild", "formal", False),
    (r"blazers?|tuxedos?", "mild", "formal", False),
    (r"suits?|bandhgalas?|sherwanis?", "mild", "formal", False),
    (r"coats?|overcoats?|trench ?coats?|parkas?|puffers?", "cold", "casual", False),
    (r"raincoats?|rain ?jackets?", "mild", "casual", False),
    (r"sweaters?|pullovers?|cardigans?|jumpers?", "cold", "casual", False),
    (r"sweatshirts?|hoodies?", "cold", "casual", False),
    (r"thermals?|thermal (?:tops?|bottoms?|sets?)", "cold", "casual", False),
    (r"shrugs?|ponchos?|capes?", "mild", "casual", False),
    # --- tops ---
    (r"t-?shirts?|tees?|polos?|polo t-?shirts?", "warm", "casual", True),
    (r"shirts?", "mild", "casual", True),
    (r"tops?|blouses?|tunics?|crop tops?|shirt style tops?", "mild", "casual", True),
    (r"tank tops?|tube tops?|bralettes?|bandeaus?", "warm", "casual", False),
    (r"kurtas?|kurtis?|kurta sets?|kaftans?|kurta pyjamas?", "mild", "casual", True),
    # --- bottoms ---
    (r"jeans|jeggings", "mild", "casual", False),
    (r"trousers?|pants?|chinos|slacks|cargos?|cargo pants", "mild", "casual", False),
    (r"track ?pants?|joggers?|lounge pants?|pyjamas?|pajamas?|leggings?|tights", "mild", "casual", False),
    (r"churidars?|salwars?|patialas?|palazzos?|culottes|harem pants|dhotis?|dhoti pants|sharara", "mild", "casual", False),
    (r"shorts|bermudas?|capris?|hot pants", "warm", "casual", False),
    (r"skirts?|skorts?", "mild", "casual", False),
    (r"mini skirts?", "warm", "casual", False),
    # --- dresses and one-pieces ---
    (r"dress(?:es)?|maxi|midi", "mild", "casual", True),
    (r"gowns?", "mild", "formal", True),
    (r"jumpsuits?|dungarees?|co-ords?|co-ord sets?|clothing sets?|clothing", "mild", "casual", True),
    (r"playsuits?|rompers?", "warm", "casual", False),
    (r"sarees?|saris?|lehengas?|lehenga cholis?|lehenga sets?|anarkalis?|ghagras?", "mild", "formal", False),
    (r"dupattas?|stoles?|scarf|scarves", "mild", "casual", False),
    (r"shawls?|mufflers?", "cold", "casual", False),
    (r"night ?suits?|night ?dress(?:es)?|nighties?|nightgowns?|lounge ?sets?|pyjama sets?|sleep ?suits?|bodysuits?|onesies?", "mild", "casual", False),
    (r"track ?suits?", "mild", "casual", False),
    (r"swim ?suits?|swimwear|bikinis?|swim ?(?:trunks|shorts|dress(?:es)?)|monokinis?", "warm", "casual", False),
    # --- headwear and gloves ---
    (r"caps?|baseball caps?", "mild", "casual", False),
    (r"hats?|sun ?hats?", "warm", "casual", False),
    (r"beanies?|gloves?|mittens?|balaclavas?|ear ?muffs?", "cold", "casual", False),
    # --- footwear ---
    (r"shoes|sneakers?|trainers|running shoes|sports shoes|walking shoes|training shoes|casual shoes", "mild", "casual", False),
    (r"formal shoes|derbys?|derby shoes|oxfords?|oxford shoes|brogues?|monk ?straps?|monks", "mild", "formal", False),
    (r"loafers?|moccasins?|slip-?ons?|boat shoes|espadrilles?|driving shoes", "mild", "casual", False),
    (r"flats|ballerinas?|ballet flats|mules|clogs|mojaris?|juttis?", "mild", "casual", False),
    (r"heels|pumps|stilettos?|peep toes?", "mild", "formal", False),
    (r"wedges|platforms?|block heels", "mild", "casual", False),
    (r"boots?|ankle boots?|chelsea boots?|chukkas?", "cold", "casual", False),
    (r"sandals?|flip-?flops?|sliders?|slides|floaters?|slippers?|chappals?|kolhapuris?|open toes?|gladiators?", "warm", "casual", False),
    # --- recognised, but not clothing we recommend: drop ---
    (r"dress materials?|unstitched dress materials?|fabrics?", DROP, DROP, False),
    (r"bras?|briefs|panties|trunks|boxers|boy ?shorts|lingerie|shapewear|innerwear|thongs?|camisoles?|vests?|bikini briefs", DROP, DROP, False),
    (r"socks?|stockings?|shoe ?laces?|insoles?|shoe care kits?", DROP, DROP, False),
]

_TYPE_PATTERNS = [
    (re.compile(r"(?<!\w)(?:%s)$" % pattern), pattern, warmth, formality, sleeves)
    for pattern, warmth, formality, sleeves in ITEM_TYPES
]

# Words that set formality. Checked in the name first, then in the first
# phrase of the description ("Blue checked casual shirt, has a ...").
FORMAL_WORDS = re.compile(
    r"\b(?:formal|semi-formal|party|partywear|evening|cocktail|wedding|bridal|festive|office ?wear|work ?wear|tuxedo)\b"
)
CASUAL_WORDS = re.compile(
    r"\b(?:casual|smart casual|sports?|sporty|running|training|gym|athleisure|lounge|loungewear|beach|everyday|daily ?wear|"
    r"denim|jogger|hiking|outdoor)\b"
)

# Words that change warmth.
COLD_WORDS = re.compile(r"\b(?:wool\w*|fleece|quilted|thermal|sherpa|faux fur|fur-lined|puffer|insulated)\b|\bpadded jacket")
WARM_SLEEVE_WORDS = re.compile(r"\b(?:sleeveless|short sleeves?|half sleeves?|cap sleeves?|strappy|spaghetti straps?|shoulder straps?|off-shoulder|tube)\b")
LONG_SLEEVE_WORDS = re.compile(r"\b(?:long sleeves?|full sleeves?|three-quarter sleeves?|3/4th sleeves?)\b")
WARM_FABRIC_WORDS = re.compile(r"\blinen\b")
LIGHT_OUTERWEAR_WORDS = re.compile(r"\b(?:lightweight|light-weight|windcheater|rain)\b")
OUTERWEAR_TYPES = {r"jackets?|bomber|windcheaters?|anoraks?", r"coats?|overcoats?|trench ?coats?|parkas?|puffers?"}


def normalise_text(text):
    """Lower-case, fix odd spaces left over from scraping, collapse whitespace."""
    text = text.replace("�", " ").replace("\xa0", " ")
    return re.sub(r"\s+", " ", text).strip().lower()


def clean_name(name):
    return re.sub(r"\s+", " ", name.replace("�", " ").replace("\xa0", " ")).strip()


_TRAILING_NOISE = re.compile(
    r"(?:\s+(?:set of \d+|pack of \d+|\(pack of \d+\)|combo|for (?:men|women|boys|girls|kids|unisex))"  # "... T-shirt for Men"
    r"|\s+\S*\d\S*"  # style codes such as "... Jeans K4050" or "... Bra P5542"
    r"|[\s,.()-]+)$"
)


def head_of_name(name_lc):
    """The part of the name that holds the item type: drop ' with ...' and trailing codes or set/pack words."""
    head = re.split(r"\s+with\s+", name_lc, maxsplit=1)[0]
    while True:
        shorter = _TRAILING_NOISE.sub("", head)
        if shorter == head or not shorter:
            return head
        head = shorter


def find_item_type(name_lc):
    """Return (pattern, warmth, formality, sleeve_sensitive) for the longest type matching the end of the name."""
    head = head_of_name(name_lc)
    best = None
    best_len = -1
    for regex, pattern, warmth, formality, sleeves in _TYPE_PATTERNS:
        match = regex.search(head)
        if match and len(match.group(0)) > best_len:
            best = (pattern, warmth, formality, sleeves)
            best_len = len(match.group(0))
    return best, head


def label_formality(name_lc, desc_head, default):
    for text in (name_lc, desc_head):
        if FORMAL_WORDS.search(text):
            return "formal"
        if CASUAL_WORDS.search(text):
            return "casual"
    return default


def label_warmth(name_lc, desc_lc, item_pattern, default, sleeve_sensitive):
    text = name_lc + " " + desc_lc
    warmth = default
    if item_pattern in OUTERWEAR_TYPES and LIGHT_OUTERWEAR_WORDS.search(name_lc):
        return "mild"
    if sleeve_sensitive:
        if WARM_SLEEVE_WORDS.search(text):
            warmth = "warm"
        elif LONG_SLEEVE_WORDS.search(text):
            warmth = "mild"
    if warmth == "mild" and WARM_FABRIC_WORDS.search(text):
        warmth = "warm"
    if COLD_WORDS.search(text):
        warmth = "cold"
    return warmth


def parse_price(raw):
    try:
        price = float(str(raw).replace(",", "").strip())
    except ValueError:
        return None
    if price <= 0:
        return None
    return int(price) if price.is_integer() else round(price, 2)


def clean(rows):
    """Turn raw catalog rows into output rows. Returns (output_rows, stats)."""
    stats = collections.Counter()
    dropped_types = collections.Counter()
    seen_names = set()
    out = []
    for row in rows:
        stats["raw rows"] += 1
        name = clean_name(row.get("ProductName", ""))
        if not name:
            stats["dropped: no name"] += 1
            continue
        name_lc = name.lower()
        item, head = find_item_type(name_lc)
        if item is None:
            stats["dropped: not clothing/footwear"] += 1
            dropped_types[" ".join(head.split()[-2:])] += 1
            continue
        pattern, warmth_default, formality_default, sleeves = item
        if warmth_default is DROP:
            stats["dropped: innerwear/socks/fabric"] += 1
            dropped_types[" ".join(head.split()[-2:])] += 1
            continue
        price = parse_price(row.get("Price (INR)", ""))
        if price is None:
            stats["dropped: bad price"] += 1
            continue
        key = name_lc
        if key in seen_names:
            stats["dropped: repeated name"] += 1
            continue
        seen_names.add(key)

        desc_lc = normalise_text(row.get("Description", ""))
        desc_head = desc_lc.split(",", 1)[0]
        out.append({
            "name": name,
            "warmth": label_warmth(name_lc, desc_lc, pattern, warmth_default, sleeves),
            "formality": label_formality(name_lc, desc_head, formality_default),
            "price": price,
        })
    stats["kept"] = len(out)
    return out, stats, dropped_types


def validate(rows):
    """Raise ValueError if the output breaks the agreed format."""
    problems = []
    names = set()
    for i, row in enumerate(rows, start=2):  # line 1 is the header
        if list(row.keys()) != OUTPUT_COLUMNS:
            problems.append(f"line {i}: columns {list(row.keys())}")
        if not row["name"]:
            problems.append(f"line {i}: empty name")
        if row["name"].lower() in names:
            problems.append(f"line {i}: repeated name {row['name']!r}")
        names.add(row["name"].lower())
        if row["warmth"] not in WARMTH_VALUES:
            problems.append(f"line {i}: warmth {row['warmth']!r}")
        if row["formality"] not in FORMALITY_VALUES:
            problems.append(f"line {i}: formality {row['formality']!r}")
        if not isinstance(row["price"], (int, float)) or row["price"] <= 0:
            problems.append(f"line {i}: price {row['price']!r}")
    if not rows:
        problems.append("no rows")
    if problems:
        raise ValueError("output failed checks:\n  " + "\n  ".join(problems[:20]))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="raw catalog CSV")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="clean CSV to write")
    parser.add_argument("--show-dropped", action="store_true", help="print the most common dropped product types")
    args = parser.parse_args(argv)

    if not args.input.exists():
        sys.exit(f"Raw file not found: {args.input}\n"
                 "Download it from https://www.kaggle.com/datasets/shivamb/fashion-clothing-products-catalog")

    with args.input.open(encoding="utf-8", newline="") as f:
        raw_rows = list(csv.DictReader(f))

    rows, stats, dropped_types = clean(raw_rows)
    validate(rows)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=OUTPUT_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} rows to {args.output} ({args.output.stat().st_size / 1024:.0f} KB)")
    for key, value in stats.items():
        print(f"  {key:<34} {value}")
    for column in ("warmth", "formality"):
        counts = collections.Counter(r[column] for r in rows)
        print(f"  {column:<10} " + ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    prices = sorted(r["price"] for r in rows)
    print(f"  price INR  min={prices[0]} median={prices[len(prices) // 2]} max={prices[-1]}")
    if args.show_dropped:
        print("Most common dropped product types:")
        for kind, count in dropped_types.most_common(60):
            print(f"  {count:5}  {kind}")


if __name__ == "__main__":
    main()
