# TRIG-14 Nut pivot at the CAD bore (z 16.0): the latch run where the nut really turns
Branch `task/TRIG-14`, 33 TRIG-14 commits (including this one), rework 3 on 2026-12-02 on Winder, its last step (TRIG-20 merged, every run again) on MSI the same day. Identities px2-winder@ and px2-msi@users.noreply.github.com only.
Every latch number is `simulated` (2D latch twin, rigid, Coulomb, quasi-static) on the merged simulator (branch head
28654b54 + this rework, TRIG-12 and TRIG-20 included); geometry is CAD or derived from CAD; springs, friction, E and Sy are
`assumed`. Nothing measured, nothing validated. Doc: `docs/trigger_v3/nut_pivot.md` (§0 lists what rework 3 changed).

## Result
- **All 478 runs regenerated on the merged simulator, twice**: after TRIG-12 (Winder, `audit_out/trig14r3`) and again
  after TRIG-20 was merged during the rework (MSI, `audit_out/trig14r5/runs.jsonl`, sets main, tband, pushfine, step,
  lattice, play, chord; 2 workers, 14 MemoryError runs re-run with 1; 0 errors). Every table and figure is from the
  second set. TRIG-20 (R1/R3/R4 to the true features on the v3 specs) moves v3 R1 ≤ 0.0005, R3 ≤ 0.0011, R4 ≤ 0.0013 mm
  and nothing else (break, hold, pull, forces, push, sear tail, figures identical); one status changes: v3a16
  mc777_102 600 N μ 0.15 R4 0.29996 FAIL → 0.30088 PASS, route (a) R4 20 → 19 (doc §0.1). Since TRIG-12 the twin's pull is the governing model and N_ns /
  N_st the force envelope. Break, R3, R4, hold and push are identical to the pre-merge runs on 157 of 162 step-1 runs
  (5 v3b16 μ 0.30 runs: break ≤ 0.0032°, R4 ≤ 0.0005 mm, no status change). Pull × 1.07–1.85, N_ns × 1.04–1.21,
  N_st × 1.12–1.95.
- **As built (CAD NutV2, Sear, TriggerLeft y 0 face, CAD pivots), the latch does not hold** at z 16 or z 17, any μ,
  517 or 600 N: sear R 1.25 notch on the trigger's R 0.25 catch fillet, hold +36.58°, break 0°, pull 0 N. The nut bears
  on the sear's Chamfer1 **vertex** (0.000 mm from the sear corner, 1.138 from the nut's shelf corner): the trigger v1
  pattern. Unchanged by the merge.
- **v3 routes, 48 runs each** (nominal + 7 worst instances × μ 0.05/0.15/0.30 × 517/600 N):

| route | string arm mm | R4 fails | R7 fails | R8 fails (limit 30 N at μ .15, 45 N at μ .30) | closing-push fails | R1, R3, R6, capture, interference |
|---|---|---|---|---|---|---|
| (a) as committed, z 16 | 8.500 | 19 | 16 | 32 (μ .15: 34.42–40.57; μ .30: 60.09–70.98) | 0 | pass |
| **(b) NutV2, z 16 (recommended)** | 8.971 | 19 | 16 | 32 (μ .15: 35.31–41.41; μ .30: 61.72–72.52) | 0 (min 33.7°) | pass |
| (c) NutV2, bore to z 17 | 7.970 | 20 | 16 | 32 (μ .15: 33.34–39.23; μ .30: 58.08–68.52) | 12 at every step level /1–/16 (μ .30, 14.93–16.04° < 16.70°); 2 not established | pass |

  R8 fails on every route at μ 0.15 already at 517 N nominal (34.32 / 35.48 / 36.20 N on c / a / b): it no longer
  separates the routes. Worse of the two pivots (b, c): R4 20, R7 16, R8 32, push 12 of 48 (+ 2 not established).
  On v3a16 and v3c17 the reported pull is governed by `statics_cad_seat`, whose 9.0831 arm belongs to NutV2 about the
  z 16 bore only (v3c17 on its own arm: 31.96 N, still FAIL): request SUP-1796183840.
