# FE-MOVE3: moving loads on the two outer plates (SliderBody_OutPlateV2 and its mirror)

**Status (session 9, 12-14 07:58): FE work done; one browser-test gate open (decision 19, Next steps). Session 7, 12-14 04:15: done on the 12-12 shape (decision 14). Stations `moving_outplate_v2` built, cycle, rear stop, slow slide and stiffness share recomputed, field exported to the twin (`data/fe_fields/manifest.d/FE-MOVE3.json`, fe_key `02c10a050b1c7c43`). Frame 83's corner miss is gone (the corner has R1.5; own peaks there +0.03 %), but frame 83 still fails the frozen far-field limit, now at the front slot's rounded rear end: 0.033 > 0.03, peaks there within 0.9 %. So the small "≈" mark stays, with its note moved to that spot (coordinator 12-14 03:50; decision 15). The tables below are session 7's, on the 12-12 shape; sessions 1-5's old-STEP numbers stay in `move3_ckpt.json` and git history.** Everything below is `simulated` unless marked.

## Result

**Design case, limb E 37 GPa (DESIGN_LOCK, design case E37 (Gabriel 12-14); it replaces E40): on SliderBody_OutPlateV2 and its mirror, 6061-T6 (allowable 276 MPa), the highest stress over the cycle is 278.0 MPa, u 1.007, margin 0.993. That is a yield exceedance by 0.7 % under the bound share kept for margins: a failing spot.** Place: the round rear end of the front slot, (-166.01, 11.41, 15.18) mm frame B (CalculiX's converged node (-165.79, 11.43, 15.06)). Time: timeline sample 94, latch/close, cycle u 0.392, latch frame 12.25 (rear pin x -155.77, front pin x -135.77; at E37 N1 244.8 N, N2 +9.6 N, half the lever-pivot reaction 164.8 N per plate at 54.0 deg). Numbers: stations re-run on an E37 timeline 278.0 MPa (`move3.json` `cycle_E37`, `docs/fe/fe_move/move3_e40.py`); CalculiX `c2f3396323157938` x 37/35 = 278.0 MPa (linear, converged +2.0 % h 0.5 -> 0.25, so the 0.7 % is inside the mesh uncertainty, but the rule is u > 1). With mu 0 (lubricated, worst) u 1.029, margin 0.97. Samples 94 and 95 (latch frames 12.25 to 16.6, rear pin x -155.8 to -160.1) exceed u 1 at E37, the same spot. **With the derived stiffness share (outer plate 0.567 of its side's slot-pin normal, below) the same spot reads u 0.571, 157.5 MPa, margin 1.75, and no sample exceeds 1.** Recorded as a failing spot, report only: nothing resized (DESIGN_LOCK, Gabriel 12-08, "no resize during Run 3"; the fix is queued separately as PLATE-FIX). Everything here is `simulated`; the 37/35 load basis is FE-COCK's 40/35 one (decision 22).

**For the record, limb E 40 GPa (the design case before 12-14: FE-COCK `E 35 x 40/35`, MID-BR N1 at E40, the rear-stop row below):** 300.6 MPa, u 1.089, margin 0.92, same spot and sample 94 (N1 264.6 N, N2 +10.4 N, pivot 178.2 N per plate); mu 0 u 1.11; samples 92 to 96 exceed; derived share u 0.617, 170.2 MPa, margin 1.62 (`cycle_E40`).

**Twin default timeline, limb E 35 GPa nominal** (p2_pick, 250 gr, EA 300, n 241, `move3_cycle.py`): 263.0 MPa, u 0.953, margin 1.05 (CalculiX `c2f3396323157938`, two densities, +2.0 %; stations u 0.953, 262.9 MPa, same spot), same sample 94 (N1 231.6 N, N2 +9.1 N, half the pivot reaction 155.9 N per plate at 54.0 deg). Bound share (each outer plate carries all of its side's slot-pin normal, 0.5 N1, FE-COCK's convention). The colours in the twin follow the twin's own timeline, so they show this E35 case.

| case (sample 94, front slot rear end) | share | MPa | u | margin |
|---|---|---|---|---|
| E35, twin timeline, mu 0.2 | bound 0.5 N1 | 263.0 | 0.953 | 1.05 |
| E35, mu 0 | bound | 268.5 | 0.973 | 1.03 |
| **E37, mu 0.2 (design case, SliderBody_OutPlateV2, 6061-T6)** | **bound** | **278.0** | **1.007** | **0.993 (fails)** |
| E37, mu 0 | bound | 283.9 | 1.029 | 0.97 (fails) |
| E37, mu 0.2 | derived 0.567 of the side | 157.5 | 0.571 | 1.75 |
| E40, mu 0.2 (earlier design case) | bound | 300.6 | 1.089 | 0.92 (fails) |
| E40, mu 0 | bound | 306.9 | 1.112 | 0.90 (fails) |
| E40, mu 0.2 | derived 0.567 of the side | 170.2 | 0.617 | 1.62 |

What causes it: the strip of plate between the front and the rear slot (z 9.1 to 14.9, 2 mm thick, about 150 mm long between the slot ends) bends under the front pin. Its influence line at the slot end peaks at 1.33 MPa per newton of N1 with the pin near mid-strip. Hand check: 116 N at mid-span of a 5.8 x 2 mm strip, M ~ FL/8 over 150 mm, gives about 190 MPa nominal before the slot-end concentration. At FE-COCK's rear stop the front pin sits at the slot end (-163.5), so that case loads the strip very little. That is why FE-COCK's rear-stop peak (137.7 MPa at the rear slot flank) does not govern the cycle.

