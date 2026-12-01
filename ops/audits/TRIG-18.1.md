# Audit TRIG-18 #1 — PASS

Branch `task/TRIG-18`, commit `aecda166e241` (base `7fdbe3acb5c7`, main after the merge of TRIG-01), 2026-12-01, auditor AUD-M2 on the MSI.
Every twin number below is `simulated`. Times are wall-clock readings on the MSI, not twin results.

## What it has to do (A.1, my words)

A speed task on a solver whose results the trigger group relies on. Nothing physical may change: the polygon contact searches of the pull statics (`_first_contact` overlap tests, and the string-on-nut bisection) may be made cheaper only if every output, check and intermediate pose of `latch_contact` stays the same float, on every shipped preset. No test, threshold, tolerance, lattice or step may be touched. The four tests the audit TRIG-01.1 named must come back within 1.5× their pre-TRIG-01 time on one PC under one stated load. Plus three paperwork items: N1 (before/after table of the shipped presets, one command), N2 (one word "measured" → "simulated" with a dated note), O4 (latching-side step study, cause, proposal, report only; `latch_convergence` and its 0.2° untouched, `frozen_cad_nut_z16` keeps its FAIL).

## Assumptions: mine vs the builder's

There are no loads, materials or geometry in play: `git diff 7fdbe3a HEAD -- data` is empty, and no part changes. What the speed-up rests on:

| assumption | mine (derived from the code) | builder's | difference |
|---|---|---|---|
| `_first_contact` only uses the sign of `_deepest`'s depth | yes: `pen(a) > 0.0` at all three uses (sim.py at base) | same | none |
| A sample point of P at distance ≤ r_P from its pivot moves in Q's axes by ≤ r_P·dθ_P + (‖PQ‖ + r_P)·dθ_Q ≤ (‖PQ‖ + r_A + r_B)(dθ_A + dθ_B) | holds: rigid rotation about fixed pivots for nut, sear, trigger; `max_r` (and the `alt` radius, sim.py:769) is the max vertex distance and sample points lie on edges, so inside it | same, margin 0.05 mm on a 0.25 mm cell | none |
| Pivots of the bodies in the pull search do not move | true for nut/sear/trigger; only bushings move (`set_pose`, sim.py:801), and they are not in `_first_contact` | not stated | none in effect |
| `_deepest`'s own cache key omits `B.px, B.py`; skipping it changes nothing | holds for fixed pivots (the cache is then a pure function, its contents do not matter) | not stated | none in effect (pre-existing quirk, see out of scope) |
| A point inside the outline has sd < 0 unless exactly on an edge; the on-edge edge is in the y-band subset | yes: an edge the point lies on has the point's y in its range | same, plus 1e-10 mm fallback guard | none |
| Python float and NumPy float64 elementwise give the same IEEE result | holds on the MSI (identity runs below) | holds on Winder; assumed elsewhere | now shown on a second PC |
| String bisection: every query within 0.5 mm of the mid point, nut fixed during it | yes (`_pull_pose`, the lambda only varies x) | same | none |

## Findings

No finding that changes the verdict. One documentation note:

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| D1 (note, not blocking) | `docs/trigger_v3/test_time.md` section 6 says "the like-for-like table is three runs in a row with nothing else from this lane". Section 1 says the opposite: the like-for-like figure is the side-by-side run, and the three-in-a-row run is *not* comparable (CPU 6 % / 33 % / 100 % at its three starts). The numbers in section 1 and in the report are the right ones; only that sentence is wrong. Fix the sentence when the file is next touched. | — | `grep -n "like-for-like" docs/trigger_v3/test_time.md` |

## Checked and fine

