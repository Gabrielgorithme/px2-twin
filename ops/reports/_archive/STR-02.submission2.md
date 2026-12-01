# STR-02 Design-space map: string lengths, cable anchors, limb section
Branch `task/STR-02`, 13 commits (7 in the rework), second submission (rework after audit STR-02.1), 2026-12-01, WINDER. Commits by px2-winder only. The first report is in `ops/reports/_archive/STR-02.submission1.md`.

All numbers are `simulated` unless marked; E 35 GPa and the `scaled_25mm` section are `assumed`.

## Result
`docs/strings/map.md` is the map, rewritten. Data: `docs/strings/map_sweep.csv`, 6 061 full `draw_force` solutions (4 453 from the first submission, 1 608 new), each with its status, the two new geometric tests and the reason it is rejected. Picks, limits and frontier: `docs/strings/map_summary.json`; the tables of the map are generated into `docs/strings/map_tables.md`. Five figures `docs/strings/map_*.png`. Code in `px2_twin/sims/string_opt/` (`sweep.py`, `sweep_stages.py`, `map_report.py`), 10 tests in `test_sweep.py`.

| 517 N at the nut, E 35, strain ≤ 1.0 %, t 5 | Anchor B | Width | Fill | Stored J E30 / 35 / 40 | Hand N |
|---|---|---|---|---|---|
| Today's build | −188.2, 27.7 | 20.0 | 0.2625 | 16.9 / 19.76 / 22.6 | 100.9 |
| Strings only | −188.2, 27.7 | 20.5 | 0.2635 | 17.0 / 19.80 / 22.6 | 102.5 |
| Max energy, width ≤ 30 | −150, 0 | 29.9 | 0.336 | 21.4 / **24.95** / 28.5 | 121.6 |
| Max energy, anchor on its own side | −135, 20 | 29.8 | 0.334 | 21.3 / **24.80** / 28.4 | 120.1 |
| Max energy, width ≤ 25 (CAD stack) | −200, −5 | 24.5 | 0.297 | 19.0 / **22.18** / 25.4 | 113.0 |
| ≤ 25, own side, primary inside the groove the CAD mesh shows | −165, 27.7 | 22.8 | 0.277 | 17.9 / **20.83** / 23.8 | 103.1 |
| Max fill | −107.5, 45 | 29.4 | **0.373** | 20.6 / 23.98 / 27.4 | 127.1 |

- The aim (41 J at 517 N) needs a fill of 0.545. Out of reach with the cams frozen.
- Best fill 0.373; best energy 24.95 J. Strings alone gain nothing (19.80 J).
- What passes every check known today is 20.8 J (+5 %), with the knob 23 mm forward at the CAD y. 24.6 to 24.95 J needs 29.5 to 29.9 mm limbs, which the 25 mm stack does not take, and a primary groove the CAD mesh does not confirm.

What limits it (map.md §1): the material bound (η ≤ 0.68 sampled → 39.8 J with 30 mm limbs, 33.1 J with 25 mm); the limb width (30 mm stock → 24.95 J, 25 mm stack → 22.2 J); strain; the end of the cable track on the frozen cam (R28 arc ends at 56.5°, confirmed on the CAD mesh); 120° of cam rotation; hand force (4.0 N per joule).

## Answers to audit STR-02.1

