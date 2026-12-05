# TWIN-RING: the shot's aftermath simulated further in time, and shown on the timeline

Frame B, mm, N, MPa, ms. Twin build `p2_pick`, string EA 300 kN unless stated. Everything is `simulated` on `assumed`
inputs (masses, string EA, damping, rail friction, limb E 35 GPa). Nothing here is measured.

## Plain summary (for Gabriel)

- The twin now plays what happens after the bolt leaves: limbs, cams, string and cables ringing down. With a bolt
  the bow and string settle in about 125-135 ms (5 % of their first swing); the string's second hit after the
  bolt has gone (the nock bouncing back) is 0.92-1.07 times the shot's own peak, below what every part was sized for.
- The dry fire cannot be followed that far: 0.22 ms after the string passes its rest position the limbs have gone
  6 mm past where the model has any geometry, so the run stops there.
- But in those 0.22 ms the string keeps loading: about 1.7 kN on each string half, 1.94 times the dry-fire load the
  cams were sized for. On that number the cam's string post, its cable boss and the Tensioner ear would bend
  permanently in a dry fire, even with the nominal string. The geometry it rests on is extrapolated, so it needs
  checking before anything is changed. Your decision (12-05, option a): nothing is resized; this stays an **open
  finding** until task **DRY-PAST** rebuilds the past-brace geometry and re-runs the dry fire. In the twin every
  dry-fire ring-down sample is flagged "extrapolated geometry, open finding (DRY-PAST)".

## 1. What the twin showed after the shot before this task

| setting | launch | after_shot | channels per sample |
|---|---|---|---|
| 250 gr (timeline bolt) | 162 samples, t 0 to 8.0795 ms (the bolt's last separation) | 9 samples, 8.0795 to 8.4965 ms (t_end, BAL-03's stop rule: the bow turned back by the string), 50 us apart | time, nock and bolt pose, bolt and nock speed, Tp, Ts, beta, cam angle and axle, limb-tip angle, limb shapes, tangent points, axle (pin) and tip-on-limb loads, limb stress and strain |
| dry fire | 129 samples to 6.360 ms (last record before the brace crossing at 6.3658 ms) | **not simulated** (placeholder, held values) | same, no bolt |

Code: `cycle_adapters.py` "Ring-down past t_end is not simulated"; shot_dynamics stops a dry fire at the brace crossing.

## 2. The run past BAL-03's end

**Model.** `px2_twin/sims/shot_dynamics/ringdown.py`. The same shot run again with BAL-11's module
(`losses.simulate_losses`) with every BAL-11 term off, which is BAL-03's equations (`test_losses.py`), on BAL-11's
ring-down stretch table (computed everywhere to 150 mm forward of brace, mask kept). Up to BAL-03's end it is BAL-03's
own run: over every BAL-03 timeline sample the largest difference is 0.10 N on Tp, 0.0001 mm on beta, 0.0002 mm on the
nock (250 gr; 0.67 N at 154 gr; 0.05 N in dry fire). Only the samples after BAL-03's audited end are new.

