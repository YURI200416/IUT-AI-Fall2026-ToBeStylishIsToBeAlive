import pytest

from src.ranking import SAMPLE_ITEMS, Item, rank_items, score_item


def test_full_match_scores_three():
    item = Item("Test coat", "cold", "formal", 100.0)
    score, reasons = score_item(item, "cold", "formal", 150.0)
    assert score == 3
    assert len(reasons) == 3


def test_no_match_scores_zero():
    item = Item("Test shirt", "warm", "casual", 500.0)
    score, reasons = score_item(item, "cold", "formal", 50.0)
    assert score == 0
    assert reasons == []


def test_budget_is_inclusive():
    item = Item("Test tee", "mild", "casual", 50.0)
    score, _ = score_item(item, "warm", "formal", 50.0)
    assert score == 1


def test_rank_items_sorts_best_first():
    ranked = rank_items(SAMPLE_ITEMS, "cold", "casual", 150.0)
    scores = [score for _, score, _ in ranked]
    assert scores == sorted(scores, reverse=True)
    assert ranked[0][0].name == "Puffer jacket"


def test_rank_items_keeps_all_items():
    ranked = rank_items(SAMPLE_ITEMS, "mild", "formal", 100.0)
    assert len(ranked) == len(SAMPLE_ITEMS)


@pytest.mark.parametrize("weather", ["cold", "mild", "warm"])
def test_each_weather_value_is_accepted(weather):
    ranked = rank_items(SAMPLE_ITEMS, weather, "casual", 200.0)
    assert ranked


from src.ranking import DATA_PATH, load_items  # noqa: E402


def test_real_catalogue_loads():
    items = load_items()
    assert len(items) == 8100
    assert all(i.price > 0 for i in items)
    assert {i.warmth for i in items} <= {"cold", "mild", "warm"}
    assert {i.formality for i in items} <= {"casual", "formal"}


def test_bad_row_is_rejected(tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_text("name,warmth,formality,price\nX,hot,casual,100\n", encoding="utf-8")
    with pytest.raises(ValueError, match="bad warmth"):
        load_items(bad)


def test_data_file_exists():
    assert DATA_PATH.exists()


from src.model import load_model, model_score_item  # noqa: E402


def test_baseline_model_file_loads():
    bundle = load_model()
    assert bundle is not None, "run: python src/train_baseline.py"
    assert set(bundle["models"]) == {"warmth", "formality"}


def test_model_score_is_in_range():
    bundle = load_model()
    item = Item("Woolen men winter jacket", "cold", "casual", 1500.0)
    score, reasons = model_score_item(item, "cold", "casual", 2000.0, bundle)
    assert 0.0 <= score <= 3.0
    assert len(reasons) == 3


def test_model_ranks_cold_jacket_above_shorts_for_cold_weather():
    bundle = load_model()
    jacket = Item("Woolen men winter jacket", "cold", "casual", 1500.0)
    shorts = Item("Men cotton beach shorts", "warm", "casual", 500.0)
    jacket_score, _ = model_score_item(jacket, "cold", "casual", 2000.0, bundle)
    shorts_score, _ = model_score_item(shorts, "cold", "casual", 2000.0, bundle)
    assert jacket_score > shorts_score


from src.ranking import detect_brand, detect_colour, filter_items  # noqa: E402


def test_detect_colour_from_name():
    assert detect_colour("Raymond Men Blue Self-Design Suit") == "blue"
    assert detect_colour("Navy Blue Solid Shirt") == "navy"
    assert detect_colour("Grey Melange Hoodie") == "grey"
    assert detect_colour("Plain Hoodie") == ""


def test_detect_brand_is_first_word():
    assert detect_brand("Parx Men Brown Shirt") == "Parx"


def test_filter_by_colour_and_brand():
    items = [
        Item("Parx Men Brown Shirt", "mild", "casual", 700.0, "brown", "Parx"),
        Item("Parx Men Blue Shirt", "mild", "casual", 800.0, "blue", "Parx"),
        Item("Puma Blue Shoe", "mild", "casual", 900.0, "blue", "Puma"),
    ]
    assert len(filter_items(items, colour="blue")) == 2
    assert len(filter_items(items, brand="parx")) == 2
    assert len(filter_items(items, colour="blue", brand="Puma")) == 1
    assert len(filter_items(items)) == 3


from src.ranking import load_raw_attributes  # noqa: E402


def test_brand_and_colour_come_from_raw_file():
    attrs = load_raw_attributes()
    assert attrs, "raw Myntra file should be present"
    items = load_items()
    checked = [i for i in items if i.name in attrs]
    assert len(checked) > 8000
    for i in checked[:200]:
        raw_brand, _ = attrs[i.name]
        if raw_brand:
            assert i.brand == raw_brand


from src.rates import FALLBACK_UZS_PER_INR, get_uzs_per_inr  # noqa: E402


def test_rate_falls_back_when_offline():
    rate, note = get_uzs_per_inr(url="http://127.0.0.1:9/none", timeout=1.0)
    assert rate == FALLBACK_UZS_PER_INR
    assert "fallback" in note


def test_live_rate_is_plausible():
    rate, note = get_uzs_per_inr()
    if "fallback" in note:
        pytest.skip("no network")
    assert 50 < rate < 300


from src.ranking import SIMULATED_PATH  # noqa: E402


def test_simulated_fields_present_and_in_range():
    assert SIMULATED_PATH.exists(), "run: python src/simulate.py"
    items = load_items()
    assert all(i.sizes for i in items)
    assert all(2.5 <= i.sim_rating <= 5.0 for i in items)


def test_size_filter_keeps_only_that_size():
    items = load_items()
    picked = filter_items(items, size="M")
    assert picked
    assert all("M" in i.sizes for i in picked)


from src.model import model_score_item_precomputed, precompute_probabilities  # noqa: E402


def test_precomputed_scores_match_per_item_scores():
    bundle = load_model()
    items = load_items()[:50]
    probs = precompute_probabilities(items, bundle)
    for item in items:
        slow, _ = model_score_item(item, "cold", "formal", 2000.0, bundle)
        fast, _ = model_score_item_precomputed(item, "cold", "formal", 2000.0, probs)
        assert abs(slow - fast) < 1e-9


def test_budget_filter_hides_items_over_budget():
    items = load_items()
    cheap = filter_items(items, max_price=1000.0)
    assert cheap
    assert all(i.price <= 1000.0 for i in cheap)
    assert len(cheap) < len(items)
