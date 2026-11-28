# Privacy & consent — two regimes, retention, and the consent copy

The requirement set for how Krey captures, keeps, and re-uses a user's photos. The code
already enforces the hard gate (`app/eligibility.py` — account + verified DOB, the
jurisdiction-keyed age policy, the §6 cascade). This doc records the *consent and
retention* requirements that sit around that gate — the part that is product + counsel,
not only code. Source: avatar sub-project spec §10 (`docs/specs/avatar_subproject_spec.html`).

> **Not legal advice.** The *requirements* are recorded here so they are not lost; the
> *wording* of any consent notice is a counsel item. Flagged inline as **[counsel]**.

## Two regimes — decided by consent + purpose, not file type

The same photo is treated differently depending on *why* the user gave it. This is the
line data-protection law (DPDP included) actually turns on, and it dissolves the apparent
conflict between "photos must not sit on a server" and a cloud pipeline.

### 1 · Scan-a-fit — zero-retention, on-device only
A garment scanned in the wild (a shop, a friend's outfit) is an **incidental** capture —
the user never signed up to hand over that frame, and bystanders / location are in it.
- Segmentation runs **on-device**; **only the garment vector leaves**.
- The source frame is **never written to phone storage and never touches the server**.
- Nothing to store because nothing was consented for storage — the strict invariant,
  honored literally.
- **Status:** unbuilt, unowned, a separate future workstream — *not* derived from the twin
  build (its own on-device model). See `scope_bakeins.md` (scan-a-product). Never let it
  "temporarily" send frames to a server.

### 2 · Twin / VTO — consented, stored, purpose-bound
A user who **voluntarily** uploads photos to build their avatar has consented to exactly
that. Photos **go to the server and are retained**, because retention has downstream
purpose: fit-scoring, render quality, and the generative→3D graduation over time. This is
where all of Service A lives, and the flow is *meant* to reach the server.

Because this regime stores biometric-grade data long-term, three things are **hard
constraints**, not good practice:

1. **Consent must name the retention and the 3D use, specifically. [counsel]**
   "Build my avatar" is not consent to "retain my body photos to train a future 3D model."
   DPDP is purpose-bound: the notice must state photos are stored, for fit / render /
   quality, **and** that they help build a future enhanced twin — consent to the roadmap,
   captured **at upload**, or the corpus can't lawfully fund Path A (3D) later.
2. **The 3D graduation is its own consent gate, not silent reuse. [counsel]**
   Repurposing stored photos to train Path A is a new purpose. Cleanest: the **premium-tier
   upgrade is the re-consent moment** — "use my photos to build my 3D twin" — so the status
   upgrade and the data-use upgrade are one tap.
3. **Minors' photos never enter the retained store.**
   A stored, long-lived face + body corpus is the most sensitive thing Krey holds — this is
   why adults-only-in-practice holds. `cBehav=false` is not enough; minor captures must not
   persist for training at all. Enforced upstream of retention, consistent with the code's
   `minors_allowed_with_consent: False` for India (below).

**Inputs vs outputs — don't conflate.** Derive-and-discard governs *raw captures* under
consented retention windows (Service A emits the compact `body_models` as the durable
artifact). A *render output* (the user wearing a garment) is a **user artifact** — content
they chose to create and keep, under retention / consent — categorically different from
hoarding raw captures.

## Jurisdiction-keyed age policy (as built)

`app/eligibility.py` resolves the minor rule from `POLICY[jurisdiction]`, populated for
India only in M1 (`M1_JURISDICTION = "IN"`); every other jurisdiction **default-denies**.
The India row **blocks minors even with verifiable parental consent**
(`minors_allowed_with_consent: False`) — DPDP §9 would *permit* consent, but constraint 3
above (no persistence of minor captures) is stricter, and the stricter rule wins. Real
country-detection (billing / SIM / declared residence) and additional policy rows are a
post-launch, **[counsel]**-gated workstream; the code is shaped to hold whatever counsel
decides, it does not decide the law.

## NIFT — a post-launch data partner, not an early dependency

The M1 launch build needs **almost no data**: pretrained keypoints + deterministic colour
+ confidence-gated confirm work out of the box (see `skin_data_plan.md`, `body_data_plan.md`).
Calibration data **accrues after launch**, in this order:

1. consented user photos (the accumulating engine),
2. social-media access (on-device album; own posts),
3. **NIFT** — a consented data-and-validation partner.

**NIFT consent realistically lands at or after launch**, so it is *not* an early
dependency — do not gate the build or pre-launch threshold calibration on it. Pre-launch,
calibrate on the best consented set available (pilot / synthetic); tighten on real users +
NIFT post-launch. The same accumulation that sharpens the M1 twin is what later unlocks
Path A (3D) — so the data gathered to improve B pays for A.

**Bias caveat (carried from the cascade):** an over-aggressive quality gate is a
discrimination vector. Calibrate thresholds on an Indian set; keep the fail path gentle
retake-coaching, never a wall, except genuine safety blocks. See `recognition_thresholds.md`.