- **Sear tail R9(d) FAILS on the CAD material** (6061-T6, 138 MPa at SF 2): 163.8 MPa at 600 N, μ 0.30 (tail tip, 0.9 mm
  before the contact), 153.9 MPa through the hole mouth (139.9 without the hole), 141.1 MPa at 517 N, μ 0.30. Passes on
  7075-T6 (SF 3.07). Hole shallower or removed: still 163.8 (the governing cut is beyond the hole). Tail outline offset
  0.15 mm outward: 136.6 MPa, PASS. Listed for TRIG-09.
- (c) also moves six holes and leaves SliderBody_MidPlate2 0.06 mm of wall (1.00 as built). Pick (b) unchanged.
- **The closing push angle is not step-independent** (latching phase, `relax()`): spread up to 2.4° on v3 and 5.1° on asbuilt17 over step levels (identical to the pre-merge values). Status
  counted only where the same at every step level computed. Break, R3, R4 and pull hold to ≤ 0.00024°, 0.00016 mm, 0.01 N except v3b16 at μ 0.30 on the merged simulator (break ≤ 0.0039°, R4 0.0006 mm, pull 0.02 N; no status change; SUP-1796188280). The as-built hold angle depends on the outline chord (36.58° at 0.002 mm, 38.18° at 0.0005; hand check 37.4°), as before the merge; now listed.

## Answers to audit TRIG-14.3
| # | Finding | Answer |
|---|---|---|
| 1 | Route R8 numbers and counts stale after the TRIG-12 merge; the pick rests on the legacy pull | Every run regenerated (478, all seven sets) on the merged simulator; `nut_pivot_tables.json/.md`, `nut_pivot_push_steps.md`, `nut_pivot_compact.md` (new generator `nut_pivot_compact.py`) and doc §3–§8 restated. My numbers equal the auditor's `rerun.log` (v3b16 517 N μ 0.15 36.20; 600 N μ 0.30 72.52; v3c17 600 N μ 0.15 39.23; v3a16 517 N μ 0.05 20.38; legacy17 517 N μ 0.15 19.97). R8 fails 32 of 48 on every route; the pick (b) now rests on the closing push and the CAD cost only (doc §6, the old rationale withdrawn there). |
| 2 | Sear tail R9(d) FAILS on 6061 | Confirmed, same numbers (163.8 / 153.9 / 139.9; 141.1; 137.8 / 146.7). Doc §3.1 says FAIL; "passes on either material" withdrawn. Options for TRIG-09 computed (`sear_tail_section.py` → `alternatives_for_TRIG09`): shallower hole / no hole do not fix it (163.8), 0.15 mm wider tail does (136.6), 7075 does (SF 3.07). |
| 3 | N_ns / N_st, Hertz and patch numbers legacy | All on the envelope: §3 table and Hertz (sear-trigger p0 1601 MPa at 517 N μ 0.15, 1960–2178 at 600 N μ 0.30), §5 patch b ≤ 0.050 mm (edge ≥ 1.172 mm, R1 still passes on v3). The "legacy … what the twin reports" sentence and "TRIG-12 (parked)" are corrected. |
| out of scope | guard test; CRLF scripts | Added `test_committed_tables_match_the_simulator_on_this_branch` (recomputes v3b16 nominal 517 N μ 0.15: pull, N_ns, N_st, break, R4 against `nut_pivot_tables.json`). The five TRIG-14 `.py` under `docs/trigger_v3/` are LF. |
| found on the rerun | — | (i) v3b16 break moves ≤ 0.0039° between step levels at μ 0.30 on the merged simulator (pre-merge: one lattice step), SUP-1796188280; (ii) `statics_cad_seat` arm 9.0831 applied to z 17 and simulator-nut designs, SUP-1796183840; (iii) as-built hold depends on the chord (36.58 / 38.18°), pre-existing, now listed; (iv) play runs reach N_st 1038.5 N, 1.4 % above the centred value the tail check uses; (v) `nut_pivot_tables.py` / `nut_pivot_compact.py` print their markdown with LF on Windows (stdout was CRLF, the cause of the 2026-12-02 line-ending failure for the .md outputs). |

