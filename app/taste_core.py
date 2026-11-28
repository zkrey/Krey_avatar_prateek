"""
Taste-probe core — the closet sandbox's "learn taste from choices, not text" engine.

The closet (Railway sandbox, a blackbox paint-test before anything touches the M1/M2 app)
shows users garment IMAGES in forced pairs (A vs B) and reads their taste from which they
pick — no questionnaire. This module is the pure, deterministic heart (stdlib only, mirrors
app/measure_core.py and bench/bench_core.py), so the whole taste math is unit-testable with
no network, no DB, no GPU.

The read, in one idea: a garment is a bundle of TAGS across a few axes (aesthetic, formality,
region, colour family). When A is picked over B, that's a revealed preference ONLY on the axes
where A and B DIFFER — picking a minimal tee over a street hoodie says something about
aesthetic, nothing about a region they happened to share. Tally those contested wins per axis
-> a taste distribution + a headline persona. Same paired-comparison logic a ranking would use,
pointed at taste instead of fit.
"""
from __future__ import annotations
from collections import defaultdict
from typing import Mapping, Sequence, Optional
import colorsys

AXES = ("aesthetic", "formality", "region")

# category -> taste tags. The one hand-maintained table; everything else derives from it + colour.
# Kept small on purpose (sandbox): five aesthetics, three formalities, two regions.
_CATEGORY_TAGS: dict[str, dict] = {
    "tee":       {"aesthetic": "minimal", "formality": "casual", "region": "western"},
    "tank":      {"aesthetic": "minimal", "formality": "casual", "region": "western"},
    "shirt":     {"aesthetic": "classic", "formality": "smart",  "region": "western"},
    "oxford":    {"aesthetic": "classic", "formality": "smart",  "region": "western"},
    "hoodie":    {"aesthetic": "street",  "formality": "casual", "region": "western"},
    "jeans":     {"aesthetic": "street",  "formality": "casual", "region": "western"},
    "trousers":  {"aesthetic": "classic", "formality": "smart",  "region": "western"},
    "chinos":    {"aesthetic": "classic", "formality": "smart",  "region": "western"},
    "skirt":     {"aesthetic": "classic", "formality": "smart",  "region": "western"},
    "top":       {"aesthetic": "bold",    "formality": "casual", "region": "western"},
    "crop top":  {"aesthetic": "bold",    "formality": "casual", "region": "western"},
    "dress":     {"aesthetic": "bold",    "formality": "dressy", "region": "western"},
    "jumpsuit":  {"aesthetic": "bold",    "formality": "smart",  "region": "western"},
    "kurta":     {"aesthetic": "ethnic",  "formality": "smart",  "region": "indian"},
    "anarkali":  {"aesthetic": "ethnic",  "formality": "dressy", "region": "indian"},
    "saree":     {"aesthetic": "ethnic",  "formality": "dressy", "region": "indian"},
    "lehenga":   {"aesthetic": "ethnic",  "formality": "dressy", "region": "indian"},
    "jutti":     {"aesthetic": "ethnic",  "formality": "smart",  "region": "indian"},
}
_DEFAULT_TAGS = {"aesthetic": "classic", "formality": "casual", "region": "western"}

# Headline persona from the dominant (aesthetic, region) — echoes the app prototype's vibe names.
_PERSONA = {
    ("minimal", "western"): "Minimalist",   ("minimal", "indian"): "Quiet Desi",
    ("street",  "western"): "Streetwear",   ("street",  "indian"): "Desi Street",
    ("classic", "western"): "Old Money",    ("classic", "indian"): "Refined Fusion",
    ("bold",    "western"): "Statement",    ("bold",    "indian"): "Bold Desi",
    ("ethnic",  "western"): "Indo-Western", ("ethnic",  "indian"): "Desi Fusion",
}


