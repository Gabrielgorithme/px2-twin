# STR-13 Best build on the anchors and the limb stack the CAD accepts: the map re-run inside CAD-10's envelope

Branch `task/STR-13`, 10 commits on top of main, 2026-12-01, WINDER. Two sessions. The session-1 wip note is archived in `ops/reports/_archive/STR-13.wip.session1.md`.

## Result

New code in `px2_twin/sims/string_opt/`: `buildable.py` (feasible set from CAD-10 r4, family rules, cached root solves, compass search, refine), `buildable_points.py` (CAD-10's named points solved exactly), `buildable_probe.py` (the region parts STR-02 never mapped), `buildable_report.py` (one full solve per pick: hand force, rear stop, cable on post, root moment, stack), `buildable_tables.py` (tables, top views), `buildable_convergence.py` (solver steps), `test_buildable.py` (6 tests, no solve). Docs: `docs/strings/buildable.md` (answer, limits, one top view per carrier), `buildable_tables.md` (all tables, generated), `buildable_summary.json`, `buildable_convergence.json`, `buildable_{slot,ear,body,between}.png`.

All values `simulated`, E 35 `assumed` (E 30-40 in the tables), bolt efficiency 0.65 `assumed`:

| family | best reachable build | stored J [E30-E40] | fill | peak at nut N E35 / E40 | hand as-built N | bolt J at 0.65 |
|---|---|---|---|---|---|---|
| today (517 N, 1.00 %, 20 mm) | knob B(-188.19, 27.68) | 19.76 [16.94-22.59] | 0.263 | 517 / 591 | 114.0 | 12.84 |
| **P2 Gabriel: ≤ 0.77 %, 30 mm full width, ≤ 600 N** | between-limbs bracket B(-140.0, ±60.0) | **15.66** [13.42-17.90] | 0.220 | 497 / 568 | 98.9 | **10.18** |
| P2, 30 mm | body-plate bracket B(-148.1, ±48.1) | 15.55 | 0.233 | 467 / 533 | 97.3 | 10.11 |
| P2, 25 mm full width | between-limbs B(-140.0, ±60.0) | 13.05 | 0.220 | 414 / 473 | 82.4 | 8.48 |
| P2, brace ≥ 17 N | B(-115, ±45) (between region; CAD-10: no carrier drawn) | 14.68 | 0.294 | 355 / 405 | 85.0 | 9.54 |
| P1 acceptance 3: 517 N, ≤ 1.0 %, ≤ 30 mm | body-plate bracket B(-119.4, ±39.4), 29.9 mm | 24.71 [21.18-28.24] | 0.333 | 517 / 591 | 135.0 | 16.06 |
| P1, ≤ 25 mm | body-plate bracket B(-150.0, ±31.9), 24.9 mm | 22.19 | 0.295 | 517 / 591 | 123.9 | 14.42 |
| P1, strings only | knob slot B(-188.19, 27.68), 20.5 mm | 19.82 | 0.263 | 517 / 591 | 115.6 | 12.88 |

- **No build reaches 11 J at the bolt at 0.77 %.** 16.9 J stored is needed; the best is 15.66 J (10.18 J at the bolt). That best is slack to within 0.5 N at brace. Per Gabriel's rule the strain is not relaxed; the numbers go to him (filed as a request to SUP, see below).
- **What limits it.** At 0.77 % the slack edge binds: on every anchor a longer primary lowers the strain but takes the brace tension to zero first. The lowest full-draw strain without slack is 0.725 % (body plates), 0.743 % (between the limbs), 0.781 % (CAD-10's roomy pair), 0.842 % (knob slot and new ear). The slot and the ear give no valid 0.77 % build at all. At 1.0 % the picks are held by strain, the 30 mm stock and the end of the R6 groove together: wrap at brace 132.3° (body), 133.3° (between), 134.0° (B(-115, 45)) against the CAD's 132.079°.
- **41 J stored is not reached by any carrier**: 16.3 J short at 1.0 %, 25.3 J short at 0.77 %. The cam proposal stays in STR-03 / STR-14.
- **What each carrier buys over today** (P1 / P2): strings only +0.06 J / none valid; new Tensioner +0.14 J / none; bracket on today's stack +2.43 J / -6.71 J; bracket and 30 mm stack +4.95 J / -4.10 J.

Noticed and fixed within the task:
- STR-02's map never solved two parts of CAD-10's body-plate region (forward of the cams, outboard of the limb tips) or the between-limbs region above y 75. They were probed (`buildable_probe.py`, 36 roots). Forward: no solve. Outboard and above y 75: slack at every probed length, slack still at 1.5 % strain.
- The P2 optima sit on the slack edge (0.5-1.4 N at brace). Table 4 gives the best energy against a brace-tension floor (not a rule), so that Gabriel sees what a usable preload costs.

## Acceptance

| # | Line (short) | Verdict | Number | Command |
|---|---|---|---|---|
| 1 | Feasible set read from CAD-10's merged file per carrier; flange R and pose margin from the file; STR-02 keep-out on top; which one bound | PASS | flange R 7.5, keep-out R 8.0, pose margin 3.0, groove z 20.00 / 21.18, R6 end 132.079 read from the files (tested); STR-02 keep-out 42.565 per solve; "bound by" column in Table 1. The slot locus is 5.0 mm in the file (task text 5.1) | `python -m pytest -q px2_twin/sims/string_opt/test_buildable.py` |
| 2 | CAD-10's nearest points solved exactly, not interpolated | PASS | B(-170.5, ±31.0) (CAD-10 r4, replaces B(-165, -15) and the withdrawn B(-165, +21), B(-171.5/-174/-174.5/-176.5, ±21)): P1 20.59 J, P2 none (slack edge 0.781 %). B(-102.47, 60.18): P2 14.49 J; P1 excluded by STR-02's keep-out. B(-101.44, 68.49) and B(-101.30, 67.78) (B(-95, 67.5), both CAD-10 readings) and B(-100.53, 75.43): excluded by STR-02's keep-out (40.6-40.9 and 37.0-37.2 mm < 42.565) at both strains. B(-115, 45) "no carrier drawn": P1 24.65 J, P2 14.68 J | `python -m px2_twin.sims.string_opt.buildable points --workers 4` (cached) |
| 3 | Sweep re-run per region at 517 N, E 35, ≤ 1.0 %; refine until the best moves < 0.1 J; best not on a grid edge | PASS | last step level moved every pick by < 0.1 J (two searches continued at 0.3125 mm: +0.000 J); every pick on an edge is on a physical one (bound by: strain, stock, R6 end, region, keep-out, slack) | `python -m px2_twin.sims.string_opt.buildable search --workers 4` then `refine --keys "body|P1_w30,between|P1_w25"`; convergence table in `buildable_tables.md` |
| 4 | Two width families: ≤ 25 mm on today's stack, up to 30 mm with the stack grown; parts listed beside every build > 25 mm | PASS | P1_w25 / P1_w30 and P2 at 25 / 30 mm; `stack_z` gives z centres 4.3 - (w-25)/2 and 42.5 + (w-25)/2; parts in Table 1. The draw solve is planar (no z input), so the moved z centres change no draw result; they enter the stack geometry only | `python -c "from px2_twin.sims.string_opt.buildable_report import stack_z; print(stack_z(30))"` |
| 5 | One table per carrier and family, today first; second table at today's hand force; rear stop from STR-09 | PASS | Table 1 (17 rows + today; margin to the nearest part = region edge + 0.5 mm static, + 3.5 mm moving, buildable.md §3), Table 2 (frozen lever ≤ 100.9 N), rear stop at STR-09's x -185.44 on `hook_outer`: 330-611 N | `python -m px2_twin.sims.string_opt.buildable_report --workers 4; python -m px2_twin.sims.string_opt.buildable_tables` |
| 6 | Cable force on the post through the draw, groove z 21.18, root moment | PASS | peak 250-369 N at full draw; brace 1-59 N; root moments (upper bound) 6.8-12.3 N·m at the OutPlateV2 face, 27.7-44.5 N·m at the riser front edge; Table 3 | same |
| 7 | What each carrier buys, one line each; 41 J gap | PASS | see Result; gap 16.3 J (1.0 %) / 25.3 J (0.77 %) | `docs/strings/buildable.md` §9 |
| 8 | New files only; draw_force, carriage_statics, STR-02's map untouched; presets bit-identical; no limit or test changed; suite green once | PASS | `git diff --name-status origin/main...HEAD` lists only added files (A) under `string_opt`, `docs/strings/buildable*`, `ops/reports`. No sim code is changed, so every preset result is bit-identical by construction | `git diff --stat origin/main...HEAD -- px2_twin/sims/draw_force px2_twin/sims/carriage_statics px2_twin/core data docs/strings/map*` (empty) |
| 9 | SUP 05:50: F1 CAD track, F2 absolute cable length, F3 own side y ≥ 21.5, O3, auditor's 25.07 J | PASS | F1: every solve on the mesh primary track (`track == "mesh"` required). F2: Ls absolute in mm; "off the track" from solved poses. F3: all regions lie at y ≥ 22.0. O3: compass search in (x, y, Ls). B(-180, -40) is a crossed anchor, 60.7 mm outside CAD-10's body region for the +Y cam: out of the envelope | `python -c "from px2_twin.sims.string_opt.buildable import regions; print(regions()['body'].bounds)"` |
| 10 | SUP 06:55: anchors judged at the rear stop; B(-171.5) withdrawn | PASS | regions are CAD-10 r4's (swept from the rear stop); B(-171.5 / -174 / -174.5 / -176.5, ±21) not used (test) | test `test_regions_are_symmetric_pairs_and_contain_cad10_points` |
| 11 | SUP 07:15 CORE-15: stock, section and I for every limb > 22.5 mm; rectangular as the bound | PASS | Table 1 "width" column: P2 full-width 25 / 30 mm strips (scaled_25mm I 239 / 287 mm⁴, rectangular 260 / 312); P1 29.9 mm from the 30 mm strip (0.1 mm trim). `ripped_one_edge` not run (raises above 22.5) | `test_section_line_states_stock_and_bound` |
| 12 | Gabriel 0.77 %: widest limb at 0.77 % and 600 N, 25 and 30 mm side by side, prefer no rip, nothing between the hook plates, 11 J floor | PASS (11 J not reached, reported, not relaxed) | 30 mm full width: 15.66 J, 497 N; 25 mm: 13.05 J. No rip. Every post at \|y\| ≥ 22, outboard of the plates. 10.18 J at the bolt < 11 | Table 1 |
| 13 | SUP 09:00 / 14:15: latch-zone pocket; only CAD-10 r4's point | PASS | pocket x -180…-164, \|y\| < 29.5 removed from the body region; latch-zone flag on B(-170.5, ±31.0) | test as line 10 |
| 14 | SUP 11:10: flag wrap at brace past 132.079° | PASS | flagged builds are never picked; picks within 2° of the end are named "R6 groove end" in "bound by" | Table 1 |
| 15 | SUP 17:25: B(-170.5, ±31.0) solved; screw head under the primary flagged | PASS | post to primary in plan ≥ 9.9 mm on every row (> R 7.5): none flagged | Table 1 column "post to primary" |

Full suite: `python -m pytest -q -p no:cacheprovider`, run once on WINDER (20:40-21:16, about 35 min): exit 0, 527 tests, 0 failed (warnings only: scipy IntegrationWarning in test_sections_ripped).

Solver steps (audit D): draw step ÷4, RK4 ×4, cam polyline ÷4 on five picks: stored energy within 0.0007 J, peak and brace tension unchanged in the digits shown (`python -m px2_twin.sims.string_opt.buildable_convergence --workers 4`, `docs/strings/buildable_convergence.json`).

## Assumptions

- E 35 GPa, range 30-40 (`assumed`, lane brief). Bolt efficiency 0.65 (`assumed`, Gabriel 2026-12-01).
- Section `scaled_25mm` for all widths (`assumed`, STR-01 §6.1). Rectangular is the bound.
- Primary track: STR-02's mesh track, read from the LeftCam mesh (`assumed`, CAD geometry in a display tessellation) with CAD-11's R6 end at 132.079° (read from `2026-12-01_cam_grooves_hooks.json`).
- Cam rotation limit 120° (`assumed`, lane brief). STR-02 keep-out 42.565 mm (`simulated`, STR-02).
- Regions, flange, pose margin, groove heights: CAD-10 r4 (`cad`, cited as merged).
- Strain: the larger of bending and bending + membrane, the membrane bound being the full axle load carried axially by the two limbs (STR-02 convention). STR-09's own field agrees to 0.001 % (Table 1).
- Head radius for the "head under the primary" flag: the flange R 7.5, an upper bound (`assumed`).
- Root moments: upper bound, full post force normal to the arm (`assumed` simplification). The ear's root is the M6 at the ear mid-plane (`assumed`: CAD-10 names none).

## Alternatives considered

| question | options | pick |
|---|---|---|
| Strain rule for the main pick | P1 (acceptance line 3, 1.0 %) / P2 (Gabriel, 0.77 %) | both reported; P2 is the build rule (Gabriel's answer replaces 1.0 %). P1 kept because the acceptance asks for it and it shows what the anchors buy |
| 0.77 % optimum on the slack edge | report as is / impose a brace floor | report as is (only > 0 is a rule); Table 4 shows the cost of a floor |
| Search | full re-grid / local compass search from STR-02's best reachable row plus a probe of unmapped parts | the latter (CPU: four suites running on WINDER) |

## What I did not do or check

- The searches are local (one seed per region and family). A second optimum away from STR-02's best map row would be missed, unless the map or the probe saw it.
- Table 2 is the best among the solved roots, not refined.
- The 0.77 % slack-edge figures (Table 5) are interpolated between two solves on a root line, among the cable lengths the search visited.
- Rear stop forces use STR-09's method as merged (rear stop x -185.44). Not cross-checked against TRIG lanes.
- No bracket drawn or sized; no interference check of a bracket against the lever swing (CAD-10's own note).
- The 1.0 % picks are 0.2-1.9° inside the R6 end; STR-15's CAD curve may move them.
- `ripped_one_edge` was not run for widths above 22.5 mm (it raises until CORE-15).
- The bit-identity tool (`bit_identity.py dump/compare`) was not run. No sim, core or preset file is changed, which `git diff` shows.

## For the next lane

- STR-03 / STR-14 (cam proposal): at 0.77 % with the frozen cam the limit is slack at brace, not the anchor. The cam has to give brace preload at lower strain (lowest non-slack strain 0.725 % body, 0.743 % between, 0.842 % slot).
- STR-03 pick inputs: `docs/strings/buildable_summary.json` (`rows`: anchor, Lp half, Ls absolute, width, all metrics; `slack_edge`; `hand_at_today`). Solve one row: `buildable_report.detail(job)` with `job = dict(name, carrier, fam, x, y, dLp, ls, width)`.
- CAD: a bracket for B(-140, ±60) (between the limbs) or B(-148.1, ±48.1) (body plates), groove z 21.18, peak 364 / 346 N along the cable at full draw.
- TRIG-10: B(-170.5, ±31.0) is in the latch zone; not buildable until cleared.
- CORE-15: P1 picks at 29.9 mm would come from the 30 mm strip.