Audit TRIG-14.2 was a PASS with no findings.

## Answers to audit TRIG-14.1
| # | Finding | Answer |
|---|---|---|
| 1 | Push angle not converged; status counted as fact; no request | Fixed in the reporting. 22 more runs at step /8 and /16 (v3c17 all 8 cases at μ 0.30, asbuilt17 nominal × 3 μ); my /8, /16 on v3c17 nominal μ 0.30 equal the auditor's (16.655 / 16.765). A push status is now counted only where it is the same at every step level computed: v3c17 12 FAIL at every level (max 16.04° over /1–/16), 2 **not established** (nominal μ 0.30, both loads); asbuilt17 μ 0.30 FAIL at every level (14.03–16.55). "(c) fails the dry closing push at nominal as well" withdrawn. Doc §8.1, `nut_pivot_push_steps.py` → `nut_pivot_push_steps.md`. Request SUP-1796158780 filed for the convergence task. Pick unchanged (b ≥ 33.72°, c ≤ 17.13° at every level). |
| 2 | CORE request recipe raises ValueError | Route (b) spec committed as data: `docs/trigger_v3/nut_pivot_v3b16_spec.json` and the outline `nut_pivot_nutv2_outline_B.json` (`make_v3b16_spec.py`); `test_trig14::test_route_b_spec_file_regenerates_from_its_parameters` checks bit-identical regeneration and that it equals the spec the study ran (`v3_spec("b16")`). Corrected request CORE-1796158719. |
| 3 | `trigger_v3.py` CRLF | Back to LF: `git diff --stat db67cf9bf740 HEAD -- px2_twin/sims/latch_contact/trigger_v3.py` → 25+ / 3−; `git ls-files --eol` → `i/lf`. No other file of this task changed its line endings against the base. |
| note | reviewer runs git-ignored | Request CORE-1796158820. |

## Answer to the rework of 2026-12-02 (SUP: tests fail on main after merge)
`tests/test_line_endings.py::test_no_cr_outside_legacy_list` (CORE-29, merged after audit #2) failed on seven files of
this task written with CRLF: `nut_pivot.md`, `nut_pivot_tables.md`, `nut_pivot_tables.json`, `nut_pivot_bore_walls.json`,
`nut_pivot_neighbours.json`, `nut_pivot_sear_tail.json` (all `docs/trigger_v3/`) and `px2_twin/sims/latch_contact/test_trig14.py`.
Converted to LF, bytes otherwise unchanged (`git diff --ignore-cr-at-eol --stat` on them is empty; 15 047 CRLF → LF, no lone CR).
Cause fixed at the source: the four writers (`nut_pivot_tables.py`, `nut_pivot_bore_walls.py`, `nut_pivot_neighbours.py`,
`sear_tail_section.py`) now pass `encoding="utf-8", newline="\n"`. No number, rule or test changed; the test is not edited.
`python -m pytest -q tests/test_line_endings.py px2_twin/sims/latch_contact/test_trig14.py` → 10 passed.
Not converted: the three TRIG files on the test's LEGACY list (TRIG-16's `asbuilt_geometry.py`, its test and
`asbuilt_geometry_tables.json`); they pass as listed and belong to TRIG-16.