Over the cycle at E35, the twin's timeline (`move3.json` `cycle`, 168 samples, `docs/fe/fe_move/move3_cycle.py`, stations v2; at E37 every row is x 37/35, at E40 x 40/35, `cycle_E37` / `cycle_E40`):

| phase | worst sample | u max | where (B, mm) |
|---|---|---|---|
| draw | 91 (xR -143.2, N1 181.4) | 0.853 | front slot rear end (-166.01, 11.41, 15.18) |
| latch/close | **94** (xR -155.8, N1 231.6) | **0.953** | same |
| latch/close, at the rear stop | 107 (xR -180.7, N1 356.1) | 0.412 | front slot end (-166.54, 11.9, 15.6) |
| latched hold (pull_away, stow, trigger, release) | 127 | 0.358 | between sear and body hole (-196.31, 10.5, 10.8) |

Sensitivity at sample 94 (`move3.json` `sensitivity_s94`, session 2 on the old STEP, `move3_sens.py`; not re-run: the peak moved 0.4 % on the 12-12 shape and the spot is the same):

| input | range | u at the slot end | change |
|---|---|---|---|
| slot friction mu (`assumed`) | 0 / **0.2** / 0.3 | +2.1 % / base / -1.0 % | worst at mu 0 |
| pin patch shape | slider profile vs flat 3 mm | -0.01 % | negligible, checked |
| share per outer plate | bound 0.5 N1 | linear in the share | see the stiffness share below |

With mu 0 (lubricated, the worst case) the E35 peak is about **u 0.973, margin 1.03** (263.0 MPa x 1.021); at E37 u 1.029, at E40 about u 1.11. Rule 2's 10 % band applies, so the share and the convergence at this spot are checked (below).

## Rear stop: moving field vs FE-COCK (`move3.json` `rear_stop`)
FE-COCK's E40 rear-stop load put through the stations: front pin at x -163.52 (N1 478.3 N), rear pin on the upper wall at -183.52 (N2 -191.1 N), share 0.5, mu 0.2, half the pivot reaction 313.9 N at 31.8 deg.

| field | peak MPa | at (B, mm) | u | moving vs this peak | far-field max abs du |
|---|---|---|---|---|---|
| moving field (stations v2, slider pressure profile) | 136.16 | (-184.79, 11.39, 9.06) | 0.493 | | |
| CalculiX station study, FE-COCK's flat patches, 12-12 shape (`02c10a050b1c7c43`, converged +1.2 %) | 137.74 | (-184.85, 11.28, 9.05) | 0.499 | -1.15 % | 0.0114 |
| in-house, the same flat-patch load | 137.97 | same | 0.500 | | |
| FE-COCK's STEP solve `33468b24` (its own mesh and old STEP, interpolated) | 137.40 | (-184.77, 11.03, 9.06) | 0.498 | -0.90 % | 0.0464 at (-197.5, 11.27, 6.05): the small step at x -197.5, h 2.5 in FE-COCK's mesh (report, not a check) |

Far field: more than 6.5 mm from both pin contacts, 4.5 mm from the pivot axis and 2.5 mm from the held holes. The moving field reads about 1 % under the flat-patch fields at the rear flank because the slider profile is smoother than a flat 3 mm patch.

## Station study and stations
- **Station model** `02c10a050b1c7c43` (`move3.py station`, Winder): FE-COCK's OutPlateV2 rear-stop model unchanged in supports and loads, on the 12-12 shape cut from `PX2_2026-12-12_b.STEP` (`docs/fe/inputs/fe_move3/SliderBody_OutPlateV2_1212.step`, decision 14), mesh h 1.25, h 0.5 balls at both slots' ends, the rear-stop flanks and the three pin bores, h 0.45 at the pivot bore. 129,581 nodes. Peak 137.7 MPa at the rear slot flank, **converged +1.2 % from h 0.5 to h 0.25** (FE-COCK 137.9 MPa).
- **Stations** `moving_outplate_v2` (`stations_outplate.py`, local PARDISO, factorisation 14 s, solves 528 s, 64,288 surface vertices). Peak RSS **2.49 GB** (`measured`): each path's result is written to the cache folder and freed before the next one, so the factorisation and the finished paths are never held together (session 1 read 3.2 GB). Paths: front lower 161, rear lower 65, rear upper 161 stations, the lever pivot as a bearing-direction path (49 stations, 7.5 deg), trigger, sear and nut bores as fixed loads. Reference: the station study's own load in-house vs CalculiX on the same mesh **+0.17 %** at the peak (guard 2 %), p95 node difference 1.0 % (10,227 nodes).

## Checks (acceptance item 4)

| check | limit (unchanged) | result | status |
|---|---|---|---|
| in-house stations vs CalculiX, same mesh and load | 2 % at the peak | +0.17 % (p95 node 1.0 %) | pass |
| two densities at the station study's peak (rear slot flank) | tools/fe converged | +1.2 % h 0.5 -> 0.25 | pass |
| rear stop: moving field vs FE-COCK's field | report | 136.2 vs 137.4 MPa (-0.9 %), same spot | reported |
| slow slide frame 38 (`ee56cdc0fab24041`) | far field 0.03, peaks 5 % | far du 0.0007, far peak -2.17 %, governing peak -1.32 % | pass |
| slow slide frame 107, rear stop (`59baafa033b0461c`) | same | far du 0.0243, far peak +2.53 %, governing peak +2.76 %; plate reaction x 34.6 N vs 46.7 N full slip (partly sticking: the stations, full slip, are conservative) | pass |
| slow slide frame 83 (`baf45e8bde738381`) | same | **far du 0.0330 > 0.03** at (-165.78, 11.02, 15.06), the front slot's round rear end, 0.2 mm from the peak: live u 0.618 vs truth 0.651; the far-field peaks there agree (live 0.649 vs truth 0.655, -0.88 %), governing peak +0.11 %, the outline corner now +0.03 % (R1.5, no longer singular) | **fail (far field)** |
| two densities at the cycle peak (front slot end, sample 94) | tools/fe converged | CalculiX `c2f3396323157938`: 263.0 MPa, u 0.953, **+2.0 % h 0.5 -> 0.25**, equilibrium ok; stations 262.9 MPa there | pass |
| stiffness share outer / mid | report, bound kept | 100 N on the front slot's lower wall at x -135.77: outer `dae49182ec84a98c` k 272.2 N/mm, mid `fd8b5f054af05836` k 207.8 N/mm -> **outer 0.567 of its side (0.283 N1)**; the margins keep the bound 0.5 N1 | reported |
| twin export self-check (reference load) | tools/fe export checks | twin peak 131.5 MPa vs 137.7 FE (-4.5 %, limit 5 %), nearest vertex 0.00 mm, 117 matching points 0.00 % | pass |