| # | Finding | Answer | Where |
|---|---|---|---|
| F1 | Best fill understated | Fixed. 35 anchors on a 2.5 mm grid at the forward corner and 28 on a 5 mm strip along the no-tangent line, cable in 2.5 mm steps, primary root-found. Best fill **0.3733** at B(−107.5, 45), Δp +50.89, cable −12.5, 23.98 J, 119.94°: the auditor's point. All steps ×2 / nominal / ÷2 / ÷4: 0.37337 / 0.37333 / 0.37332 / 0.37332. Resolution stated: the fill rises 0.010 per 2.5 mm toward the no-tangent line and the next anchor has no tangent, so the true corner may be up to about 0.01 higher. Frontier restated (map.md §5.3). Root searches now end inside the cap; the first ones accepted ± 0.003 % | map.md §2, §5, §6; stages `refine_fill`, `refine_corner`, `refine_energy`, `polish_*` |
| F2 | Three picks anchor the cable inside the cam | Fixed, and the test is stricter than asked. Every solve records the least post-to-axle distance over brace and all draw positions; valid needs ≥ 42.57 mm = 33.57 (largest pitch radius) + 9.0 (knob groove circle R 7.5 + cable 1.5, CAD-02). 118 rows fail it first; the first submission's B(−95, 75) picks are among them. **One difference from the audit:** the axle does not travel to the CAD Load pose (−69.3, 47.3). Solved, it ends at y 65 to 70 (today's build: B(−65.8, 65.0)). So B(−107.5, 45) is 49.0 mm from the axle path, 6.4 mm clear, and stays valid | `sweep.py` `keep_out_mm`, `post_axle_fields`; CSV `post_axle_min_mm`, `cam_clear_mm`; test `test_post_inside_the_cam_is_rejected_whatever_else_holds` |
| F3 | Width does not fit the stack | Fixed. Every pick is given at ≤ 30 and ≤ 25 mm, with its limb-to-cam z gaps. z values re-read from the export meshes and equal to the auditor's. Best at ≤ 25 mm: **22.18 J** (B(−200, −5)), 21.83 J on its own side. Request **CAD-1796097257** for the limb spacing | map.md §1, §5.1, §7.1; `z_gaps` |
| F4 | Own-side energy pick missing | Fixed. Picks ranked by energy for every anchor set. Own side (y ≥ 15): **24.80 J** at B(−135, 20). Knob moved in x only: 24.60 J at B(−130, 27.7) | map.md §1, §5.1; picks `*_y15_maxenergy`, `*_cady_maxenergy` |
| F5 | Brace against the catch | Fixed. `catch_ok` = brace x ≤ −38.01, in the CSV and in `feasible()`. 733 rows fail it first; 144 are valid but for it, up to 24.79 J. The max-fill brace at −59.4 is flagged for the return-path check | map.md §3, §4 |
| F6 | Cable-track end not labelled | Answered from the CAD mesh and labelled. LeftCam export mesh: R28 groove bottom (r 26.50) to 56.53–56.58°, then the profile turns inward. The twin's 56.5° is the end of the arc; the corner after it is not modelled. Request **CAD-1796092216** for the sketch values. The same read on the primary track found a mismatch, below | map.md §1 item 5, §7.2 |
| F7 | Two sentences | Corrected. (a) 102 of the 104 discarded rows have fill ≤ 0.30, two reach 0.324; counted anyway they give at most 18.45 J. (b) correlation η–fill −0.59 over the 3 489 `ok` rows of the new data set (the auditor's −0.47 was on the 2 078 of the first) | map.md §1 item 2, §4; `map_summary.json` → `suspect`, `corr_eta_fill_status_ok` |
| O1 | Energy optimum against cable length | Cable in 2.5 mm steps on the strip: 24.84 / 24.95 / 24.91 J at −2.5 / 0 / +2.5 at B(−150, 0) | map.md §2 |
| O2 | η bound is a sampled maximum | Wording changed: sampled, on the edge of the range, the auditor's extension quoted, "not a proof" | map.md §1 item 1 |
| O3 | 0.77 % | Root-found again inside the cap: 14.43 J, Tp 2.9 N at brace. None fits 25 mm limbs | map.md §5.1 |
| O4 | Hand force | Kept as a limit and as a pick (≤ today's: 20.0 J). Fit redone on 952 rows: 4.0 N per joule | map.md §1 item 8 |
| O5 | Picks on three limits at once | Said in the map: strain on the cap, limb 0.0–0.3 mm from the cam, brace 0.22 mm behind the catch on one pick. STR-03 takes the margins | map.md §5.1 notes |
| O6 | "10 workers" | Default is now at most 4; text corrected | `sweep.py` `--workers`, map.md §9 |
| O7 | Figures | Figure 2 redrawn as a map in B with the Tensioner, the knob and the axle positions. Figure 3 labels no longer overlap | `map_anchor_best_fill.png`, `map_string_plane.png` |
| O8 | Knob and Tensioner extents | In the map and on figure 2 | map.md §7.3 |

## Found in the rework, not in the audit

1. **The primary track past the R6 corner.** The twin runs the corner from 180° to 61.9°. The LeftCam export mesh has the R6 groove from 180° to 131.8° only. Today's build leaves the cam at 151° at the least (inside). The max-energy picks leave at 120.5° (11° past), the max-fill pick at 78° (54° past). Flagged in every row (`pri_in_mesh_groove`), not excluded: for 11° the tangent point moves 0.11 mm at most, but the string would bear on whatever follows the groove. The max-fill number is not to be trusted until CAD-1796092216 is answered. Among the 952 valid rows 225 are inside; the best of those is 22.9 J (≤ 30 mm), 21.6 J (≤ 25 mm). These are lower bounds: no search was run along that boundary. This also concerns STR-01's baseline model, which uses the same pitch curve.
2. **Root searches ended on either side of the cap.** A root at 1.002 % is not a valid point, so some (anchor, cable) pairs had no point on the line. Fixed for all root-finding stages; 607 searches redone.
3. **Strings only now reaches 19.80 J**, not 19.49 J: the first value was a grid point at 0.977 %.

## Acceptance
| Line | Status | Number | Command |
|---|---|---|---|
| swept: primary and secondary length, cable anchor position, limb width 20–30 mm, thickness 5 and 6 mm, E 30–40 GPa | PASS | Primary −10 to +75, cable −20 to +20 from its reference, 161 anchors in x −240…−85, y −40…+75. Width, thickness and E are exact scalings, checked against direct solves to 10⁻⁶. Picks need 20.5 to 29.9 mm; E 30/35/40 given for every pick | `python -m pytest -q px2_twin/sims/string_opt/test_sweep.py` (10 passed); `docs/strings/map_sweep.csv` |
| slack (negative brace tension) and cam-rotation-limited combinations excluded and shown | PASS | 859 slack, 359 over 120°, 1 118 without a cable tangent, 132 unsolved, 104 discarded; of the 3 489 `ok` rows, 118 with the post inside the cam and 733 braced forward of the catch. All in the CSV with status and `reject_1.0_w30`; figures 1 to 3 | `python -m px2_twin.sims.string_opt.map_report --details audit_out/str02/details.json`; `map_tables.md` → Counts |
| the best fill factor reachable with cams frozen is stated, with what limits it | PASS | 0.373 at 1.0 %, t 5, ≤ 30 mm (23.98 J); best energy 24.95 J at fill 0.336; 0.330 and 22.18 J at ≤ 25 mm. Limits in map.md §1, each with its number; the cost of each constraint in §5.2 | same; `map_summary.json` → `limiting`, `frontier` |

Full suite: `python -m pytest -q` from the repository root on WINDER: exit code 0, 140 progress dots, no F or E (this run prints no count line; one third-party deprecation warning). It ran on the tree before the last figure-only edit of `map_report.py`; `python -m pytest -q px2_twin/sims/string_opt` was rerun on the final tree: 17 dots, no F or E.

## Assumptions
- E 35 GPa (30–40): `assumed`. Section `scaled_25mm`: `assumed`; the rectangular-rip width is given next to it.
- Cam-rotation limit 120°: `assumed` (lane brief). Strain cap 1.0 %: North Star default. 0.77 %: STR-05 draft, unaudited, `assumed`.
- 41 J aim and 65 % efficiency: North Star, derived / `assumed`.
- Keep-out 42.57 mm: twin cam geometry (frozen snapshot) + CableKnob dimensions from CAD-02 (CAD geometry). A different, smaller post would change it.
- Catch seat x −38.01: HANDOFF 3.3 and 4 (rear pin −35.21, seat C(−2.8, 19.5)).
- z stack and both groove reads: CAD export meshes 2026-11-30_v1, display tessellation. The z gaps and the 131.8° / 56.5° angles are my reads, `assumed` until the CAD lane reads the sketch.
- Cable reference length per anchor: the length that puts the cam at the CAD Load pose. A convention.
- Membrane strain: upper bound, the full axle load taken as axial.
- Hand force: `carriage_statics` with the frozen lever, not audited for this use.
- Post-to-axle distance of 290 rows (strain > 1.3 % at t 5) is an estimate from a segment spanning the solved axle positions; solved axles lie up to 14.5 mm from it. Those rows enter only the frontier above 1.3 %.

## Alternatives considered
The map is the comparison (map.md §1 and §5.1): with and without the 25 mm stack, with and without the centreline crossing, with and without the primary-groove flag, hand force held, 6 mm, 1.2 %, 0.77 %. No pick is made here; STR-03 picks. This lane's recommendation for STR-03: start from the own-side picks, and treat 20.8 J (everything confirmed) and 24.8 J (wider stack and primary groove confirmed) as the two ends of the table.

## What I did not do or check
- No independent check of the solver on moved anchors. The audit's note stands: the work–energy balance would not catch a cable on the wrong side of the track.
- No search along the primary-groove boundary (131.8°), and none along the catch line. The "inside" picks are the best existing rows.
- The best-fill corner is resolved to 2.5 mm in the anchor and 2.5 mm in the cable, not root-found on the no-tangent line or on 120°.
- Caps other than 1.0 % (t 5, t 6) and 0.77 % (t 5) are grid values, lower bounds.
- Why the sweep stops before brace in the 104 discarded and 132 unsolved cases: not investigated. Bounded only (18.45 J).
- The carriage return path with the brace 21 mm behind the catch (max-fill region): not run.
- No 3D beyond the limb–cam z gaps: cable against the Tensioner, handles, plates and limb holders needs an anchor envelope that does not exist.
- −Y side asymmetry (0.1 mm) not solved. Uniqueness of the equilibrium branch not examined.
- Tests were not mutation-checked.
- The cam proposal is STR-03's. Its required numbers are in map.md §1.

## For the next lane
- **STR-03:** `map_summary.json` → `picks` (keys `t5_cap1.0[_y15|_cady|_cadpost|_pri][_w25][_maxenergy|_hand]`), each with lengths, widths, E 30/35/40 values, cam clearance, catch margin, primary leaving angle and z gaps. `map_sweep.csv` columns `valid_1.0_w30`, `valid_1.0_w25`, `reject_1.0_w30`, `catch_ok`, `cam_clear_mm`, `pri_in_mesh_groove`, `stored517_J`, `width517_t5_mm`, `strain_t5_pct` let you filter without the code. Full curves: `python -m px2_twin.sims.string_opt.sweep --stage details` → `audit_out/str02/details.json`.
- **STR-01 / STR-11:** the primary pitch curve past 131.8° (finding 1 above). Today's build stays inside it.
- **CAD:** CAD-1796092216 (both groove ends on LeftCam), CAD-1796097257 (limb spacing for limbs wider than 25 mm). The anchor envelope asked in CAD-1796089052 is still missing: CAD-02 gave the knob, not where a post may go.
- **CORE:** hand force limit, request CORE-1796089056, unchanged. Max-energy picks: 120 to 122 N at E 35, 137 to 139 N at E 40.
- **BAL:** at 517 N the stored energy is 517 × fill × stroke. Use the pick's curve, not a scaled baseline.

PC: 4 workers, about 55 solves a minute; the 2 292-row re-solve pass took 51 min. Nothing abnormal.