## Acceptance
| # | Line (short) | Verdict | Numbers | Shown by |
|---|---|---|---|---|
| 1 | Bore, screw, plate holes coaxial at B(−185.9867, 16.0); where the simulator polygon and 17.0 come from; outline and pivot of the as-built parts and of v3 | PASS | simulator nut = `Handoff_2026-11-29/data/latch_geom_nut_frame.json` "nut", frame N origin = nut axis of `Nut_Slider_study.step` = B z 17.0; as-built drawn and run about the bore; v3 candidate = that nut placed at z 16 (1.0 mm below) + v3 features about z 16 | doc §1, `nut_pivot_nut_bases.png` |
| 2 | As-built on CAD outlines about the bore; old polygon only as labelled comparison | PASS | asbuilt16/17 via TRIG-16's loader; trigger bands y 1.0 / 3.0 / 4.5 / bracket identical; legacy17 labelled comparison | doc §3; `python docs/trigger_v3/nut_pivot_study.py audit_out/trig14r5/runs.jsonl 2 main` (then `tband`), `nut_pivot_tables.py` |
| 3 | True runs at both pivots, v3 nominal + worst, μ 0.05/0.15/0.30, 517/600 N; side by side; status changes; worse of the pivots | PASS (rules themselves FAIL as listed) | 48 runs per route + 18 as-built; flips between pivots: push 12 (z 17 fails), R4 1 (0.302 / 0.298); R8 fails on both (32 / 32); worse: R4 20, R7 16, R8 32, push 12 + 2 not established of 48 | doc §4, `nut_pivot_tables.md`, `nut_pivot_compact.md` |
| 4 | ≥ 3 alternatives with numbers and CAD cost; pick by NS 5.6 | PASS | (a)/(b)/(c); pick (b); (c): MidPlate2 wall 1.00 → 0.06, nut wall 2.50 → 2.39, six holes | doc §6 |
| 5 | Item 2: latched nut-sear contact vs corners, both pivots, tolerance extremes, next to R3 | PASS (R1 FAILS on the as-built, reported) | as-built: on the sear's vertex (0.000), 1.138 from the nut corner (0.988 with the screw play); v3: patch edge ≥ 1.172 mm, R3 ≥ 0.846 | doc §5, §3.2 |
| 6 | Nothing relaxed; frozen presets untouched; pivot change via CORE | PASS | no file under `data/`, no check, threshold or test of the latch changed by this task (`git diff --stat 28bad5f6 HEAD -- data px2_twin tests`: only `test_trig14.py`, one test added); CORE-1796148262 / CORE-1796158719 | doc §6, §10 |
| 7 | Step and lattice independence on the runs reported; pytest green | **FAIL as written on two quantities, no status affected**: v3b16 break at μ 0.30 moves 0.0039° between step levels on the merged simulator (TRIG-01 tolerance 0.001°); as-built hold 36.58 / 38.18° with the outline chord (tolerance 0.01°). PASS for everything else. Push angle NOT step-independent (reported, statuses counted only where settled, §8.1). Tests: `python -m pytest -q px2_twin/sims/latch_contact tests/test_drift.py tests/test_line_endings.py` 229 passed, exit 0, on cc0def61 (`audit_out/trig14r5/pytest_full.txt`, MSI) | break ≤ 0.00024°, R3/R4 ≤ 0.00016 mm, pull ≤ 0.01 N, except v3b16 μ 0.30: break ≤ 0.0039°, R4 0.0006 mm (no status change, SUP-1796188280); lattice 2^-8/2^-10: 0 change; push spread ≤ 2.4° (v3) / 5.1° (asbuilt17) | doc §8, §8.1 |
| 8 | SUP 02:25: y bands and common width per pair; stress on the common width; blade rounding; edge treatments | PASS | nut-sear 6.80 / v3 6.6; sear-trigger 10.50 (8.5 with chamfers) / v3 6.0; nut-closer 2 × 0.90 / v3 2 × 0.80 | doc §2, §3 |
| 9 | SUP 02:40 / 03:00: trigger tab notch; sear blind hole section at 517 and 600 N | PASS (R9(d) FAILS on 6061, reported) | tab bands identical; tail 163.8 MPa max, mouth 153.9 (139.9 without the hole) vs 138 (6061) / 251.5 (7075); options for TRIG-09 | doc §3, §3.1 |
| 10 | SUP 04:20: build on TRIG-16's loader | PASS | `asbuilt_geometry.load_asbuilt` only | `nut_pivot_cases.asbuilt_spec` |
| 11 | SUP 06:55: where the nut bears latched; 0.0140 supersedes 0.095; section limits; TriggerSpringSupport reach; sear mouth; no trimesh in tests | PASS | §3 first paragraph; support: trigger ≥ 0.607, sear ≥ 3.28 mm; mouth wall 0.201 listed; `test_trig14` uses no trimesh | doc §3, §7 |
| 12 | Gabriel: bore stands; compare routes, supervisor picks; NutV2 6.8 with 3 mm groove intended | PASS | routes compared, (b) recommended | doc §6 |
| 13 | Request TRIG-1796122867: CAD-12 values used, what each changes, source | PASS | doc §9 | doc §9 |
| 14 | SUP 14:15: CAD-03 zones re-read | PASS | support +0.2306 z: 0.607 mm; MidPlateV2 \|y\| 5.5 not in any contact | doc §7 |
| 15 | SUP 15:40: each run says which trigger outline | PASS | as-built: CAD R 26 blade (y 0 face); v3: legacy-based v3 trigger | doc §3, §4 |