**Bit-identity, rerun on the MSI (C).** Trees by `git archive 7fdbe3a` and `git archive aecda16`; dumps with the builder's tool but run by me, compared leaf by leaf with exact equality. 11 runs (5 shipped presets as shipped, plus `frozen_2026_11_29` μ 0.05 / 0.30, `cad_baseline` μ 0.30, `frozen_cad_nut_z16` μ 0.05, `trigger_v3_candidate` μ 0.05 / 0.30; breaks 1.43 to 10.50°): **0 differences** in every run, leaf counts equal to the builder's table (e.g. `frozen_2026_11_29` 89 372 output + 132 check + 22 184 trace). `latch_contact` time per run 51–62 s → 15–21 s on the old presets.
I checked the compare tool has teeth: a 1e-15 change of `sear_break_deg` in one file is reported (`DIFFERENT: 1`).

    S=C:\PX2work\run\AUD-M2.scratch
    git archive 7fdbe3a | tar -x -C %S%\tree_7fdbe3a ; git archive aecda16 | tar -x -C %S%\tree_aecda16
    python aud_preset_results.py dump tree_7fdbe3a dump_base asbuilt_2026_11_30,cad_baseline,frozen_2026_11_29,frozen_cad_nut_z16,trigger_v3_candidate,frozen_2026_11_29@0.05,frozen_2026_11_29@0.30,cad_baseline@0.30,frozen_cad_nut_z16@0.05,trigger_v3_candidate@0.05,trigger_v3_candidate@0.30
    (same on tree_aecda16 → dump_head) ; python aud_preset_results.py compare dump_base dump_head      → IDENTICAL

