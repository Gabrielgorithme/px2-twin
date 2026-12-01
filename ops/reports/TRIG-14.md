# TRIG-14 Nut pivot at the CAD bore (z 16.0): the latch run where the nut really turns
Branch `task/TRIG-14`, 11 commits, 2026-12-01, PC Winder. Identity px2-winder@users.noreply.github.com only.
Every latch number is `simulated` (2D latch twin, rigid, Coulomb, quasi-static); geometry is CAD or derived from CAD;
springs, friction, E and Sy are `assumed`. Nothing measured, nothing validated. Doc: `docs/trigger_v3/nut_pivot.md`.

## Result
- **As built (CAD NutV2, Sear, TriggerLeft y 0 face, CAD pivots), the latch does not hold** at z 16 or z 17, any μ,
  517 or 600 N: the sear's R 1.25 notch bears on the trigger's R 0.25 catch fillet, force line 5.59 mm from the
  trigger pivot, hold +36.6° (hand check 37.4°), break 0°, pull 0 N. The nut bears on the sear's Chamfer1 **vertex**
  (0.000 mm from the sear corner, 1.138 mm from the nut's shelf corner): the trigger v1 pattern. The legacy simulator
  polygons hid this (hold +1.83°).
- **The committed v3 candidate is the forbidden mix**: `trigger_v3.py` places the simulator nut (STEP study, drawn about
  z 17) at the z 16 pivot, 1.0 mm below where it was drawn. New generator option `nut_base: "cad_nutv2"` +
  `nut_base_outline_B` (default unchanged, candidate bit-identical) builds v3 on NutV2 kept where the CAD has it; the
  outline is passed in, so no `px2_twin` module imports TRIG-16's reader (its test forbids it).
- **v3 routes, 48 runs each** (nominal + 7 worst instances × μ 0.05/0.15/0.30 × 517/600 N):

| route | string arm mm | R4 fails | R7 fails | R8 fails | closing-push fails | R1, R3, R6, capture, interference |
|---|---|---|---|---|---|---|
| (a) as committed, z 16 | 8.500 | 20 | 16 | 5 (600 N μ .15, 30.03–30.89 N) | 0 | pass |
| **(b) NutV2, z 16 (recommended)** | 8.971 | 19 | 16 | 8 (600 N μ .15, 31.05–32.38 N) | 0 (min 33.7°) | pass |
| (c) NutV2, bore to z 17 | 7.970 | 20 | 16 | 0 | 12 at every step level /1–/16 (μ .30, 14.93–16.04° < 16.70°); 2 not established (nominal μ .30: 16.655–16.765°) | pass |

  R4/R7 fail at μ 0.30 on every route (dry; release relies on oil), R4 also at μ 0.15 on mc777_55 / _102 (0.289–0.297).
  Worse of the two pivots (b, c): R4 20, R7 16, R8 8, push 12 of 48 (+ 2 not established).
- (c) also moves six holes and leaves SliderBody_MidPlate2 0.06 mm of wall (1.00 as built).
- Sear tail with the blind hole: 92.3 MPa at the mouth (600 N, μ 0.30), 83.9 without the hole, against 138 (6061, CAD)
  / 251.5 (7075) MPa: R9(d) passes. The 0.201 mm wall at the hole mouth is listed for TRIG-09.
- **The closing push angle (latching phase, `relax()`) is not step-independent**: spread over step levels up to 2.4°
  on v3, 5.1° on asbuilt17, non-monotone. A push status is counted only where it is the same at every level computed
  (/1, /2, /4 everywhere; /8, /16 on v3c17 μ 0.30 and asbuilt17: 22 runs added). v3c17 nominal μ 0.30 is **not
  established** (16.734 / 16.675 / 16.659 / 16.655 / 16.765°, limit 16.70°). Doc §8.1, `nut_pivot_push_steps.md`.
  Convergence task requested: SUP-1796158780. Break, R3, R4, hold and pull hold to ≤ 0.00024°, 0.00016 mm, 0.01 N.
- Found on the way: the CAD assigns 6061-T6 to all four latch parts; the nut screw has 0.15 mm radial play in NutV2;
  MidPlate2's 1.0 mm wall at the nut screw (request to CAD).

## Acceptance
| # | Line (short) | Verdict | Numbers | Shown by |
|---|---|---|---|---|
| 1 | Bore, screw, plate holes coaxial at B(−185.9867, 16.0); where the simulator polygon and 17.0 come from; outline and pivot of the as-built parts and of v3 | PASS | simulator nut = `Handoff_2026-11-29/data/latch_geom_nut_frame.json` "nut", frame N origin = nut axis of `Nut_Slider_study.step` = B z 17.0; as-built drawn and run about the bore; v3 candidate = that nut placed at z 16 (1.0 mm below) + v3 features about z 16 | doc §1, `nut_pivot_nut_bases.png`; CAD-02 `nut_pivot` (merged) |
| 2 | As-built on CAD outlines (NutV2, Sear, both trigger halves by y layer) about the bore; old polygon only as labelled comparison | PASS | asbuilt16/17 from the merged CAD-02 snapshot via TRIG-16's loader (no second reader); trigger bands y 1.0 / 3.0 / 4.5 / bracket identical; legacy17 labelled comparison | doc §3; `python docs/trigger_v3/nut_pivot_study.py audit_out/trig14/runs.jsonl 4 main,tband` then `nut_pivot_tables.py` |
| 3 | True runs at both pivots, v3 nominal + worst 20, μ 0.05/0.15/0.30, 517/600 N: capture, break, R3, R4, R7, hold, pull, string arm; side by side; status changes listed; worse of the pivots | PASS (rules themselves FAIL as listed) | 48 runs per route + 18 as-built; flips: R8 (8, z 16 fails), push (12, z 17 fails at every step level; 2 more not established), R4 (1); worse: R4 20, R7 16, R8 8, push 12 + 2 not established of 48 | doc §4, `nut_pivot_tables.md` |
| 4 | ≥ 3 alternatives with numbers and CAD cost; pick by NS 5.6 | PASS | (a)/(b)/(c) table; pick (b); (c): MidPlate2 wall 1.00 → 0.06, nut wall 2.50 → 2.39, six holes | doc §6; `nut_pivot_bore_walls.py` |
| 5 | Item 2: latched nut-sear contact vs corners, both pivots, tolerance extremes, next to R3 | PASS (R1 FAILS on the as-built, reported) | as-built: on the sear's vertex (0.000), 1.138 from the nut corner (0.988 with the screw play); v3: patch edge ≥ 1.173 mm, R3 ≥ 0.846 | doc §5, §3.2 |
| 6 | Nothing relaxed; frozen presets untouched; pivot change via CORE | PASS | `git diff --name-status origin/main...HEAD`: no file under data/, no check or test edited; generator default unchanged (test); CORE-1796148262 | doc §6, §10 |
| 7 | Step and lattice independence on the runs reported; pytest green | PASS for TRIG-01's quantities; push angle NOT step-independent (reported) | break ≤ 0.00024°, R3/R4 ≤ 0.00016 mm, pull ≤ 0.01 N; push min moves ≤ 2° (v3), 5° (asbuilt17); suite: full suite 504 tests (before the last refactor): 503 passed, 1 failed = `test_asbuilt_geometry::test_no_existing_module_imports_the_reader` (the generator imported the reader); fixed by passing the outline as a parameter, then `test_asbuilt_geometry.py` + `test_trig14.py` 28 / 28 pass on the final head; the full suite was not rerun after that change (only the `cad_nutv2` path of `trigger_v3.py` changed; the default path is tested bit-identical) | doc §8; `python -m pytest -q` |
| 8 | SUP 02:25: y bands and common width per pair before any plan-view run; stress on the common width; blade rounding stated; edge treatments with and without | PASS | nut-sear 6.80 / v3 6.6; sear-trigger 10.50 (8.5 with chamfers) / v3 6.0; nut-closer 2 × 0.90 / v3 2 × 0.80 | doc §2, §3 |
| 9 | SUP 02:40 / 03:00: trigger tab notch; sear blind hole section at 517 and 600 N | PASS | tab: y 1.0 band with notch and y 3.0 without give identical runs; hole section 92.3 MPa max (83.9 without) vs 138 / 251.5 | doc §3, §3.1 |
| 10 | SUP 04:20: build on TRIG-16's loader | PASS | `asbuilt_geometry.load_asbuilt` only | `nut_pivot_cases.asbuilt_spec` |
| 11 | SUP 06:55: first, where the nut bears latched; surfaces and edge distances; 0.0140 supersedes 0.095; limits of the sections; TriggerSpringSupport reach; sear mouth; no trimesh in tests | PASS | §3 first paragraph; bands run both outlines; support: trigger ≥ 0.607, sear ≥ 3.28 mm; mouth wall 0.201 listed; test_trig14 uses no trimesh | doc §3, §7 |
| 12 | Gabriel: bore stands; compare routes, supervisor picks; NutV2 6.8 with 3 mm groove intended | PASS | routes compared, (b) recommended, NutV2 6.8 used as is | doc §6 |
| 13 | Request TRIG-1796122867: CAD-12 values used, what each changes, say which source | PASS | read from `origin/task/CAD-12` (not merged) | doc §9 |
| 14 | SUP 14:15: CAD-03 zones re-read | PASS | support +0.2306 z (`origin/task/CAD-03`, not merged): 0.607 mm; MidPlateV2 |y| 5.5 not in any contact | doc §7 |
| 15 | SUP 15:40: each run says which trigger outline | PASS | as-built: CAD R 26 blade (y 0 face); v3: legacy-based v3 trigger | doc §3, §4 |

## Assumptions
- Springs: preset torques (trigger 150 N·mm, sear 15 N·mm), assumed; CAD has none (CAD-12 `springs`).
- Nut angle limits −15 / 46° (preset), assumed; CAD has no nut stop.
- Closer: the legacy closer bushing polygon for every design (CAD closer read by CAD-12, orientation unresolved).
- String: the twin's carriage-seat string (r 1.5), arm 0.11–0.13 mm below the CAD groove's 9.083 (stated, §4).
- 600 N: the draw_force hook force handed to latch_contact is replaced; nothing else changes (tested).
- Hertz: E* 115 385 MPa steel/steel (v3 patch width), 38 660 MPa 6061/6061 (as-built corner), assumed handbook E, ν.
- Sy 503 (7075-T6) and 276 MPa (6061-T6), handbook, assumed; R9(d) SF 2.
- Sear tail free body: N_st + μ N_st tangential in the worse sense; spring seat load ignored.
- Nut screw play ±0.15 mm (CAD-12 reduced shank r 1.35 in r 1.5), applied as a rigid shift of the whole nut.
- v3: trigger outline is the v3 one (legacy trigger below z −3), not the CAD R 26 blade; finger radius 38 mm.
- CAD-12 and CAD-03 values read from `origin/task/CAD-12` and `origin/task/CAD-03` (not merged when run).

## Alternatives considered
Doc §6: routes (a), (b), (c) with CAD cost and the 48-run comparison above. Pick (b) (NS 5.6: CAD numbers, no plate wall
to 0.06 mm, no hole moved, dry closing push 33.7° vs 14.2°); it costs R8 at 600 N μ 0.15 by 1.0–2.4 N (TRIG-04's budget).
The supervisor picks (Gabriel 2026-12-01). All routes rebuild from `nut_pivot_cases.v3_spec("a16"|"b16"|"c17")`.

## What I did not do or check
- The full suite ran once, on the commit before the last refactor (503 / 504, the one failure fixed by it); after the
  refactor only the two affected test files were rerun (28 / 28), not the whole suite (Winder CPU-bound, session end).
- No rule, check, threshold, preset or frozen file changed; no preset written (requested from CORE).
- The CAD closer bushing is not modelled; nut-closer results are the legacy closer on each nut. No closer stress rule.
- R9a/b/c, R5, R10, R11, R13 and the B1 midarm eye were not evaluated (other tasks); Hertz numbers are reported only.
- The as-built trigger halves' 0.5 chamfers: which edges carry them is unread; widths given with and without.
- The v3 runs use the reviewer's 7 instances, not a new Monte Carlo at the new pivot.
- The pull is the twin's reported (legacy) pull; TRIG-12 (parked) found the contact statics higher.
- The trigger outline of v3 is still not the CAD R 26 blade (15:40 line): stated, not changed here.
- The latching phase (`relax()`) is not converged in step: the push angle moves by up to 2–5°. Not fixed here (it is
  the solver, outside this task's acceptance); it needs its own TRIG task like TRIG-01 for the pull statics.
- Request TRIG-1796147824 (CAD-03 rework: midarm/closer statement withdrawn, IF-2 volumes) belongs to the B1/IF-2 task;
  only the sentence in §7 that repeated the withdrawn statement was corrected.

## For the next lane
- CORE: CORE-1796148262 (as-built preset = CAD-outline spec + bore 16 together; v3 route (b) preset if picked).
- CAD: CAD-1796148268 (MidPlate2 1.0 mm wall; 6061 assignment).
- TRIG-10 / CAD-05: build the nut on NutV2 about the bore B(−185.9867, 16.0) (`nut_base: "cad_nutv2"`), not on the
  simulator nut. TRIG-09: sear blind-hole mouth wall 0.201 mm. TRIG-04: R8 at 600 N, μ 0.15 on route (b) 31.05–32.38 N.
- Tools: `docs/trigger_v3/nut_pivot_cases.py` (designs, 600 N override), `nut_pivot_study.py` (resumable, `procs` arg),
  `nut_pivot_tables.py`, `nut_pivot_figures.py`, `sear_tail_section.py`, `nut_pivot_neighbours.py`,
  `nut_pivot_bore_walls.py`; runs in `audit_out/trig14/runs.jsonl` (git-ignored).