## Assumptions
- Springs: preset torques (trigger 150 N·mm, sear 15 N·mm), assumed; CAD has none (CAD-12 `springs`).
- Nut angle limits −15 / 46° (preset), assumed; CAD has no nut stop.
- Closer: the legacy closer bushing polygon for every design (CAD closer orientation unresolved in CAD-12).
- Pull and forces: the twin's merged models (TRIG-12) as they are; the `statics_cad_seat` arm 9.0831 is applied by the
  twin to every design (stated, request SUP-1796183840).
- 600 N: the draw_force hook force handed to latch_contact is replaced; nothing else changes (tested).
- Hertz: E* 115 385 MPa steel/steel (v3 patch width), 38 660 MPa 6061/6061 (as-built), assumed handbook E, ν.
- Sy 503 (7075-T6) and 276 MPa (6061-T6), handbook, assumed; R9(d) SF 2.
- Sear tail free body: N_st (envelope) + μ N_st tangential in the worse sense; spring seat load ignored; the beam
  formula used 0.9 mm from the contact. TRIG-09 option geometry (outline offsets, hole depths) derived, not CAD.
- Nut screw play ±0.15 mm (CAD-12), a rigid shift of the whole nut.
- v3: trigger outline is the v3 one (legacy trigger below z −3), not the CAD R 26 blade; finger radius 38 mm.
- CAD-12 and CAD-03 values as read in the earlier rounds (doc §7, §9).

## Alternatives considered
Doc §6: routes (a), (b), (c) with CAD cost and the 48-run comparison above. Pick (b) (NS 5.6: CAD numbers, no plate wall
to 0.06 mm, no hole moved, dry closing push 33.7° vs 14.2°). R8 fails on all three alike (32 of 48), so it is not a
cost of (b) against the others any more. All routes rebuild from `nut_pivot_cases.v3_spec("a16"|"b16"|"c17")`.
Sear tail options for TRIG-09: doc §3.1.

Acceptance 7 (convergence, two quantities over TRIG-01's tolerance, no status affected). Options weighed:
(1) fix the break in `sim.py`'s pull statics: the shift appeared with the TRIG-12 merge and lives in TRIG-12's model;
changing it here would change a merged model under its owner and under audit TRIG-14.3's instruction (SUP/TRIG-12
decides) → requested, SUP-1796188280; (2) judge the break on a coarser lattice or at one step level only: that redefines
the convergence check → not done; (3) the as-built hold: refine the chord further (0.0005 already gives 38.18° against
the true-arc hand check 37.4°, so the faceted polygon does not converge to it from either side; the as-built parts have
no generator features for an exact contact) → reported with the hand check, status margin 38°. Picked: report (1) and
(3) as FAIL with numbers; no rule depends on either.

