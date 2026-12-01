# TRIG-11 Contact geometry that does not depend on faceting (dowels, edge breaks as exact arcs)

Branch `task/TRIG-11`, 5 commits on top of `5078d0b` plus a merge of `origin/main` before submitting (70 commits; the
only code it brings is `latch_contact/asbuilt_geometry.py` and its tests, which do not import the sim: 23 of 23 pass
after the merge; the full suite, 348 of 348, ran just before it), 2026-12-01, PC Winder. Every number of the
twin is `simulated` (2D latch twin, rigid parts, Coulomb friction, quasi-static, 517 N at the nut). Nothing here is
measured or validated. Frame B, mm, N, deg. All tables and commands: `docs/trigger_v3/convergence.md` section 8.

## Result

Both contacts of the latch statics are now exact. The sear nose cross dowel is a true circle on the nut catch blade,
modelled as its true face line, R `edge_break_mm` catch edge break and insert end (`trigger_v3.contact_features`
→ `nut_sear`, `sim._resolve_ns_exact`, `_LatchSim._nut_on_sear`). This adds to the TRIG-01 sear–trigger contact
(tail dowel on the blade face, release edge break and spine). The route is the preferred one: contact against the
arcs as machined. Fallback to polygons is guarded and counted: **0 poses in all 240 runs of the facet, step and internal studies.**

| study, nominal + 7 worst-20 instances × μ 0.05 / 0.15 / 0.30 (24 (case, μ)) | largest change |
|---|---|
| facets k = 1 / 2 / 4 / 8 (QS × k, SIMPLIFY_MM / k) | **break 0, hold 0, pull 0, N_ns 0** (identical in all 24); corner measure R1 / R3 / R4 up to 0.017 mm (see below) |
| solver step ×1, ½, ¼ (R14) | 0 in break, R3, R4, hold, pull; **0 of 24 differ** |
| every internal increment ×1, ½, ¼ (audit D) | break 0.000183° (< one 0.000244° lattice step) in 24 of 24; the TRIG-01 miss mc777_55 μ 0.15 (3.7051 → 3.6965°) now 3.700684 / 3.700684 / 3.700623° |

Compare TRIG-01 (nominal μ 0.30, k = 1 / 2 / 4 / 8): break 4.124 / 4.413 / 4.368 / 4.321° with both contacts
faceted. Now **4.310547° at every k**.

**Nominal now** (μ 0.05 / 0.15 / 0.30): break 3.378 / 3.759 / 4.311°, reported pull 18.15 / 27.14 / 36.67 N,
latched N_ns 723.5 / 748.6 / 789.8 N, N_st 233.7 / 214.8 / 183.0 N, hold −4.50°. Compared with TRIG-01: break
+0.0015 to +0.004°, pull −0.2 to −0.6 N, N −0.6 to −1.5 %. TRIG-01 read the nut–sear point off a dowel vertex up to
0.05 mm from the true tangent point.

**The corner measure is the one facet-dependent quantity left. It is parked and was not changed.** R1 / R3 / R4
measure to the nearest convex-corner vertex of the exported outline. Those vertices move when the export is
refined. mc777_102 at μ 0.15: R4 0.303 / 0.313 / 0.311 / 0.296 mm at k = 1 / 2 / 4 / 8, so it passes at three
resolutions and fails at the fourth. On the true features the same distance is 0.2975 mm (FAIL), bit-identical at
k = 1 and 4 (`docs/trigger_v3/true_corner_distance.py`, new). Over the 24, check minus true is −0.003 to +0.006 mm.
The question is in `ops/parked/TRIG-11-corner-measure.md`: adopt the true-feature measure, or keep the vertex
measure. It is parked under its own ID, so this task is not parked.

Noticed and handled within this task:
- A latch-contact run of the candidate takes about 11 s instead of about 100 s. The polygon nut touching search was
  the cost.
- The check's vertex measure reads up to 0.006 mm optimistic, and it hides a real R4 FAIL (mc777_102 μ 0.15). This is
  reported in the rule list below and parked.
- `facet_study.py` now covers the worst-20 instances (`cases=worst`). The studies and tables also record which
  contact model each run used.

## Acceptance

| line | result | number | command |
|---|---|---|---|
| break, R3, R4, R7, hold for nominal + worst 20 at μ 0.05 / 0.15 / 0.30 within a stated tolerance when the geometry is refined twice more | **PASS** for break / R7, hold, pull, N. **FAIL on the check's vertex measure** for R3 / R4 (and R1); PASS for the same distances on the true features | break, hold and pull spread **0** over k = 1, 2, 4, 8 in 24 of 24 (case, μ). The vertex measure spreads 0.017 mm (R3, R4) and 0.008 (R1), against a 0.001 mm tolerance. True-feature R1 / R3 / R4 spread 0 at k = 1 / 4. | `python docs/trigger_v3/facet_study.py audit_out/trig11/facet_worst.json 4 worst 1,2,4,8`; `python docs/trigger_v3/convergence_tables.py facet=audit_out/trig11/facet_worst.json`; `python docs/trigger_v3/true_corner_distance.py <out> <cases> 1,4` |
| tolerance stated and justified against the rule margins, not chosen to pass | PASS | Break 0.001° against the smallest R7 margin of 0.095° (1/95). Hold 0.01° against 0.50° (R6). R3 / R4 / R1 0.001 mm against the smallest margins: 0.046 mm (R3), **0.0025 mm** (R4, mc777_102 μ 0.15, true value) and 0.225 mm (R1). Pull 0.05 N against 2.9 N. Each tolerance is set from the tightest margin in the 24, below it. | convergence.md 8.3 |
| preferred route: true arcs; no check, corner measure or threshold changed; a measure question parked with numbers | PASS | Exact circle-on-chain contacts for both dowels. Diff: no test edited (one new file, `test_trig11.py`), no check, threshold or window touched. The measure question is parked. | `git diff --stat origin/main...HEAD`; `ops/parked/TRIG-11-corner-measure.md` |
| every rule that fails on the converged geometry listed | PASS (list below) | R7 and R4 at μ 0.30 everywhere; R4 at μ 0.15 on mc777_55 and mc777_102; R8 by the contact statics | convergence.md 8.6 |
| R14 step independence still holds; pytest green | PASS / see the last line | step: **0 of 24 differ**. pytest: **348 of 348 passed** in one full run on the final code (`[100%]`, no F or E; `audit_out/trig11/pytest_full.log`; the run prints no summary line because `-q` plus `addopts -q` is `-qq`) | `python docs/trigger_v3/convergence_study.py audit_out/trig11/conv_step.json 4 step`; `python -m pytest -q` |
| SUP 03:00: start with the exact nose dowel; mc777_55 μ 0.15 converged | PASS | internal increments ×1 / ½ / ¼: 3.700684 / 3.700684 / 3.700623° (was 3.7051 → 3.6965). Finger force across 3.6875–3.7070° is smooth: second difference < 0.01 N, where the vertex change gave 0.19 N. Both are tests. | `python docs/trigger_v3/convergence_study.py audit_out/trig11/conv_internal.json 4 internal`; `pytest px2_twin/sims/latch_contact/test_trig11.py` |

