# Decisions — index

One entry point for every locked product/architecture decision, pointing to where it is
authoritative. **This is an index, not the source of truth** — the linked doc or code
wins. When a decision changes, change the doc/code first, then update the one-line pointer
here. Don't re-argue a decision in this file.

_Compiled 2026-11-28. "Where" is the authoritative home. Most entries were recorded in the
source docs dated 2026-08-26 (`backend_status.md`); entries marked **(2026-11-28)** were
recorded with this index._

## Render & fit

| Decision | Why (one line) | Where |
|---|---|---|
| **M1 render = generative (Path B)** + rule fit-score | A per-garment 3D asset doesn't scale to open inventory; generative uses photos already held | `render_approaches.md`, `specs/avatar_subproject_spec.html` §2 |
| **3D / Blender (Path A) → M2 premium**, gated on M1 fit-score ~85% + fast on-phone render | Complementary fit-truth tier, not the M1 engine; avoids UX collapse | `scope_bakeins.md` (Sohan reconciliation), `backend_status.md` |
| **Fit-score decoupled from the render** (rule engine, no GPU) | "Does it fit?" is the free habit; it must not be bundled behind a paid render | `specs/avatar_subproject_spec.html` §5, `scope_bakeins.md` |
| **Fit = measurement × preference** (fitted/true/relaxed/oversized, per garment) | Users wear a size by taste, not just measurement; enables outfit combos + size-up/down | `scope_bakeins.md`, `app/config/fit.json` |
| **Fit contract is method-agnostic** (`method:"rule-fit-v0"` → future `mesh-fit-v1`) | A later 3D engine slots behind the same interface without caller changes | `scope_bakeins.md` (fit-score contract note) |
| **Two accuracy axes:** twin likeness ~85% OK, product fit must be exact | A recognisable twin is fine; a misfit is not (unless the user asked) | `backend_status.md`, `recognition_thresholds.md` |

## Privacy & consent

| Decision | Why (one line) | Where |
|---|---|---|
| **Two privacy regimes** — scan-a-fit zero-retention vs twin/VTO consented-retained | Consent + purpose, not file type, decides how a photo is treated | `privacy_consent.md`, `scope_bakeins.md` #2 |
| **Consent must name retention + the future 3D use** **(2026-11-28)** | DPDP is purpose-bound; "build my avatar" ≠ consent to retain + train 3D | `privacy_consent.md` **[counsel]** |
| **Premium upgrade = the 3D re-consent gate** **(2026-11-28)** | Re-using stored photos for Path A is a new purpose; the upgrade tap carries the consent | `privacy_consent.md` **[counsel]** |
| **Minor captures never persist** in the retained store | A long-lived face+body corpus is the most sensitive data Krey holds | `privacy_consent.md`, `app/eligibility.py` |
| **Jurisdiction-keyed age policy** — IN-only M1, minors blocked even with consent, default-deny others | Product no-persistence rule is stricter than DPDP's floor; the stricter wins | `app/eligibility.py` (`POLICY`, `M1_JURISDICTION`) |
| **NIFT = post-launch data partner, not an early dependency** **(2026-11-28)** | Launch needs ~no data; calibration accrues after launch (users → social → NIFT) | `privacy_consent.md` |

## The gate

| Decision | Why (one line) | Where |
|---|---|---|
| **One `canRender` chokepoint** (account+DOB → jurisdiction → cascade → funds) | Per-feature checks are how the guest leak happened; one wall, never scattered | `app/eligibility.py` |
| **§6 input cascade** — cheapest-first (device → CPU → GPU), reuses slice confidence | Make the input earn the render; GPU is 94–98% of the bill, so junk dies cheap | `app/cascade.py`, `app/config/cascade.json` |
| **Fail path = gentle retake-coaching** (except genuine safety); **underage → review**, never auto-block | Over-aggressive gating is a discrimination vector; face-age is unreliable | `app/cascade.py`, `recognition_thresholds.md` |
| **Capture-token anti-spam** — grants held, resolved by the cascade (garbage earns 0) | The token ladder must not reward junk uploads | `app/capture_tokens.py` |

