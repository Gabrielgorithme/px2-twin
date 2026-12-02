# Audit TRIG-20 #1 — PASS

Branch `task/TRIG-20`, commit `216b3db1` (base `d07a8dec`), 2026-12-02, auditor AUD-W on Winder. All figures below are
`simulated` (2D latch twin, 517 N, μ and tolerance bands `assumed`). Reruns are in `C:\PX2work\run\AUD-W.scratch`
(scripts `probe.py`, `r3probe.py`, `stepprobe.py`, `p101.py`; outputs `probe/*.json`, `facet_102.json`, `pkg_tests.txt`).

## What it has to do (A.1, my words)

The latch holds the string at 517 N (600 N overload) through two dowel-on-flat contacts: the sear nose dowel (Ø, a true
circle) on the nut's catch-blade insert face, and the sear tail dowel (Ø2) on the trigger blade insert face. Each insert
face is a ground flat with an edge break (generator `edge_break_mm`, 0.1 nominal) at both ends. The rules keep the load
off those breaks: R1, nut-sear contact ≥ 1.0 mm from the catch edge; R3, engagement 0.8–1.0 mm, contact to the start of
the release-edge break at latch; R4, sear-trigger contact ≥ 0.3 mm from any convex corner at latch and over held
trigger positions up to 50 % of the break (D10, with the edge value interpolated). Gabriel's decision (2026-12-01
10:29) changes only *how* the distance is measured: along the flat from the exact contact point to the tangent point
where the edge break starts, on the generator's true features where the spec carries them. The vertex measure stays
only for specs without features, and each row says which measure it used. Limits, R3 band and D10 window are not
touched. The task must also show the new figure is facet-independent, give the before/after on the 24 pairs, list any
test change, and restate the oil picture over the 300-instance band.

## Assumptions: mine vs the builder's

| item | primary source (mine) | builder | agrees |
|---|---|---|---|
| Rule text R1/R3/R4, D10 window | `docs/trigger_v2/00_constraints.md` D8, D10; `02_profiles.md` R1/R3/R4 rows | same; `CORNER_CONTACT_MIN_MM` {ns 1.0, st 0.3}, `R4_HELD_FRACTION` 0.5 unchanged (diff checked) | yes |
| Measure | Gabriel via SUP.md 11:07:07 and 14:52:41 (letters changed at 12:39; his choice = true-feature distance, `true_corner_distance.py`) | `_ExactST.flat_distance` | yes |
| Features | `trigger_v3.contact_features`: flat `face`/`catch_face` = chain[0], p1 = release/catch break tangent, p0 = tangent of the break at the other end (both ends broken by construction, `face0 = a + t·eb`) | nearer of p0/p1; 0 if contact is off the flat | yes. "Any convex corner" (R4) covers both ends. For R3, p0 can govern only above ~1.5 mm engagement (face below is fixed `st_blade_len_below_mm` 1.6 − eb), which already fails R3 ≤ 1.0, so it never turns a FAIL into a PASS (verified, below) |
| Dowel side | a true circle, no edge | not measured; vertex body is nut / trigger wherever computed | yes (2D) |
| Latched pose | statics pose = trigger-pull frame at 0° (exact contact) | same; the vertex measure used the `pull_away` polygon pose | yes: R1 1.3453 vs 1.3448 vertex |
| Frames counted | every held frame in the window | only frames with exact contact \|gap\| ≤ 0.003 mm; if none, the key falls back to vertex | partly: see O1 |

## Findings

None that meet the rework bar (wrong part, wrong Prototype-2 number or unsafe mechanism). Observations are under
"Out of scope".

## Checked and fine