def colour_family(hex_colour: Optional[str]) -> str:
    """Coarse colour bucket from a #rrggbb string — neutral / dark / earthy / bright / pastel.
    Pure; unknown/None -> 'neutral' so a garment with no colour never breaks a pair."""
    if not hex_colour:
        return "neutral"
    s = hex_colour.lstrip("#")
    if len(s) != 6:
        return "neutral"
    try:
        r, g, b = (int(s[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    except ValueError:
        return "neutral"
    h, l, sat = colorsys.rgb_to_hls(r, g, b)
    if sat < 0.18:
        return "dark" if l < 0.35 else "neutral"
    if l < 0.30:
        return "dark"
    hue = h * 360.0
    if 20 <= hue <= 70 and l < 0.70 and sat < 0.60:   # browns / olives / beiges (not neon/gold)
        return "earthy"
    if l > 0.72 and sat < 0.55:               # washed-out = pastel
        return "pastel"
    return "bright"


def tag_garment(g: Mapping) -> dict:
    """Taste tags for one catalog garment ({category, color, ...}). Adds colour family to the
    category's axis tags. Pure — the tested seam between the catalog and the taste maths."""
    cat = str(g.get("category", "")).strip().lower()
    tags = dict(_CATEGORY_TAGS.get(cat, _DEFAULT_TAGS))
    tags["colour"] = colour_family(g.get("color"))
    return tags


def _differs(a: Mapping, b: Mapping, axis: str) -> bool:
    return a.get(axis) is not None and a.get(axis) != b.get(axis)


def contrast(a: Mapping, b: Mapping) -> list[str]:
    """Axes (incl. colour) on which two garments' tags differ — the axes a pick between them
    would actually inform. More contrast = a more informative pair."""
    return [ax for ax in (*AXES, "colour") if _differs(tag_garment(a), tag_garment(b), ax)]


def make_pairs(garments: Sequence[Mapping], n: int = 12, seed: int = 0) -> list[tuple]:
    """Build up to `n` forced-choice pairs, each WITHIN a cloth_type (tops vs tops is a fair
    ask) and contrasting on >=1 taste axis (an uninformative A-vs-A' pair is skipped). Pairs are
    ordered most-contrasting first so a short probe still separates the big axes. Deterministic
    for a given seed so a session can be replayed. Returns (garment_a, garment_b) tuples."""
    import random
    rng = random.Random(seed)
    by_type: dict = defaultdict(list)
    for g in garments:
        by_type[g.get("cloth_type", "?")].append(g)

    cand: list[tuple] = []
    for group in by_type.values():
        gs = list(group)
        rng.shuffle(gs)
        for i in range(len(gs)):
            for j in range(i + 1, len(gs)):
                c = contrast(gs[i], gs[j])
                if c:
                    cand.append((len(c), rng.random(), gs[i], gs[j]))
    cand.sort(key=lambda x: (-x[0], x[1]))          # most contrast first, random tiebreak
    return [(a, b) for _, _, a, b in cand[:n]]


def score_choices(choices: Sequence[Mapping]) -> dict:
    """
    Fold forced-choice picks into a taste read. Each choice is
        {"winner": <garment>, "loser": <garment>}
    and contributes to an axis ONLY where winner and loser differ on it — a contested win.
    Per axis: the tag distribution over contested wins, the leading tag, and a margin (lead over
    the runner-up) that stands in for confidence. Never invents a signal for an axis never
    contested (it's omitted). Pure; mirrors capture_core's weighted-tally shape.
    """
    wins: dict = {ax: defaultdict(float) for ax in (*AXES, "colour")}
    contested: dict = {ax: 0 for ax in (*AXES, "colour")}
    for ch in choices:
        w, l = tag_garment(ch["winner"]), tag_garment(ch["loser"])
        for ax in (*AXES, "colour"):
            if _differs(w, l, ax):
                wins[ax][w[ax]] += 1.0
                contested[ax] += 1

    axes_out: dict = {}
    for ax in (*AXES, "colour"):
        total = contested[ax]
        if not total:
            continue
        dist = {k: round(v / total, 3) for k, v in sorted(wins[ax].items(), key=lambda x: -x[1])}
        leader = next(iter(dist))
        runner = list(dist.values())[1] if len(dist) > 1 else 0.0
        axes_out[ax] = {"top": leader, "margin": round(dist[leader] - runner, 3),
                        "distribution": dist, "n": total}

    aesthetic = axes_out.get("aesthetic", {}).get("top")
    region = axes_out.get("region", {}).get("top", "western")
    persona = _PERSONA.get((aesthetic, region)) if aesthetic else None
    # Overall confidence: mean per-axis margin, scaled by how much of the probe was decisive.
    margins = [v["margin"] for v in axes_out.values()]
    decided = sum(1 for c in choices if c.get("winner") and c.get("loser"))
    conf = round((sum(margins) / len(margins) if margins else 0.0) * min(1.0, decided / 8.0), 3)

    return {
        "persona": persona,
        "axes": axes_out,
        "n_choices": decided,
        "confidence": conf,
        "surfaced_to_user": True,   # unlike the private fit sensitivities, the taste read is the payoff
    }
