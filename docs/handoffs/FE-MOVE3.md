# FE-MOVE3: moving loads on the two outer plates (SliderBody_OutPlateV2 and its mirror)

**Status (session 6, 12-14 03:20): the export found that the FE plate was older than the CAD at one corner (the CAD has R1.5 there, decision 14); the chain is re-solved on the 12-12 shape on Winder (station study, three slow-slide frames, cycle peak 263.0 MPa u 0.953 margin 1.05, converged +2.0 %); the stations, the checks and the export are left (## Next steps). The tables below are still session 5's, on the old STEP.**

**Status (session 5, 12-13 23:20): all solves and checks done. Frame 83's far-field check is recorded as FAILED at the frozen 0.03 (0.040 seen); the field goes into the twin marked approximate near that corner, with a quiet mark that explains itself only when clicked (coordinator 12-13 23:10 option (a) and 23:15 with Gabriel's word, decision 13). Slow slide: 38 and 107 pass; 83 fails the far field at one vertex 0.6 mm below a sharp inner corner of the plate outline at (-3.31, 0), where the two fields' own peaks agree within 1 % (+0.76 %). Cycle peak unchanged: 264.9 MPa, u 0.960, margin 1.04 (CalculiX, converged). The twin export still waits for FE-1212 (not on `main` at 23:20); the manifest entry is ready in `docs/fe/fe_move/manifest_FE-MOVE3_pending.json` and the twin passes the approximate region through (`fe_fields.registry_accuracy`, `accuracy.region`).** The spec: "don't export against the old GLB". Everything below is `simulated` unless marked.

## Result

**Highest outer-plate stress over the cycle: 264.9 MPa, u 0.960, margin 1.04 (CalculiX, two densities, +1.3 %; the stations give 262 MPa, u 0.949, at the same spot)**, at the round rear end of the
front slot, (-165.66, 12.09, 15.02) mm frame B, at timeline sample 94 (latch/close; rear pin x -155.77, front pin
x -135.77, N1 231.6 N, N2 +9.1 N, half the lever-pivot reaction 155.9 N per plate). This assumes the bound share
(each outer plate carries all of its side's slot-pin normal, 0.5 N1, FE-COCK's convention). Under u < 1, report only:
nothing resized (DESIGN_LOCK, 12-08).

What causes it: the strip of plate between the front and the rear slot (z 9.1 to 14.9, 2 mm thick, about 150 mm long
between the slot ends) bends under the front pin. Its influence line at the slot end peaks at 1.34 MPa per newton of N1
with the pin near mid-strip. Hand check: 116 N at mid-span of a 5.8 x 2 mm strip, M ~ FL/8 over 150 mm, gives about 190
MPa nominal before the slot-end concentration. At FE-COCK's rear stop the front pin is at the slot end (-163.5), so that
case loads the strip very little. That is why FE-COCK's rear-stop peak (137.9 MPa at the rear slot flank) does not
govern the cycle.

Over the cycle (`move3.json` `cycle`, 89 + 79 samples, `docs/fe/fe_move/move3_cycle.py`):

| phase | samples | worst sample | u max | where |
|---|---|---|---|---|
| draw | 63 | 91 (xR -143.2, N1 181.4) | 0.857 | front slot rear end (-165.66, 15.02) |
| latch/close | 16 | **94** (xR -155.8, N1 231.6) | **0.949** | same |
| latch/close, at the rear stop | | 107 (xR -180.7, N1 356.1) | 0.418 | front slot end (-166.5, 15.6) |
| latched hold (pull_away, stow, trigger, release) | 89 | 127 | 0.361 | between sear and body hole (-196.3, 10.5, 10.8) |

Sensitivity at sample 94 (`move3.json` `sensitivity_s94`, in-house on the station mesh, `move3_sens.py`):

| input | range | u at the slot end | change |
|---|---|---|---|
| slot friction mu (`assumed`) | 0 / **0.2** / 0.3 | 0.969 / **0.949** / 0.939 | +2.1 % / base / -1.0 % |
| pin patch shape | slider profile vs flat 3 mm | 0.9490 vs 0.9489 | -0.01 %: negligible, checked |
| share per outer plate | bound 0.5 N1 (all of a side) | 0.949 | linear in the share: see the stiffness share below |

With mu 0 (lubricated, the worst case) the peak is u 0.969 on the stations, about **u 0.980, margin 1.02** scaled to the converged CalculiX value (x 264.9 / 262). Rule 2's 10 % band around the limit applies, so
the share and the convergence at this spot are checked (below).

## Rear stop: moving field vs FE-COCK (`move3.json` `rear_stop`)
FE-COCK's E40 rear-stop load put through the stations: front pin at x -163.52 (N1 478.3 N), rear pin on the upper wall
at -183.52 (N2 -191.1 N), share 0.5, mu 0.2, half the pivot reaction 313.9 N at 31.8 deg.

