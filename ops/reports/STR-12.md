# STR-12 Carriage statics to the rear stop: hand force and carriage loads over the last 2.7 mm
Branch `task/STR-12`. 4 commits on 815393d for the first submission, then a merge of `origin/main` 829606e and 8 rework commits, then rework 2 after a merge of `origin/main`, then rework 3 (suite time: draw_force memo, this report included). 2026-12-01, WINDER.

All values are `simulated` unless labelled. E is `assumed` at 30–40 GPa. μ is `assumed`. The grip radius is `assumed`: a point on the ArmSpacer, chosen by Gabriel on 2026-12-01. Hook kink y 10.0 is CAD-11's read, `assumed` until CAD-11 merges (it is in needs_audit); 8.1, the inner face, is the lower bound. Full write-up: `docs/strings/baseline.md` section 10, rework 1 in 10.8, rework 2 in 10.9.

## Rework 3 (SUP, 2026-12-01 21:47: "tests fail on main after merge: test suite timed out")

| Item | Answer |
|---|---|
| Cause on my side | `hook_points` (rework 1) solves a second whole draw in every draw_force run: 2.47 → 5.56 s per run (frozen preset, engine `timings_ms`, WINDER under load; 3.5–4.5 → 7.4–9.0 s alone on the seven presets). A full engine run is about 41 s, of which latch_contact 20.2 s and shot_dynamics 17.0 s, so STR-12 added about 8 % to each engine run. Rework 1 said "the engine caches it": true only inside one `TwinEngine`. The suite builds a new engine in most tests, so it paid the extra cost every time. The 1800 s merge limit also stopped CAD-03 today, so the suite was already near the limit. |
| Fix | `DrawForceSim._solve` is now a memo in front of `_solve_raw` (the old body, unchanged). The key is a sha256 of the full design JSON, the full CAD snapshot JSON and the arguments (probe xs, kink_y, length_kink_y). It is a process-wide LRU of 32 entries and returns deep copies. The root / tip options bypass it, because their extras are keyed by object id. Any repeat solve of the same design in one process now costs about 10 ms instead of 5–9 s (the suite total did not drop measurably, see below). This also covers the draw_force runs that main itself repeated before STR-12. No output, check, threshold or test changed; version stays 1.3.0 (no output changed). |
| Bit identity | Engine on all 7 presets, branch (first call and memo hit) against `origin/main` 19fd208, checks keyed by id. The only differences on base keys are `lever_full_draw_angle` limit / margin / note (the requested display) and the summary counts (six added rows), the same as audit STR-12.3. The memo hit equals the first call on all 7 presets. Scripts: `STR.scratch/t/dump.py`, `cmp.py`. |
| Found by my own suite run | The first full run (33 min, 23:00–23:33 on WINDER) failed `string_opt/test_track.py::test_long_primary_build_changes_on_the_mesh_track...`: fill 0.3733 where 0.319 is expected. `string_opt.mesh_track.primary_track('mesh')` swaps `draw_force.sim._build_cam_polylines` at module level. That changes the solve without changing any input, so the content key returned the twin-track result. Fix: the memo is used only while every module-level name of `draw_force.sim` and every `DrawForceSim` attribute is the object it was at import (`_module_pristine`). Otherwise it is neither read nor written. No other code in the repo swaps a draw_force name (grep for assignments to the module or SIM). |
| Test | `px2_twin/sims/draw_force/test_memo.py`: inside `primary_track('mesh')` the memo is bypassed and the result differs from the twin track; after the block the memo answers again and equals the twin result. Also: a memo hit is equal, JSON for JSON, to `_solve_raw`; it is a distinct object; mutating a returned result does not reach the next call; a changed E misses the memo. |
| Audit STR-12.3 O1, O2 | Added to baseline.md 10.9 (the frozen rows are past the 140° cap; the as-built flank WARNs before the stop on the cocking path). |
| Not mine | Request **SUP-1796162403**: if the suite still exceeds 1800 s on MSI under load, the levers are `test_timeout_s` in the local config or a cache in latch_contact / shot_dynamics (37 of the 41 s). I touched neither. |