## What I did not do or check
- The full suite was not run (CPU rule of 2026-12-01: left to `merge-audited`); run instead: latch_contact package + `tests/test_drift.py` + `tests/test_line_endings.py`, 229 passed, exit 0, on cc0def61 (the regenerated tables in; the guard test `test_committed_tables_match_the_simulator_on_this_branch` passes on them).
- Winder's run files (`audit_out/trig14`, `trig14r3`, `trig14r4`) went with Winder's retirement (2026-12-02 08:17);
  everything committed is regenerated from MSI's `audit_out/trig14r5`. The pre-TRIG-12 "before" column of the
  compact table is read back from the committed `nut_pivot_tables.json` at fab21ec8, not re-run.
- 14 of the 478 runs on MSI ended in MemoryError (2 workers, four loops on a 15.8 GB PC); moved aside to
  `audit_out/trig14r5/errors_memory.jsonl` and re-run with 1 worker, all completed (event filed).
- I did not change TRIG-12's pull model (fixed CAD-seat arm on z 17 designs): requested (SUP-1796183840).
- The break shift on twelve v3b16 μ 0.30 runs after the merge (≤ 0.0039°, step-level spread on the merged simulator):
  cause not traced (SUP-1796188280).
- My command to stop my own study processes to add fields (`taskkill /F /T` on the study's bash and python PIDs) was
  denied by the permission system; the run went on unchanged, so the step-1 main rows do not carry the new per-model
  fields (`pull_models_N`, `force_envelope`); later sets do. The three nominal per-model figures in the doc come from
  a separate run of `nut_pivot_cases.run_job`.
- The CAD closer bushing is not modelled; nut-closer results are the legacy closer on each nut.
- R9a/b/c, R5, R10, R11, R13 and the B1 midarm eye were not evaluated (other tasks); Hertz numbers are reported only.
- Which y-face edges carry the as-built trigger's 0.5 chamfers is unread; widths given with and without.
- The v3 runs use the reviewer's 7 instances, not a new Monte Carlo at the new pivot.
- The trigger outline of v3 is still not the CAD R 26 blade (15:40 line).
- The latching phase (`relax()`) is not converged in step (SUP-1796158780).

## For the next lane
- SUP: SUP-1796183840 (cad_seat arm on designs that are not NutV2 about z 16), SUP-1796158780 (push convergence).
- CORE: CORE-1796148262 item (1), CORE-1796158719 (route (b) preset from `docs/trigger_v3/nut_pivot_v3b16_spec.json`),
  CORE-1796158820 (reviewer runs).
- CAD: CAD-1796148268 (MidPlate2 1.0 mm wall; 6061 assignment).
- TRIG-09: sear tail R9(d) FAIL on 6061 at μ 0.30 (163.8 / 141.1 MPa vs 138) with options (doc §3.1); blind-hole mouth
  wall 0.201 mm. TRIG-04: R8 fails on every route at μ 0.15 from 517 N (34–41 N) and at μ 0.30 (58–73 N).
- TRIG-10 / CAD-05: build the nut on NutV2 about the bore B(−185.9867, 16.0) (`nut_base: "cad_nutv2"`).
- Tools: `nut_pivot_cases.py`, `nut_pivot_study.py` (resumable, `procs` arg), `nut_pivot_tables.py`,
  `nut_pivot_compact.py` (new), `nut_pivot_push_steps.py`, `nut_pivot_figures.py`, `sear_tail_section.py`,
  `nut_pivot_neighbours.py`, `nut_pivot_bore_walls.py`; runs in `audit_out/trig14r5/runs.jsonl` (git-ignored; MSI), `nut_pivot_old_rows.py` (pre-TRIG-12 rows from git).
  `test_trig14::test_committed_tables_match_the_simulator_on_this_branch` fails if latch_contact changes under the tables.
