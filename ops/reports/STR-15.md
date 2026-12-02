# STR-15 Draw curve on the cam grooves the part really has (CAD-11), and the hook edge the string bears on
Branch `task/STR-15`, 2 commits of this task plus this report, 2026-12-02, WINDER. First submission.

Every force, energy, strain and angle from a solve is `simulated` (draw_force, whole mechanism at every position). E is `assumed` (30/35/40, solved directly). The hook seat choice is `assumed` (both run). The track geometry is CAD-11's (`data/cad_snapshots/2026-12-01_cam_grooves_hooks.json`, merged). Bend-ratio figures are `assumed` (literature). Nothing is measured.

## Result

- **`px2_twin/sims/string_opt/cad_grooves.py`** builds the LeftCam tracks from the snapshot. Primary: R33, flat, R6 to 132.079°, straight 23.046, R8 hub to −21.794° (108.264 mm). Cable: R8, R28 to 56.528°, R5 to 148.798° (69.073 mm). `cad_track()` swaps them into draw_force for one solve, the way mesh_track does. Neither draw_force nor the frozen snapshot is edited.
- **Study** `cad_grooves_study.py` writes `docs/strings/cad_grooves_metrics.json` and `cad_grooves_curve_E35.csv`. **Doc** `docs/strings/cad_grooves.md`. **Tests**: 6 in `test_cad_grooves.py`.

**Today's build (STR-11 string): the wrap never passes 132.079°.**
- The primary leaves R6 at 171.18° at brace, goes furthest at **151.57° (draw 73.3 mm)** and is at 179.97° at full draw. That leaves 19.5° of margin.
- The cable leaves R28 at 20.5° at most; R28 ends at 56.528°.
- CAD grooves minus the twin's track, whole curve brace to rear stop: **≤ 0.0029 N, ≤ 0.0001 J** at E 30/35/40. That is the rounding of the twin's centres.

The build on the CAD grooves, E 30 / 35 / 40:

| State | Force N | U above brace J | Strain + membrane |
|---|---|---|---|
| Full draw, hooks y 10.0 | 513.0 / 598.5 / 684.0 | 19.569 / 22.830 / 26.092 | 1.0613 % |
| **Latched (nut 3.5236)** | **434.2 / 506.6 / 578.9** | **16.771 / 19.567 / 22.362** | 1.0089 % |
| Rear stop, seat C(−2.656, 18.669), μ < 0.1795 | 538.8 / 628.6 / 718.4 | 20.901 / 24.384 / 27.867 | 1.0859 % |
| Rear stop, seat C(−2.785, 19.389), μ above | 540.1 / 630.2 / 720.2 | 20.970 / 24.465 / 27.960 | 1.0872 % |

Whole draw at E 35: on the nut 19.825 J, 511.8 N, fill 0.2657; on the hooks 22.830 J, 598.5 N, fill 0.2617; stroke 145.784 mm in both. The hooks cross 600 N at the rear stop from E 33.41 GPa (33.33 on the no-sliding seat).

**Builds that pass 132.079°.**
- STR-02 map: 682 of the 914 valid rows (462 at brace, 195 at full draw, 220 only in mid-draw). 492 of them were solved on the mesh track and 190 on the twin's track; 188 of those 190 pass only in mid-draw.
- STR-02 headline picks: all but today's and the strings-only pick.
- STR-13: 9 of the 16 non-today geometries pass in mid-draw. These are the P1 body, between and B(−115, 45) builds. STR-13 flags only a brace past 132.079°, so **none of them is flagged**. The P2 (0.77 %) picks stay in the groove.
- Re-solved on the CAD grooves against the mesh track they were solved on (E 35): **stored energy −0.019 J at most, peak ±0.003 N, strain < 1e-5 %**. Every pick and ranking stands.
- Where the brace leaves on the hub, the brace moves forward 0.78–0.90 mm. The main pick's catch margin falls from 2.33 to 1.54 mm. **STR-02's 1.2 % what-if pick braces at −37.44, forward of the catch seat −38.01**; it is a what-if, not a build pick.