Frame 83, why it misses and what that means: the spot sits on the steep side of the slot-end concentration (u drops from 0.65 to 0.62 within 0.2 mm). The truth and the station meshes are both h 0.5 there but place their nodes differently, so the interpolated difference at one vertex reaches 5 % of the local value while the two peaks agree within 1 %. Frames 38 and 107 load the plate far less there (their far-field peaks are u 0.020 and 0.286) and pass. The governing number does not come from the stations but from the converged CalculiX case at sample 94, and the stations agree with it there (262.9 vs 263.0 MPa).

Outer-plate colours following the cocking in the twin: exported (SliderBody_OutPlateV2#1 and its mirror, load case `moving_cocking_outplate_E40`, moving texture `mv_236095576d9a`), shown in live mode in place of FE-COCK's fixed rear-stop field (decision 16).

## Decisions
1. **Share 0.5 of N1 / N2 per outer plate, i.e. all of one side's pin normal, as FE-COCK's `SLOT_SHARE`.** The spec
   says "the outer plates 0.5, both bounds". I read that as FE-COCK's convention, the number it already uses for the
   outer plate's 137.9 MPa: 0.5 of the total N1, all of one side, the same bound as the mid plate's "share 1.0 of its
   side". Alternative: 0.5 of one side (0.25 N1), which halves every pin stress (cycle peak about 0.47) but is not a
   bound and would not compare with FE-COCK. Why: conservative and like for like at the rear stop.
2. **Station model = FE-COCK's outer-plate model, not the mid plate's two-plate model.** The plate alone, held at its
   four rear body holes and two front screws. Alternative: FE-MOVE2's mid-plate model, where OutPlateV2 is body 1 held
   only at its rear holes and tied at the front screws (not its real support). Why: the acceptance compares with
   FE-COCK's field, and this keeps its supports and reference load exactly.
3. **The lever pivot is a path in the load's direction, not two fixed x and z loads.** A bearing traction is not
   linear in its direction (the loaded half of the bore turns with it), so x and z unit loads would not add up at the
   bore. 49 stations over 360 deg, interpolated like a pin position. The backend will need the pivot reaction's
   magnitude and angle per sample (see Next steps).
4. **Pivot reaction per sample from the sample's own solved forces**: midarm force (value, direction), lever angle
   and hand force (carriage_statics through the cycle), joint J rebuilt on the midarm line at the lever angle (midarm
   length comes out constant, 125.39 to 125.40 mm over all 79 samples, which checks it), hand normal to the grip radius
   with FE-COCK's grip-angle offset, force on the plates = C u + H, half per outer plate (FE-COCK's split).
   Direction checked against FE-COCK's rear-stop vector (both point +x +z).
5. **Trigger, sear and nut pins: TRIG-HW's latched statics** (`trig_hw.py pin_forces`, scaled by the sample's
   string-on-nut force), 0.5 of each pin force per outer plate (a bound like the slot share), directions from the same
   statics with its 2-D frame taken as frame B x-z (`assumed`). They act only while the nut holds the string: during
   cocking no sim gives them a load, so they are zero there.
6. **Peak reported on the whole plate**, with the held-hole rings shown apart (2.5 mm, as FE-MOVE2). The cycle peak is
   30 mm from any held hole, so both read the same.
7. **Orphaned Winder solves are read back, not relaunched.** The session's background limit (10 min) stopped two
   clients while Winder still had their requests. Frame 107 (a contact solve) is read back with FE-MOVE2's
   `move2.finish_from_frd` (mesh from the solved `.inp`, nothing sent again: `move3.py finish truth_107`). The linear
   peak case's pass A was queued again (about 30 s on Winder) because its convergence passes need a live client.

