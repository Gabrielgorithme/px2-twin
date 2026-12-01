# Audit STR-02 #3 — PASS
Branch `task/STR-02`, commit `791a832` (base `aeb31c2`), 2026-12-01, auditor AUD-W on WINDER.
17 commits, author and committer `px2-winder@users.noreply.github.com` only (`git log aeb31c26cbc8..HEAD --format='%ae %ce'`). 25 files, all added against the base; nothing existing modified (`git diff --diff-filter=MDR --name-status aeb31c26cbc8 HEAD` is empty).

All numbers below are `simulated` (E 35 GPa `assumed`, section `scaled_25mm` `assumed`) unless marked. The primary track past the R6 corner is read from a display mesh: `assumed`, by the builder and by me.

My scripts are in `C:\PX2work\run\AUD-W.scratch\str02r3\` (this round) and `...\str02\` (round 2, reused). Run them from the repository root at the audited commit with
`set PYTHONPATH=<repo root>;C:\PX2work\run\AUD-W.scratch\str02;C:\PX2work\run\AUD-W.scratch\str02r3` and the px2-twin interpreter. They modify nothing in the repository.

**In one paragraph.** The three findings of audit #2 are fixed, and the fixes hold under checks the builder did not run. The stated best fill, 0.333 with the anchor on its own side (0.338 through the body), reproduces on my own track code, at a flat radius eight times larger than the builder's largest. 121 of the rows the map now rejects, re-solved on the mesh track, give 0.327 at the most: the old "max fill" family is gone, not hidden. The new picks pass my independent solver check and the cable-against-cam check. A finer cable step finds 0.335 and 24.86 J at the same anchor: inside the ± 0.1 J the map states, and listed as O1. I would build on this map. What STR-13 and STR-03 must not forget is in the observations: the headline pick lies on a flat nobody has read from the sketch, and every best pick needs limbs the stack does not take.

## What it has to do (A.1, my words)

Tell Gabriel how much more energy the bow can store under the same 517 N at the nut by changing only what does not touch the cams: the two string lengths, where the cable is anchored, and the limb section. Each combination is a full solve of limb, cam and both strings from brace to the nut. Combinations that cannot exist are removed and shown. The output is one stated number, the best fill factor reachable with the real, frozen cam, and the reason it stops there. STR-03 makes the string table and the cam proposal from it, so a limit in the list must be a property of the mechanism, and a pick must be mountable or marked as not.

## Assumptions: mine vs the builder's

Mine are those of audit #2 (HANDOFF §3.1, §3.3, §4, snapshot `2026-11-29_baseline.json`, export `data/cad_exports/2026-11-30_v1`), written before I read this submission's report.

| Item | Mine | Builder, this issue | Difference |
|---|---|---|---|
| Limb, clamp, axle offset, strings, solver | HANDOFF 3.1; Load strings | same, `draw_force` unchanged | none |
| Peak, strain, slack, catch, width, cam keep-out | 517 / 600 N; 1.0 %; Tp, Ts > 0 at brace; brace x ≤ −38.01; ≤ 30 mm stock, 25 mm stack; post ≥ 42.57 mm from the axle | same; tests unchanged since audit #2 | none |
| Primary track | R6 groove to 131.82°, flat 23.03 mm, corner R 6.51 + 1.5 (mesh) | 131.82°, 23.04 mm, R 6.51 + 1.5, in a new file; flat laid on the arc's tangent (41.82° against 42.10° in the mesh) | none. 0.11 mm at the far end of the flat |
| Flat in the solver | a large radius, varied, and the limit taken | 400 mm in the sweep; 200 to 6400 on two picks; 1/R limit quoted | none. Checked to 51 200 mm |
| Cable track | impossible only if the cable leaves the track at a solved pose | read from solved poses; absolute cable length | none |
| Own side | post centre y ≥ 12.50 + 9.0 = 21.5 | same; y ≥ 23.5 also given | none |
| Ranking | energy at 517 N; fill is the acceptance number | same; on the real track the two coincide | none |
| Frames, units | B, mm, N, J, deg | same | none |

## Findings

None.

## Observations (do not change the verdict)

| # | Observation | Numbers | Reproduce |
|---|---|---|---|
| O1 | The stated own-side best is at the map's cable resolution (2.5 mm), and a 1.25 mm step finds a little more at the same anchor. The energy is inside the ± 0.1 J the map states. The fill is 0.002 above the headline, so "0.333" is a floor to the third decimal, not the value. "Two builds, two routes, the same answer" (map.md §6) is neater than the data. | B(−130, 25), cable 114.89 (map: 113.64), primary +34.294: valid, strain 0.9997 % with membrane, width 29.94, brace −40.04. Fill 0.3361 at flat radius 400, **0.3349** at 51 200; **24.86 J** (map 0.3328 / 24.78 J). 221 solves on 6 anchors around it: nothing above that. | `python ...\str02r3\probe.py 2`; `python ...\str02\track.py "[[34.294,114.89,[-130.0,25.0],\"probe best\"]]" 51200` |
| O2 | The headline pick rests on the flat. At brace the primary lies along the whole 23 mm flat and leaves on the first degrees of the R 6.5 corner (leaving angle 54.7° about the R6 centre; the flat ends at 56.5°). The map says the geometry is `assumed` and that what the string bears on there is not known, and gives the pick that never touches the flat next to it (0.3323 / 24.68 J). STR-03 should start from that one until CAD-11 answers. | 460 of the 914 valid rows brace on the flat; 454 do not use it at brace or full draw | `python ...\str02r3\csv4.py` |
| O3 | 414 valid rows are from the first two issues and have no least-tension-over-the-stroke column. The builder found that the least can be up to 10 N below the brace value. 115 of those rows have a brace tension under 10 N, 7 under 1 N. None is near a pick (best among them 20.18 J; the picks brace at 27 to 59 N). The slack rule is applied at brace, as written. It changes a count, not the answer. | least brace tension among valid rows: Tp 0.02 N, Ts 0.03 N (20 × 5, E 35) | `python ...\str02r3\csv4.py` (last line) |
| O4 | Text and figure against the data, none changes a number that matters. (a) §3.1: "kept when both poses leave inside the groove (454 of the valid rows)": 414 twin-track rows are kept; 454 is those plus 40 mesh rows that do not use the flat. (b) Figure 1's legend gives the sweep fills 0.334 / 0.340 where the text headlines the straight-flat 0.333 / 0.338. (c) The report says 30 package tests; the count line is not printed here either, 30 dots. | — | `csv4.py`; `docs/strings/map_fill_vs_strain.png` |
| O5 | Every best pick still sits on three caps at once: strain on the cap by construction, width 29.6 to 29.9 of 30, and −0.2 to +0.2 mm between limb and cam on today's centres. On the 25 mm stack the answer is 21.9 J (+11 %), not 24.8. Hand force 120 to 125 N against "about 100". The map says all of it. It decides more than the third decimal of the fill. | map.md §1, §5.1, §7.1 | — |
| O6 | The any-anchor best is on the edge of the searched range, B(−210, −80). The map says so and why it is not physical (cable through the body), and the gain along the last 50 mm is 0.05 J. On the own side the best is not on an edge: B(−130, 25), with y 21.5 and 23.5 on one side and the cam keep-out on the other both searched. | 25.01 → 25.04 → 25.06 J | `csv4.py` |

## Earlier findings (audit #2)

| # | Fixed? |
|---|---|
| F1 best fill on track the cam does not have | **Yes.** Mesh track in a new file; snapshot and `draw_force` untouched. Twin-track rows that leave past 131.8° at brace or full draw are rejected (1 807). No valid twin row leaves below 132.0° at brace or 135.2° at full draw. Limit 6 and the 0.400 sentence are gone. Headline restated: 0.333 / 0.338. My own track code gives the same numbers (below). |
| F2 "no cable tangent" was the convention | **Yes.** Absolute cable length; the 40 anchors solved; 13 have a valid point, best 25.01 J at B(−180, −40) (mine: 25.07 J with another cable length, twin track). No solved row has the cable past 52.3° on the R28 arc (ends 56.5°); 25.6° among valid. Limit 5 rewritten as the body, with the ridge table. The edge is stated (O6). |
| F3 own side on the post centre | **Yes.** y ≥ 21.5, tested; picks re-made. B(−130, 25): knob lip 5.0 mm, cable loop 3.5 mm from the plate face. B(−135, 21.5) has the loop on the plate (0.0), and the map says so. |
| O1 to O4 | Recorded and used as the report says. |

Audit #1 findings stay fixed: the keep-out, catch, width and strain tests in `feasible()` are unchanged since audit #2 (`git diff 68d9b2b HEAD -- px2_twin/sims/string_opt/map_report.py`, no threshold line changed).

## Checked and fine

**The headline fills, on my own track code** (`str02\track.py`, written for audit #2, not the builder's `mesh_track.py`). Main own-side pick B(−130, 25), +36.144, cable 113.64: fill 0.3345 at flat radius 400, 0.3329 at 6400, **0.3328 at 51 200** (map: 0.33446, 0.33290, limit 0.33279); 24.78 → 24.77 J; brace −40.35 → −39.67; width 29.90. Any-anchor pick B(−210, −80): 0.3396, 0.3381, **0.3380** (map limit 0.33795); 25.06 J. So the 1/R extrapolation is right and the limit exists. `python ...\str02\track.py "[[36.144,113.64,[-130.0,25.0],\"main\"],[36.964,245.06,[-210.0,-80.0],\"any\"]]" 51200` (also 400, 6400; logs `str02r3\trk_*.log`).

**Is there a better fill among what was thrown out?** The map rejects 1 807 `ok` twin-track rows and re-solved only those on a strain line. 554 of the rejected have strain ≤ 1.0 % and width ≤ 30 on the twin track, 258 of them off the strain line. I re-solved 121 on the mesh track, same strings and anchor: the 60 with the highest twin fill (0.373 down to 0.343) and 61 spread over the ones under 0.99 %. Best valid result **0.3272** (24.41 J, B(−115, 40)); the old 0.3733 build gives 0.3188. None beats 0.3345. Fill and energy do peak at the same builds on this track. `python ...\str02r3\csv4.py` then `python ...\str02r3\resolve.py 60 60 4` (log `resolve.log`).

**Independent check of the solver on the new picks** (own elastica at 10⁻¹¹, closed-form arc lengths and tangency on the HANDOFF pitch curves, cam force and moment balance; it knows the R6 groove only, so it covers the picks that do not use the flat). Four picks, three states each: own side not on the flat B(−135, 21.5), knob in x only B(−130, 27.7), own side ≤ 25 B(−115, 60), any ≤ 25 B(−200, −5). Worst over 12 states: axle closure 1.1·10⁻⁷ mm, end moment 5·10⁻⁵ N·mm, string and cable length 0.007 mm, force 3·10⁻⁹ N, cam moment 2·10⁻¹² N·mm, tangency ≥ 0.999998. ΔU mine against the builder's: 0.0005 J at most; fill 0.00001. `python ...\str02\indep2.py "<cases>"` (cases and log in `str02r3\indep_new.log`).

**The cable does not pass through the cam** on the new picks: eight cases (four solved on my mesh track, four in the groove), brace and nine draw positions, five sections of the LeftCam mesh. No crossing; least distance from the cord axis to the cam 0.28 mm in every case, the same as today's build (the groove wall at the tangent point). Post to the nearest cam material below z 22: 24.4 mm at the least (B(−115, 60)). `python ...\str02r3\cc_mesh.py "<cases>" mesh|twin` (logs `cc_flat.log`, `cc_groove.log`).

**B. Rule as written**, from the committed CSV. 8 006 rows; status counts 5 136 / 859 / 567 / 1 118 / 178 / 148 and first-failing-test counts 1 807 / 78 / 689 / 977 / 671 / 914 match map.md §4. Valid rows: all `ok`; strain ≤ 0.999999 %; width ≤ 29.997; rotation ≤ 118.0°; brace x ≤ −38.014; cam clearance ≥ 0.63 mm; both brace tensions > 0; 0 non-monotonic; |W − ΔU| ≤ 1.9 mJ; first solved point ≤ 2.9 mm from brace. 135 anchors, 547 own side, 326 at ≤ 25 mm, 500 on the mesh track. The 15 rows over 120° that pass the other tests reach 22.68 J and 0.323: the rotation limit is not what stops the map. Picks per set reproduce from the CSV (24.78 / 24.68 / 24.95 / 25.06 / 22.27 / 21.87 J). `csv4.py`.

**C. Reproduction.** Main pick and any-anchor pick re-solved (above); four more through the independent check, whose builder-side numbers match map.md §5.1 and §6 (0.33232, 0.33115, 0.28862, 0.29651). `python -m pytest -q px2_twin/sims/string_opt`: 30 dots, no F or E.

**D. Convergence.** Main pick with all three solver steps ÷ 4 on my track code: fill 0.3345, ΔU 16.576 against 16.577 J at 20 mm (`set STEPS_DIV=4`, log `trk_400_div4.log`). The builder's table (× 2, ÷ 2, ÷ 4 on two picks; 0.003 J, one direction, as expected of a trapezoid) not repeated beyond that. Flat radius: above.

**F. Gaming.** Nothing existing modified against the base. Since audit #2 (`git diff 68d9b2b HEAD -- px2_twin/sims/string_opt`): `test_sweep.py`, `test_metrics.py`, `metrics.py`, `baseline.py` unchanged; `test_track.py` new (13 tests, read in full). The two rule changes tighten: twin rows past the groove are invalid, own side 15 → 21.5. Both, and the absolute cable length, are in `ops/decisions/STR.md` on main (06:43). `draw_force`, the snapshot and `core/` are not touched by this lane. Picks on the caps: O5.

**H. Provenance.** Labels are truthful. The mesh track and what rests on it are `assumed` in the file, the map header and each pick row. "Validated" is not used. The headline fill is an extrapolation and is called one.

**Figures.** Opened figure 1 and figure 2. Figure 2 shows the body-plate band, the knob band, the 40 anchors now solved, the keep-out anchors and both stated bests. Figure 1 shows the rejected twin-arc rows in their own colour.

**Full suite.** See the last line.

## Not checked, and why

- **The CAD sketch of LeftCam.** The flat and the corner are from the display mesh, read by the builder and by me with the same result. Whether the groove walls continue along the flat is not known to either of us. That is CAD-11, on the MSI.
- **The picks on the flat, independently of `draw_force`.** My independent check has the R6 groove in closed form only. For the flat I rely on my own polyline (same device as the builder's: a large radius) fed to the builder's solver, and on the work–energy balance.
- **All 1 807 rejected rows.** I re-solved 121. The other 433 with strain ≤ 1.0 % and width ≤ 30 mm were not; the 121 include the 60 highest fills, and the correction only ever lowered the fill.
- **0.77 % and 1.2 % statements** ("no geometry reaches 517 N at 0.77 % with ≤ 30 mm", the 1.2 % what-ifs, the 6 mm rows). The map calls them lower bounds off the 1.0 % line. I checked none of them on the mesh track.
- **A finer search everywhere.** O1 is six anchors around the own-side best. The ridge behind the body and the ≤ 25 mm picks were not refined.
- **The 27 anchors of §3.2 without a valid point.** I did not re-derive which test each fails.
- **η 0.680, the −0.73 correlation, 3.7 N per joule.** Not recomputed this round (η bound extended by AUD-M in audit #1).
- **Hand force.** `carriage_statics` as it is, not audited for this use; the builder says the same.
- **3D beyond the knob against the plate and the cable against the cam:** Tensioner, a bracket for forward anchors, lever plates, limb holders, the cable between the limbs. This map is not an envelope; STR-13 is.
- **z gaps of the limb stack.** From audit #1 and the map; not re-read.
- **The −Y side.** One side solved and doubled.
- **Uniqueness of the equilibrium branch.** Each checked solution satisfies the equations; that there is no other is not shown.
- **Mutation of the tests.** Read, not mutated. `test_committed_map_keeps_no_row_on_the_arc_the_cam_does_not_have` would catch a twin-arc row coming back into the valid set.
- **Section E** (part sanity): no part is designed here.

PC: 4 processes at most; the mesh re-solve ran 121 solves in about 3 min. The full suite is slow on this PC while other lanes run (over 20 min; see the last line).

**Full suite.** `python -m pytest -q` from the repository root on WINDER at `791a832`: exit code 0, 228 progress dots, no F or E (this run prints no count line; one third-party deprecation warning). Log `C:\PX2work\run\AUD-W.scratch\str02r3\pytest_full.log`. Working tree clean afterwards; nothing committed.