| field | peak MPa | at (B, mm) | u | moving vs this peak | far-field max abs du |
|---|---|---|---|---|---|
| moving field (stations, slider pressure profile) | 135.73 | (-184.85, 11.13, 9.04) | 0.492 | | |
| CalculiX on the station mesh, FE-COCK's flat patches (5df67c46, converged +0.6 %) | 138.09 | same | 0.500 | -1.71 % | 0.0102 |
| in-house, the same flat-patch load | 137.96 | same | 0.500 | | |
| FE-COCK's STEP solve 33468b24 (its own mesh, interpolated) | 137.63 | (-184.75, 11.10, 9.06) | 0.499 | -1.38 % | 0.0757 at (-197.5, 6.05): the small step at x -197.5, h 2.5 in FE-COCK's mesh |

Far field: more than 6.5 mm from both pin contacts, 4.5 mm from the pivot axis and 2.5 mm from the held holes. The
moving field reads 1.4 to 1.7 % under the flat-patch fields at the rear flank because the slider profile is smoother
than a flat 3 mm patch.

## Station study and stations
- **Station model** `5df67c466280d984` (`move3.py station`, Winder): FE-COCK's OutPlateV2 rear-stop model unchanged in
  supports and loads (STEP `docs/fe/inputs/SliderBody_OutPlateV2_frameB.step`, identical in the 12-12 CAD: CAD-SYNC2
  accepted the OutPlateV2 pair as unchanged), mesh h 1.25 (FE-COCK h 2.5 left one element through the 2 mm plate), h 0.5
  balls at both slots' ends, the rear-stop flanks and the three pin bores, h 0.45 at the pivot bore. 129,553 nodes.
  Peak 138.1 MPa at the rear slot flank, **converged +0.6 % from h 0.5 to h 0.25 at the peak** (two densities; FE-COCK
  137.9 MPa). 3 solves, 49.5 s CalculiX.
- **Stations** `moving_outplate_v1` (`stations_outplate.py`, local PARDISO, one factorisation 143 s, peak RSS 3.2 GB
  (`measured`), 64,080 surface vertices, 15,999 lite). Paths: FE-MOVE's three slot paths on the outer plate's walls
  (front lower 161, rear lower 65, rear upper 161 stations, same axis and positions as the mid plate), the lever pivot as
  a path in the bearing direction (0 to 360 deg in 7.5 deg steps, 49 stations), and the trigger, sear and nut bores as
  fixed loads (9 copies each). Reference: the station study's own load in-house vs CalculiX on the same mesh **-0.10 %**
  at the peak (guard 2 %), p95 node difference 1.0 % (10,534 nodes, whole plate off the held holes).

## Checks (acceptance item 4)

| check | limit (unchanged) | result | status |
|---|---|---|---|
| in-house stations vs CalculiX, same mesh and load | 2 % at the peak | -0.10 % (p95 node 1.0 %) | pass |
| two densities at the station study's peak (rear slot flank) | tools/fe converged | +0.6 % h 0.5 -> 0.25 | pass |
| rear stop: moving field vs FE-COCK's field | report | 135.7 vs 137.6 MPa (-1.4 %), same spot | reported |
| slow slide, frames 38 / 83 / 107 | far field 0.03, peaks 5 % | after the gap fix (decision 11), all three converged on Winder (107 `0fdadc75d1df69a2` 151 s, one increment, 6 iterations; 83 `f52ffa3f4d265500` 321 s; 38 `e8518034d563afa9`), `move3_check.py` -> `move3.json`. **38**: far du 0.0025, far peak -1.15 %, governing peak -1.43 %: pass. **107** (rear stop): far du 0.0251, far peak +0.41 %, governing peak (rear slot rear end) +3.13 %: pass. Its plate reaction in x is 35.0 N against 46.7 N for full slip (mu 0.2): the 0.05 mm slide leaves the contact partly sticking, so the truth carries about 25 % less friction than the stations (which take full slip, conservative). **83**: far peak +0.76 %, governing peak -0.07 %, but **far du 0.0399 > 0.03: fail**, at one spot (-3.33, 11.08, -0.61), live u 0.325 against truth 0.365. Frame 38 shows the same truth/live ratio (1.15) at the same spot, at a level too small to fail, so it follows the load linearly: a mesh difference at that spot (truth mesh vs station mesh, both h 1.25 there), not the pin model. **Session 4, found at that spot:** the vertex sits 0.6 mm below a sharp inner corner of the outline, edge 176 of the STEP, a straight line through the thickness at (-3.31, 0) with no fillet. u changes by about 0.27 per mm there. Each mesh's own surface-node peak within 1 mm of the corner (no interpolation) agrees: frame 83 live 0.4222 vs truth 0.4190 (+0.76 %), frame 38 -1.32 %, frame 107 +4.27 % (u 0.06). Second density: the same frame 83 truth with an h 0.25 ball r 2.5 at the corner (`6ec23434ac2a1553`, 158,227 nodes, Winder) reads 0.736 at the corner against 0.419 at h 1.25 (+76 %, singular: no converged value exists), worst far du 0.309 on the corner vertex itself; far-field peak +0.73 %, governing peak -0.12 %, reactions unchanged. So refining the truth only widens the gap, and refining the stations would chase a singularity. The check stays failed at 0.03 (frozen) | **38, 107 pass; 83 fails far field (sharp CAD corner)** |
| corner (-3.31, 0) over the cycle | report | stations (h 1.25): highest u 0.421 at sample 84 (draw, xR -131.6, N1 140.7 N); times the h 0.25 corner factor 1.76 about u 0.74 (203 MPa) and still rising with refinement, because the CAD corner is sharp. The machined plate has R >= 1.1 there (DESIGN_LOCK, Gabriel 12-03: internal profile corners of plates R1.1, R0.6 strict minimum), which caps it. It does not govern: the slot-end peak is u 0.960 | reported |
| two densities at the cycle peak (front slot end, sample 94) | tools/fe converged | CalculiX `f67a2c9891e01fb7` (local, FE-COCK-style flat 3 mm patches, share 0.5, mu 0.2, half the pivot force): **264.9 MPa at (-165.69, 11.63, 15.03), u 0.960, converged +1.3 % h 0.5 -> 0.25 at the peak**, equilibrium ok; stations 262 MPa there (-1.1 %: the station mesh, h 0.5 at the slot end, against the converged h 0.25; the patch shape moves it only -0.01 % here) | pass |
| stiffness share outer / mid | report, bound kept | 100 N on the front slot's lower wall at x -135.77 (sample 94), each plate on its own model: outer `790f1f3afccaf083` k 271.6 N/mm, mid `fd8b5f054af05836` (FE-MOVE2's two-plate model, Winder, session 4) k 207.8 N/mm -> **outer plate 0.567 of its side (0.283 N1), mid 0.433** (`move3.json` `stiffness_share`, linear, each plate alone on its supports). The margins keep the bound, 0.5 N1 per outer plate: with the derived share the pin part of the cycle peak would read about 0.57 of its value | reported |