Rules that FAIL on the converged geometry (517 N; values for TRIG-02 / TRIG-04 / TRIG-07, not fixed here):

| rule | where | check's value | true-feature value |
|---|---|---|---|
| R7 break 2–4° | μ 0.30, nominal and all 7 instances | 4.276–4.495° (nominal 4.311) | same |
| R4 ≥ 0.3 mm | μ 0.30, nominal and all 7 | 0.208–0.242 (nominal 0.237) | 0.202–0.237 (nominal 0.236) |
| R4 ≥ 0.3 mm | μ 0.15, mc777_55 | 0.297 | 0.291 |
| R4 ≥ 0.3 mm | μ 0.15, mc777_102 | 0.303 (PASS; FAIL at k = 8) | **0.2975** |
| R8 pull, contact statics (TRIG-01 §7; the reported pull is still the legacy one: 27.14 / 36.67 N, PASS) | nominal, trigger 0° | n/a | 33.45 N at μ 0.15 (limit 30), 57.95 N at μ 0.30 (limit 45) |

At μ 0.05 everything passes in the 8 geometries. The dry contact (μ 0.30) fails R4 and R7 everywhere, so the release
relies on oil. This goes in the first lines of the TRIG-10 handoff.

## Assumptions

| input | value | label |
|---|---|---|
| String force at the nut | 517 N (preset `trigger_v3_candidate`) | simulated (upstream draw_force) |
| Friction, both contacts | 0.05 / 0.15 / 0.30, Coulomb, same at both | assumed |
| As-built instances | the reviewer's (`r14.jsonl`, `mc.jsonl`, `corners.jsonl`, copied from `<onedrive_px2>/DigitalTwin/audit_out/review_runs/`) | assumed (tolerance bands D12) |
| Catch insert geometry | as `_nut` builds it: blade on the face plane through C_ns, `ns_blade_len_in_mm` in, out to 0.05 inside R_periphery, every corner broken with `edge_break_mm` | design parameters (generator) |
| Fit tolerance of features on outlines / overlap guard | 0.005 mm / 0.003 mm (TRIG-01 values, reused) | solver parameters |

## Alternatives considered

The route was fixed by the task: exact arcs, as the supervisor directed for TRIG-01. The other option, a fine
export proven converged, was not built. With exact contacts the mechanics are already identical at k = 1–8, and a
finer export would not stop the vertex measure moving (it moves most between k = 4 and 8 on mc777_102). For the
measure, the comparison is the two columns of the rule table (vertex vs true features). The pick is parked, not
made.

## What I did not do or check

- No change to R1 / R3 / R4 measures (parked). No design change for the failing rules (TRIG-02 / 04 / 07).
- 600 N runs (B5), the B1 midarm eye, R9 on the edge break (B2): not rerun; this task changes no geometry.
- The latching and firing phases still use `relax()` on polygons. Only the pull statics (hold test, break, reported
  forces, contact points) use the exact contacts. The latched frame used by R3 comes from `relax()`; its R3 is the
  same at every solver step (8.5).
- The true-feature distances were checked at k = 1 and 4 on 8 (case, μ), not on all 24. The remaining 16 were run at
  k = 1 only to save time on a loaded PC. The 8 pairs were bit-identical.
- The check's corner window (R4 at ≤ 50 % of the break, D10) and the R4 minimum position: the R4 true minimum sits at
  the window edge in all 24.
- 2D only: no y-tilt of the dowels.

## For the next lane

- New output fields of `latch_contact`: `ns_contact_model` (exact / polygon / mixed), `ns_exact_poses`,
  `ns_fallback_poses`, next to the `st_*` ones. Any spec from `trigger_v3` gets both exact contacts automatically. A
  spec without generator features (`cad_baseline`, frozen presets) is unchanged.
- `trigger_v3.contact_features(params)["nut_sear"]` gives the catch insert chain (face, catch edge break, insert end)
  and the nose dowel. TRIG-10 / CAD-05 can take the catch face line and the edge-break arc from it directly.
- TRIG-02 / 04 / 07: use the true-feature R4 column until the parked question is answered. mc777_102 μ 0.15 is a real
  FAIL that the check misses at k = 1.
- Decision needed: `ops/parked/TRIG-11-corner-measure.md`.
- Study outputs (git-ignored): `audit_out/trig11/` in the Winder TRIG clone.