**Equivalence of the pieces, my own test (not the builder's).** `scratch/aud/ov_check.py`: per preset, from the touching pose found by the sim, 30 000 random moves (log-uniform steps 1e-8 to 2°, both signs, 2 % far jumps of ±3°), all six ordered pairs of nut/sear/trigger, one shared candidate store, `_overlap` against the sign of `_deepest`; and `edges_within` + `sd_single` against `sd_single` over all edges on 60 000 points at ρ 0.1 / 0.5 / 1.0. All five presets: **0 mismatches in 900 000 overlap tests** (32 662 to 65 754 overlapping per preset), **0 fallbacks** taken, **0 edges_within mismatches**.

    python aud\ov_check.py tree_aecda16 trigger_v3_candidate,frozen_2026_11_29,frozen_cad_nut_z16,cad_baseline,asbuilt_2026_11_30

**Code reading.** `_overlap` repeats `_deepest`'s point transform with the same grouping, the same half-open box test, the same truncating cell index (in-box, so `int` = `astype(int)`), and `inside_batch`'s crossing expression on the edges whose y range can contain the point; skipped edges cannot change the parity. Candidate pre-filter (`near_wide`, one-cell dilation, padded beyond the box) is correct by construction. `_apart` is the old code moved verbatim. `sd_single` with a subset keeps edge order, so first-index tie-breaking is unchanged; the 0.001 mm margin in `edges_within` is far above float noise.

**Tests (F).** `git diff 7fdbe3a HEAD --stat -- tests px2_twin/sims/latch_contact/test_sim.py px2_twin/sims/latch_contact/test_trig01.py px2_twin/sims/latch_contact/test_twin_fixes.py pyproject.toml data` is empty. One file added (`test_trig18.py`, 10 tests incl. a mutation that removes the reuse limit and must fail). The "shorter random walk" commit (1500 → 600 iterations) is inside that new file, not an existing test. No threshold, step, lattice or tolerance constant changed in `sim.py` (the four new `_OV_*` constants only pick candidates).

**Timing on the MSI (acceptance line "result").** The four named tests, `d2976cb` (pre-TRIG-01) and `aecda16` side by side, 07:45:06 → 07:48:03, CPU 27 % at start with about 30 Python processes of other lanes on the PC:

| test | base s | branch s | ratio |
|---|---|---|---|
| `test_latch_geometry_frame_b_alignment_and_phase_continuity` | 59.64 | 73.06 | 1.23 |
| `test_latch_contact_baseline_vs_frozen` | 31.19 | 38.70 | 1.24 |
| `test_end_to_end_golden_presets` | 32.01 | 40.28 | 1.26 |
| `test_cycle_trajectory_continuity` | 15.95 | 19.93 | 1.25 |

All four within 1.5× (builder on Winder: 1.13–1.34). All 8 passed in both trees.

    (in each tree, at the same time) python -m pytest -q -p no:cacheprovider --durations=6 <the four test ids of test_time.md §1>

**Full suite** on `aecda16` (scratch tree): 229 passed (72 × 3 + 13 progress dots, no F or E), exit code 0, 07:48:10 → 08:01:31 = 13 min 21 s, PC loaded by other lanes. `python -m pytest -q -p no:cacheprovider --durations=10` in `tree_aecda16`.

**N1.** The table in `docs/trigger_v3/presets_before_after.md` matches the audit TRIG-01.1 N1 table cell for cell (break 7.75 → 7.9976 / 8.2520 / 7.7441, 3.3750 → 3.7571; R4 0.409 → 0.32 at μ 0.15, before = `origin/main` `d2976cb`, not the faceted intermediate). My "after" dumps give the same breaks to the last bit (7.99755859375, 8.251953125, 7.744140625, 3.757080078125). Labelled simulated. One command (`preset_results.py n1`). I did not rerun the "before" side (see below).

**N2.** `ops/reports/TRIG-01.md` row b now reads "simulated earlier" with a dated correction note. `git grep -n -i "measured\|validated" -- docs/trigger_v3/ ops/reports/TRIG-01.md` returns nothing.

**O4.** Reproduced the nominal row independently with full engine runs (not the builder's driver), `trigger_v3_candidate` with `solver.latch_travel_step_mm` 0.05 / 0.025 / 0.0125 / 0.00625: min push 26.1526 / 26.1463 / 25.9793 / 25.8956°, same as the document (26.153 / 26.146 / 25.979 / 25.896). Break 3.757080078125° at all four steps (pull side step-independent, as TRIG-01 claimed). `latch_convergence` PASS on the candidate at all four steps (its 0.006° step→half-step is inside 0.2°), consistent with the doc. `latch_convergence` stays FAIL on `frozen_cad_nut_z16` in my dumps on both trees. Cause (relax() path, overlap reading, facet sawtooth, 0.02°-per-step gate) and the six-point numbered proposal are present; nothing was edited in the check. Request SUP-1796104343 exists (`ops/requests/done/`) and became TRIG-19.

**Requests.** CORE-1796106830 (pytest `-q` doubling) exists on `origin/main`. No marking request was needed (the four tests are within 1.5×).

**Provenance (H).** Every twin number in the three documents and the report is labelled simulated; timings are labelled clock readings. No "validated".

**E (part sanity).** Not applicable: no geometry, no part changed (`data/` untouched).

## Out of scope (do not change the verdict)

- `_deepest`'s result cache (`b_cache`, key `(A.deg, B.deg, A.px, A.py)`) does not include `B.px, B.py`. For bodies whose pivot moves (the bushings, `set_pose` sim.py:801) a stale entry could be returned if A's pose repeats while B has moved. Pre-existing, not on the TRIG-18 path, not shown to bite. Worth a look by whoever next touches `relax()` (TRIG-11 / TRIG-19).
- `frozen_cad_nut_z16` and `trigger_v3_candidate` report the same `min_push_deg` 26.153 in the N1 table. Probably the same nut outline on the latching side; I did not verify.

## Not checked, and why

- N1 "before" column (`d2976cb`): not regenerated; I extracted the tree and used it for timing only. The values agree with the earlier audit's independent table, which was produced from that same commit.
- O4 on the nine non-nominal geometries: the reviewer's dataset (`audit_out/review_runs/*.jsonl`) is not on the MSI. Only the nominal row was reproduced.
- Bit-identity on the 900-instance tolerance set and at 600 N: not run (same gap as the builder states). The pieces are proven equal by construction and by 900 000 random comparisons, so I consider the risk small, but it is not shown.
- The builder's Winder timings and the 38 min → 18 min suite figures: not reproducible here (other PC, other load). My own MSI figures are above.
- Full suite on main before the change: not run (38 min on Winder; the acceptance's before/after is the builder's, mine is the side-by-side of the four tests).
- Behaviour on another NumPy/Python version: identity holds on both PCs as installed; not tested beyond.