8. **The format carries the fixed loads with two optional fields, not a new mode** (session 2). A moving-load entry
   already treats a path with no position as a load at its first station (`_moving_pins_for_sample`), so the trigger,
   sear and nut pins only needed `force.scale` and `force.offset_N`: force = scale x `nut_string_N` + offset, the
   TRIG-HW latched statics (linear in the string force plus the trigger's 45 N x 1.2 finger term) times the 0.5 share
   (trigger 0.317 x + 27.0 N, sear 1.0924 x, nut 1.1466 x). Old entries have neither field and read as before.
   Alternative: a separate "fixed" scaling block next to the moving one, which the page and the cache key would both
   have to learn. Why: one backend line, no change to the page (it gets pins, never computes them) or the shader.
9. **The pivot's force and angle are derived in the backend from the sample's own forces**
   (`px2_twin/twin/plate_loads.py`, scalars `lever_pivot_per_outplate_N` and `lever_pivot_angle_deg_B`, read by
   `fe_fields` like any sample scalar), not added to carriage_statics' output. Alternative: new scalars in the sim,
   which would touch a sim and its tests for a quantity only this field uses. The code is move3_cycle's `pivot_force`;
   over all 372 timeline samples the backend pins match the cycle rows within 0.0005 N and 0.005 deg (pivot) and
   0.04 N (latched pins, pin_forces rounds to 0.1 N), and give no load on a sample the cycle had none on
   (`docs/fe/fe_move/move3_pins_check.py`). The pivot path runs in degrees: tools/fe/twin.py
   takes `p0_deg`/`step_deg` when a path has no `p0_mm`/`step_mm`, and step 0 for a fixed load.

10. **The peak case ran locally once; everything else stays on Winder** (session 2). With frame 107 holding Winder past 90 min
   and two other tasks' solves ahead, I swapped my own queued `peak_94` request (client stopped by PID, request moved to
   `_winder_queue/_archive`) for a local run: 131k nodes, about 2 GB, done in 2 min (`f67a2c9891e01fb7`). The stiffness pair
   followed in the same client; its mid half (FE-MOVE2's two-plate model) reached **11 GB on this PC** and the coordinator had
   it stopped (PID 18384, 20:07). It is back in the Winder queue. Rule from then on (coordinator 20:08): Winder only, wait
   on the queue. `move3.py peak` keeps an optional `where` argument (default winder).

11. **Slow-slide sliders built on the STEP's real slot walls, zero initial gap** (session 3, `move3.py` `DZ_STEP = -0.00119614`).
   The plate STEP's slot walls are 1.2 um below the nominal z (every wall node in the mesh: 14.8988039, 19.0988039,
   2.89880386, 9.09880386). A 1.2 um open gap is beyond CalculiX's contact-generation distance for the linear
   pressure-overclosure law (frame 83: 0 contact elements, so nothing held the sliders in z), and a 1.2 um overclosure at the
   penalty 70000 N/mm^3 (tools/fe default, 20 x E of W300) is an 84 MPa preload that throws the slider off its own pin load
   (frame 107). FE-MOVE2's mid plate has its walls on nominal, which is why its frame 107 converged with the same tools/fe
   contact. Alternatives: CalculiX's `ADJUST` on the contact pair (tools/fe does not write it: a tools/fe change shared by
   every task), or a softer penalty (changes the contact law, and does not fix an open gap). Why: a one-line geometry fix
   in this task's own case, no shared code touched, checked on the written `.inp` before spending Winder hours.

12. **Frame 83's far-field miss is diagnosed and left failed, not refined away** (session 4). The plan from session 3
   was a refined truth at the spot. It ran (`6ec23434ac2a1553`) and showed the spot is a singular corner: the truth's own
   corner value rises 76 % from h 1.25 to h 0.25. Neither mesh can converge there, so no mesh change makes the interpolated
   du meet 0.03 honestly. Each mesh's own peak there agrees within 0.8 %. FE-MOVE2's decision 6 reports both numbers
   side by side, and so does this one (`move3.json` `slow_slide` `corner_own_peak_*`, the refined frame as `truth_83_corner`).
   Alternatives: refine the station mesh at the corner (a new 3+ GB station factorisation, then the stations and the truth
   would both chase the singularity); round the corner in the CAD first (R1.1, as the lock already asks for plate profiles;
   a CAD edit and a full re-solve, outside this task); leave the far field out near the corner (redefines the check: not
   allowed). Why: the spec says a miss stops with the table, and the physical fix is a CAD radius Gabriel's rule already
   requires.

