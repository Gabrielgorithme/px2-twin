# TWIN-DRYFIRE: FE colours follow the load in dry fire

## Cause
Two faults together, both in the FE stress view of a dry-fire answer:
1. **Page (`fe_stress.js pickSummary`)**: in a dry fire it picked the part's `dry_fire` field at *every* sample,
   cocking and latched included, not only after the release.
2. **Server (`fe_fields.py compute_fe_scales`)**: the dry-fire fields of the cams, tensioner, risers and rear limb
   holders are `scaling.mode: "none"` (elastic-plastic, or an elastic load pair baked at the event's loads). A
   mode-none field gets scale 1.0 at every sample, so it showed its baked peak for the whole cycle.

Not the same as TWIN-GAB4 item 4 (latch channel missing after the release, so the 1.0 fallback was used): here the
channel is present at every sample but the field was never scaled. GAB4's rest-colour entry (`_unloaded_entry`) is
reused for a dry-fire sample without the channel.

## Fix
- Page: in a dry fire with live scaling, loading phases (return to trigger pull, release) use the latched field, as
  a normal shot does (same loads). Launch and after-shot use the dry-fire field when it scales with the load (linear,
  or elastic mode none); for an elastic-plastic dry-fire field (baked u > valid_u_max: cams, tensioner) they use the
  linear shot field while its live scale is not past yield, and the baked dry-fire field only at the samples where
  the linear field passes yield. The baked mode and a case override are unchanged.
- Server: in a dry-fire payload, per-sample entries of a `dry_fire` mode-none field go through `_dry_fire_follow`:
  elastic field scaled live / ref on its channel (status `approximate`, warn badge); elastic-plastic field kept at
  1.0 (only shown past the linear field's yield); no live channel: rest colour. The `peak` entry is unchanged.

## Before / after
Default build p2_sized, dry fire EA 300 kN, n 241, ringdown on (`scratch/dry_table.py`, not committed). u is the
field's baked governing peak × the sample's scale (simulated loads, simulated FE fields). Before: the dry-fire field
at 1.0 for every sample.

| Sample | Phase | Ts (N) | clamp (N) | LeftCam u before → after | RiserLeft u before → after | Tensioner u before → after |
|---|---|---|---|---|---|---|
| 0 | brace (return) | 82 | 107 | 1.138 → **0.063** (latched) | 0.675 → **0.014** (latched) | 1.073 → **0.053** (latched) |
| 206 | latched | 488 | 657 | 1.138 → **0.375** (latched) | 0.675 → **0.052** (latched) | 1.073 → **0.312** (latched) |
| 220 | launch | 94 | 203 | 1.138 → **0.075** (shot) | 0.675 → **0.036** (dry, approx.) | 1.073 → **0.044** (shot) |
| 228 | after-shot, past brace | 1636 | 1781 | 1.138 → **1.138** (dry, plastic) | 0.675 → **0.317** (dry, approx.) | 1.073 → **0.775** (shot) |
| 231 | after-shot | 2303 | 2508 | 1.138 → **1.138** (dry, plastic) | 0.675 → **0.447** | 1.073 → **1.073** (dry, plastic) |
| 239 | after-shot peak | 3100 | 3384 | 1.138 → **1.138** (dry, plastic) | 0.675 → **0.603** | 1.073 → **1.073** (dry, plastic) |

The cam's linear shot field passes yield at Ts ≈ 1257 N (0.9907 × Ts / 1245 N), the tensioner's at ≈ 2111 N
(0.8668 × Ts / 1829.8 N); above that the elastic-plastic dry-fire field is the honest picture and stays at its baked
value. Other parts: retainers, holders and knobs already had linear dry-fire fields (now the latched field while
cocking, same u within 0.001); the rear limb holders scale like the riser; limbs stay per-state as in a normal shot
(latched field while cocked, dry-fire state after the release; before, 0.205 was shown while cocked instead of 0.992).

Check: `test_live_scaling_and_honesty_guards` (`px2_twin/web/3d/test_fe_tex.py`) gained one synthetic elastic
dry-fire field: its per-sample scale equals live Ts / ref and varies along the dry fire. No test loosened.

## Decisions
- **Elastic-plastic fields are not scaled down.** Scaling the cam's plastic dry-fire field (u 1.138 at 3443 N) by
  load would show u 0.54 at 1636 N where the elastic shot field says 1.30: a 2.4× underestimate. Alternatives: scale
  it anyway (rejected: wrong and discontinuous), show the linear past-yield extrapolation up to the dry-fire reference
  (rejected: at EA 300 the peak 3100 N never reaches the 3443 N reference, so the plastic field would never show, and
  the extrapolation reaches u 2.46). Chosen: linear shot field while valid, baked plastic field past its yield.
- **Elastic mode-none fields (riser, rear limb holders) scale on their channel, flagged approximate.** They are mode
  none because the bending pair and butt push do not scale together, not because of plasticity; one-channel scaling is
  the least wrong per-frame picture and is labelled so (warn badge), not passed off as exact.
- **Dry-fire only.** The normal-shot riser shot field (mode none, u 0.06) has the same held value; it is outside this
  task (look lock) and listed as an idea.
- **Browser self-test failure before audit (attempt 1) was a timing flag, not this change.** The only gating false
  flag was `dmesh.sample_ratio_ok` (FE-on / FE-off sample-step time <= 1.15, measured in one run on a shared PC); the
  check steps a normal shot, where none of this task's code runs (`pickSummary`'s new branch needs a dry-fire payload,
  the server change needs `shot.mode == "dry_fire"`). Re-run unchanged on 12-11 22:18: ratio 1.106 (703 / 778 ms per
  step), `test_fe_tex_browser_selftest` passes. Code and check left as they are; no threshold touched.
- **Merge rework (12-12): the failure was the harness's build timeout, not this change.** `test_fe_tex_browser_selftest`
  timed out in `headless_dump` waiting for p2_sized to warm: any code change starts the build cache cold, a cold
  p2_sized takes about 1100 s on this PC and the browser test waits 600 s. Fixed in the orchestrator (a7f23a75: the
  suite pre-warms p2_sized and p2_pick before the shards). No code or test changed here; no cold build run.
