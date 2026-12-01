# Audit STR-02 #2 — REWORK
Branch `task/STR-02`, commit `68d9b2b` (base `fd02b6a`), 2026-12-01, auditor AUD-W on WINDER.
13 commits, author and committer `px2-winder@users.noreply.github.com` only (`git log fd02b6abfc00..HEAD --format='%ae %ce'`). 17 files, all added; no existing file modified.

All numbers below are `simulated` (E 35 GPa `assumed`, section `scaled_25mm` `assumed`) unless marked. Geometry I read from the CAD export mesh is CAD geometry in a display tessellation; what I built on it (the corrected primary track in F1) is `assumed`.

My scripts are in `C:\PX2work\run\AUD-W.scratch\str02\`. Run them from the repository root at the audited commit with
`set PYTHONPATH=<repo root>;C:\PX2work\run\AUD-W.scratch\str02` and the px2-twin interpreter. They modify nothing in the repository. `track.py` wraps the cam polyline builder in memory, in its own process only; the frozen snapshot and `draw_force` are untouched.

**In one paragraph.** The energy side of the map holds and I would build on it: 24.95 J, 24.80 J, 22.18 J and 20.83 J reproduce, pass an independent check of the solver on moved anchors, and do not move when the primary track is corrected to what the CAD mesh shows. The fill side does not hold. The stated best fill, 0.373, is the task's third acceptance line, and it exists only on a piece of cam track the CAD does not have: on the track the export mesh shows, the same build has a fill of 0.319. Two of the eight "what limits it" items are artefacts (the cable track, and 120° of cam rotation at the max-fill point). The 1 118 "no cable tangent" rows are excluded by the cable-length convention, not by the cam.

## What it has to do (A.1, my words)

Tell Gabriel how much more energy the bow can store under the same 517 N at the nut by changing only what does not touch the cams: the two string lengths, where the cable is anchored, and the limb section. Each combination is a full solve of limb, cam and both strings from brace to the nut. Combinations that cannot exist are removed and shown. The output is one stated number, the best fill factor reachable with the real, frozen cam, and the reason it stops there. STR-03 makes Gabriel's string table from this map and the cam proposal from its list of limits, so a limit in that list must be a property of the mechanism, and a pick must be mountable or marked as not.

## Assumptions: mine vs the builder's

Mine are from HANDOFF §3.1, §3.3, §4, the snapshot `2026-11-29_baseline.json`, and the export `data/cad_exports/2026-11-30_v1` (LeftCam and OutPlate meshes, transforms), written before I read the report.

| Item | Mine (source) | Builder | Difference |
|---|---|---|---|
| Limb, clamp, axle offset, strings, solver equations | HANDOFF 3.1; Load strings only | same (`draw_force` unchanged) | none. Checked independently, see "Checked and fine" |
| Peak, strain, slack, catch, width, cam keep-out | 517 N / 600 N; 1.0 %; Tp, Ts > 0 at brace; brace x ≤ −38.01; ≤ 30 mm stock, 25 mm stack; post outside the cam | same | none |
| **Primary track** | HANDOFF 3.1 says R6 corner 180° → 61.9°. The LeftCam mesh in the string plane has the R6 groove bottom (r 4.50) from 180° to 131.82°, then a **straight flat 23.03 mm long**, tangent to the arc (42.1° against 41.8°), then a corner of R 6.51 (fit residual 0.013 mm). The twin's arc from 131.8° to 61.9° is not on the part | uses the twin's arc; flags rows that leave past 131.8° at any draw position; keeps them valid; estimates the effect as R(1 − cos Δ): 0.11 mm at 11°, 2.5 mm at 54° | **F1** |
| **Cable track** | R8 + R28 to 56.5° (HANDOFF 3.1; mesh agrees, 56.5–56.6°). A cable anchor is impossible only if the cable runs off the track at a pose the mechanism takes | "no tangent" is tested once, at the CAD Load pose (axle (−69.3, 47.3), φ 79.9°), which the lengthened-string builds never reach (the map says so itself in §3) | **F2** |
| Cable reference length | any convention, as long as it does not remove cases | length that puts the cam at the CAD Load pose with that anchor; no length exists when that pose has no tangent | **F2** |
| What else is at the anchor | CableKnob lip R 7.5, with cable R 9.0, z 18–22. OutPlate outer face y 12.50, z up to 23.0, x −265.7 to +14.0 (export) | "own side" = post centre y ≥ 15 | **F3** |
| Ranking | energy at 517 N; fill is the acceptance number | same | none |
| Frames, units | B, mm, N, J, deg | same | none |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| F1 | **The stated best fill, 0.373, is not reachable with the frozen cam the CAD shows** (acceptance line 3; standard B and G; North Star: numbers from the CAD over assumptions). At that point the primary leaves the cam at brace 49° past the end of the R6 corner, on an arc the part does not have. On the part the string lies on the 23 mm flat instead. The report marks the acceptance line PASS with 0.373 while map.md §7.2 says the number "is not to be trusted". The mesh the builder read is enough to compute it. The same error carries limit 6 ("the max-fill point turns the cam 119.9° of ~120°"), "geometries past 120° reach a fill of 0.400", the fill columns of §5.2 and §5.3, and the right panel of figure 2. The §7.2 estimate (tangent point off by 2.5 mm) understates it: the brace moves 19 mm. | Max-fill build B(−107.5, 45), Δp +50.89, Ls 73.56, width 29.39. Twin track → mesh track: fill **0.3733 → 0.3187**, brace x −59.38 → −40.13, stroke 124.3 → 143.5, cam rotation 119.9° → 110.4°, peak 517 → 512 N, stored 23.99 → 23.44 J, largest force difference at the same string position −41 N (−10.5 %). Stable: flat regularisation radius 200 / 400 / 800 / 1600 mm → fill 0.3197 / 0.3187 / 0.3195 / 0.3200; all solver steps ×2, ÷2, ÷4 → 0.3188 / 0.3187 / 0.3187. Of the 952 valid rows, **537** leave past 131.8° at brace or at full draw; **all 83 rows with fill > 0.34** are among them (their brace leaving angle is at most 119.1°). The 415 rows whose brace and full-draw poses are both inside the groove are not affected in energy or fill (stored energy is a difference of two poses): best fill there **0.3357**, best energy 24.95 J, both at B(−150, 0). Whether an affected row re-solved on the real track beats 0.336 is not known; I re-solved the picks only. | `python C:\PX2work\run\AUD-W.scratch\str02\cam_trace.py` (flat and corner in the mesh); `python ...\track.py picks` (every pick on both tracks, about 6 min; log `track_picks.log`); regularisation: `python ...\track.py "[[50.89,73.56,[-107.5,45.0],\"max fill\"]]" 1600`; steps: same with `set STEPS_DIV=4`; row counts: `python ...\csv3.py`; force difference: `python ...\curve_diff.py` |
| F2 | **The 1 118 "no cable tangent" rows are excluded by the cable-length convention, not by the cam, and limit 5 ("the cable track of the frozen cam") is not a limit** (acceptance lines 2 and 3; optimisation rule "optimum not on the edge of the searched range"). `solve_case` returns `no_tangent` when the cable has no tangent at the CAD Load pose. Solved with an absolute cable length, the same anchors give ordinary solutions that pass every test of map.md §3. In them the cable leaves the R28 arc far from its end. Both stated optima "sit on the last anchor before that line" (map.md §1 item 5): the line is the edge of what was searched. This is finding F1 of audit #1 again, one step further out; the first rework refined up to the line instead of asking what the line is. | At the stated max-fill pick the cable leaves R28 at **−6.8°** at full draw; at the max-energy own-side pick at 17.9°; the track ends at 56.5°. I solved 39 of the 40 excluded anchors (714 solves, cable in 5 mm steps, primary root-found on the strain line): 525 ok, 161 over 120°, 28 not solved; largest cable leaving angle over all of them 48.7°. **15 anchors have a valid point** (t 5, 1.0 %, ≤ 30 mm, catch, keep-out), 28 valid points. Best energy **25.07 J** at B(−180, −40), Δp +29.17, Ls 200.70, width 29.99, fill 0.3337, 99.8°, brace −38.31; primary inside the mesh groove at brace (142.2°) and at full draw (165.5°), so F1 does not touch it; all steps ×2, ÷2, ÷4: 25.07 J; confirmed by my independent check. That is above the stated best, 24.95 J. On the CAD knob's own y, B(−120, 27.677) is excluded and has a valid point (23.75 J). The fills I found there (up to 0.378) are F1 artefacts and I do not count them. My grid is coarse: this shows the class is wrong, it is not the new optimum. | `python ...\notan.py ref` (the two picks through an absolute length: reproduces 0.3733 and 24.80 J, prints the cable leaving angles); `python ...\notan.py probe` (36 solves at B(−105 / −102.5 / −100, 45)); `python ...\search.py nt` (reads `jobs_nt.json`; 17 min, 4 workers) then `python ...\ana.py ...\search_nt.json`; `python ...\track.py picks` (last case: 25.07 J on both tracks) |
| F3 | **"Anchor on its own side" is tested on the post centre (y ≥ 15), and the pick it selects puts the CableKnob against the body plate** (E/G: what else is in the zone; the same knob radius is already used for the cam keep-out). The map labels the row "the same, without crossing the body" and the report tells STR-03 to start from the own-side picks. | OutPlate outer face y 12.50 (z −10.6 to 23.0; knob z 18–22). Pick B(−135, 20): knob lip to plate **0.00 mm**, cable loop **1.50 mm into the plate**. At the rule's threshold y 15: 5.0 and 6.5 mm into the plate. With y ≥ 12.5 + 9.0 = 21.5: best valid energy 24.78 J at B(−130, 25) (24.80 J stated), 613 rows instead of 660; ≤ 25 mm unchanged, 21.83 J at B(−120, 55). The cost is 0.02 J; the point is that the labelled pick does not mount with the CAD knob. | `python ...\zone.py` |

**What I would ask for in the rework.** This is the second rework; a third parks the task, so this list is everything I found.
1. F1. State the best fill on geometry the CAD confirms. Either (a) re-solve the rows that leave past 131.8° at brace or full draw with the primary track read from the mesh (R6 to 131.8°, flat 23.0 mm, corner R 6.5 + 1.5), in a new file since the snapshot is frozen, labelled `assumed` until CAD-1796092216 is answered; or (b) with no new solve, restate the best fill, the frontier and §5.2 on the rows with `pri_leave_brace_deg` ≥ 131.8 and `pri_leave_full_deg` ≥ 131.8 (0.3357 / 24.95 J), and give 0.373 only as "on the twin's track, 0.319 on the mesh track". Either way, remove limit 6 and the 0.400 sentence or recompute them, and change the acceptance line in the report. The flag itself can be narrowed: energy and fill only need brace and full draw inside; the least angle over the stroke matters for the curve shape (−1.5 % at most on the max-energy picks).
2. F2. Give the cable length for the 40 anchors in a way that does not need the CAD Load pose (absolute length, or a reference at a solved pose), sweep them, and merge. Decide "cable off the track" from the solved poses. Rewrite limit 5 and the §4 line; redraw figure 2. If the optimum is still on the edge of the anchor range afterwards, say which edge and why it is physical.
3. F3. Use the knob radius in the own-side rule (y ≥ 21.5 with the CAD knob) and re-pick.

## Observations (do not change the verdict)

| # | Observation | Numbers | Reproduce |
|---|---|---|---|
| O1 | The frozen snapshot and HANDOFF 3.1 carry a primary pitch curve (R6 to 61.9°) that the CAD mesh contradicts. This is a drift between the twin and the CAD, outside this lane. The builder's request CAD-1796092216 covers it and is on the board. STR-01's baseline is inside the real groove (least 151.4°), and is unchanged on the mesh track to the digits shown. | today's build on both tracks: 517.0 N, 19.76 J, 0.2625, brace −38.05 | `track.py picks`, first case |
| O2 | On the real track, long-primary builds brace near x −40 instead of −59: the string lies on the flat. So the "brace 21 mm behind the catch, return-path check needed" note in §4 probably disappears with F1. | max-fill build: brace −59.38 → −40.13 | `track.py picks` |
| O3 | The anchor axis is close to degenerate: anchors along the cable's line of action give nearly the same curve (max-fill family 0.366–0.378 from B(−120, 27.7) to B(−150, −40) on the twin track; energy 24.5–25.1 J from B(−140, 5) to B(−180, −40)). A map in (cable direction, cable length) would need far fewer solves and would have no "line". For STR-03. | — | `ana.py search_nt.json`, "best per anchor" |
| O4 | Width cap applied as "≤ 30 mm at 517 N". A 30 mm limb that peaks below 517 N is also a build; counting those does not change the best (24.93 J at 515.5 N, B(−145, 5), against 24.95 J). | — | `python ...\csv2.py` |

## Earlier findings (audit #1)

| # | Fixed? |
|---|---|
| F1 best fill understated | The 2.5 mm refinement was done and 0.3733 reproduces. Superseded by F1 and F2 above. |
| F2 post inside the cam | Yes. `post_axle_min_mm` is the least over brace and all draw positions; 42.57 mm rule in `feasible()`; least clearance among valid rows 0.68 mm. Against the mesh the rule is conservative: at the max-fill pick the post centre is 23.7 mm from the nearest cam material below z 22. |
| F3 width against the stack | Yes. ≤ 25 mm picks and z gaps given; LeftCam z 19.08–27.48 re-read. Request CAD-1796097257 is on the board. |
| F4 own-side energy pick | Yes, but see F3. |
| F5 catch | Yes. `catch_ok`, 733 rows; largest brace x among valid rows −38.014. |
| F6 cable-track end | The read is right: R28 groove bottom r 26.50 to 56.5–56.6°, then inward. The conclusion drawn from it is F2. |
| F7 two sentences | Yes. 104 discarded, 2 above 0.30, max 0.324. |

## Checked and fine

**Independent check of the solver on moved anchors** (not done by the builder or by audit #1). Own code: `scipy.solve_ivp` elastica at tolerance 10⁻¹¹ from the HANDOFF 3.1 limb numbers, closed-form arc lengths and tangency tests on the HANDOFF pitch curves, force and moment balance on the cam, pin tangency. Ten cases (today's build, eight picks, one F2 point), each at brace, mid-draw and full draw. Worst over the 30 states: axle closure 1.6·10⁻⁷ mm, end-moment residual 8·10⁻⁵ N·mm, string and cable length −0.007 mm, force residual 10⁻⁹ N, cam moment 10⁻¹² N·mm, tangency ≥ 0.999998 with the wrap on the fixed-point side, hook force and strain equal in the digits printed. ΔU from my integration against the builder's: 0.0006 J at most; fill 0.00002 at most. `python ...\indep2.py picks` (log `indep2_picks.log`).

**The cable does not pass through the cam.** Cable span (tangent point to post) as a line at z 21.29 against five sections of the LeftCam mesh placed at each solved pose, ten cases, brace and nine draw positions each: no crossing; the least distance from the cord axis to the cam is 0.28–0.29 mm in every case including today's build (the groove wall next to the tangent point). `python ...\cable_cam.py picks`.

**Energy picks on the corrected primary track.** Max energy B(−150, 0), own side B(−135, 20), knob in x B(−130, 27.7), ≤ 25 mm B(−200, −5), "primary inside" B(−165, 27.7), strings only: peak, stored energy, fill and brace unchanged to the digits shown. Own side ≤ 25 mm B(−120, 55): fill 0.2962 → 0.2957, brace −41.07 → −40.82, 21.83 J unchanged. Curve shape of the max-energy picks: −3.0 N at most (−1.5 %) near x −129. So the §7.2 sentence "the max-energy numbers would barely move" is right. `track.py picks`, `curve_diff.py`.

**B. Rule as written.** Slack: all 859 slack rows have a brace tension ≤ 0, no `ok` row has one. Rotation: no `ok` row above 120°. Valid rows: strain ≤ 0.999994 %, width ≤ 29.97 mm, 0 non-monotonic, |W − ΔU| ≤ 2.6 mJ. Brace tension is the least over the stroke in the cases I looked at (least Ts over the stroke printed by `notan.py`). Counts in map.md §4 match the CSV (952 valid, 109 anchors, 660 / 335 / 225).

**C. Reproduction.** Ten cases re-solved from the generator; all match map.md §5.1 and `map_tables.md` (main pick 345.5 N at 20 mm → 29.93 mm, 24.95 J, 0.3357, −39.90, 101.4°; max fill 0.3733, 23.99 J, 119.9°). `python -m pytest -q px2_twin/sims/string_opt`: 17 passed.

**D. Convergence.** Builder's table (all three steps ×2, ÷2, ÷4 on three picks) not repeated on the same points; I ran it on the two new numbers of this audit (F1: 0.3188 / 0.3187 / 0.3187; F2: 25.07 J, fill 0.3337 / 0.3336 / 0.3336) and on the twin-track max fill (0.3734 / 0.3733 / 0.3733).

**F. Gaming.** `git diff --diff-filter=MDR --name-status fd02b6abfc00 HEAD` is empty: nothing existing was touched. `draw_force`, `metrics.py`, `core/` unchanged. The root-search band was tightened, not loosened. Decisions of 02:37 and 04:57 are in `ops/decisions/STR.md`. Picks sit on the strain cap by construction, the max-energy picks at 29.5–29.9 of 30 mm and 0.0–0.3 mm from the cam; the builder says so and hands the margins to STR-03.

**H. Provenance.** Labels are truthful as written; "validated" is not used. Exception: limit 5 presents a convention as a property of the cam (F2).

**Figures.** Opened figures 1 and 2. Figure 2 shows the no-tangent anchors, the keep-out anchors, the Tensioner, the knob and the axle positions as described.

**Full suite.** `python -m pytest -q` from the repository root on WINDER: 140 progress dots, no F or E, exit 0 (this run prints no count line), one third-party deprecation warning (log `C:\PX2work\run\AUD-W.scratch\str02\pytest_full.log`). Working tree clean afterwards; nothing committed.

## Not checked, and why

- **The affected rows on the corrected track, beyond the picks.** I re-solved ten cases. The real best fill is not established by this audit; it is at least 0.3357 on confirmed rows.
- **The CAD sketch of LeftCam.** The flat and the R 6.5 corner are read from the display mesh, not from the sketch. Not a CAD-lane task and I am not on the MSI. The flat has two mesh vertices 23.03 mm apart and two sections (z_part 0.9 and 2.22) agree, so I hold the flat as real; the corner radius after it is a 40-point fit.
- **What the string bears on along the flat.** Whether the groove (walls) continues along the flat, or the string runs on a bare edge there, I did not read. It matters for every row that uses the flat.
- **A full search of the 40 excluded anchors.** Cable in 5 mm steps, two reference poses, one anchor of the 40 not reached (B(−85, 60)). Enough to show the class is wrong, not to place the optimum.
- **Uniqueness of the equilibrium branch.** My check confirms each solution satisfies the equations; it does not show there is no other.
- **Hand force.** `carriage_statics` used as it is; not audited for this use (the builder says the same). The −3 N curve change of F1 would move it by under 1 %.
- **3D beyond the knob against the OutPlate and the cable against the cam:** lever plates, handles, Tensioner bracket for forward anchors, cable between the limbs, limb holders. No anchor envelope exists.
- **The −Y side.** One side solved and doubled.
- **z gaps of the limb stack.** Taken from audit #1 and the map; I re-read the cam z only.
- **Mutation of the tests.** Read, not mutated.
- **Section E** (part sanity): no part is designed here. F3 is the one physical point that applies.

PC: 4 workers, about 40 solves a minute during the search (714 in 17 min); nothing abnormal.