13. **Frame 83's miss: the field goes in, marked approximate near the corner, the check stays FAILED** (coordinator 12-13
   23:10, option (a), under Gabriel's standing rule for these cards and his rule 1; 23:15, Gabriel: "Be careful about the
   approximate warning, should be explained if I click on it but not put a bunch of text all over the interface"). The
   0.03 limit is not changed and the check is not removed or loosened: `move3.json` keeps frame 83 at far du 0.0399, fail.
   The entry carries `"accuracy": {"level": "approximate", "note", "region"}`. The mark is the twin's existing quiet one
   (VIEW-BLACK, `fe_accuracy.js`, unchanged): a small muted "≈" after the part's name and the FE legend title, its note
   shown only on hover or click. The note is the plain explanation only: "near the outline corner by the front screws:
   within 0.04 of the allowable there, next to a corner that is sharp in the CAD and gets a 1.1 mm radius on the real
   plate; the peak stress there agrees within 1 %". The numbers sit in the entry's `accuracy_detail` (not displayed):
   live u 0.325 vs truth 0.365 at (-3.33, 11.08, -0.61), own corner peaks +0.76 % (frame 83) and -1.32 % (frame 38),
   h 0.25 truth +76 % (singular). `region` is a 2 mm ball around the corner, centre (-3.31, 11.5, 0.0) frame B (the mirror
   plate has the same corner mirrored), kept as data for a later on-model mark. Twin side: `registry_accuracy` passes a
   well-formed `region` through with the tag (optional; entries without it read as before;
   `tests/test_fe_move.py::test_accuracy_region_passes_through`); `fe_accuracy.js` builds its text from `level` and
   `note` only, so the region adds no visible text. Panel check with numbers after the export: the outer plates gain one
   "≈" element each and nothing else (to be counted in the export session, item 4 below).
   Alternatives: grey the corner as `not_converged` (would drop it from the live peak and hide its colour; the corner
   never governs, u 0.42 there against 0.96 at the slot end); a ring drawn in the 3D view (new overlay, against VIEW-BLACK's
   quiet design and Gabriel's 23:15 word); the full numbers in the note (the text he asked not to have). Why: the existing
   quiet mark already does what Gabriel asked; the least change.

14. **The outer plate is re-solved on its 12-12 shape, which has an R1.5 radius at the corner that failed frame 83**
   (session 6). The export (`python -m tools.fe export-all`, after `git merge main`) stopped on the exporter's own
   self-check 3: "corner vertex distance 0.7085 mm > 0.1 mm from twin surface". Four FE surface nodes, all at the
   outline corner by the front screws, sat off the twin's 12-12 GLB; every other node was within 0.028 mm. Reason: the
   twin's plate (mesh set px2_2026-12-12, tessellated from `PX2_2026-12-12_b.STEP`, and already px2_2026-12-07_final) has
   an R1.5 arc there (twin vertices from (-4.92, 0) to (-3.43, -1.5), centre (-4.92, -1.5)), while FE-COCK's input
   `docs/fe/inputs/SliderBody_OutPlateV2.step` is the part STEP of 12-04 17:48 (`OneDrive/PX2/STEP`), and the SLDPRT was
   saved again at 12-04 20:25. The raw part STEP has a straight line (edge 176) at the corner; the 12-12 assembly STEP has
   the arc (its volume is 1.2 mm3 larger, an R1.5 x 2 mm fillet is 0.97 mm3). So the "sharp CAD corner" of decisions 12
   and 13 was a stale FE input, not the CAD: Gabriel's plate already follows his R1.1 rule there.
   Done: `docs/fe/fe_move/geom1212.py` cuts the plate out of `PX2_2026-12-12_b.STEP` (frame B, read-only) into
   `docs/fe/inputs/fe_move3/SliderBody_OutPlateV2_1212.step` (volume -0.031 % vs the twin, every coarse surface node within
   0.025 mm of the twin, `geometry_check.json`); its slot walls sit at nominal (the old STEP read 1.2 um low), so
   `DZ_STEP` becomes -1e-7 and the sliders still sit on the real walls. `move3.py` points at it with its own checkpoint
   `move3_1212_ckpt.json` (`move3_ckpt.json` keeps sessions 1-5's keys on the old STEP), stations cache
   `moving_outplate_v2`, and the station study, stations, the three slow-slide frames, the cycle peak case and the outer
   stiffness case are solved again; supports, loads, mesh sizes and every limit unchanged.
   Alternatives: widen or skip the exporter's 0.1 mm check (redefines a check: not allowed); export the field without the
   display mesh (the moving mode needs it: "moving scaling needs the display mesh"); add the radius to the old STEP by hand
   (a guess of Gabriel's geometry when his own 12-12 STEP has it). Why: the only route that passes the check unchanged,
   the twin and the FE then show the same plate, and it removes the singular corner behind frame 83's miss.

15. **Frame 83 still fails on the 12-12 shape, now at the slot end: the "≈" mark stays, with its note moved there**
   (session 7, under the coordinator's 12-14 03:50 instruction "if it still fails, keep the small ≈ with its note behind a
   click"). The corner the old mark pointed at no longer misses (R1.5, own peaks +0.03 %). The miss is now 0.0330 against the
   frozen 0.03 at (-165.78, 11.02, 15.06), on the steep side of the front slot's rear-end concentration, 0.2 mm from the
   peak, where the far-field peaks agree within 0.9 % and the governing number comes from the converged CalculiX case
   (263.0 MPa), not from the stations. The limit and the check are unchanged and `move3.json` records frame 83 as failed.
   The entry's `accuracy.note` (the only text shown, on hover or click) now reads: "at the rounded rear end of the front
   slot: the colour there can differ from the detailed check by up to 0.033 of the allowable, because the stress changes
   quickly over a fraction of a millimetre; the peak value agrees within 1 %"; `region` moved to a 2 mm ball at
   (-165.78, 11.5, 15.06); the numbers sit in `accuracy_detail` (not displayed). Alternatives: drop the mark (the check
   fails, so no); refine the stations at the slot end (a new factorisation and a new texture to chase 0.003 at one vertex,
   for a spot whose value the converged CalculiX case already gives). Why: what Gabriel and the coordinator already
   decided for a miss, with the note made true for the new spot.

16. **FE-COCK's OutPlateV2 entry stays registered; the twin prefers the moving field in live mode** (session 7). The
   plan was to remove it from `manifest.d/FE-COCK.json`, but `tests/test_fe_cock.py` asserts that file's seven parts,
   OutPlateV2 among them, and its governing-peak note, and tests are not edited to pass. The two entries have different
   load cases, so `manifest_entries` accepts both. The page took the first `latched` field per part, by file name, which
   would have shown FE-COCK's fixed field and hidden the moving one. One line in `fe_stress.js` `pickSummary`: in live mode,
   a `moving` field of the wanted group comes before a fixed one on the same part. Today only OutPlateV2 and its mirror have
   both. FE-COCK's field stays selectable by its load case. Alternatives: remove the entry (breaks an audited test); rename
   the moving case so it sorts first (works by accident of spelling). Why: the least change that shows the moving
   stress, and it leaves FE-COCK's record and test as they are. Session 12: the preference now holds in baked mode too (decision 21).

17. **The station build spills each path to disk** (session 7). The coordinator's rule was 5.5 GB of free commit for a 3.2 GB
   build and less than 3 GB per script. The paths' results (float32) are written to the cache folder and freed while the
   factorisation is alive, then read back after it is freed: peak 2.49 GB (`measured`), same output format and same
   numbers path (reference +0.17 %). It also started at once, at 5.5 GB free.

18. **`test_perf` failure before audit (session 8, 12-14): no code change kept.** The orchestrator's run failed in the
   phone part of `test_perf_harness_desktop_and_phone` (its log kept only the tail). Same-machine runs of that test on
   this branch, desktop `same_run_ratios.fe_on_vs_off` (limit 1.15, unchanged):
   | code | fe_on_vs_off | result |
   |---|---|---|
   | branch as committed (5fa9c8c3) | 1.1245 (220.0 / 247.4 ms) | **pass**, phone pass, FE uploads per step 0 |
   | `ensureFieldData` awaiting the moving lines (c85425a1) | 1.2395, 1.2794 | fail (desktop) |
   | same, live-mode moving preference off | 1.2868 | fail (desktop) |
   Tried: make `ensureFieldData` settle only after a moving field's textures attach, so a late 148 MB upload could not
   land inside the harness's measured steps. It made the harness time moving-mode drawing it never reached before,
   for the mid plates too (switching off decision 16 did not bring it back), and broke the desktop ratio three runs out
   of three, so it is reverted (58bbc6a4). The branch as committed passes the whole test here; the orchestrator's
   failure is taken as load-dependent (the PC was shared with other agents; this ratio has read 1.09 to 1.20 on main
   in earlier logs). Alternative: keep the fix and cut the moving shader's cost, which is a viewer task, not this one.
   Note for later: the perf harness does not wait for moving lines, so its FE ratio measures the baked fields.

19. **`test_fe_tex_browser_selftest` failure before audit (session 9, 12-14): diagnosed, not yet fixed or measured.**
   The orchestrator's run failed on `moving.frame_ratio_ok` (and so `moving.pass`, `moving_ok`, `pass`); the other
   false flags in its tail are false by design (`gpu3.defaults_off.*` must be false, `dmesh.legacy_fallback_flat_shading`
   and `baked_peak_vertex.on_drawn_vertex` are informational, not in `pass`). Check 9e times frames with the moving
   field against the baked field by switching `setFeScaleMode("live")` / `("baked")` for the whole scene. With decision
   16 the outer plates now also draw the moving field in live mode, so the "moving" frame carries four moving plates
   instead of two: the outer pair's moving display mesh is 64,288 vertices each (window 32, three pins on a cocking
   sample) against the mid pair's 58,838 each (window 32, two pins), i.e. about twice the moving vertex-shader work,
   while the baked side shows FE-COCK's fixed field there. Earlier runs on main read frame_ratio 1.03 to 1.05 with the
   mid plates alone (FIX-FETEX handoff), limit 1.15 (unchanged). Most likely cause: the outer plates' moving lines, not
   load. Not measured this session: three attempts here, two stopped at the app server's 600 s warm-up (p2_pick's
   run_build took 17 min cold with the PC at 100 % CPU from other sessions) and the third at the page's own 600 s wait
   for the check. No code changed this session.

20. **`moving.frame_ratio` fixed in the moving shader's row scan (session 10, 12-14), order of the plan kept.**
   Measured first, same machine, browser selftest 9e (SwiftShader, lite level), limit 1.15 unchanged:
   | code | frame_moving_ms | frame_plain_ms | frame_ratio | probes |
   |---|---|---|---|---|
   | branch as committed (bf2a6dbb) | 778.7 | 665.0 | **1.171 fail** | real 1.2e-7 to 2.7e-7, pass |
   | row scan, first version (index bug) | 674.3 | 594.1 | 1.135 | **fail**: synthetic 0.28, real 0.009 |
   | row scan, fixed (b4ee3705), session 10 | not measured | | | run timed out at the page's 600 s wait, PC at 100 % CPU |
   | row scan, fixed (b4ee3705), session 11, CPU 61 % mean over 1 min | 754.6 | 662.5 | **1.139 pass** | synthetic 1.2e-7 to 6.0e-7, real (9b full / lite) 1.2e-7 to 2.7e-7, pass |
   Cause, from the data rather than a second browser run: at the lite level 9e draws the outer plates with 16,051 moving
   vertices against FE-COCK's 2,494-vertex GLB field in the baked frame, and 57,042 of the outer plate's 64,288 vertices
   carry fine windows (159,885 rows, up to 12 per vertex; front slot 17,398 / rear lower 4,354 / rear upper 6,912 /
   pivot 11,400 lite rows, fixed pins 0), against 13,255 of 58,838 on the mid plate. The shader scanned every vertex's rows
   from the first one again for each pin, and the pivot's rows come last, so the outer plates' three pins read most rows
   three times.
   Plan step (a), no zero-force pins: already the case. `fe_fields._moving_pins_for_sample` drops every pin whose force
   is zero or has the wrong sign, so nothing changed there.
   Chosen: the same kind of cut, per-vertex work with an unchanged picture. `setPins` sends the pins in rising q, and the
   scan in `fe_moving.js` keeps its row from one pin to the next and stops at the first row starting past q. It skips only
   rows that end before q, so before every later pin too, which means it finds the same first row as before (checked
   offline: each vertex's rows rise in j0 on both moving fields, 0 unsorted vertices; on the synthetic grid and the real
   9b probes in the browser). The first version advanced its start row inside the loop that read it, so it skipped rows,
   and the synthetic probe caught it (0.28). It was fixed before commit.
   Not needed: step (b), a coarser outer display mesh. That mesh is the FE mesh's own boundary surface
   (`tools/fe/twin.py build_display_surface`), so coarsening it means a coarser FE mesh and a re-solve of a converged
   study. Step (c), reversing decision 16. Alternatives: (b) and (c), as above.
   Offline check of the fixed scan (a throwaway script in the ignored `scratch/`: an emulation of both GLSL loops on the exported j0 rows, 40 random sorted pin
   sets of 1 to 4 pins on every 7th windowed vertex): outer plate 920,837 pin-vertex cases, 0 row mismatches, row reads
   2,356,135 -> 1,255,477 (-47 %); mid plate 187,506 cases, 0 mismatches, 285,702 -> 195,240 (-32 %). The first version's
   1.135 includes its skipped rows. So the fixed version's ratio has to be measured, and it is expected near 1.13 to 1.14.
   Measured (session 11, 12-14): 1.139, inside the expected range and under 1.15 (margin 0.011, 1 %), whole selftest
   `pass: true`, no console errors. So step (c) is not needed: decision 16 stays, and the outer plates keep showing
   the moving field in live mode.
   `test_perf.py` on the same code (shader shared with the mid plates): first run at 09:40-09:50 failed on desktop
   `fe_on_vs_off` 1.2134 (254.7 / 209.9 ms, limit 1.15) with the PC at 98 to 100 % CPU (another session held the
   browser lock 219 s before it); waited for a quiet PC (CPU 81 to 100 % from 09:53 to 10:13, 57 % at 10:16), re-run
   10:17-10:30: 5 of 5 passed. Taken as load, as in decision 18 (that ratio has read 1.09 to 1.20 on main, and the
   harness measures the baked fields, which this change does not touch). No code, test or limit changed.

21. **Second pre-audit failure of the browser selftest (session 12, 12-14): two causes in this branch, both fixed.**
   The orchestrator's run failed on `moving.frame_ratio_ok` and, new, `moving.lite_ok` (the other false flags are
   false by design, decision 19).
   (a) `lite_ok`: check 9f filed the moving records by level only, so with two moving plates the last-loaded lite and
   full records won, whichever plate they came from. Sizes from the exported metadata (`measured`, bytes): mid plate lite
   14,759,400 / full 58,909,048 = 0.2505; outer plate 37,013,196 / 147,949,184 = 0.2502; but outer lite against mid
   full = 0.628, which is what 9f reads when the outer plate's 148 MB full set has not finished loading (slow under load).
   Fixed in `fe_check.js` 9f: records grouped per file set; the reported numbers are the mid plate's set (what the
   check meant before FE-MOVE3), and every set with both levels loaded must also be <= 0.30. Threshold unchanged; the
   check is stricter (it now covers the outer plate's set too), not looser.
   (b) `frame_ratio`: in 9e the "plain" frame drew the outer plates with FE-COCK's fixed field on the twin's 2,494-vertex
   mesh, the "moving" frame with the 16,051-vertex lite display mesh. So the ratio measured a mesh swap as well as the
   moving shader, and decision 20's 1.139 (margin 1 %) did not survive a loaded PC. Chosen: decision 16's preference
   holds in baked mode too (`pickSummary`, one condition removed): the outer plates show the moving entry in both modes,
   in baked mode its own reference load, which is FE-COCK's E40 rear stop solved on the 12-12 shape (peak 137.74 MPa,
   FE-COCK's own 137.4 to 137.9 MPa, table above), on the same display mesh as in live mode, as the mid plates do. 9e
   then compares the moving shader against mode 1 on the same meshes, which is what it was written to time.
   Alternatives: a coarser outer display mesh (a re-solve, decision 20); show the outer plates' moving field only on
   request (undoes decision 16, Gabriel's 12-12 ask); keep FE-COCK's field in baked mode (an older shape, sharp corner,
   and a 6x lighter mesh in only one of the two frames the check compares). FE-COCK's field stays selectable by its load
   case; its manifest entry and test are untouched.
   Measured (session 12, 12-14, commit 14d0e49c, PC at 70 to 100 % CPU from other sessions, same SwiftShader page):
   | run | frame_moving_ms | frame_plain_ms | frame_ratio | lite ratios (mid, outer) | selftest | page end |
   |---|---|---|---|---|---|---|
   | session 11, before this change (decision 20) | 754.6 | 662.5 | 1.139 | not reported per set | pass | under 600 s |
   | session 12, this change | 775.0 | 713.5 | **1.086** (limit 1.15, margin 5.6 %) | **0.2505, 0.2502** (limit 0.30) | **pass**, 0 console errors | 636.7 s |
   | session 12, the test itself (`test_fe_tex.py`) | | | **1.048** | | **pass** | 655.6 s (page clock) |
   The plain frame grew by 51 ms (the outer display mesh is now drawn in both frames), the gap fell from 92 to 62 ms: what
   is left is the moving shader on four plates. Every other selftest flag kept its value; the false ones are the five
   false by design (decision 19). Run through a copy of the test with a 1500 s wait (`scratch/`, deleted), because the
   test's own run the same hour stopped at its 600 s harness wait: page phases `before_9` 354.2 s (FIX-FETEX on main:
   353.6 s), section 9 194 s, sections 10 to 11 88 s, end 636.7 s. Sections 1 to 8 take main's time; the time over 600 s is the load
   (section 9's frames are about 10 % slower with four moving plates); on a quieter PC the page ended inside 600 s (session 11). The 600 s wait is harness time
   and stays as it is (rule 6); a loaded PC can still stop the test there, as in FE-COCK and TWIN-GAB4's handoffs.

22. **The cycle at the design limb modulus, E 37 (Gabriel 12-14) with E 40 kept (audit 12-14).** E37 came in from the
   coordinator during this session: DESIGN_LOCK, design case E37 (Gabriel 12-14), committed on the coordinator branch,
   reaching main after CAD-TOUCH's merge. Same method at 37/35:
   u 1.007 at sample 94 (bound share, mu 0.2), 1.029 at mu 0, samples 94 and 95; derived share u 0.571. Failing spot,
   report only. What follows is the E40 run, made first, kept for the record. The audit found the cycle peak was given on the
   twin's E35 timeline without saying so, while the design case for this plate is E40. Chosen: keep the E35 cycle (it is
   what the twin shows) and add the E40 cycle as the governing number, by scaling each sample's forces by 40/35 and
   re-running every sample through the stations (`move3_e40.py`, `move3.json` `cycle_E40`, 1 min, local). Basis, the same
   as FE-COCK's `E_SCALE`: at a fixed pose the limb deflection is set by the geometry, so the string force is proportional
   to the limb modulus, and every carriage, lever and latch force of a sample is linear in it (slot normals, midarm C,
   hand, string on the nut; `trig_hw.pin_forces` is linear). The poses do not change, so the stations' stress is exactly
   x 40/35 under the bound share (stations 262.9 -> 300.5 MPa). Alternative: a new twin timeline at E40; the twin has
   no limb-modulus input, and the result would be the same linear scaling. Result: u 1.089 at E40, mu 0.2, bound share
   (1.112 at mu 0), samples 92 to 96, recorded as a failing spot, no resize (Gabriel 12-08). With the derived share 0.567
   (pin part only; the pivot and latched pins stay at the bound) u 0.617. The margins keep the bound (unchanged rule), so
   the reported result is the failure; the derived share is shown beside it because it says the real plate is likely
   well under yield if the mid plates take their stiffness part. Nothing in the tests, the stations or the twin changed.

## CAD follow-up
None. Session 4 asked for an R1.1 radius at the outline corner by the front screws; the 12-12 CAD already has R1.5
there (decision 14). The old part STEP `OneDrive/PX2/STEP/SliderBody_OutPlateV2.step` (12-04 17:48) is older than the
SLDPRT (12-04 20:25); anything else still reading it reads the sharp corner.

## Next steps
Session 13 (12-14): none left. The audit's request is done at E37 (design case from 12-14) and E40 (decision 22). The failing spot at E37 (u 1.007) goes to PLATE-FIX (queued by the coordinator).

Session 12 (12-14): none left for this task. The second pre-audit failure is fixed and measured (decision 21: selftest
frame_ratio 1.086, lite ratios per file set 0.2505 / 0.2502, pass; `test_perf` desktop fe_on_vs_off 1.061, pass). Ready
for audit. Risk left, not a code fault: on a PC at 90 to 100 % CPU the selftest page needs about 640 s, past the test's
600 s harness wait (decision 21).

Cached keys from session 9, for reuse only:
`docs/fe/fe_move/move3_1212_ckpt.json` (station `02c10a050b1c7c43`, truths 38 `ee56cdc0fab24041`, 83
`baf45e8bde738381`, 107 `59baafa033b0461c`, peak `c2f3396323157938`, stiffness `dae49182ec84a98c` / `fd8b5f054af05836`),
stations cache `moving_outplate_v2`, moving texture `mv_236095576d9a`.


Tests (session 13, 12-14): `tests/test_line_endings.py tests/test_fe_move.py` 12 passed (the 3.2 GB mid-plate export
test deselected); `px2_twin/web/3d/test_perf.py px2_twin/web/3d/test_fe_tex.py` 21 passed in 1399 s (export-all deselected,
over 2 GB), browser selftest included.

Tests (session 12, 12-14, PC at 70 to 100 % CPU): `tests/test_line_endings.py tests/test_fe_move.py` 12 passed (the 3.2 GB
mid-plate export test deselected); `px2_twin/web/3d/test_perf.py` 5 passed (desktop fe_on_vs_off 1.0611); browser selftest:
the test's own run stopped at its 600 s wait, a copy with a 1500 s wait passed at 636.7 s (decision 21); `test_fe_tex.py`
(export-all deselected, over 2 GB): 16 passed, `test_fe_tex_browser_selftest` among them
(frame_ratio 1.048, page clock end 655.6 s, the five by-design false flags only).

Tests (session 11, 12-14): `tests/test_line_endings.py tests/test_fe_move.py` 12 passed (the 3.2 GB mid-plate export
test deselected, left to the merge suite); `px2_twin/web/3d/test_fe_tex.py` 16 passed (15 + `test_fe_tex_browser_selftest`;
`test_export_all_idempotent_and_never_solves` deselected, over 2 GB); `px2_twin/web/3d/test_perf.py` 5 passed (second run,
quiet PC; first run failed under load, decision 20).

Tests (session 8, 12-14): `tests/test_line_endings.py tests/test_fe_move.py` 13 passed; `px2_twin/web/3d/test_perf.py::test_perf_harness_desktop_and_phone` passed on the committed code (decision 18); `test_fe_tex.py` not re-run this session (code unchanged since session 7's 15 passes).

Tests (session 7): run one file at a time under a 2 GB cap (coordinator 12-14 04:22: nothing over 2 GB locally while
CAD-TOUCH holds SolidWorks). Passed: `tests/test_line_endings.py` 4, `tests/test_fe_move.py` 8 of 9, `test_fe_tex.py` 15,
`test_perf.py` 4, `test_va_black.py` 2, `test_view_mesh.py::test_fe_mesh_index_covers_every_target_and_files_match`
(after `python -m tools.fe.mesh_edges` added the moving display mesh, max 0.063 mm from the twin), `tests/test_fe_cock.py`
without its export-all test. Not run here, each over 2 GB (left to the merge suite): `test_fe_move.py::test_real_midplate_moving_export_shared_urls_and_check_file`
(re-exports the mid plate's field, 3.2 GB), `test_fe_tex.py::test_export_all_idempotent_and_never_solves` and
`test_fe_cock.py::test_export_all_idempotent_from_cache` (full export-all; the real export-all of session 7 ended with
2 exported and 92 up to date), and the browser tests `test_fe_tex_browser_selftest`, `test_perf_harness_desktop_and_phone`,
`test_black_everything`, `test_accuracy_tag`, the ones that load the page with the `pickSummary` change (decision 16).