Full suite, rework 3, on cde2f409 (final code; later commits change only this report): `PY -m pytest -q -p no:cacheprovider` exited 0, 566 dots, no F, E or s, 32 min 28 s wall time on WINDER with about 29 python processes running (other lanes). The first rework-3 run, before the bypass fix, took 33 min 01 s and had the one failure described above. **The memo does not visibly shorten the suite on a loaded WINDER.** The suite's slowest items are latch_contact convergence tests (TRIG-01 / TRIG-11, 50–103 s each) and the golden / calibration engine runs. A merge on MSI under load may still exceed 1800 s; that is SUP's limit (request SUP-1796162403), not something this branch can settle. Suite times are `measured` on WINDER; nothing was measured on MSI.

## Rework 2 (audit STR-12.2)

| Item | Answer |
|---|---|
| **Finding 1.** The rear-stop status list and "pins and sliders within limits" came from carriage_statics' concept rows only. The merged `slider_beam` (Winkler dowel, TRIG), fed the rear stop, turns `beam_flank_peak` PASS → WARN on both presets at the nominal case. | **Accepted and fixed in the deliverables.** `rear_stop_study` now runs the unedited `slider_beam` on the shipped presets, E 30/35/40 × μ 0.1/0.2/0.3: on `points` (as the scorecard), on `overtravel_points` (rear stop), on the whole hook path, and point by point. It reproduces the auditor's figures to the digit: as-built 28.91 PASS → **33.11 WARN**, frozen 27.44 PASS → **31.36 WARN** (E 35 μ 0.2); dowel 187.5 → 200.4 / 152.9 → 156.3 MPa; worst 40.59 / 254.1. Six PASS → WARN cases, 12 of 18 WARN at the rear stop, the same six the auditor lists. Item 5 and baseline.md 10.4 now list them. "Within limits" and "do not need it" are withdrawn: no pin or slider conclusion is drawn (O1 unmodelled). Requests **TRIG-1796142341** (run slider_beam over the cocking path or add rear-stop rows) and **SUP-1796142351** (O1). New test `test_slider_beam_flank_warns_at_the_rear_stop`. baseline.md 10.9. |
| Found on the way | slider_beam evaluates only the point with the largest slot normal, and that is not where its own flank and bending peak. Point by point, as-built E 35 μ 0.2: flank 31.28 MPa WARN at rear pin −173.05 on today's `points`, where the scorecard row shows 28.91 PASS; 34.94 MPa on the hooks, at the same place, above the 33.11 at the rear stop. Dowel peak at −176.46 (214.4 MPa on the hooks). Request **TRIG-1796143254**. |
| O1 rear-pin bending from the midarm pull along x | Not modelled; no pin conclusion drawn. Request SUP-1796142351 with the auditor's hand bounds (575–1169 MPa at the rear stop, `assumed`). |
| O2 CAD-11 spans 2.728 / 5.56 | Noted in baseline.md 10.6: σ unchanged, deflection 0.081 instead of 0.083 mm. Spans stay CAD-11's until its rework merges. |
| O3 scorecard shows no 120 N failure | CORE's (CORE-1796132778). Repeated under For the next lane. |
| O4 plate at 1.9 mm, +50 % load or −0.1 mm | Added to Alternatives: 386 / 287 MPa lower bound, past the 6061 minimum. Supports the 7075 + FE pick. |
| O5 suite count wrong (535) | Corrected below; the count is from this rework's own run. |

## Rework 1 (audit STR-12.1)