## Token economy

| Decision | Why (one line) | Where |
|---|---|---|
| **The Habit Line** — free = habit (fit answer, try-on, twin, browse); paid = value on top | Charging for the habit taxes the behaviour the flywheel needs; the habit is the asset | `DOCTRINE.md`, `app/entitlements.py` |
| **No-moving-up rule** (hard) — a habit item is never moved behind the wall to convert | Breaks the habit and starves the data engine; `classify_feature` defaults unknown → free | `DOCTRINE.md`, `tests/test_entitlements.py` |
| **Two barriers** — Free→Metered at the creation line; Metered→Pass at the proactive line | Meter produced renders; reserve the pass for Krey doing unasked work | `DOCTRINE.md`, `specs/token_economy_barrier.html` |
| **Four fixes** — fit-score standalone free · save/skip/wear-log free forever · own-wardrobe tripwire · scan-a-fit = COST not LAZYCOST | Close the habit/value mis-files in the token map | `DOCTRINE.md` |
| **Permeable wall / token pass** — cash buys tokens or the pass; ₹999/yr = cash shortcut to the same pass | No hard cash-only door; grind, promote, or pay all cross | `DOCTRINE.md` |
| **Pass is a resetting cap, not truly unlimited**; allowance + period are open loops | ~₹1.6/render ⇒ ₹999 covers ~1.7 renders/day; truly-unlimited loses money on heavy users | `DOCTRINE.md` (benchmark section) |
| **Token numbers are samples**, env-overridable, finalised at Slice-4 benchmark | Real values settle against measured per-render GPU cost + the free-tier subsidy | `DOCTRINE.md`, `token_map()` / `earn_map()` |

## Data, models & capture

| Decision | Why (one line) | Where |
|---|---|---|
| **First GPU benchmark** — IDM-VTON ≈16.6 GPU-s ⇒ ~₹1.6/render (directional, n=1) | Grounds ₹999 and the pass cap; render caching is the biggest cost lever | `DOCTRINE.md`, `render_benchmark_plan.md`, `bench/` |
| **Skin tone is deterministic** (CIELAB → Monk via CIEDE2000, continuous tone) | No training; needs validation/calibration, not a model | `app/monk.py`, `skin_data_plan.md` |
| **Robust aggregation over per-frame white balance** | Measured: WB increased spread on skin crops; MAD-rejecting outlier frames halved it | `scope_bakeins.md` (skin section), `app/whitebalance.py` (kept, not wired) |
| **Capture = identity (pooled, stable) vs appearance (recency-weighted via EXIF)**; owner-only retention | Salvage messy multi-face sets; keep the twin current; discard non-owners | `scope_bakeins.md` (capture session) |
| **Hair texture is the one train-worthy slice** (single-label classifier); post-M1 polish | Colour/eye are deterministic; texture closes the last recognition gap (90→100%) | `hair_texture_plan.md`, `train/` |
| **Licence gates** — InsightFace `buffalo_l` (research-only) · SMPL-X (commercial) · YOLO AGPL (prefer YOLOX/RT-DETR) | Swap to licence-cleared models before commercial launch | `scope_bakeins.md` (licence flags) |

## Process & forward scope

| Decision | Why (one line) | Where |
|---|---|---|
| **Analytics is a Phase-1 dependency** ("the gates are the events"); guest→user stitch; `gpu_seconds` on renders | Not a backfill; the funnel + cost validation depend on it from day one | `scope_bakeins.md` (bake-in 1), `specs/analytics_spec.html` |
| **Twin is the B2B product** — same engine as magic-mirror / retailer SDK | B2B is distribution, not new R&D, if boundaries stay clean | `scope_bakeins.md` |
| **Garment input is source-agnostic** (`catalog \| wardrobe \| scan \| B2B`) | Scan-a-product and B2B catalogs slot in without new plumbing | `scope_bakeins.md` (bake-in 3) |
| **`main` is the single source of truth**; `type/scope-detail` branches; no parallel canonical branches | One line of history; a prior four-branch split caused duplication | `BRANCHING_SOP.md`, `CONTRIBUTING.md` |
