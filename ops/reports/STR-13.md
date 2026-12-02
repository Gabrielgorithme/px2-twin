# STR-13 Best build on the anchors and the limb stack the CAD accepts: the map re-run inside CAD-10's envelope

Branch `task/STR-13`, 19 commits on top of main (this one included), 2026-12-02, WINDER. This is the rework of audit STR-13.1. The first report is archived in `ops/reports/_archive/STR-13.audit1.md`.

## Result

All values are `simulated`. E 35 is `assumed` (E 30-40 in the tables) and the bolt efficiency 0.65 is `assumed`. Every pick holds ≥ 5 N at brace and is the best of a coarse global pass plus seeded local searches.

| family | best reachable build | stored J [E30-E40] | fill | peak at nut N E35 / E40 | hand as-built N | bolt J at 0.65 | cable window (tensioned; strain ≤ cap + 0.003) |
|---|---|---|---|---|---|---|---|
| today (517 N, 1.00 %, 20 mm) | knob B(-188.19, 27.68) | 19.76 [16.94-22.59] | 0.263 | 517 / 591 | 114.0 | 12.84 | - |
| **P2 Gabriel: ≤ 0.77 %, 30 mm full width** | between-limbs bracket B(-120.0, ±78.1) | **15.89** [13.62-18.16] | 0.209 | 532 / **607** | 99.3 | **10.33** | 0 / +1.0 mm |
| P2, 30 mm | body-plate bracket B(-143.8, ±45.0) | 15.41 | 0.239 | 450 / 515 | 94.1 | 10.02 | 0 / +1.0 |
| P2, 25 mm | between-limbs B(-118.8, ±78.1) | 13.18 | 0.209 | 439 / 501 | 81.6 | 8.57 | 0 / +1.0 |
| P2, 25 mm | body-plate B(-142.5, ±43.8) | 12.80 | 0.242 | 369 / 422 | 77.8 | 8.32 | 0 / +1.0 |
| P1 acceptance 3: 517 N, ≤ 1.0 %, ≤ 30 mm | body-plate bracket B(-126.6, ±29.7), 30.0 mm | 24.82 [21.28-28.37] | 0.334 | 517 / 591 | 136.3 | 16.13 | −0.25 / +1.0 |
| P1, ≤ 25 mm | body-plate bracket B(-149.7, ±31.9), 25.0 mm | 22.22 | 0.296 | 517 / 591 | 123.9 | 14.44 | −0.25 / +1.0 |
| P1, strings only | knob slot B(-188.19, 27.68), 20.5 mm | 19.81 | 0.263 | 517 / 591 | 115.6 | 12.88 | 0 / +1.0 |

- **No build reaches 11 J at the bolt at 0.77 %.** That needs 16.92 J stored. The best is 15.89 J (10.33 J at the bolt), 1.03 J short. With brace tension only > 0 the best is 16.11 J (3.6 N at brace), still short. The strain is not relaxed; this goes to Gabriel as the best numbers (§ For the next lane).
- **41 J stored is not reached by any carrier**: 16.18 J short at 1.0 %, 25.11 J short at 0.77 %. The cam proposal stays in STR-03 / STR-14.
- **What each carrier buys over today** (P1 / P2): strings only +0.05 J / none valid; new Tensioner +0.15 J / none; bracket on today's stack +2.46 J / −6.58 J; bracket and 30 mm stack +5.06 J / −3.87 J.

### Audit STR-13.1, answered