**Settle criterion (stated).** Settled when the limb tip (cam axle displacement from its brace position) and the nock
(displacement from brace) each stay below **5 % of their first swing** after the exit (bolt departure, or the dry
fire's brace crossing) for **20 ms**. **Valid end:** the run stops earlier if the state leaves the stretch table
(beta below -6 mm, where even the linear past-brace poses end; nock more than 150 mm forward), enters a cell where
the wrap routine found no length, or the energy residual leaves 0.1 % of E (BAL-11's guards, applied from the exit
on). Cap 200 ms after BAL-03's end.

| case (EA 300) | BAL-03 audited end | run end | which came first, and why | first swing tip / nock | at the end, fraction of first swing tip / nock | residual |
|---|---|---|---|---|---|---|
| 154 gr | 7.825 | 154.78 | **settled at 134.8 ms**: no guard trips; the nock, bouncing on a slack string, is last to settle (the bow is quiet much earlier) | 9.14 / 66.24 mm | 0.004 / 0.050 | 0.09 mJ |
| 250 gr | 8.496 | 145.24 | **settled at 125.2 ms** (bow below 5 % from 53 ms) | 5.34 / 36.63 mm | 0.004 / 0.050 | 0.07 mJ |
| 400 gr | 11.871 | 152.39 | **settled at 132.4 ms** | 2.69 / 28.88 mm | 0.007 / 0.050 | 0.01 mJ |
| dry fire | 6.366 (brace crossing) | **6.588** | **model's valid end first**: the string is still stopping the bow and beta passes -6 mm, the end of the stretch table and of the past-brace poses, 0.22 ms after the crossing; the bow has not even turned back | - | - | 0.12 mJ |

Tolerance 15.07 mJ (0.1 % of E 15.07 J). Samples: 50 us for 2 ms past the end, then 200 us (250 gr: 715 new samples).

**Sensitivity (each input once).**
- Time step 0.25 us instead of 0.5: 250 gr settles at 142.1 ms instead of 125.2 (+13 %); the peaks after the end
  move by under 0.1 N, the first swings by under 0.01 mm. Exploratory runs at 1 and 2 us gave 75 and 95 ms. **The
  settle time is the weak number** (band 75-142 ms): the late motion is a nock bouncing on a string that goes slack
  and taut, sensitive to small changes. The dry fire is unchanged at 0.25 us (end 6.588 ms, Tp 1676.0 N).
- String EA (assumed band 75 / 1200 kN): 154 gr at EA 1200 is not settled at the 200 ms cap (nock still at 7.5 % of
  its first swing); at EA 75 the state leaves the stretch table at 7.57 ms, before BAL-03's own end (8.13 ms), so there
  is no new window. Dry fire EA 1200: not settled at the cap (nock 10 %); EA 75: valid end at 6.593 ms.
- Losses left out (limb modes, hysteresis, axle friction, air) would all damp the ringing: within this model the
  settle times are upper estimates.

## 3. In the payload, the timeline, the 3D view and the sections

- `POST /api/twin/timeline` takes `"ringdown": true` (default false: every answer as before, byte for byte). The
  answer then has the segment **`after_shot.ring_down`** (`time_s`, simulated, source shot_dynamics) at the end of the
  cycle; in a dry fire it replaces the unsimulated after_shot placeholder. Its description states the audited end, the
  run end, the reason and the settle time. `shot.ringdown` carries the whole summary (criterion, reason, first swings,
  end amplitudes, peaks after the end, residual, seam).
- Every ring-down sample is marked: scalar **`past_audited_end: true`** (its source names BAL-03's audited end), a
  note "past BAL-03's audited end ... simulated, not audited", values still `simulated` (never "validated"). BAL-03's
  own samples are not marked. The bolt is not drawn there (free flight off the crossbow; `missing` says so).
- The segment takes its u from after_shot's own span only (`RING_SHARE` 0.8 of its 0.05 with a bolt, all of it in a dry
  fire), so every sample before it keeps its u and its values: at n 241 about 10 ring-down samples; the native answer
  (`n: null`, the workstation's sections and plots) carries them all. Contract kept at 1.2.0
  (no schema field; segment and scalar only on request), documented in `docs/core/cycle_contract.md`.
- **Extrapolated geometry marked** (Gabriel 12-05): a ring-down sample whose bow sits past the past-brace poses
  BAL-03.1 audited (beta below -1.6 mm) carries scalar **`extrapolated_geometry: true`** (its source gives the beta)
  and a note. Every dry-fire ring-down sample has it (beta -3.06 to -5.9 mm), plus the open-finding note naming
  DRY-PAST, also in the segment's description and in `shot.ringdown.open_finding` (null with a bolt). The shot clock
  shows "extrapolated geometry, open finding (DRY-PAST)". Ring-down cache version 1.1.0 so no stale answer is served.
- Viewer: the 3D view, the shot mode and the workstation (sections and time plots) ask for the ring-down; the shot
  clock shows "ring-down, past BAL-03's audited end: simulated, not audited" on those samples; the workstation's
  phase strip labels the band "ring-down".

## 4. Loads after BAL-03's end against what the parts were sized for

Peaks over every 10 us record after the audited end (`docs/twin/TWIN-RING/ring_study.json`). Stress = AS-SIZE's
stress for that case (its section 2 table) times (new load / the same run's BAL-03 peak), linear (assumed).

| case | load after the end (N), x the case's own BAL-03 peak | result |
|---|---|---|
| 154 gr | Tp 613, Ts 1209, axle 1592, clamp 1324 (0.92x) at 16-17 ms (the nock's rebound hit) | below sizing; cam post root 347 MPa, margin 1.45 (sized 1.33) |
| 250 gr | Tp 417, Ts 827, axle 1088, clamp 909 (0.95x) | below sizing |
| 400 gr | Tp 282, Ts 575, axle 756, clamp 642 (**1.066x** its own peak) | above the 400 gr case's own peak, far below the 154 gr loads that size the parts: lowest margin 3.14 (cam post root) |
| 154 gr, EA 1200 | Tp 697.5 (1.044x the 154 gr EA 300 peak the parts were sized on) | cam post root 394 MPa, **margin 1.28** (sized 1.33): passes |
| **dry fire, EA 300** | **Tp 1676, Ts 3302, axle 4350, clamp 3606 (1.94x)** at 6.56-6.57 ms, beta -5.9 mm | **fails** (below); **open finding, DRY-PAST** |
| dry fire, EA 75 | Tp 439, Ts 884 (1.22x its own crossing value, 0.51x the EA 300 sizing load) | passes |
| dry fire, EA 1200 | Tp 3539, Ts 6890 (1.83x) | AS-SIZE already fails here (capability EA 320); now worse |

**Dry fire, EA 300, parts whose margin falls under 1** (margin = allowable / stress; sized margin in brackets):

| part | stress MPa | allowable | margin |
|---|---|---|---|
| Cam primary post R4.0, as decided: post root (FE) | 930 | 503 | **0.54** (1.05) |
| Cam H1 boss R8: boss root (FE) | 862 | 503 | **0.58** (1.13) |
| Cam primary post: lug and pillar | 718 | 503 | **0.70** (1.36) |
| Cam primary lobe at the H1 boss root | 630 | 503 | **0.80** (1.55) |
| Tensioner 6061: ear root | 300 | 276 | **0.92** (1.78) |

Just above 1: post groove 1.09, M6 no-preload upper bound 1.10. Everything else at least 1.59 (axle pin, bores,
sleeve, LimbClamp 7075 wall 3.0 2.07, cords 2.2-3.6 against their assumed break).

**How much to trust it.** The extra load comes while the bow is 3 to 5.9 mm of beta past brace, where BAL-03's poses
are a linear extrapolation audited only to -1.6 mm (BAL-03.1); BAL-03's own dry fire already reaches -3.06 mm at the
crossing. BAL-11's distributed-string model reached 1663 N on Tp in its dry fire (BAL-04 section 2, "indication
only"), against 1676 N here: two models agree, on the same extrapolated geometry. Physically: at the crossing the
nock and the string's lumped mass still move at 123 m/s, and only the string can stop them. This is a finding, not a
fix: nothing was resized. AS-SIZE's "dry fire with no yield up to EA 320 kN" was judged at the brace-crossing load
and does not hold on the load after it.

## 5. Files

- `px2_twin/sims/shot_dynamics/ringdown.py` (new), `losses.py` (opt-in `record_history`, `guard_from_exit`,
  `settle_frac`/`settle_quiet_ms`; every default run unchanged, BAL-11's tests pass), `sim.py` (`timeline(...,
  indices=)`, default unchanged).
- `px2_twin/core/cycle_adapters.py` (ring_down segment, marker), `core/cycle.py` (comment), `twin/service.py`, `twin/ring.py`,
  `api/server.py` (`ringdown` flag; ring table cached in `scratch/twin_cache/`).
- Viewer: `web/3d/cycle.js`, `shot.js`, `viewer.js`, `viewer.css`, `ws/workstation.js`.
- Tests: `px2_twin/sims/shot_dynamics/test_ringdown.py`, `tests/test_twin_ring.py` (incl. the extrapolated-geometry marker).
- Study: `docs/twin/TWIN-RING/ring_study.py` and `ring_study.json` (about 5 min).

## Decisions

1. **Continuation model: BAL-03's equations** (BAL-11's module with its terms off) on BAL-11's ring-down table.
   Alternatives: BAL-11's nominal model (limb modes, 8 string segments, losses), or a restart from BAL-03's end
   state. Chosen because it continues BAL-03's own run without a seam (0.1 N), keeps the launch and the existing peaks
   exactly, and BAL-11's string-distributed loads do not converge with the segment count (BAL-04 section 2). Cost:
   less damping, so the settle time is an upper estimate.
2. **Settle criterion: limb tip and nock below 5 % of their first swing for 20 ms**, cap 200 ms. Alternatives: an
   energy fraction, or BAL-11's reversed-strain test (meaningless without limb modes: the static shapes barely
   reverse). Amplitude is what the viewer shows; 20 ms is longer than the slowest swing seen.
3. **Guards from the exit on** (`guard_from_exit`). BAL-11's guards act only after BAL-03's stop rule; the dry fire
   leaves the stretch table before that rule triggers and would otherwise run on, unguarded. Default off.
4. **Opt-in `ringdown` request flag**, the viewer asks for it. Alternative: on by default, which changes every
   existing answer, cache key and the tests that pin them (TWIN-6, TWIN-9). Same pattern as TWIN-8's `effort`.
5. **Contract version kept at 1.2.0.** No schema field is added; the new segment name and scalar appear only on
   request, as TWIN-CHK and SLIDE-CHK's optional additions did. Alternative: 1.3.0, which every default answer would
   carry for nothing.
6. **Own segment `after_shot.ring_down`, its u taken from after_shot's span only** (0.8 of it with a bolt). Alternative,
   tried first: 0.25 of the whole u, about 48 samples at n 241. Rejected: it re-grids every earlier phase, which moved
   sample-based effort peaks (limbs 0.9910 -> 0.9907, from pull_away to a close sample in the rear-stop range gap) and
   broke the effort self-test; the acceptance keeps the existing peaks. Cost: a coarse ring-down at n 241 (about 10
   samples over 140 ms) in the 3D view; the workstation (native answer) plays every sample.
7. **Samples 50 us for 2 ms past the end, then 200 us**; exact peaks in the summary over every 10 us record. Keeps the
   native answer (workstation) at 29 MB for 250 gr instead of ~70 MB at 50 us.
8. **No bolt in the ring-down**: after BAL-03's end the bolt is in free flight off the crossbow and the rail friction
   the model applies no longer exists.
9. **Margins by linear scaling of AS-SIZE's stresses** with the new load over the same run's BAL-03 peak. Alternative:
   re-running AS-SIZE's FE at the new loads; not done, since the loads themselves rest on extrapolated geometry and
   decide whether a resize is needed at all (decision card).
10. **needs_human** on the dry fire, as the task asks when a margin fails. Gabriel chose (a) on 12-05: confirm
    before resizing. No part changed; the finding stays open, pointing to DRY-PAST (rebuild the past-brace geometry,
    re-run the dry fire).
11. **Mark extrapolation per sample by beta** (below BAL-03.1's audited -1.6 mm), not per case. Alternative: flag the
    whole dry-fire segment. Per sample is the same answer for the dry fire (all flagged) and stays true if a bolt
    ring-down ever goes that deep; it is a new optional scalar, on request only, so the contract stays 1.2.0.
12. **The service reaches the ring-down sim through `px2_twin/twin/ring.py`** (merge rework). service.py may call the
    sims only through `shot_dynamics.sim`'s four entry points (TWIN-PLAN 3.2.1, `px2_twin/twin/test_service.py`);
    the first version imported `shot_dynamics.ringdown` there and failed that test at merge. Alternatives: add the
    ring-down to the test's allowed list (a test edit, not authorised) or fold it into `sim.rerun_shot` (changes that
    function's meaning). The bridge module plays the role build.py plays for run_build; same calls, same cache file,
    nothing computed changes. The other merge failure, `tests/test_golden.py` slider_beam 133.75 ms > 100 ms, is a
    timing threshold: the sim is not touched here, it measured 48-88 ms on this branch and on branch+main alike and
    the same test passed on a rerun of the merged tree; left as is.
