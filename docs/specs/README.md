# Source specs — provenance

The upstream design artifacts the repo's `.md` docs derive from. They were authored
outside the repo (in the Krey design sessions / the claude.ai Project) and are committed
here so a reader can trace a decision back to where it was reasoned, not just where it
landed.

**The `.md` docs are canonical.** These HTML specs are the *source*, captured at a point
in time; where an `.md` doc and a spec disagree, the `.md` (and the code) win — they are
the living form. Do not edit these to change a decision; change the `.md`/code and, if the
decision itself moved, note it in [`../DECISIONS.md`](../DECISIONS.md).

| File | What it is | Derived into |
|---|---|---|
| `avatar_subproject_spec.html` | The avatar sub-project spec — §2 render fork (generative B vs 3D A), the two-service split, the §6 eligibility cascade, the §10 two-regime privacy + jurisdiction age policy, build sequence. | `render_approaches.md`, `scope_bakeins.md`, `privacy_consent.md`, `app/eligibility.py`, `app/cascade.py` |
| `token_economy_barrier.html` | The habit/value pricing framework — three seams, the two barriers, the four fixes, the audit of the token map. | `DOCTRINE.md`, `app/entitlements.py` |
| `analytics_spec.html` | The analytics instrumentation spec — the event spine, funnel, and `gpu_seconds` cost events. | `scope_bakeins.md` (bake-in 1), the analytics layer in `app/` |
| `master_spec_backend_handoff.html` | The M1 master spec / backend handoff — data model, guardrail cross-check (§7), render_jobs (§8b), invariants. | `scope_bakeins.md`, the Service A contracts |
| `reference_architecture.html` | The reference architecture — systems, on-device vs cloud split, the GPU-cost reasoning. | `render_approaches.md`, `render_benchmark_plan.md`, `DOCTRINE.md` benchmark section |

Not yet committed (live only in the claude.ai Project; add here when exported): the
**B2B in-store spec** (cited by `scope_bakeins.md`). Pull it in for full provenance when
it's available — don't reconstruct it from memory.