| # | Finding | What changed | Numbers now |
|---|---|---|---|
| F1 | P2 search local, missed B(−120, ±75) | New `buildable_global.py`. Coarse pass: 15 mm grid over body and between regions, 76 anchors × 5 cable lengths × 2 strain lines = 760 roots. Then the best two roots ≥ 20 mm apart per carrier and family seed the compass search, refined to < 0.1 J. Run for P1 too. All tables regenerated; §2's "every anchor runs into the slack edge", the "17 N → 14.68 J" line and the probe claim are withdrawn | between P2: 15.663 J at B(−120, 75) (the auditor's point, reproduced) → **15.888 J at B(−120, 78.1), 5.1 N**. Body P1 30 mm: 24.71 → **24.82 J** at B(−126.6, 29.7) (found from the second seed). Table 4 at floors 0/5/10/15 N: between 16.11 / 15.89 / 15.47 / 14.78 J; body 15.55 / 15.41 / 14.96 / none. Table 5: lowest strain without slack 0.630 % between, 0.705 % body (the first report's 0.743 / 0.725 % came from a local sample) |
| F2 | P2 picks have no string-length tolerance | Pick rule: brace tension ≥ 5 N at E 35, own width (`buildable.FLOOR_N`, in `evaluate`, tested). Each pick solved again at cable −0.5 … +1.0 mm and primary ±0.25 mm (`buildable_global tolerance`). Window column in Table 1. P2 at 25 mm has its own search (the 30 mm geometry at 25 mm has 4.2 N) | All picks stay tensioned over cable −0.5 … +1.0 mm (≥ 3.1 N at +1.0). Strain moves 0.014-0.016 %/mm of cable: between P2 0.7735 % at −0.25 mm, 0.7658 % at +0.25 mm (15.70 J). Rule for building: cut the cable long, never short |
| F3 | Root moment not an upper bound | `root_moment(carrier, post, curve)`: arm = distance to the farthest root point (riser front edge read from CAD-10's outline: (−235.64, 0.20)-(−235.64, 6.07)). Full rx·Fy − ry·Fx over every pose of the draw and every root point, plus the bound \|F\|max·\|r\|max. Tested | between P2 30 mm: in-plane max 8.07 N·m, bound 54.78 N·m (arm 139.4 mm); OutPlateV2 alternative 21.64 / 25.78 N·m. Body P2: 7.53 / 10.38 N·m |
| F4 | BAL-08 bolt masses | `buildable.md` header: 0.65 stands in for 154 / 250 / ~400 gr because BAL-08 is parked; 11 J is checked at 0.65 only | - |
| F5 | Label 'cad' (not one of the three) | Replaced by CAD-10's own labels (post size and pose margin `assumed`, poses `simulated`) in the tables, the summary and this report | no 'cad' label left in buildable*.md, the summary or this report |

Also taken from the audit's "outside the scope" notes: hand force against Gabriel's 120 N cap as well as the 100 N target; rear-stop forces over 600 N flagged; the between-limbs bracket route under the primary marked not checked (buildable.md §3).

Noticed and fixed: the P2 pick between the limbs is 532 N at E 35 but **607 N at E 40**, over 600 N if E is at the top of its range. At E 40 it would hold 600 N at 29.63 mm (15.69 J). The body-plate P2 pick is 515 N at E 40. Both are stated in buildable.md §1.

## Acceptance

| # | Line (short) | Verdict | Number | Command |
|---|---|---|---|---|
| 1 | Feasible set from CAD-10's merged file per carrier; flange R, pose margin from the file; STR-02 keep-out on top; which bound | PASS | flange R 7.5, keep-out R 8.0, pose margin 3.0, groove z 20.00 / 21.18, R6 end 132.079 read from the files (tested); STR-02 keep-out 42.565 per solve; "bound by" column in Table 1. Slot locus 5.0 mm in the file (task text 5.1) | `python -m pytest -q px2_twin/sims/string_opt/test_buildable.py` |
| 2 | CAD-10's nearest points solved exactly | PASS | B(−170.5, ±31.0): P1 20.59 J, P2 none (slack edge 0.781 %). B(−102.47, 60.18): P2 14.49 J (20 N at brace), P1 excluded by STR-02's keep-out. B(−101.44, 68.49), B(−101.30, 67.78), B(−100.53, 75.43): excluded by keep-out. B(−115, 45) "no carrier drawn": P1 24.65 J, P2 14.68 J | `python -m px2_twin.sims.string_opt.buildable points --workers 4` |
| 3 | Sweep re-run per region at 517 N, E 35, ≤ 1.0 %; refine until < 0.1 J; best not on a grid edge | PASS | coarse global pass, then 2 seeds per carrier and family; every search's last level moved < 0.1 J (convergence table). Edges reached are physical (region, R6 end, stock, strain), named in "bound by" | `python -m px2_twin.sims.string_opt.buildable_global coarse --workers 4`, then `search --workers 4` |
| 4 | Two width families; moved z centres; parts beside builds > 25 mm | PASS | `stack_z` (tested); parts in Table 1. The draw solve is planar (no z input) | `test_stack_grown_outward` |
| 5 | One table per carrier and family, today first; second table at today's hand force; rear stop from STR-09 | PASS | Table 1 (19 rows + today), Table 2, rear stop 317-667 N | `python -m px2_twin.sims.string_opt.buildable_report --workers 4; python -m px2_twin.sims.string_opt.buildable_tables` |
| 6 | Cable force on the post through the draw, groove z 21.18, root moment | PASS | peak 208-393 N at draw 140.8-145.5 mm; brace 6-59 N; moment over the whole draw at the true arm (F3) | Table 3 |
| 7 | What each carrier buys; 41 J gap | PASS | Result; gap 16.18 J (1.0 %) / 25.11 J (0.77 %) | buildable.md §9 |
| 8 | New files only in string_opt; draw_force, carriage_statics, STR-02 map untouched; presets bit-identical; no limit or test changed; tests green | PASS | `git diff --name-status origin/main...HEAD` lists only A (and the archive moves of this task's own files under docs/strings/_archive and ops/reports/_archive). No sim, core or preset file is changed, so every preset result is bit-identical by construction. Tests: see below | `git diff --stat origin/main...HEAD -- px2_twin/sims/draw_force px2_twin/sims/carriage_statics px2_twin/core data docs/strings/map*` (empty) |
| 9 | SUP 05:50: CAD track, absolute cable, own side, O3, B(−180, −40) | PASS | mesh track required on every solve; Ls absolute; all regions at y ≥ 22.0; B(−180, −40) is a crossed anchor 60.7 mm outside the body region | as before |
| 10 | SUP 06:55: anchors at the rear stop | PASS | CAD-10 r4 regions (swept from the rear stop); withdrawn points tested outside every region | `test_regions_are_symmetric_pairs_and_contain_cad10_points` |
| 11 | SUP 07:15 CORE-15: stock, section, I above 22.5 mm | PASS | Table 1 width column; `ripped_one_edge` not run | `test_section_line_states_stock_and_bound` |
| 12 | Gabriel 0.77 %: widest limb at 0.77 % and 600 N, 25 and 30 side by side, no rip, 11 J floor | PASS (11 J not reached, reported, not relaxed) | 30 mm: 15.89 J, 532 N at E 35 (607 N at E 40, stated); 25 mm: 13.18 J. 10.33 J at the bolt < 11 | Table 1 |
| 13 | SUP 09:00 / 14:15: latch pocket; only CAD-10 r4's point | PASS | pocket removed; latch-zone flag on B(−170.5, ±31.0) | test as line 10 |
| 14 | SUP 11:10: flag wrap at brace past 132.079° | PASS | flagged builds are never picked (objective) | Table 1 |
| 15 | SUP 17:25: B(−170.5, ±31.0) solved; head under the primary flagged | PASS | post to primary in plan ≥ 7.7 mm on every row (> R 7.5): none flagged; the 30 mm P1 body pick is the closest (0.2 mm over) | Table 1 |

Tests: `python -m pytest -q px2_twin/sims/string_opt/test_buildable.py tests/test_drift.py tests/test_line_endings.py`. Per the lane protocol of 2026-12-02 (lane.md, CPU section), the full suite is left to `merge-audited` on MSI and was not run here.

## Assumptions

- E 35 GPa, range 30-40 (`assumed`). Bolt efficiency 0.65 (`assumed`, Gabriel 2026-12-01), standing in for the three bolt masses because BAL-08 is parked.
- Brace floor 5 N (`assumed`: a pick rule of this task, not a twin rule; reason in F2).
- Section `scaled_25mm` for all widths (`assumed`, STR-01 §6.1); rectangular is the bound.
- Primary track: STR-02's mesh track (`assumed`, display tessellation) with CAD-11's R6 end at 132.079° (from `2026-12-01_cam_grooves_hooks.json`).
- Cam rotation limit 120° (`assumed`). STR-02 keep-out 42.565 mm (`simulated`).
- Regions, flange, pose margin, groove heights: CAD-10 r4, cited as merged (post size and pose margin `assumed`, poses `simulated`, per CAD-10).
- Strain: larger of bending and bending + membrane (membrane bound: full axle load axial in two limbs).
- Ear root: the M6 at the ear mid-plane (`assumed`; CAD-10 names none). Body root point: the OutPlateV2 face opposite the post (the bracket footprint is not drawn).

## Alternatives considered

| question | options | pick |
|---|---|---|
| Tolerance rule (F2) | (a) brace-tension floor in the search, window reported; (b) a cable window imposed in the search (3 solves per point) | (a), 5 N: one solve per point, and the window check shows every pick tensioned over −0.5 … +1.0 mm |
| Floor value | 0 / 5 / 10 / 15 N | 5 N: costs 0.22 J (between P2) against 0 N; 10 N costs 0.42 J, 15 N 1.11 J (Table 4) |
| Global pass | full 15 mm grid with 5 cable lengths on both strain lines (760 roots, 33 min) / the auditor's 4 lengths on P2 only | the former, so P1 is covered too |
| P2 at 25 mm | the 30 mm geometry at 25 mm / its own search | own search: the 30 mm geometry at 25 mm has 4.2 N at brace |

## What I did not do or check

- The coarse grid is 15 mm. A basin narrower than that, more than 20 mm from both seeds, could still be missed. The winning P2 search moved 3.1 mm from its seed; the 30 mm P1 body search moved 18.6 mm from its second seed B(−145, 32.5).
- The window offsets are discrete (−0.5, −0.25, 0, +0.25, +0.5, +1.0 mm); "0 / +1.0" means the −0.25 mm solve was over the cap + 0.003 band (between P2: 0.7735 % against 0.773 %).
- Table 2 is the best among solved roots, not refined.
- Solver-step convergence (`buildable_convergence`) was run on the first audit's picks, not rerun on the new ones (same solver and settings).
- Rear-stop forces use STR-09's merged method; not cross-checked with TRIG lanes.
- No bracket drawn or sized. No route for a between-limbs bracket checked. No interference check of a bracket against the lever swing.
- The full test suite was not run (protocol change of 2026-12-02). The bit-identity tool was not run; no preset-affecting file is changed.

## For the next lane

- **Gabriel (via SUP): 0.77 % best numbers.** 15.89 J stored / 10.33 J at the bolt (0.65) at B(−120, ±78.1), 30 mm, 5 N at brace. 16.11 J with no brace margin. 11 J needs 16.92 J. The request filed in the first round still holds with these numbers.
- STR-03 / STR-14 (cam proposal): at 0.77 % the frozen cam gives preload at brace only above 0.630 % (between) / 0.705 % (body) / 0.842 % (slot). The cam has to add preload at lower strain.
- STR-03 pick inputs: `docs/strings/buildable_summary.json` (`rows`: anchor, Lp half, Ls absolute, width, all metrics, `tol_window`, `tol_rows`). Solve one row: `buildable_report.detail(job)`.
- CAD: a bracket for B(−120, ±78.1) (between the limbs, riser root, route under the primary to be shown) or B(−143.8, ±45.0) (body plates, 32.5 mm reach). Groove z 21.18. Peak 393 / 319 N along the cable at full draw. Moments in Table 3.
- Hooks / carriage: rear-stop force 667 N on the between-limbs 30 mm P2 pick (521 N body plates). Peak at the nut 607 N at E 40 on the between-limbs pick.
- TRIG-10: B(−170.5, ±31.0) is in the latch zone; not buildable until cleared.