| Item | Answer |
|---|---|
| **Finding 1.** `hand_peak_whole_travel_N` was a max across two holders: `points` at y 5.352, then `overtravel_points` on the hooks at y 10.0. It read 114.0 N as-built where the cocking value is 127.1 N, and a test pinned it. | **Fixed by computing the peak on the hooks**, the third option the auditor offered. draw_force 1.3.0 adds `hook_points`: the whole draw with the string on the hooks, at the string x of every entry of `points`, additive. carriage_statics 1.2.0 adds `hook_points`. The `hand_peak_*` fields now cover `hook_points` and `overtravel_points` only, and are `None` with a note when the travel is incomplete, the hook-held draw does not cover the range of `points`, or the holders differ. New row `carriage_hand_force_hooks`, with the same limit and rule as `carriage_hand_force`. Engine: **as-built 127.07 N, frozen 112.42 N**, peak at rear pin −161.85 / −160.39, on `hook_points`. These equal the study's hook-held peak to within 4.8e-13 N in all 36 cases. The mixed-holder test is replaced. Five carriage_statics tests and four draw_force tests cover the fix, and none of them can pass on the `points` value. |
| O1: over-push at the rear stop | Not in this task's acceptance. Filed as request **SUP-1796132908**, with the auditor's figures: 120 N push gives C about 1260 N, flank 28.6 MPa, pin 158.6 MPa; 150 N push gives C about 1570 N and flank 35.7 MPa. These are a linear scaling, `assumed`. A proper solve needs a CAD read of the stop contact. |
| O2: strain at the rear stop over 1.0 % / 0.77 % | Now stated in item 5. |
| O3: rows still reading `points` | `carriage_hand_force` and the old rows stay bit-identical, as required. The engine now carries the hook-held value beside them (row `carriage_hand_force_hooks`). The core row `hand_force_target` is CORE's: request **CORE-1796132778**. |
| O4: frozen-lever rear-stop values come from a pose the CAD cannot reach | Now labelled in the result table and in item 4. |

Rejected alternatives for finding 1:
- Removing the three fields would have left the engine showing only the low row.
- Renaming them would have kept a number that no hand applies.

Cost of the fix: a draw_force run goes from about 3 s to about 7 s on WINDER. The engine caches it.

## Result

carriage_statics 1.2.0 now runs from the brace to the rear stop on two holders, kept apart:
- `points`, the old range, string at the CAD Load kink. Unchanged.
- `hook_points` then `overtravel_points`, the cocking path with the string on the hook plates: brace → full draw → rear stop at rear pin −183.520.

Six check rows sit beside the old ones with the same limits and rules: five rear-stop rows and `carriage_hand_force_hooks`. Everything that existed before is bit-identical, both draw_force's full output and carriage_statics', on seven presets against `origin/main` 829606e. The one exception is the display of `lever_full_draw_angle`, which the task asked for.

Hand-force peak at the grip on the hook-held curve over the whole draw. Worse face 10.0, inner face 8.1 in brackets. Handoff seat. These values are now also the engine's `hand_peak_whole_travel_N`.

| Lever, grip | E 30 μ 0.1 / 0.2 / 0.3 | E 35 μ 0.1 / 0.2 / 0.3 | E 40 μ 0.1 / 0.2 / 0.3 | Hand at the rear stop, μ 0.2, E 30 / 35 / 40 |
|---|---|---|---|---|
| as-built 86.4 / 125.4, ArmSpacer 216.77 | 99.2 / 108.9 / 122.1 | 115.7 / **127.1** (121.5) / 142.4 | 132.2 / 145.2 / **162.8** (155.6) | 72.7 / 84.8 / 96.9 |
| frozen 85 / 126.75, 228.96 | 87.4 / 96.4 / 105.6 | 101.9 / 112.4 / 123.3 | 116.5 / 128.5 / 140.9 | 53.6 / 62.6 / 71.5 (at 148.07°, past the 140° the CAD allows) |
| frozen, at 216.77 | 92.3 / 101.8 / 111.6 | 107.7 / 118.7 / 130.2 | 123.0 / 135.7 / 148.8 | |

1. **The hand-force peak is mid-draw, not at the rear stop.**
   - It sits at rear pin −158 to −162 (string draw about 123 to 127 mm of 145.6), on a flat top: within 1 % of the peak from −166.2 to −155.0.
   - Over the last 2.677 mm the string force rises from 579 to 611 N (E 35, hooks). But the crank nears toggle (as-built 133.7° → 139.7°, frozen 140.5° → 148.1°), so the hand force falls: 96.6 → 84.8 N as-built.
2. **Against Gabriel's 120 N, the as-built lever is over at the nominal case**: 127.1 N at E 35, μ 0.2 (121.5 N on the inner face).
   - Against the North Star's 100 N: over at every E for μ ≥ 0.2.
   - **Against the 150 N fail limit: over at E 40, μ 0.3 (162.8 N)**, and nowhere else.
