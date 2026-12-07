"""Streamlit front end. Run with: streamlit run app/app.py"""

import sys
from pathlib import Path

import streamlit as st

# Make `src/` importable when Streamlit runs this file directly.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.model import load_model, model_score_item_precomputed, precompute_probabilities  # noqa: E402
from src.rates import get_uzs_per_inr  # noqa: E402
from src.ranking import filter_items, load_items, rank_items  # noqa: E402

TOP_N = 20


@st.cache_data
def get_items():
    return load_items()


@st.cache_resource
def get_model():
    return load_model()


@st.cache_resource
def get_probs(_model, _items):
    """Model probabilities for every item, computed once per server start."""
    return precompute_probabilities(_items, _model)


@st.cache_data(ttl=6 * 60 * 60)  # refresh the live rate every 6 hours
def get_rate():
    return get_uzs_per_inr()


st.set_page_config(page_title="To Be Stylish", page_icon="👔")

UZS_PER_INR, RATE_NOTE = get_rate()

st.title("To Be Stylish Is To Be Alive")
st.caption("Ranked clothing picks from Myntra listings. Prices shown in sums (UZS).")
st.info(
    "DEMO: sizes and popularity (ratings, likes) are SIMULATED for this presentation. "
    "They are not real Myntra data."
)

items = get_items()
model = get_model()

# Priority 1: colour, brand and size narrow the list.
colours = sorted({i.colour for i in items if i.colour})
colour = st.selectbox("Colour", ["any"] + colours, index=0)
brand = st.text_input("Brand (first word of the name, e.g. Puma)", value="")
sizes = sorted({s for i in items for s in i.sizes})
size = st.selectbox("Size (simulated)", ["any"] + sizes, index=0)

# Priority 2: weather, occasion and budget shape the ranking.
st.markdown("**Ranking factors**")
weather = st.selectbox("Weather", ["cold", "mild", "warm"], index=1)
occasion = st.selectbox("Occasion", ["casual", "formal"])
budget_uzs = st.slider(
    "Budget (sums): hides items above this price",
    min_value=30_000, max_value=2_000_000, value=300_000, step=10_000,
)
budget_inr = budget_uzs / UZS_PER_INR

filtered = filter_items(
    items,
    colour=None if colour == "any" else colour,
    brand=brand.strip() or None,
    size=None if size == "any" else size,
    max_price=budget_inr,
)
st.caption(f"{len(filtered):,} items are within the budget and the other filters.")

if model is not None:
    probs = get_probs(model, items)
    results = rank_items(
        filtered, weather, occasion, budget_inr,
        scorer=lambda item, w, o, b: model_score_item_precomputed(item, w, o, b, probs),
    )
    st.caption("Ranking: trained model (baseline).")
else:
    results = rank_items(filtered, weather, occasion, budget_inr)
    st.caption("Ranking: rule-based (model file not found).")
st.caption(f"Exchange rate: {UZS_PER_INR:.2f} sums per rupee, {RATE_NOTE}.")

st.subheader(f"Top {min(TOP_N, len(results))} of {len(results):,} matching items")
if not results:
    st.info("No items match this colour and brand. Try 'any' or a different brand.")
for item, score, reasons in results[:TOP_N]:
    why = "; ".join(reasons) if reasons else "no criteria matched"
    price_uzs = item.price * UZS_PER_INR
    sizes_text = ", ".join(item.sizes) if item.sizes else "none listed"
    st.write(
        f"**{item.name}**, {price_uzs:,.0f} sums · score {score:.2f}/3 · {why}  \n"
        f"Sizes (simulated): {sizes_text} · Rating (simulated): "
        f"{item.sim_rating:.1f}/5 · {item.sim_likes:,} likes (simulated)"
    )
