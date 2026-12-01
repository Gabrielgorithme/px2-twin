# Audit STR-02 #1 — REWORK
Branch `task/STR-02`, commit `c76c4d3` (base `530148a`), 2026-12-01, auditor AUD-M on MSI.
Five commits, author and committer `px2-winder@users.noreply.github.com` only. No personal address, path or credential in the diff.

All numbers below are `simulated` (E 35 GPa `assumed`, section `scaled_25mm` `assumed`) unless marked. My scripts are in `C:\PX2work\run\AUD-M.scratch\`; they call the builder's `solve_case` / `derive` unchanged, so they test the map's resolution and geometry, not the solver's physics (see "Not checked").

The physics, the reproduction and the main conclusion hold: with the cams frozen the 41 J aim is out of reach, and about 24.8 J is the most this model stores at 517 N and 1.0 %. The rework is about the stated best fill (understated), three picks whose anchor is inside the cam, and a limb width the CAD cannot take as it is.

## What it has to do (A.1, my words)

Tell Gabriel, before he makes strings or moves the cable knobs, how much fatter the draw curve can get under the same 517 N at the nut by changing only what he can change without touching the cams: the two string lengths, where the cable is anchored, and the limb section (20 to 30 mm wide, 5 or 6 mm thick, E 30 to 40 GPa). For every combination the whole limb–cam–string mechanism must be solved from brace to the nut. Combinations that cannot exist are removed and shown: a string slack at brace, a cam turned past its track. The result is a map and one stated number, the best fill factor reachable, with the reason it stops there. STR-03 builds Gabriel's string table on this map, so a pick in it must be something that can physically be mounted, or be marked as not.

## Assumptions: mine vs the builder's

Derived from HANDOFF §3.1, §3.3 and §4, the snapshot `2026-11-29_baseline.json`, the CAD export `data/cad_exports/2026-11-30_v1` (meshes and transforms) and the lane brief, before reading the report.

| Item | Mine (source) | Builder | Difference |
|---|---|---|---|
| Solver, limb, cam, strings | `draw_force` as audited in STR-01; Load strings only | same | none |
| Section and E | positions and curvature depend on lengths and anchor only; forces ∝ E·I; bending strain ∝ t | same, tested to 10⁻⁶ | none |
| Peak | 517 N at E 35, 600 N overload (North Star 4) | width sized to 517 N at E 35, 591 N at E 40 | none |
| Strain | 1.0 % default; STR-05 draft 0.77 % | bending + membrane bound against 1.0 %, 0.77 % and 1.2 % shown | none (stricter than STR-01) |
| Slack | Tp or Ts ≤ 0 at brace | same | none |
| Cam rotation | ≤ about 120°, `assumed` (lane brief) | same | none |
| Cable track | modelled track is R8 + R28 up to 56.5° (handoff 3.1). Where the real groove ends is not in the twin | "no tangent" = "geometrically impossible with the frozen cam" | **F6** |
| Limb width | the limb's width is along z. CAD: limbs z −8.20..16.80 and 30.00..55.00, cam z 19.08..27.48, limb clamps to 18.68 and from 27.88 (export meshes). The stack is built for 25 mm | width ≤ 30 mm, "stock" | **F3** |
| Anchor region | anywhere the Tensioner or a bracket could reach, but outside the cam's own sweep (cam radius 33.56 mm from the axle, mesh; axle travels (−68.3, 115.5) → (−69.3, 47.3)) | x −240..−85, y −40..+75, no exclusion | **F2** |
| Catch | hooks seat the string at x −38.01 (catch rear pin −35.21, seat C(−2.8, 19.5), HANDOFF 3.3 and 4). A brace forward of that cannot be caught without redoing the stow | not considered | **F5** |
| Ranking | energy at 517 N, since fill alone rewards a short stroke | same (decision logged 02:37) | none in §1; §7 still ranks by fill (**F4**) |
| Frames, units | B, mm, N, J, deg | same | none |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| F1 | **The stated best fill is not the best under the builder's own rules** (acceptance line 3; optimisation rule "optimum not on the edge"). The max-fill point sits against the no-tangent boundary, where the anchor grid is 10 mm and the fill moves 0.02 per 5 mm. A 2.5 mm anchor grid with the same root-finding on the strain line gives a higher valid point. It holds when every solver step is halved twice. The frontier values in map.md §1.3 (0.90 % → 0.328, 1.1 % → 0.386 …) come from the same grid. | Stated: 0.351 at B(−115, 45), Δp +51.1, cable −15, 22.6 J. Found: **0.3733** at B(−107.5, 45), Δp +50.78, cable Δref −12.5: 24.01 J, strain 0.9945 % bending / 0.9998 % with membrane, width 29.37 mm, cam rotation 119.86°, brace Tp > 0, monotonic, W − ΔU −3.0 mJ. Step halving ×2, ×4 and doubling: fill 0.37333 / 0.37332 / 0.37332 / 0.37337. At B(−110, 42.5), cable −10: 0.363 and 24.48 J. The true optimum is at the corner of three limits (120°, strain, cable track end) and is probably a little higher still; my grid is not a proof either. | `python C:\PX2work\run\AUD-M.scratch\refine.py T3` (120 root searches, about 6 min with 4 workers; result `refine_T3.json`), then `python C:\PX2work\run\AUD-M.scratch\verify373.py` |
| F2 | **Three of the eight picks in map.md §5 anchor the cable inside the cam.** The post centre is closer to the cam axle than the cam's own radius, at full draw. This needs no CAD-02 envelope: the cam geometry is in the snapshot and the export. The CAD post is R7.5. Affected rows: "hand ≤ today" (also in the §1 answer table and the report table), "max energy, 6 mm" and "max energy, 1.2 %". | Post to axle at full draw: B(−95, 75) 30.3 mm (hand pick) and 30.9 mm (6 mm pick); B(−95, 60) 29.1 mm (1.2 % pick). Cam radius 33.56 mm (LeftCam mesh), primary pitch 33.57, cable track 25.68. Free cable span down to 14.5–18.3 mm. Without anchors closer than 45 mm to the axle path: hand ≤ 100.9 N → 21.44 J at B(−115, 60) (map says 21.3 J); 6 mm at 1.0 % → 22.0 J (map says 23.0 J, and "6 mm is worse" gets stronger); 1.2 % → 27.36 J at B(−165, −15) (map 27.43 J). B(−115, 60) is itself 45.9 mm from the axle path, 4.8 mm clear of cam plus R7.5 post. | `python C:\PX2work\run\AUD-M.scratch\picks.py` (last block: post–axle distance and cable span per pick); `python C:\PX2work\run\AUD-M.scratch\verify373.py` (last block: picks with and without those anchors); cam radius: `python C:\PX2work\run\AUD-M.scratch\zstack.py` |
| F3 | **The width that every max-energy pick needs does not fit the CAD limb stack, and the map presents 30 mm as a stock limit only** (G, third direction). The limb's width is along z. The two limbs of a pair and the cam between them are stacked for 25 mm. This changes "what limits it": below 30 mm stock, the first limit is the 25 mm stack, unless the riser holders, limb clamps and axle are redesigned to move the limbs apart by about 4.5 mm or more. | CAD export: limbs z −8.20..16.80 and 30.00..55.00; LeftCam z 19.08..27.48 (clearance 2.28 / 2.52 mm today); ExtLimbClamps reach 18.68 and 27.88. On the same centres a 29.47 mm limb (main pick) reaches 19.04 and 27.77: 0.04 / 0.29 mm from the cam faces, 0.75 mm from the Ø3 cable and string, and no room for the clamp walls. 30 mm overlaps the cam by 0.22 mm. Max-fill pick 27.07 mm: 1.24 / 1.49 mm. With width ≤ 25 mm the best valid point in the builder's CSV is **21.7 J** (fill 0.305, B(−200, −15)), 21.6 J with anchor y ≥ 15 (B(−165, 15), Δp +45, cable −12.5, 24.7 mm). z clearances are an `assumed` hand calculation from CAD z values. | `python C:\PX2work\run\AUD-M.scratch\zstack.py`; `python C:\PX2work\run\AUD-M.scratch\csvlook2.py` (first block, "w<=25") |
| F4 | **map.md §7 understates what is reachable without crossing the body, by ranking on fill after the decision to rank on energy.** It says "Anchors at y ≥ 15. The best is fill 0.351 / 22.6 J at B(−115, 45)". The headline pick B(−165, −15) sends the +Y cable across the centreline through the plates (cable z 21.3, plates top 23.0, both cables meeting at y 0), as §7 itself says. The energy optimum is flat over anchors, so nearly the same energy is available at anchors that stay on their own side, one of them at the CAD knob's y. That is the pick Gabriel can use and the map does not show it. | Valid at 1.0 %, ≤ 30 mm, from the committed CSV: B(−165, −15) 24.80 J; **B(−140, 15) 24.71 J**; B(−150, 5) 24.63 J; **B(−130, 27.677) 24.60 J** (CAD y, knob 58 mm forward; Δp +28.5, cable Δref +2.5, 29.5 mm, 102.1°, hand 117.3 N). Re-solved with all steps halved twice: 24.7097 → 24.7090 J at B(−140, 15). | `python C:\PX2work\run\AUD-M.scratch\csvlook.py` (lines "maxE y>=15" and "anchor best"); `python C:\PX2work\run\AUD-M.scratch\picks.py` (rows `maxE_y15`, `maxE_cad_y`) |
| F5 | **Brace position against the frozen catch is not a criterion, and 69 of the 439 valid points fail it** (G; HANDOFF 3.3, 4). The hooks seat the string at x −38.01. A brace forward of that leaves the string ahead of the seat when the hooks rise. No pick in §5 is affected, but STR-03 will choose among these rows, and the best points sit on the line. | Valid rows (1.0 %, ≤ 30 mm) with brace x > −38.0: 69, up to 24.49 J (B(−180, −25), brace −37.95). Main pick brace −38.25: 0.24 mm behind the catch. Along the 1.0 % line at the main anchor: cable Δref +3.75 → brace −37.72 (fails), +1.25 → −38.86 and 24.85 J. The max-fill points brace at −58.9 to −59.2: the carriage runs 21 mm upright before it meets the string, which needs the HANDOFF 3.3 return-path check at the new brace. | `python C:\PX2work\run\AUD-M.scratch\csvlook.py` (line "feasible with brace forward of -38.0"); `python C:\PX2work\run\AUD-M.scratch\refine.py T2` |
| F6 | **Limit 4 ("the cam's secondary track") is the end of the modelled pitch curve, not a measured end of the groove, and is not labelled** (H, G). For all 40 no-tangent anchors the tangent point falls beyond the far end of the R28 arc at 56.5°, the last angle the handoff extraction gives. The map calls these cases "geometrically impossible with the frozen cam". The best fill rises toward exactly this boundary (F1), so the answer to "what limits it" depends on a number nobody has read from the cam. Same question at the primary track: the max-fill points use it to 69.3–69.4 mm of 71.1 mm at brace. | 1 118 cases, 40 anchors. Sign of the tangency test at the track end is negative for all 40 and positive for every solvable anchor. | `python C:\PX2work\run\AUD-M.scratch\tangent_probe.py` (columns `end(...)`); `picks.py` (columns `s_sec`, `s_pri`) |
| F7 | **Two statements in map.md do not match the data.** Neither changes a conclusion. (a) §4: "All 104 [discarded] have fill ≤ 0.30": two are above, max 0.324. (b) §1.2: "η falls as the fill rises (correlation −0.41)": −0.47 over the 2 078 valid rows; the report gives no command for it. | If the 104 discarded rows were counted on their brace and full-draw solutions, they would reach 18.45 J at 1.0 % (valid best 24.80) and 14.57 J at 0.77 % (valid best 14.26). | `python C:\PX2work\run\AUD-M.scratch\suspect.py`; `python C:\PX2work\run\AUD-M.scratch\csvlook2.py` (line "corr eta-fill") |

**What I would ask for in the rework** (none of it needs a new model):
1. Refine the anchor grid next to the no-tangent boundary (or root-find the boundary) and restate the best fill and the frontier, with the resolution stated. F1.
2. Exclude anchors inside cam radius + post radius of the axle path, using the twin's own cam geometry, and re-pick. F2.
3. Report the best energy at width ≤ 25 mm next to the ≤ 30 mm one, state the z-stack numbers in §1 and §7, and file the CAD request for the limb spacing. F3.
4. Headline (or put next to the headline) the best-energy anchor that stays on its own side of the body. F4.
5. Add a brace-against-catch flag to the CSV and the feasibility list. F5.
6. Label the cable-track end `assumed` and file a CAD request for the real end angles of both grooves on LeftCam. F6.
7. Correct the two sentences. F7.

## Observations (do not change the verdict)

| # | Observation | Numbers | Reproduce |
|---|---|---|---|
| O1 | The energy optimum moves slightly when the cable length is refined at the main anchor: the 7.5 mm cable grid is fine enough. | 24.85 J at cable Δref 0 to +1.25 against the stated 24.80 J at +2.5 | `refine.py T2` |
| O2 | The η "bound" is a sampled maximum on three edges of the searched range (anchor x −240, y 60, cable −20). I extended the range; it holds, as a plateau along the slack boundary. It is still a sampled value, not a proof, and "no setting can store more than 39.8 J" should say so. | Stated 0.680. Out to x −320, y 120, cable −40: max 0.683 at B(−280, 60) → 39.96 J | `refine.py T1` |
| O3 | At 0.77 % the best points sit at the cable range edge (−20) and at primary +67 to +75, hemmed in by slack on one side and by cases where the sweep stops before brace on the other. The conclusion "below today's build" has margin: 19.8 J at 517 N would need η 0.57 with 30 mm limbs and the valid points there have 0.46. | 14.26 J stated; 14.46 J at B(−165, 37.5) re-rooted; 15.4–15.8 J at cable −15 but width 29.8–30.8 mm and brace Tp 2–4 N; shorter cables do not complete | `python C:\PX2work\run\AUD-M.scratch\t4.py` |
| O4 | Every moved-anchor pick puts the lever at 117–127 N at E 35 and 134–145 N at E 40, against the North Star's "about 100 N". The builder reports this and filed CORE-1796089056. Stated here because it decides more than the fill does. | main pick 119.8 / 136.9 N | `picks.py` |
| O5 | Every pick has its strain on the cap by construction (root-found), and the main pick has its brace 0.24 mm from the catch and its limb 0.04 mm from the cam. The builder says the strain margin is STR-03's to take. It should take all three. | 0.9998 %, −38.25, 19.04 vs 19.08 | F3, F5 |
| O6 | `sweep.py` docstring and map.md §9 say "10 workers"; the default is cpu − 2. The supervisor's note for Winder is 4 at most. | — | `sweep.py` lines 23, 241 |
| O7 | Figure 2's title is cut off at the right edge. Figure 3's labels overlap at the max-energy anchor. | — | `docs/strings/map_anchor_best_fill.png`, `map_string_plane.png` |
| O8 | CableKnob and Tensioner in the export: knob x −195.69..−180.69, z 18..22; Tensioner front edge x −180.70, y ±35.2. Every anchor forward of about x −188 is off the Tensioner and needs a new bracket. For CAD-02. | — | `zstack.py` |

## Checked and fine

**B. Rule as written.**
- "swept: primary and secondary length, cable anchor position, limb width 20–30 mm, thickness 5 and 6 mm, E 30–40 GPa": 4 453 rows, 106 anchors. Width, thickness and E are applied as scalings. The scaling is exact for this model and `test_section_and_E_are_exact_scalings` re-solves two off-reference sections directly.
- "slack and cam-rotation-limited combinations excluded and shown": 854 slack and 168 over 120° are in the CSV with their status and in figures 1 and 3. All 854 slack rows have both brace tensions ≤ 0. The 20 slack rows whose sweep did not reach brace are all at primary +75 with fill ≤ 0.26.
- "best fill stated, with what limits it": stated, but see F1, F3, F6.

**C. Reproduction.** Nine cases re-solved from the generator on this PC: today's build, strings only, max energy, max fill, hand-limited, 6 mm, 1.2 %, and the two y ≥ 15 energy points. All match map.md §5 and the CSV to the digits shown (main pick: 516.958 N, 24.8028 J, fill 0.32999, 0.99398 %, 99.786°, hand 119.79 N). `python -m pytest -q px2_twin/sims/string_opt`: 13 passed.

**D. Convergence**, all three solver steps, both directions, on three points (the report had halved the draw step only):

| Point | ×2 coarse | nominal | RK4 ×2 / ×4 | cam step /2, /4 | all /2 | all /4 |
|---|---|---|---|---|---|---|
| Max energy, ΔU J | 24.8048 | 24.8028 | 24.8023 / 24.8021 | 24.8028 / 24.8028 | 24.8023 | 24.8021 |
| Max energy, fill | 0.33002 | 0.32999 | 0.32999 | 0.32999 | 0.32999 | 0.32999 |
| Max fill (0.351), ΔU J | 22.6381 | 22.6362 | 22.6358 / 22.6356 | 22.6362 / 22.6362 | 22.6358 | 22.6356 |
| Max fill, rotation ° | 117.856 | 117.855 | 117.855 | 117.855 | 117.855 | 117.855 |
| B(−140, 15), ΔU J | 24.7117 | 24.7097 | 24.7092 / 24.7090 | 24.7097 / 24.7097 | 24.7092 | 24.7090 |

Peak, strain, stroke, rotation and hand force do not move in the digits shown. Command: `python C:\PX2work\run\AUD-M.scratch\picks.py`.

**Conservation.** Over the 2 078 valid rows: |W − ΔU| ≤ 8.0 mJ, pointwise |dU/dx − F| ≤ 0.57 N, first solved point ≤ 3.1 mm from brace, all monotonic with the peak at the nut. `csvlook.py`, last line.

**F. Gaming.** `git diff 530148a54f37 HEAD --stat`: 14 files, all new. No existing test, check, limit or tolerance touched. `draw_force/`, `carriage_statics/` and `core/` are unchanged. The strain compared with the cap is larger than STR-01's definition, and it puts today's build over 1.0 % (1.009 %). The three STR-02 decisions are in `ops/decisions/STR.md` on main (02:37). Requests CAD-1796089052 and CORE-1796089056 exist. The picks sit on the strain cap by construction, which is what a frontier is; the builder says so.

**"Strings alone cannot improve today's build."** Holds: at the CAD anchor the best valid point is 19.49 J (Δp +30, cable −5, 21.3 mm). With STR-01's bending-only strain it is 19.83 J against today's 19.76 J. `csvlook2.py`.

**H. Provenance.** Results `simulated`; E, section, 120° and the 0.77 % cap `assumed`; hand force `simulated`, flagged as not audited for this use. "Validated" is not used. Exception: F6.

**Figures.** Opened all five. Figure 1 shows the three excluded classes and the frontier; figure 3 shows the unsolved cases and the root-found strain line; figure 2 shows the no-tangent anchors as "none".

**Full suite.** See the last line of this report.

## Not checked, and why

- **The solver's physics on moved anchors, independently.** My reruns use the builder's `solve_case`. STR-01's independent check (AUD-W, own elastica and closed-form tangents) covered the CAD anchor only. For moved anchors I rely on the work–energy balance, which ties the statics to the kinematics but would not catch a cable wrapped on the wrong side of the track or passing through the cam body.
- **Where the real grooves end on LeftCam** (F6). SolidWorks is on this PC, but this is not a CAD-lane task and I did not open it. The export mesh could answer it; I did not extract the groove from the STL.
- **Why the sweep stops before brace in the 104 discarded cases and the 131 unsolved ones.** Long primaries or long cables. It may be the end of the primary track or the solver. I only bounded what they could be worth (F7, O3).
- **Uniqueness of the equilibrium branch**, as in STR-01. One coarse case is on a wrong branch by the builder's own account, so other branches exist.
- **The hand force model.** `carriage_statics` is used as it is, with μ 0.2 from the preset. I checked that it reproduces 100.93 N for today's build and scales with the force; nothing more.
- **3D beyond the z stack in F3**: cable path against the Tensioner, handles, body plates, limb holders, and the cable running between the limbs. No envelope exists yet (CAD-02).
- **The −Y side** (0.1 mm asymmetry, STR-01 O2). One side solved and doubled.
- **Tests failing when the feature is broken.** I read the six tests; I did not mutate the code.
- **A global search.** F1 shows the grid misses 0.02 of fill near one boundary. I refined one neighbourhood (20 anchors) and the cable length at three anchors. Other neighbourhoods of the boundary (for example around B(−165, −15) to B(−120, 37.5)) were not refined.
- **Section E** (part sanity): no part is designed here. The physical points that apply are F2, F3 and F5.

**Full suite.** `python -m pytest -q` from the repository root on MSI: 52 passed, exit 0, one third-party deprecation warning (log: `C:\PX2work
un\AUD-M.scratch\pytest_full.log`). Working tree clean afterwards; nothing committed.