3. **The hook-held curve raises the hand-force peak by 11.5 %** against the engine's `points` curve (127.1 against 114.0 N, as-built, E 35, μ 0.2).
   - Since the rework the engine shows both values. `carriage_hand_force` still reads `points` (100.9 / 114.0 N, bit-identical by requirement). `carriage_hand_force_hooks` reads the hooks (112.4 / 127.1 N).
   - The core row `hand_force_target` (Gabriel's 120 N on `asbuilt_2026_12_01_gabriel_limits`) still reads `points` and shows 114.04 N PASS. On the hooks it is 127.07 N. That row is CORE's: request CORE-1796132778.
4. Carriage loads at the rear stop (hook-held, outer face, E 30 / 35 / 40, μ 0.2):
   - Frozen lever, at 148.07°, which the CAD cannot reach (core row `lever_rear_stop_angle` FAILs it): F 523.9 / 611.3 / 698.6 N; midarm C 746.6 / 871.0 / 995.5 N; slot N1 567.7 / 662.4 / 757.0 N and N2 −303.0 / −353.4 / −403.9 N; flank 17.3 / 20.2 / 23.1 MPa; pin bending 96.4 / 112.4 / 128.5 MPa.
   - As-built lever at 139.69°, reachable: C 762.3 / 889.3 / 1016.4 N; flank 17.3 / 20.2 / 23.1 MPa; pin bending 96.1 / 112.1 / 128.1 MPa.
   - Worst case (as-built, E 40, μ 0.3): flank 24.3 MPa against the 30 target and 60 limit; pin bending 135.2 MPa against 500.
   - These flank and pin values are carriage_statics' concept rows. They peak at the rear stop in every case. No jam in any case.
   - The twin's Winkler model `slider_beam`, not edited, on the shipped presets: flank 33.11 MPa as-built and 31.36 MPa frozen at the rear stop (E 35, μ 0.2), against its 30 MPa target and 60 MPa limit; dowel bending 200.4 / 156.3 MPa against 500. Worst at the rear stop 40.59 / 254.1 (as-built E 40 μ 0.3). Point by point over the hook path the flank peak is higher and earlier: 34.94 MPa at rear pin −173.05 (as-built, nominal). baseline.md 10.9.
   - The rear pin's bending from the midarm pull along x is in no model (audit O1). No pin verdict is drawn.
5. **Checks that pass at full draw and do not pass at the rear stop. None goes to FAIL.**
   - `slider_beam` `beam_flank_peak`, PASS → WARN in six cases. As-built: E 30 μ 0.3 (27.78 → 30.44), E 35 μ 0.1 (26.98 → 30.87), **E 35 μ 0.2 (28.91 → 33.11)**. Frozen: **E 35 μ 0.2 (27.44 → 31.36)**, E 35 μ 0.3 (29.44 → 33.49), E 40 μ 0.1 (29.26 → 33.64). It WARNs at the rear stop in 12 of 18 cases. This was missing from the first two submissions.
   - `cad_baseline`: `draw_strain` PASS 1.190 % → `draw_strain_rear_stop` WARN 1.258 %.
   - carriage_statics' own rows and `beam_dowel_bending`: no change.
   - Frozen strain: 1.000 → 1.060 % bending (1.071 % with membrane), PASS against the LimitsSpec 1.2 / 1.5 %. That is over the 1.0 % `limb_strain_target` and over Gabriel's 0.77 %. Both targets are defined at full draw, so this is information for STR-05 / STR-03, not a row that flips.
6. **Hook plate side load** (Tp (1 − |u_y|), outer face): 250.9 N per plate at full draw and 271.0 N at the rear stop at E 35; 286.7 / 309.7 N at E 40.
   - Plate bending, `assumed` bracket: 225–450 MPa at E 35 and 257–515 MPa at E 40, against 276 MPa for the 6061-T6 the CAD assigns. **The notch edge may yield on 6061.**
   - Deflection is at most 0.083 mm, so the string cannot ride off the seat.
   - Pick: 7075-T6 plus a plate FE (request CAD-1796125316). Comparison in Alternatives.
7. Found on the way: the **0.65 N at the catch** (STR-04).
   - draw_force has no point at the brace. Its nearest point is 2.1 mm behind it (−40.143, 0.648 N), and `np.interp` in carriage_statics holds that edge value from the brace to there.
   - No result moves by more than 1 N. Left as is because the old range must stay bit-identical; a code comment explains it. `hook_points` has the same edge, at 0.674 N.
8. Found on the way: `draw_strain_rear_stop` could not go into draw_force.
   - It WARNs on `cad_baseline`, and the unedited test `draw_force/test_sim.py::test_draw_force_cad_baseline` asserts that every draw_force row passes.
   - It is emitted by carriage_statics with the other rear-stop rows. The WARN is on the scorecard either way.
9. Found in the rework: on the hooks the limbs hold more energy at full draw than on `points`: 21.895 J against 19.762 J above brace, frozen.
   - Same string, bent at y 10.0 instead of 5.352. The work-energy balance on `hook_points` closes to 0.3 mJ.
   - This is the cocking state, not the latched one. STR-09 has the latched energy (18.766 J on today's nut).

## Acceptance

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. Study: `PY -m px2_twin.sims.carriage_statics.rear_stop_study` (about 6 min) writes `docs/strings/carriage_rear_stop_metrics.json`.

| Line | Status | Number | Command |
|---|---|---|---|
| CORE-1796091155: extend carriage_statics to the rear stop −183.520 on draw_force's overtravel_points | PASS | `overtravel_points` runs from xR −180.843 to −183.520: 7 samples on the frozen preset, spacing 0.4876 mm, the last exactly at the rear stop, F 611.3 N at E 35. Since the rework, `hook_points` covers brace → full draw on the same holder, and its last entry is identical to `overtravel_points[0]`. | `PY -m pytest -q px2_twin/sims/carriage_statics -k "overtravel or hook"` |
| Old outputs bit-identical on the shipped presets, field by field; frozen presets untouched | PASS | 7 presets against `origin/main` 829606e. 32 614 leaves each (33 064 on `cad_baseline`), now including all of draw_force's output. Identical except the `lever_full_draw_angle` limit, margin and note, which is the display change the task asks for. draw_force adds only `hook_points`, `hook_note` and `hook_kink_y_B`; no draw_force row changed or was added. `git diff origin/main -- data` is empty. | `PY -m px2_twin.sims.carriage_statics.bit_identity dump a.json` on a `git archive` of 829606e (with PYTHONPATH pointing at it) and on the branch, then `... compare a.json b.json`. Log: `docs/strings/bit_identity_STR-12_rework.txt`. Test: `test_old_range_unchanged` |
| Hand force and carriage, pin and slot loads at the rear stop, E 30/35/40, frozen and as-built lever, against 100 / 150 N, peak position, μ 0.1 / 0.2 / 0.3 | PASS (values over 100 N and 120 N at nominal, over 150 N at E 40 μ 0.3) | Result table, items 1–4; baseline.md 10.2–10.4 | JSON keys `carriage.<E>.<lever>|<seat>|mu<μ>.hook_outer|hook_inner.{rear_stop,full_draw,hand_peak}` |
| No check, threshold or test edited; rear-stop rows added; every check that passes at full draw and fails at the rear stop listed | PASS (list corrected in rework 2) | `git diff origin/main -- tests px2_twin/core px2_twin/sims/carriage_statics/test_sim.py px2_twin/sims/draw_force/test_sim.py px2_twin/sims/draw_force/test_sections_ripped.py` is empty. New rows: `carriage_{flank_pressure,pin_bending,hand_force,no_jam}_rear_stop`, `draw_strain_rear_stop`, `carriage_hand_force_hooks`. Pass→fail: none. Pass→warn: `slider_beam` `beam_flank_peak` in six cases, both presets at the nominal case (item 5), and `cad_baseline` strain. In `test_rear_stop.py`, which is new in this task, the test the auditor found pinning the low value was replaced. | `test_rear_stop_rows_same_limits_as_existing`, `test_hook_points_are_the_cocking_curve`, `test_slider_beam_flank_warns_at_the_rear_stop`; JSON `slider_beam_presets` |
| 0.65 N at the catch explained if found | PASS (found) | Item 7 | `PY -c "...DRAW_SIM.run(load_preset('frozen_2026_11_29'),...)"` shows the first point at −40.143, 0.648 N; brace −38.047 |
| Convergence: step halved twice; request to CORE naming keys; full suite green | PASS | Rear-stop F, hand, N1, N2 and C are identical to 9 digits for draw step 0.5 / 0.25 / 0.125 with 300 / 600 / 1200 samples. Engine hand peak on the hooks: 112.4193 / 112.4213 / 112.4211 N, rear pin −160.391 / −160.183 / −160.200. It moves both ways by 0.002 N and equals the study's value at each step. Requests: **CORE-1796125312** (over-travel keys) and **CORE-1796132778** (hook keys, core row, cycle contract). Full suite: last line. | JSON key `convergence` |
| SUP 03:50: carriage loads and hand force with the STR-09 hook force, string bent on the hook plates, both ends of the bracket, both seats, E 30/35/40; y 5.352 figures not used for a carriage load | PASS | The study uses the hook-held whole draw at 8.1 and 10.0, with the handoff seat and the CAD-11 notch-bottom seat. Its figures reproduce STR-09's and the auditor's: 572.9–600.8 N at −185.440 and 583.4–611.3 N at −186.320 (E 35); 654.8–686.6 / 666.7–698.6 N (E 40). In the engine, the old-range rows still read `points` (y 5.352) because they must stay bit-identical. The hand force and carriage loads past full draw, and the whole-travel hand peak, are on the hooks. | JSON `hook_force_and_side_load` |
| SUP 03:50 O4–O6: rear-stop strain row beside draw_strain (bending and membrane, holder named), existing row bit-identical; design_sections / version / overtravel_note | PASS | `draw_strain_rear_stop`: 1.060 % frozen; its note gives 1.071 % with the membrane term, kink y 10.0 and the string x range. Limits 1.2 / 1.5 %, as `draw_strain`. draw_force already lists `carriage` and `plates_sliders`; its version goes to 1.3.0 for `hook_points`; the empty over-travel note reads "no over-travel". carriage_statics goes 1.0.0 → 1.2.0. | `test_draw_strain_rear_stop_row` |
| SUP 05:50: carriage_statics on the hook-held curve to the rear stop beside the present result; hand force against 100 / 150 on the worse face | PASS | The engine now does it, not only the study: `hook_points` + `overtravel_points` on the outer face 10.0 (the worse face), beside `points`. As-built 127.1 N against 114.0 N. Row `carriage_hand_force_hooks` against 150 N. | `test_asbuilt_hand_peak_on_the_hooks`; JSON `carriage.*.engine` beside `.hook_outer` |
| SUP 06:55: side load per plate at full-draw x and at the rear stop at E 30/35/40; bending and tip deflection over the CAD-11 free height, labelled assumed, against yield with source; alternatives if it yields | PASS (finding: may yield on 6061) | Item 6; baseline.md 10.6. Yields from ASM / MatWeb and ASTM B209 | JSON `plate` |
| Gabriel 2026-12-01: grip at ArmSpacer centroid, 120 N; crank 140°; plates empty between; above 600 N resize hooks / pins / sliders if needed | PASS | 216.77 used and 120 N reported. As-built lever at the rear stop is 139.69°, under 140. No spacer proposed. Whether pins and sliders need resizing at 611–699 N is **not concluded**: `slider_beam`'s flank WARNs at the rear stop at the nominal case (33.11 / 31.36 against 30), its dowel bending passes (≤ 254 MPa) but leaves out the pull along x on the rear pin (O1, SUP-1796142351). | baseline.md 10.9 |
| CAD-11 side-load backing keys | PASS | Used from branch `task/CAD-11` (not merged), labelled | `git show origin/task/CAD-11:data/cad_snapshots/2026-12-01_cam_grooves_hooks.json` |
| STR-1796117553: lever row limit / margin show the 112 | PASS | Frozen 140.5 / 112 / −28.5 / WARN. The note names 135 and its margin −5.5. Status rule unchanged. | `test_lever_row_shows_the_bound_that_sets_its_status` |

Tests: `PY -m pytest -q px2_twin/sims/carriage_statics px2_twin/sims/draw_force/test_hook_points.py` gives 20 passed. 15 are in `test_rear_stop.py` (rework 2 added `test_slider_beam_flank_warns_at_the_rear_stop`) and 1, unchanged, in `test_sim.py`. They include the frictionless limit C·|u_x| = F, linearity in F, no peak across holders, and no use of a partial hook-held draw. 4 are in `test_hook_points.py`: equal to `solve_at_string_x(kink_y=10)` to 1e-6 N (measured 2.4e-9), and work = energy.

Reproduction: the rework rerun of `rear_stop_study` changed only the JSON's `engine` entries: `hand_peak_*`, the new `worst_hand_hook_N` and `hand_peak_kink_y_B`, and the new row. Every hook-held, plate and convergence figure is unchanged, and the CSV is byte-identical.

## Assumptions
- E 35 GPa (30–40): `assumed`. Each E is solved directly, not scaled.
- μ 0.1 / 0.2 / 0.3 on the slot flanks: `assumed`.
- Grip radius 216.77 (ArmSpacer centroid; Gabriel chose the part, the point is `assumed`). The frozen preset uses 228.96.
- Hook kink y 10.0 R1.5: CAD-11 branch read (CAD, not merged). 8.1 is the inner face, a lower bound. The engine's `hook_points` and `overtravel_points` use 10.0, the outer face of `plates_sliders.plate_y_band`, which is the worse face.
- Seat: handoff C(−2.8, 19.5) (engine, `carriage.hx` / `zs`). CAD-11 notch bottom C(−2.656, 18.669) as the alternative.
- String: handoff Load string 166.50 + 20 (as STR-09), not today's CAD string 164.81 (STR-11; about +3 % force).
- Plate model: a cantilever strip with a 45° spread, spans 1.669 to 5.64 mm from CAD-11 (branch). An `assumed` hand formula.
- Yields: 6061-T6 276 MPa typical / 240 minimum; 7075-T6 503 typical / about 455 minimum (ASM / MatWeb, ASTM B209): `assumed`. Al moduli 68.9 / 71.7 GPa: `assumed`.

## Alternatives considered

Whole-travel hand peak (audit STR-12.1 finding 1):

| Option | Engine shows (as-built, E 35, μ 0.2) | Cost | Pick |
|---|---|---|---|
| Remove the fields | only `carriage_hand_force` 114.0 N (low) | none | no |
| Rename them for what they are (mixed holders) | 114.0 N, labelled | none | no: a number nobody applies |
| **Compute on the hooks: draw_force `hook_points`, peak over one holder, new row** | **127.1 N** (row `carriage_hand_force_hooks`) beside 114.0 | draw_force about 3 → 7 s per run (cached) | **yes** (decision logged) |
| Move `points` onto the hooks | 127.1 N in `carriage_hand_force` | moves every full-draw result (stored energy, nut force); breaks bit identity | no: outside this task |

Where to put the rear-stop strain row:

| Option | Pick |
|---|---|
| In draw_force, beside `draw_strain` | no: its WARN on cad_baseline breaks an existing test I may not edit |
| **In carriage_statics with the other rear-stop rows**, same limits and rule, holder in the note; draw_force's rows unchanged | **yes** (decision logged) |

Hook plate at E 40, rear stop; σ bracket 257–515 MPa at t 1.9:

| Option | Result | Pick |
|---|---|---|
| 6061-T6 as assigned | upper bound 1.87 × yield | no |
| **7075-T6, t 1.9** | lower bound 0.51 × yield; upper bound at the typical yield | **yes, with a plate FE** |
| 6061-T6, t 1.9, at +50 % load or 0.1 mm thinner (audit O4) | lower bound 386 / 287 MPa, both past the 6061 minimum 240 | no: supports 7075 + FE |
| t 2.5 outward | 297 MPa; interferes by 0.1 mm with out_inner_y 10.5; kink moves out 0.6 mm, about +8 N on the hooks | if the FE says 7075 at 1.9 is not enough |
| t 2.5 / 3.0 inward | closes the 0.6 mm MidPlate gap | no |
| Spacer at seat height; raised seat | excluded by Gabriel | no |
| MidPlate as backing | never reached (0.083 mm against 0.6 mm) | no |

## What I did not do or check
- The scorecard's `carriage_hand_force` and the core row `hand_force_target` still read `points` (CAD kink y 5.352), 11.5 % low. The engine now carries the hook-held value beside them. Moving `points` itself onto the hooks would move every full-draw result and is not done.
- The over-push load case at the rear stop (audit O1): request SUP-1796132908.
- No plate FE. The bracket's factor of 2 is the open question.
- Not modelled: the pull-away hand-over from the hooks to the nut, carriage tilt, and friction at the kink.
- Today's CAD string (STR-11) is not used.
- No CAD read of my own: the CAD-11 values come from its unmerged branch.
- The frozen lever past 140° is solved, but the CAD does not allow it (core row `lever_rear_stop_angle`).
- Mutation testing of the new tests: not done by me (the auditor's four mutations were all caught).
- `slider_beam` is not edited and no slider_beam row is added (TRIG's paths). Its rear-stop and point-by-point values are in the study JSON and baseline.md 10.9 only; the scorecard still shows its row on one point of `points`.
- The rear pin's bending from the midarm pull along x (audit O1): no model. Request SUP-1796142351.
- slider_beam's own convergence in `beam_dy_mm` is not rerun (CORE-09 reports +0.3 % per halving).
- `hook_points` is solved at the outer face only. The inner-face (8.1) whole draw is in the study, not in the engine.

## For the next lane
- **CORE**, request CORE-1796132778:
  - The core row `hand_force_target` should read `carriage_statics.hand_peak_whole_travel_N`: 127.07 N against Gabriel's 120 N on `asbuilt_2026_12_01_gabriel_limits`, where it now shows 114.04 PASS. `tests/test_gabriel_limits.py` line 73 pins 114.04; that test is CORE's.
  - Cycle contract: cocking samples should come from `hook_points` (brace → full draw) then `overtravel_points` (full draw → rear stop). These are one holder; drop the duplicate full-draw entry. Do not join `points` and `overtravel_points` (CORE-1796125312).
- **STR-10 / STR-14** (open STR branches that also edit `draw_force/sim.py`): the version line will conflict (1.3.0 here). The `hook_points` block sits after the over-travel block and before the probes.
- **STR-03 / supervisor**: the 120 N grip target is exceeded at the nominal case on the as-built lever: 127.1 N, mid-draw. The ways down are lower μ, a longer grip, or a different crank. The rear stop is not the issue.
- **CAD** (request CAD-1796125316): PlateSliderV3 material (6061 → 7075 suggested) and a plate FE at 271–310 N per plate.
- **TRIG** (slider_beam owner): TRIG-1796142341, run slider_beam over `hook_points` + `overtravel_points` or add rear-stop rows (flank WARN at the rear stop on both presets at nominal). TRIG-1796143254, its single-point choice by max |N| misses its own peak (as-built nominal 28.91 shown, 31.28 point by point on `points`). Values: JSON `slider_beam_presets`.
- **SUP**: SUP-1796142351, the rear pin's x bending (O1) needs an owner and a CAD read of the dowel spec. Before anyone quotes the scorecard on hand force, check that CORE-1796132778 has landed (audit O3).

Decisions logged: rear-stop list kept separate; no plate check row (assumed formula); strain row placement; rework option for finding 1.

Full suite, rework 2, on 30a366d (the final code; the commit after it changes only this report): `PY -m pytest -q -p no:cacheprovider` exited 0, 502 dots to [100%], no F, E or s; `PY -m pytest --co -q -p no:cacheprovider -o addopts=""` gives "502 tests collected" (more than the auditor's 440 because this branch now includes the latest `origin/main`). The only warnings are scipy IntegrationWarnings in `draw_force/test_sections_ripped.py` and a starlette deprecation. It took about 50 min, with about 34 python processes on WINDER (logged with `event info`).

The earlier report gave 535 tests for the run on 95c4f52. That count was wrong (audit O5: 440 items are collected at d9bf7d5); it is replaced by the line above.

An earlier full run on cb80697 was stopped at about 13 %, with no failure, to add the coverage guard. `powershell.exe -NoProfile -Command "Stop-Process -Id 35304 ..."` was denied by the permission system; I stopped my own background task with the session's task control instead. No other process was touched. Nothing was installed.
