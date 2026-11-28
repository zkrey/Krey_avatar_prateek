"""
Deterministic verification of the taste-probe core — tagging, colour buckets, pair contrast,
pair generation, and the paired-comparison scoring. No network, no DB, no image, no GPU.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app import taste_core as tc


def _g(gid, cloth_type, category, color=None):
    return {"garment_id": gid, "name": gid, "cloth_type": cloth_type,
            "category": category, "color": color, "image_url": None}


# ---- colour buckets -------------------------------------------------------------------
def test_colour_family_buckets():
    assert tc.colour_family("#000000") == "dark"
    assert tc.colour_family("#efeee8") == "neutral"       # near-white, low saturation
    assert tc.colour_family("#6b6a3a") == "earthy"        # olive
    assert tc.colour_family(None) == "neutral"
    assert tc.colour_family("bad") == "neutral"


# ---- tagging --------------------------------------------------------------------------
def test_tag_garment_maps_category_and_colour():
    t = tc.tag_garment(_g("x", "upper", "kurta", "#6b6a3a"))
    assert t["aesthetic"] == "ethnic" and t["region"] == "indian" and t["formality"] == "smart"
    assert t["colour"] == "earthy"


def test_unknown_category_falls_back_not_crashes():
    t = tc.tag_garment(_g("x", "upper", "space-suit"))
    assert t["aesthetic"] == "classic" and t["region"] == "western"   # default tags


# ---- contrast -------------------------------------------------------------------------
def test_contrast_lists_only_differing_axes():
    tee = _g("a", "upper", "tee", "#efeee8")        # minimal/casual/western/neutral
    kurta = _g("b", "upper", "kurta", "#6b6a3a")    # ethnic/smart/indian/earthy
    c = tc.contrast(tee, kurta)
    assert set(c) == {"aesthetic", "formality", "region", "colour"}
    # two near-identical tees contrast on nothing
    assert tc.contrast(tee, _g("c", "upper", "tank", "#efeee8")) == []   # both minimal/casual/western/neutral


# ---- pair generation ------------------------------------------------------------------
def test_make_pairs_within_type_and_contrasting_and_deterministic():
    gs = [_g("s01", "upper", "tee", "#efeee8"), _g("s04", "upper", "kurta", "#6b6a3a"),
          _g("s12", "upper", "hoodie", "#8a8d93"), _g("s06", "lower", "trousers", "#cbb894"),
          _g("s07", "lower", "jeans", "#33415c")]
    pairs = tc.make_pairs(gs, n=10, seed=1)
    for a, b in pairs:
        assert a["cloth_type"] == b["cloth_type"]       # fair: compare like with like
        assert tc.contrast(a, b)                         # never an uninformative pair
    assert pairs == tc.make_pairs(gs, n=10, seed=1)      # deterministic for a seed


# ---- scoring --------------------------------------------------------------------------
def test_score_reads_dominant_taste_only_on_contested_axes():
    tee = _g("a", "upper", "tee", "#efeee8")        # minimal/casual/western
    hoodie = _g("b", "upper", "hoodie", "#222228")  # street/casual/western
    # pick minimal over street three times; formality & region never contested here
    choices = [{"winner": tee, "loser": hoodie}] * 3
    read = tc.score_choices(choices)
    assert read["axes"]["aesthetic"]["top"] == "minimal"
    assert read["axes"]["aesthetic"]["distribution"]["minimal"] == 1.0
    assert "formality" not in read["axes"]          # both casual -> never contested -> omitted
    assert read["persona"] == "Minimalist"
    assert read["n_choices"] == 3


def test_score_empty_is_safe():
    read = tc.score_choices([])
    assert read["axes"] == {} and read["persona"] is None and read["confidence"] == 0.0


def test_confidence_rises_with_decisive_volume():
    tee = _g("a", "upper", "tee", "#efeee8")
    kurta = _g("b", "upper", "kurta", "#6b6a3a")
    few = tc.score_choices([{"winner": tee, "loser": kurta}] * 2)
    many = tc.score_choices([{"winner": tee, "loser": kurta}] * 10)
    assert many["confidence"] > few["confidence"]