**Hook edge.** The cord turns 82.5–83.9° over a sharp 90° edge. Per plate edge at E 35 that is 398 N at full draw and 422–424 N at the rear stop, rising to 484 N at E 40. Spread over a 3 mm contact (assumed) that is 141 N/mm.
- A sharp edge is D/d 0 for the cord. The literature charts (`assumed`) give 50–65 % of strength kept at D/d 1 and 65–72.5 % at 2.
- Proposal for CAD-06 (request CAD-1796174717): A, an R1.5 edge break on both plates as the minimum; B, preferred, a saddle outside each plate of R ≥ 3 (R4.5 matches the cam's R6 groove). B needs y room next to the outer sliders.

**Noticed and fixed.**
- SliderSpacer lower edge corrected in place in `baseline.md`: 2.89 → 2.728, corner 5.64 → 5.556, least gap to the cord 5.605 / 5.327, deflections 0.068/0.073/0.083 → 0.066/0.071/0.081 mm. The interim audit paragraph is removed.
- The same span is fixed in `carriage_statics/rear_stop_study.py`. Its JSON plate block is refreshed with the new `--plate-only` option; only the deflections change (98 lines).
- `baseline.md` line 224's open question to CAD-11 now carries its answer: the flat at 180° and R33 are grooved.

**Noticed, not fixed** (outside this task): STR-02's `track_ok` and STR-13's flag look only at brace and full draw, so mid-draw runs over the straight go unflagged. The 188 twin-track valid rows of STR-02 have their mid-draw curve and hand force solved on an arc the part does not have. Their stored energy, peak and strain do not depend on it. The size of the error, from §4 of the doc, is up to 5 N on the curve and 1.6 N on the hand peak.

## Acceptance

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. Study: `PY -m px2_twin.sims.string_opt.cad_grooves_study --workers 4` (7 min).

| Line | Status | Number | Where / command |
|---|---|---|---|
| 1. Primary as the part has it, keys `segments_from_fixed_point`; cable R28 to 56.528 then R5; cam frozen | PASS | primary 108.264 mm, ends (−0.6867, 18.3618); cable 69.073 mm. CAD track equals the twin's within 0.0004 mm up to 63.733 mm and is 0.5 mm off R6 5 mm later. Convex, G1. Snapshot and draw_force untouched | `PY -m pytest -q px2_twin/sims/string_opt/test_cad_grooves.py`; `git diff origin/main --stat -- data px2_twin/sims/draw_force` (empty) |
| 2. Draw curve, stored energy, nut at latch, hook at rear stop, CAD vs twin, E 30/35/40, STR-11 string; wrap; which STR-02/13 builds pass | PASS | Table above. CAD − twin ≤ 0.0029 N. Wrap furthest 151.57°, never past 132.079°. Passing builds: doc §3 (counts plus 28 builds with draw ranges), §4 (mesh vs CAD) | doc §0, §2–§4; JSON `build_runs`, `build_cad_minus_twin`, `str02_map_rows`, `builds_mesh_vs_cad_E35` |
| 3. Hook edge: bend radius (cord Ø, literature, assumed) and line force; proposal for CAD-06 | PASS | per-edge 341–484 N, 114–161 N/mm, pressure table sharp / R0.5–R4.5; options A / B / C with D/d and fit; request CAD-1796174717 | doc §5; JSON `hook_edge` |
| 4. Seated cord centre (superseded by line 6) | PASS | both CAD-11 seats run; the handoff seat C(−2.8, 19.5) beside them: 630.3 N vs 628.6 / 630.2 (E 35) | doc §2 |
| 5. Labels; no threshold or test edited; full suite green | PASS (labels, no edit); full suite not run here | No test, threshold or check touched (`git diff origin/main --stat -- tests`: empty). The span edit is a CAD value the task asks to correct. Per lane.md (CPU, 2026-12-01) the full suite is left to merge-audited on MSI. Run here: test_cad_grooves, test_track, test_cad_path, carriage_statics, test_drift, test_line_endings: **171 passed** | command below |
| 6. SUP 18:40: cite merged snapshot; R5 seated only to 148.80 (69.073); two seats both run; SliderSpacer 2.728 corrected in place | PASS | `R5_corner.a_to_deg` 148.798 and 69.073 used (tested); seats −186.176 / −186.305 run at E 30/35/40; baseline.md corrected in place (2.728, 5.556, 5.605 / 5.327, δ 0.081) and the correction paragraph removed; rear_stop_study span and JSON refreshed | `git diff origin/main -- docs/strings/baseline.md px2_twin/sims/carriage_statics` |

Tests: `PY -m pytest -q -p no:cacheprovider px2_twin/sims/string_opt/test_cad_grooves.py px2_twin/sims/string_opt/test_track.py px2_twin/sims/string_opt/test_cad_path.py px2_twin/sims/carriage_statics tests/test_drift.py tests/test_line_endings.py` → 171 passed.

## Assumptions
- E 35 GPa (30–40), `assumed`. Section `scaled_25mm`.
- Build string = STR-11's: CAD Load string (half length at kink y 3.5236) + 20.
- Nut kink y 3.5236 with R1.5 (the CAD string sketch). CAD-11's rule gives 2.900 with R2.0; not run (decision logged).
- Hooks at y 10.000 with R1.5 (CAD-11).
- Hook seat: both CAD-11 seats run. Which one applies depends on μ (0.1795 limit), `assumed`.
- Seat z ignored (plan solve).
- Cord Ø3 (CAD). Contact width 3 mm with no flattening, `assumed`.
- Bend-ratio charts (RYA, Cortland, Seahorse), `assumed`.
- Positions: full draw −183.643 (engine), latched −183.135 (latch_contact, STR-11), rear pin at the rear stop −183.52 (preset).
- STR-13 rows read from `origin/task/STR-13` (not merged) with `git show`; Lp0 166.496 on the handoff convention, as they were built.

## Alternatives considered

| Question | Options | Pick |
|---|---|---|
| Straight in the polyline | exact straight / R 400 / R 1600 arc | exact. The arcs move energy by −0.0003 / −0.00002 J (doc §4.3) |
| Comparison base for the map builds | twin track / mesh track | mesh: that is what they were solved on (twin past 132.079 is not a valid curve) |
| Hook edge fix | A edge break R1.5 / B outside saddle R3–4.5 / C thicker plate | B if the y stack allows, A as the minimum; C interferes (outer face 11.1 against 10.5) |

## What I did not do or check
- The nut on CAD-11's rule (2.900, R2.0): draw_force has no kink-radius argument.
- The kink after the proposed edge radius or saddle (new kink centre and radius) is not solved.
- The STR-02/13 builds were re-solved at E 35 only; E 30/40 follow by exact scaling, shown on today's build.
- Convergence was halved twice on one build that runs over the straight (STR-02 main pick): −0.0006 / −0.0007 J. Today's build is the same curve as STR-11's, whose convergence stands.
- The STR-02 map rows themselves were not re-solved (5 462 rows). Counts come from their stored angles; only the headline builds were re-solved.
- The cord's bending fatigue and the real string spec (strands, serving).
- Byte reproducibility of the study JSON was not rerun.
- One `git push` failed (remote rejected, transient); the retry went through.

## For the next lane
- **STR-03 (pick)**: CAD-11 changes nothing on today's build. On map builds that run over the straight it changes ≤ 0.02 J, and the brace moves forward up to 0.90 mm. Recheck the catch margin of any pick whose brace leaves on the hub (the 1.2 % what-if fails it).
- Solve on the CAD grooves with `with cad_grooves.cad_track(): ...`. Wrap per state comes from `cad_grooves.primary_leave(state)` / `cable_leave(state)`.
- **STR-13 audit / rework**: its brace-only flag misses mid-draw runs over the straight (9 geometries). Their numbers hold (≤ 0.0001 J on the CAD grooves).
- **CORE** (CORE-1796174733): put the CAD tracks into a dated snapshot or preset and into drift.
- **CAD** (CAD-1796174717): hook edge radius proposal for CAD-06.
- **TRIG**: nut at the latch on the CAD grooves is unchanged: 434.2 / 506.6 / 578.9 N.

No package installed. PC: Winder shared with other lanes; this task used at most 4 worker processes; no slowdown.