Outer-plate colours following the cocking in the twin: not exported yet (waits for FE-1212, per the spec); entry ready (decision 13).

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

## CAD follow-up
None. Session 4 asked for an R1.1 radius at the outline corner by the front screws; the 12-12 CAD already has R1.5
there (decision 14). The old part STEP `OneDrive/PX2/STEP/SliderBody_OutPlateV2.step` (12-04 17:48) is older than the
SLDPRT (12-04 20:25); anything else still reading it reads the sharp corner.

## Next steps
Session 6 (12-14): `run2(FE-1212)` is on main and merged into this branch. The export stopped on self-check 3 (0.71 mm at
the outline corner): the FE input STEP was older than the plate CAD, which has an R1.5 radius there (decision 14). The
chain is being solved again on the 12-12 shape, checkpoint `docs/fe/fe_move/move3_1212_ckpt.json`:
- done (all on Winder, 12-12 STEP, `simulated`): station study `02c10a050b1c7c43` (129,581 nodes, 137.7 MPa at the rear
  slot flank (-184.85, 11.28, 9.05), u 0.499, converged +1.2 % h 0.5 -> 0.25; old STEP 138.1, +0.6 %); slow-slide truths
  107 `59baafa033b0461c` (138,905 nodes, peak 82.1 MPa), 83 `baf45e8bde738381` (139,747 nodes, 180.8 MPa), 38
  `ee56cdc0fab24041` (2.4 MPa); **cycle peak case sample 94 `c2f3396323157938`: 263.0 MPa at the front slot's round rear
  end (-165.79, 11.43, 15.06), u 0.953, margin 1.05, converged +2.0 % h 0.5 -> 0.25** (old STEP `f67a2c98`: 264.9 MPa,
  u 0.960, +1.3 %: the corner radius is 160 mm away, the 0.7 % change is the mesh); outer stiffness case
  `dae49182ec84a98c` (mid `fd8b5f05` cached, unchanged); `move3_share.py` still reads the old checkpoint (share 0.567
  not recomputed: the plate differs only at the far corner).
- left, in this order (each cached run is only read back, never relaunched; every Winder case above is cached):
  1. `python docs/fe/fe_move/stations_outplate.py` -> cache `moving_outplate_v2` (local PARDISO, about 3.2 GB peak: start
     it only with 5.5 GB commit free, `scratch/waitmem_move3.ps1`), then `python docs/fe/fe_move/move3_cycle.py`
     (cycle + rear stop) and `python docs/fe/fe_move/move3_check.py` (slow slide), and `move3_sens.py` if the peak moves.
  2. Update the tables above (the Result and checks tables still give the old-STEP numbers), the manifest's `governing_peak_note`, `max_live_force_N` and `accuracy` (drop the
     approximate mark if frame 83 now passes; keep it with the new numbers if not), then
     `git mv docs/fe/fe_move/manifest_FE-MOVE3_pending.json data/fe_fields/manifest.d/FE-MOVE3.json` and
     `python -m tools.fe export-all` (fe_key `02c10a050b1c7c43`, station cache `moving_outplate_v2`).
  3. Remove FE-COCK's OutPlateV2 entry from `manifest.d/FE-COCK.json` once the moving one exports (keep its files); count
     the panel with numbers; run the targeted tests, `test_perf.py`, `px2_twin/web/3d/ws_v/a/test_va_black.py`.