| check | result | reproduce |
|---|---|---|
| C. Key figures | nominal μ 0.15 R4 **0.31815 PASS**, μ 0.30 **0.23596 FAIL**; mc777_102 μ 0.15 **0.29751 FAIL** (vertex 0.29631); mc777_55 μ 0.15 **0.29126 FAIL**; R1 1.3453 / 1.2253 / 1.2628, R3 0.8800 / 0.8593 / 0.8460. All match the report to the digit | `python probe.py repro` |
| C. Independent measure | I projected each frame's `contact_st_B` onto the generator's face line in trigger axes and took the distance to `face1`: agrees with the twin's `corner_true_st_mm` within **0.00054 mm** (the 0.001 mm rounding of `contact_st_B`), normal offset ≤ 0.0005 mm, every window frame `face:p1` | `python probe.py repro` (fields `indep_*`) |
| C. One status change in the band | mc777_101 μ 0.15 R4 **0.30010 PASS**, vertex 0.29953: reproduced. Passes by 0.0001 mm; the builder says so | `python p101.py` |
| D. Facet independence | mc777_102 at k = 1 and 4, μ 0.05/0.15/0.30: R1, R3, R4 and the break bit-identical; 0 fallbacks | `python docs/trigger_v3/facet_study.py <out> 2 mc777_102 1,4 true` |
| D. Trigger step halved twice | 0.125 → 0.0625 → 0.03125°: mc777_102 and mc777_55 μ 0.15 R1/R3/R4 and break identical to every digit (vertex R4 moves 1e-6) | `python stepprobe.py` |
| B. Rule as written | measure is along the flat to the break tangent (not to a vertex), both ends counted for R4's "any convex corner", 0 on the break; check note names the measure and the feature; output says `true_feature`/`vertex` per contact | code `sim.py` `flat_distance`, `_worst_true_corner`, `_corner_measure` |
| B. Fallback for specs without usable features | face sunk 0.25 mm (D16-type case): every window frame loses the exact contact, R3/R4 fall back to the vertex measure and say so (`vertex`, 0.252 FAIL). Frozen preset → `vertex` (test) | `python probe.py d16 -0.15,-0.25,0.15` |
| B. R3 with the nearer-end rule | engagement 1.1 / 1.3 / 1.4 mm: R3 reads 1.1000 / 1.3000 / 1.4000 at `face:p1` (FAIL as it should). My suspicion that p0 could mask a high engagement is disproved | `python r3probe.py 1.1,1.3,1.4` |
| p0 end for R1 | face +0.15 mm: R1 window governed by `catch_face:p0` 1.408 mm at 1.85°, a real broken inner end; correct per "any corner" | `probe.py d16` row `st_face0.15` |
| F. Gaming | no change to any limit, window, guard, band or turn/window constant. `test_trig11.py` gains one comment line, assertions unchanged (the decision is the reason, as acceptance 4 allows). New `test_trig20.py` asserts every held window frame carries the true figure on `face:p1`, so a silent frame drop on the two pinned cases would fail | `git diff d07a8dec8764 HEAD -- px2_twin/sims/latch_contact/test_trig11.py`; `git diff d07a8dec8764 HEAD -U0 \| grep CORNER_CONTACT_MIN_MM` |
| F. Tuned definition | the definition is Gabriel's, chosen before results; it is stricter than the vertex measure in 23 of 24 pairs by ≤ 0.0012 mm and looser by ≤ 0.0018 mm in a few (reported by the builder, contradicting TRIG-11 8.4). Pass/fail changes 0 of 24 and 1 of 900 | doc §2–3 |
| H. Provenance | every figure `simulated`, μ and bands `assumed`, nothing `validated` | report, doc |
| Decisions log | implementation choices (nearer end, 0 off flat, 0° statics frame, gap guard) logged through the helper, `ops/decisions/TRIG.md` 2026-12-02T02:32:27 | main clone |
| Package tests | exit 0, all pass | `python -m pytest -q px2_twin/sims/latch_contact tests/test_drift.py tests/test_line_endings.py` |

What the result means for the design, restated (not a finding against this task, whose job is to report it):
on the new measure v3 fails R4 dry (μ 0.30) in 300/300 and at μ 0.15 in 41/300 (min 0.263 mm); nominal μ 0.15 has
0.018 mm of margin. Oil is required and μ 0.15 oil is not enough over the band. That goes to TRIG-10's handoff.

## Out of scope (do not change the verdict)

- **O1. Frames dropped one at a time.** `_true_corner` gives a frame no true distance when the exact contact's
  \|gap\| > 0.003 mm. `_worst_true_corner` then skips that frame instead of counting it as 0 or reading the vertex
  measure for it. It falls back to the vertex measure only when *every* frame of a key lacks the value. In the 24
  pairs, the 900 band runs and my 9 probes no frame was dropped (0 polygon fallbacks; `drop_st` = `drop_ns` = 0), so no
  reported number is affected. But for a future spec where the polygon contact (another feature touching first, the
  D16 case) holds for only part of the window, the check would take its minimum over a subset of the held frames.
  That is the B2 pattern, on a latch rule that may only be tightened. Recommend: per frame, fall back to the vertex
  distance (or 0) and report the count of such frames in the output. Reproduce the counter: `python probe.py repro`
  (`drop_st`, `drop_ns`).
- **O2.** `test_trig11::test_corner_measure_converged_on_the_delivered_export` now passes trivially on R1/R3/R4: the
  true figure does not depend on `CORNER_EXPORT_K`. The vertex measure's convergence is no longer pinned by any test.
  This is allowed by acceptance 4, but a one-line assertion on `corner_vertex_*` would keep the TRIG-11 guarantee.
- **O3.** mc777_101 μ 0.15 passes R4 by 0.0001 mm and nominal μ 0.15 by 0.018 mm. That is the design's margin, not the
  measure's. TRIG-09/10 should ask for margin there.
- **O4.** R3 is still reported, not enforced, by `latch_corner_contact` (unchanged, builder says so). mc777_250 R3
  0.7868 FAIL comes from the band summary only.

## Not checked, and why

- The 900-run band (acceptance 5) was not rerun in full: about 75 min at 4 workers on a loaded Winder. I reproduced
  one band instance (mc777_101, the only status change) and the 4 headline pairs. The 300/259/0 and 222/190/0 counts are
  taken from the builder's driver and are unverified beyond that.
- The facet study was rerun on 1 of 8 geometries (mc777_102, k = 1 and 4, 3 μ), not all 24 pairs at k = 1/2/4/8.
- The builder's inference that 858 band runs have the same vertex status as true status (because they sit more than
  0.002 mm from a limit and the measures differ by ≤ 0.0018 mm) was not checked by recomputing the vertex measure on those runs.
- 600 N not run (task asks 517 N; the measure is a geometric read of the pose, but the pose depends on load).
- 3D/y direction (dowel ends, line contact becoming a point) and the CAD comparison (G): the task changes a
  measurement, not geometry. The as-built CAD vs twin trigger outline is TRIG-14/CAD-12's business.
- Convergence check `latch_convergence` (half-step R14) on the true measure: exercised only via the package tests.
- Package tests ran and passed: `python -m pytest -q px2_twin/sims/latch_contact tests/test_drift.py tests/test_line_endings.py`,
  exit 0, ~222 tests, no F/E, 16 min 25 s serial (no xdist on Winder) (`pkg_tests.txt`). Full suite not run (auditor rule).
