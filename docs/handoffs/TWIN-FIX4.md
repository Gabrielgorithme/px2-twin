# TWIN-FIX4: knob cable, lever tuck on p2_sized, release block 503, and the cable post question

Branch `run2/TWIN-FIX4`. Spec `run2/specs/TWIN-FIX4.md`. Frame B, mm, N, J, deg. Default build `p2_sized`, 250 gr,
EA 222.5 kN, the smooth timeline the viewer plays (n 241 + ring-down, 326 samples).

## Plain verdict
Session 2 (12-12, after the coordinator's 07:20 decision, option (c)). Session 1's verdict is kept below where it still
holds; what changed is marked.

- **The cable post now matches the CAD, with the cable re-sized (item 3, option (c)): done, no limit crossed.** The
  simulation pulls the cable from the CableKnob centre where the CAD has it (−190.4962, 38.4992), and the cable is
  3.30 mm shorter (the way TENS-OPT sized the cable for this knob: by the limb strain at full draw, here kept at
  today's 0.749 %). Bolt energy floor 12.03 J (was 11.72, limit 11.0), limb strain 0.749 % (limit 0.77, unchanged).
  The bow gets stiffer at the hand: full draw 366.9 N (was 317.6), hand force 85.4 N (limit 120 target / 150).
  **Cable to make: the CAD's cable as it is, no CAD change** (CableKnob centre → cam fixed point 157.58 mm, centre →
  eye throat 165.58 mm, TENS-OPT S2'). The twin's cable (Ls 166.85 mm) is 0.71 mm shorter than TENS-OPT's twin Ls
  167.56 for that same CAD cable, so it is the CAD cable with 0.71 mm taken up at the Tensioner (about 0.9 mm of slot).
  Do not cut it shorter: the limb reaches 0.77 % at 1.64 mm of take-up. Table and numbers in item 3.
- **The main string now goes round the cam to its end post (item 4, Gabriel's report).** Past the end of the cam track,
  the twin draws the rest of the string as the CAD has it (the R9.836 turn and the straight to the end post) and its eye
  round the R3.559 end post; the cable gets its eye round the H1 post. Both sides, every frame, placed by the cam's own
  pose. The wrap tubes and their checks against the string model are unchanged.
- **Sear, trigger and release block at latch samples 127–130 (item 1): the 0 N there is the physical state; the text
  was wrong and is fixed.** In those frames the string touches the nut, but the nut is still being turned shut (−4.2° →
  0°) and the sear still rides it (2.0° → 0.04°): the sear engages at latch t 2.60. The hand-over model has the carriage
  teeth carrying the whole string there (≈ 330 N on the teeth, 0 N on the nut). So there is no sear load to evaluate.
  The reason text that said "the reaction at the sear exists physically" now says this. Item 1 changes no force. The
  sear's cycle peak goes 0.352 → 0.406 because of item 3 (latched sear load 503 → 581 N), not item 1.
- **Front cushion at the stow curve entry (item 0b): fixed in the sample path, limit 1.0° unchanged.** The stow
  timeline now takes the sample nearest the curve entry exactly at the entry (same count of samples). Front cushion axis 1.18° → 0.03°. `twin_motion_check --cock` now passes tuck, slot paths and axis on p2_sized, p2_pick and p2_pick_strbal. The last one failed only because it opened on the old 11-15 mesh, and it now opens on the current mesh.
- **One margin to know about (not a build check, not a design-lock hard limit): the cam at a 154 gr shot.** The
  re-sized cable carries 13 % more at the shot peak (154 gr: 1245 → 1404 N). The twin's cam field for that shot is
  linear, 498.3 MPa at 1245 N (u 0.991, FE-CAM), so it reads about 562 MPa (u ≈ 1.12) against 7075-T6's 503 MPa at the
  new load: the H1 boss root would yield locally with the lightest bolt. At the default 250 gr it reads u 0.78 (983 N).
  This was already only 1 % from the limit before. It is the load the CAD's knob position and TENS-OPT's cable always
  implied, now shown, and the cam's own task owns it (ideas). Bolt speeds rise slightly: 250 gr 39.94 → 40.66 m/s.
- Items 0 (knob cable drawing), 2 (scale cache) and 5 (release block 503 MPa) are as session 1 left them.

## Item 0: the cable at the knob
**What was wrong** (numbers, `scratch/fix4/knob_check.py` on the p2_sized timeline, 326 samples × 2 sides):

| Item | Where (frame B) | Source |
|---|---|---|
| CableKnob centres, mesh `px2_2026-12-07_final` | (−190.4962, +38.4992, 20.0002) / (−190.4962, −38.5992, 20.0002); body z 18.0–22.0, r 7.5 | GLB bbox, as `animate.js knobCentre` |
| CAD-STR knob centres (knobs at TENS-OPT (b)) | (−190.496, +38.499) / (−190.496, −38.599) | `docs/cad/CAD-STR/string_geometry.json` Path_EyeKnob |
| CAD-STR eye | groove centreline r 7.479, throat 14.000 from the centre, z 20.0; free span from the throat (z 20.0) to the cam (z 21.2172) | Path_EyeKnob, Path_SpanFree |
| Sim post `secondary_post_B` | (−188.187, ±27.677): 11.066 mm (left) / 11.164 mm (right) from the knob centres | preset `str03_pick_camD_30x5`, from before CAD-A3 |
| Drawn eye (TWIN-GAB4) | round the mesh knob, throat on the line knob → cam tangent | `animate.js knobEye` |
| Drawn cable line (TWIN-GAB4) | from the sim post, 11 mm from the eye's throat | contract `cable_secondary_*` |

**Which is right.** The CAD: the eye loops round the knob and turns about its centre, so the span line passes through
the knob centre and leaves at the throat. The sim's post is neither the knob centre nor a tangent point: it is the
old knob position (CAD-A3 moved the knobs to TENS-OPT (b); `docs/established/CAD-A3.md`).

**Fix (display).** `animate.js knobThroat()` gives the throat F = K + 14.0 · u (K the mesh knob centre, u toward
this frame's cam tangent point) at the CAD eye height (`knob_eye.z_mm` 20.0, served by `server.py knob_eye()`). The
eye is drawn from F round the groove and back to F. The cable tube's first point is F, and the rest of the contract
shape is unchanged. The contract post is kept in `tb.simPost` and reported (`wrapReport` `sim_post`, `throat`,
`knob_centre`). With the wraps off (`V.wrapsOn(false)`) the contract shape is drawn as served.

**Check (stated 0.5 mm).** Worst over 326 samples × 2 sides:
- loop start = throat = cable start: 0 by construction;
- eye legs tangent to the groove circle r 7.479: 0.000 mm;
- mesh knob centre against CAD-STR: 0.0003 mm;
- eye z against the knob groove mid-plane: 0.0002 mm.

The browser test `test_string_wrap.py` gets one check for this item (`worst["knob_join"]`: drawn cable start and eye
start against the throat, knob centre against CAD-STR, eye z against the knob's z centre, ≤ 0.5 mm). It has not
been run in this session (see Tests).

**Honest label.** Session 1: until item 3 was decided, the drawn leg (throat → cam) and the sim's leg (post → cam)
differed in direction by up to 4.59°. Session 2: on p2_sized the sim's post is now the knob centre (item 3), so the
sim's leg passes through the throat and the two coincide (the throat lies on the line knob centre → cam tangent point
by construction; left side exact, right side within the CAD's 0.100 mm knob asymmetry). On p2_pick and p2_pick_strbal
(the comparison rows) the old post and the 4.6° stay.

## Item 0b: lever tuck and slot paths on p2_sized
`python -m tools.twin_motion_check --build p2_sized --ea-kN 222.5` (mesh `px2_2026-12-07_final`, the one
`meshes/index.json` gives p2_sized; thresholds TWIN-COCK's, unchanged):

| | Before (main) | After |
|---|---|---|
| Held stowed pose (sample 188), lever | −16.5996° vs CAD −7.0134° (−9.586°) | −7.0026° vs −7.0134° (+0.011°) |
| Rear pin / midarm joint off the stowed pose | 4.966 / 14.440 mm | 0.000 / 0.016 mm |
| Last stow sample (187), lever | −16.6845° (−9.671°) | −7.2287° (−0.215°; the held pose 188 is the tuck the check judges, as TWIN-COCK) |
| Worst off slot centreline | front cushion 4.974 mm (catch), closer cushion 3.986 mm, closer pin 3.981 mm | front cushion 0.016 mm, closer cushion 0.018 mm, pins ≤ 0.016 mm, rear 0.000 |
| Worst cushion axis vs slot tangent | front 17.00°, closer 15.24° | **front 1.18°** (stow.tilt, midpoint 166 → 167), closer 0.33°, rear 0.00° |
| Verdict tuck / paths / axis | FAIL / FAIL / FAIL | **PASS / PASS / FAIL** |
| Hand-over check (draw → stow) | fail 0 | fail 0 (unchanged) |
| Jumps | 1 (trigger at release, 11.53 mm, pre-existing) | the same |

**The remaining 1.18°.** It is at one blend midpoint (w 0.5) between samples 166 and 167, nowhere else. At 166 the
front cushion is at x −16.000, still on the straight slot (the curve starts at −15.2097). At 167 it is at −14.508,
2.364° into the curve. The midpoint pin (−15.254) is still on the straight (tangent 0°), but the pose blend gives the
cushion −1.18°. On p2_pick the same midpoint read 0.95° (TWIN-COCK), just under the limit, because there the samples
fall elsewhere relative to the curve start. The positions are right (0.007 mm). The fix is a sample at the curve
entry, or a blend that follows the slot. Both change the timeline's sample grid or the playback blend, which sample
indices across tests and specs depend on, so session 1 left it.

**Session 2: fixed.** `cycle_adapters.py _snap_curve_entry`: on the smooth timeline, in each stow_progress segment
(catch.unstow, stow.tilt), the uniform sample nearest the curve entry is taken exactly at stow_kinematics' last
upright key (front pin at the top of the curve, tilt 0). The number and order of samples are unchanged, and only that
sample's u moves. The 1.0° limit is unchanged. Re-run after all session 2 changes (post and cable included):

| Build (mesh) | tuck: held stowed lever vs CAD | worst off slot | worst cushion axis | hand-over | verdict tuck / paths / axis |
|---|---|---|---|---|---|
| p2_sized (12-07_final) | −7.0026 vs −7.0134° (+0.011) | 0.018 mm (closer cushion) | front **0.03°**, closer 0.11°, rear 0.00° | fail 0 | PASS / PASS / PASS |
| p2_pick (12-07_final) | −7.0026 vs −7.0134° (+0.011) | 0.018 mm | front 0.03°, closer 0.11° | fail 0 | PASS / PASS / PASS |
| p2_pick_strbal (11-15, as served before) | −7.0026 vs −119.6433° (the 11-15 mesh's lever, drawn before the stow existed) | pins 0.016 mm (the old mesh has no cushions) | none to measure | fail 97 (old sliders) | FAIL / PASS / FAIL |
| p2_pick_strbal (12-07_final, as served now) | −7.0026 vs −7.0134° (+0.011) | 0.018 mm | front 0.03°, closer 0.11° | fail 0 | PASS / PASS / PASS |

`audit_out/twin_motion/{p2_sized,p2_pick,p2_pick_strbal}_fix4b.json`, `p2_pick_strbal_finalmesh.json`. The only cause
on p2_pick_strbal was its mesh. `meshes/index.json` gave it no entry, so the page fell back to the 11-15 export (CAD-01,
before the stow and the cushions). Its kinematics equal p2_pick's (it differs only in the cam's mass in the shot), so
it now opens on `px2_2026-12-07_final` like the other two builds (Decision 12). Jumps: 1 per build (the trigger at
release, 11.3–11.7 mm), pre-existing.

**Cause, by number.** It is the build, not the mesh. `p2_sized.json` had no `stow.arc_centre_x_B`, so stow_kinematics
placed the curve by its brace rule (catch + dx). The other three candidates:
- **The mesh.** CAD-GAB3's midarm and handle are not in `px2_2026-12-07_final` yet (CAD-SYNC2 backlog). They do not
  move the pin centrelines: the pins and cushions are off by the stow-curve shift, about 5 mm, the same for all of
  them.
- **The rear slot path.** The rear pin is 0.000 mm off its slot at every sample, and so is the rear cushion.
- **The cushions' slot axis.** It follows the pins.

**Fix.** `data/twin/builds/p2_sized.json` gets the same `stow.arc_centre_x_B` −15.2097 (from CAD) as p2_pick and
p2_pick_strbal. Build checks that move (all others identical):

| Check | Before | After | Limit |
|---|---|---|---|
| `stow_crank_margin` | 6.05 mm | **1.09 mm** | 1.0 |
| `stow_return_clearance` | 3.49 mm | 7.86 mm | 0.0 |
| `stow_lever_floor` | −7.71 mm | 9.23 mm | −9.713 |

The crank margin 1.09 mm is the CAD curve's own value (Run 1 docs/stow/stow.md 1.0877; TWIN-COCK 1.09 on p2_pick).
It is 9 % above its 1.0 mm limit, which is unchanged.

**Every selectable build.** The selector offers `p2_pick`, `p2_pick_strbal` and `p2_sized` (`build.list_builds`).
All three pass after session 2 (table above).

## Item 3: the cable post from the CAD, cable re-sized (option (c), done)
**Session 1** (kept): the post at the CAD knob with the same cable makes the bow 16 % weaker (stored 14.55 → 12.22 J)
and `bolt_energy_floor_target` drops to 9.94 J (< 11.0), because TENS-OPT chose knob (b) together with a shorter cable
and the twin's cable was never changed with it. Stopped with needs_human.

**Coordinator 12-12 07:20, option (c):** move the post to the CAD knob eye, size the cable the way TENS-OPT did, solve,
report; stop if a hard check fails or the floor drops below 11.62 J.

**How the cable is sized.** TENS-OPT (`docs/tens_opt/slot_dial.json`, "cable re-set to 0.770 % at full draw at each
knob position") set the cable by the limb strain at full draw. Its row at (−190.5, 38.5) needed dLs −3.29 mm. The
twin's limb runs at 0.749 % today, so the cable is set to give 0.749 % again: the same limb load at full draw, the
same margin to 0.77. Trial solves (`scratch/fix4/post_trial.py`, p2_sized with the post at the knob, cable change on
top of the build's own length rule; all `simulated`):

| Cable change | 0 (session 1) | −3.0 mm | −3.7 mm |
|---|---|---|---|
| draw_force Ls (mm) | 170.147 | 167.147 | 166.447 |
| Stored energy, nut seat (J) | 12.219 | 15.042 | 15.741 |
| Full draw / latched (N) | 315.0 / 311.7 | 361.9 / 358.4 | 373.6 / 370.1 |
| `draw_strain` (%) | 0.674 | 0.742 | 0.758 |
| `draw_strain_rear_stop` (%) | 0.702 | 0.770 | 0.786 (WARN) |
| `bolt_energy_floor_target` (J) | 9.94 (WARN) | 11.84 | 12.29 |
| Hand force (N) | 69.8 | 83.9 | 87.5 |

Strain is linear in the cable change (0.0226 %/mm): 0.749 % at −3.30 mm. The build carries it as
`cable_post_B.cable_length_change_mm` −3.30 (`data/twin/builds/p2_sized.json`, applied in `build.py build_design`
after the STR-MODEL length correction). The final solve with it is the "after" column below.

**Before / after** (before: main's p2_sized, post (−188.187, 27.677), today's cable; after: post at the CAD knob, cable
−3.30 mm; `scratch/fix4/final_table.py` on the two cached results; all `simulated`, limb E assumed):

| Quantity | Before | After |
|---|---|---|
| post | [-188.187, 27.677] | [-190.4962, 38.4992] |
| delta_Ls_mm | 1.122 | -2.256 |
| Ls_mm (draw_force) | 170.224 | 166.847 |
| stored energy, nut seat (J) | 14.554 | 15.340 |
| full draw / latched force (N) | 317.6 / 314.9 | 366.9 / 363.4 |
| E_shot (J) | 14.394 | 15.154 |
| bolt 154 gr (m/s) | 48.470 | 49.102 |
| bolt 154 gr KE (J) | 11.722 | 12.030 |
| Ts peak 154 gr (N) | 1245.426 | 1403.998 |
| axle peak 154 gr (N) | 1633.211 | 1798.476 |
| bolt 250 gr (m/s) | 39.939 | 40.661 |
| bolt 250 gr KE (J) | 12.921 | 13.392 |
| Ts peak 250 gr (N) | 859.252 | 983.398 |
| axle peak 250 gr (N) | 1126.119 | 1259.294 |
| bolt 400 gr (m/s) | 32.364 | 33.092 |
| bolt 400 gr KE (J) | 13.575 | 14.192 |
| Ts peak 400 gr (N) | 563.096 | 630.130 |
| axle peak 400 gr (N) | 732.421 | 806.545 |
| dry fire nock (m/s) | 119.085 | 118.679 |
| latched N_ns / N_st (N) | 503.4 / 182.3 | 580.8 / 210.6 |

| Check | Before | After | Limit | Status |
|---|---|---|---|---|
| Brace primary tension (no slack) (`draw_brace_tension`) | 31.6 | 26.2 | 0.0 N | PASS -> PASS |
| Brace secondary (cable) tension (no slack) (`draw_brace_cable_tension`) | 82.3 | 70.7 | 0.0 N | PASS -> PASS |
| Max iglidur flank pressure (concept) (`carriage_flank_pressure`) | 10.46 | 12.09 | 60.0 MPa | PASS -> PASS |
| Max dowel bending stress (concept) (`carriage_pin_bending`) | 58.1 | 67.1 | 500.0 MPa | PASS -> PASS |
| Max lever hand force (`carriage_hand_force`) | 79.1 | 85.4 | 150.0 N | PASS -> PASS |
| Max iglidur flank pressure, full draw to rear stop (concept) (`carriage_flank_pressure_rear_stop`) | 11.3 | 13.18 | 60.0 MPa | PASS -> PASS |
| Max dowel bending stress, full draw to rear stop (concept) (`carriage_pin_bending_rear_stop`) | 62.8 | 73.2 | 500.0 MPa | PASS -> PASS |
| Max lever hand force, full draw to rear stop (`carriage_hand_force_rear_stop`) | 54.2 | 62.9 | 150.0 N | PASS -> PASS |
| Peak limb surface strain, full draw to rear stop (`draw_strain_rear_stop`) | 0.775 | 0.777 | 1.5 % | WARN -> WARN |
| Max lever hand force, brace to rear stop, string on the hooks (`carriage_hand_force_hooks`) | 81.6 | 88.4 | 150.0 N | PASS -> PASS |
| Min plate-to-string clearance on return (`stow_return_clearance`) | 7.86 | 7.61 | 0.0 mm | PASS -> PASS |
| Peak Winkler flank pressure (D1/D2) (`beam_flank_peak`) | 17.73 | 20.48 | 60.0 MPa | PASS -> PASS |
| Peak dowel bending stress (Winkler) (`beam_dowel_bending`) | 114.6 | 132.3 | 500.0 MPa | PASS -> PASS |
| Peak Winkler flank pressure (D1/D2), max over points (`beam_flank_peak_path`) | 19.96 | 22.52 | 60.0 MPa | PASS -> PASS |
| Peak dowel bending stress (Winkler), max over points (`beam_dowel_bending_path`) | 120.3 | 136.9 | 500.0 MPa | PASS -> PASS |
| Peak Winkler flank pressure (D1/D2), max over hooks_to_rear_stop (`beam_flank_peak_hooks`) | 20.6 | 23.34 | 60.0 MPa | PASS -> PASS |
| Peak dowel bending stress (Winkler), max over hooks_to_rear_stop (`beam_dowel_bending_hooks`) | 124.2 | 142.0 | 500.0 MPa | PASS -> PASS |
| Rear pin bending, x and z planes, stiff plate support, brace to rear stop (`rear_pin_bending_stiff`) | 75.1 | 87.6 | 500.0 MPa | PASS -> PASS |
| Rear pin bending, x and z planes, loose plate support, brace to rear stop (`rear_pin_bending_loose`) | 167.4 | 195.1 | 500.0 MPa | PASS -> PASS |
| Nut/sear Hertzian contact stress (`latch_nut_sear_stress`) | 1373.7 | 1475.6 | 3000.0 MPa | PASS -> PASS |
| Peak trigger pull force (`latch_trigger_pull`) | 11.2 | 12.3 | 45.0 N | PASS -> PASS |
| Contact distance to nearest convex corner (nominal) (`latch_corner_contact`) | 0.545 | 0.565 | 0.3 mm | PASS -> PASS |
| Bolt energy at the North Star's assumed 65 % efficiency against the 11 J floor (`shot_energy_bolt_floor`) | 9.3 | 9.79 | 11.0 J | WARN -> WARN |
| String clears the shaft's rear end, latch to brace (`bolt_string_clears_shaft`) | 5.669 | 5.591 | 0.0 mm | PASS -> PASS |
| Bolt speed against BAL-02 (shot_energy) at the same bolt (`shot_dynamics_vs_energy_balance`) | -0.83 | -2.3 | 5.0 % | PASS -> PASS |
| Max lever hand force vs design target (`hand_force_target`) | 79.123 | 85.417 | 120.0 N | PASS -> PASS |
| Bolt energy (shot_dynamics, least of the 154 / 250 / 400 gr shots) vs the 11 J floor (`bolt_energy_floor_target`) | 11.7223 | 12.0299 | 11.0 J | PASS -> PASS |

Also (same two results): `draw_strain` / `limb_strain_target` 0.7492 → 0.7492 % (limit 0.77, matched by design);
dry fire nock 119.09 → 118.68 m/s, dry-fire cable peak Ts 1381.6 → 1457.1 N, axle 1796 → 1852 N; checks that do not
move (`stow_crank_margin` 1.09 mm, `lever_full_draw_angle` 134° WARN, the bolt-guide WARNs) are as before.
`latch_convergence` FAILs on both (the R14 half-step sear-break bracket, 3.780 → 3.551° here): it is on main and not
caused by this change.

**Cam and knob loads.** The cable (knob) load at the shot peak rises 13 % (154 gr: 1245 → 1404 N) and in a dry fire 5 %
(1382 → 1457 N). The cam axle load rises 10 % / 3 %. The tensioner was checked at knob (b) with TENS-OPT's own cable
(TENS-ROOT2, E40): shot 1708 N, margin 1.56; dry fire 1701 N. Both new peaks are below those loads. The cams' dry-fire
limit (TENS-OPT: no yield up to EA 271 kN at (b), with a cable set to 0.770 %) is above the twin's 222.5 kN. The
latched sear load goes 503 → 581 N (nut/sear Hertz 1374 → 1476 MPa, limit 3000), and the trigger pull 11.2 → 12.3 N
(limit 45).

**Cable to make (absolute lengths, against the CAD).** The −3.38 mm above is a change of the *twin's* cable only
(draw_force Ls 170.224 → 166.847 mm: −3.30 mm on top of the build's length rule, which itself moves −0.08 mm with the
post). It catches the twin up with the cable the CAD already has; it is **not** a cut to make on the CAD cable.
- The CAD cable at knob (b) already carries TENS-OPT's −3.29 mm: CableKnob centre → R11 fixed point 160.87 → **157.58 mm**,
  centre → eye throat **165.58 mm** (`docs/handoffs/TENS-OPT.md` S2'; CAD-STR's poses close it at 157.573 / 157.574;
  CAD-A3 reads 157.94 on CAD-A2's older full-draw pose). TENS-OPT's twin length for that cable is Ls 167.562 mm.
- The twin's Ls 166.847 is 0.715 mm shorter, i.e. the same cable with 0.7 mm taken up: **156.87 mm centre → fixed point,
  164.87 mm centre → throat** effective (the twin and the CAD differ by a constant here, since the post is now the CAD
  knob centre). The Tensioner takes that up: 0.77 mm of cable per mm of slot (TENS-OPT), so about 0.9 mm of slot out of
  0–2.6 mm.
- **So: make the cable to the CAD's 157.58 / 165.58 mm, no CAD change,** and set it with the Tensioner. Strain is linear,
  0.0226 %/mm of take-up (`simulated`): 0.733 % at the CAD length with no take-up, 0.749 % at the twin's 0.71 mm, and the
  0.77 % hard limit at 1.64 mm of take-up (effective 155.94 / 163.94 mm). Cutting it 3.38 mm shorter than the CAD
  would give about 0.81 % (> 0.77): never do that.

**Not changed.** The right knob is mirrored from the left (the CAD's right knob is 0.100 mm further out, −38.5992):
the sim is symmetric. `p2_pick` and `p2_pick_strbal` keep the preset's post (they are the comparison rows).

## Item 5: release block 7075-T6
- `data/fe_fields/TriggerReleaseBlock/L2_latched_600N_mu030_O1_D2.json`: `allowable_MPa` 1000 → 503, with its
  allowable name. The `u` file is re-exported as vm / 503 from the committed vm file. The old u equalled vm / 1000
  to 4.6e-5, so the field is linear in the allowable. `governing_peak.twin_u` 0.1608 → 0.3196 (160.76 MPa twin peak,
  164.6 MPa FE peak). The load case name is kept, so the cache and manifest keys stay the same.
- `data/fe_fields/manifest.d/FE-TRIG.json`: the same allowable on its entry.
- `docs/fe/trig/post_trigger_block.py`: block body u on 503 for a future re-run.
- `tests/test_fe_trig.py` line 21 (TriggerReleaseBlock#1) 1000.0 → 503.0 and line 150 `release_block_vm < 503.0`:
  the authorised edit. The NutV2 row and the other 1000 values are unchanged. FE-TRIG's block 172.6 MPa < 503: passes.

## Item 2: cheaper `/api/fe_fields/scale`
`server.py fe_fields_scale` keeps up to 16 answers by key: the request JSON, the SHA-1 of the timeline body, and the
signature (name, size, mtime) of every field meta, f16 and manifest file. Stat-ing those 320 files takes 0.3–0.4 s
on this PC, so the signature is re-read at most every 10 s. A repeated request (the FE self-check's fallback asks
what the page asked) skips `compute_fe_scales` (1.8–4.7 s) and the JSON parse. Gates are unchanged.

## Item 1: sear, trigger and release block at latch samples 127–130 (done: text corrected, no force changed)
latch_contact frames of the p2_sized build (pull_away, `scratch/fix4/probe_lc.py`):

| latch t (mm) | holder (latch_contact) | nut (deg) | sear (deg) | N_ns / N_st (N) | hand-over: teeth / nut (N) |
|---|---|---|---|---|---|
| 1.70 | slider | −4.581 | 2.000 | 0 / 0 | 333.2 / 0 |
| 1.75–2.35 | nut | −4.58 → −1.21 | 2.000 | 0 / 0 | 332.9 → 329.6 / 0 |
| 2.40–2.55 | nut | −0.91 → −0.005 | 1.55 → 0.04 | 0 / 0 | 329.3 → 328.5 / 0 |
| 2.60 | nut | +0.050 (shut) | −0.018 (engaged) | 516.9 / 147.3 | 328.2 / 0 |
| 2.70 on | nut | +0.050 | −0.018 | 492.0 / 140.1 | 327.7 / 0 |

latch_contact calls the nut the holder as soon as the string is within 0.06 mm of it. At that point the carriage
bushing is still turning the nut shut and the sear has not dropped behind it. A nut that is not shut cannot push on the
sear, and the hand-over model (STR-HAND, the newer contact model on the CAR-W teeth) puts the whole string on the
teeth. The sear, trigger and release block carry no load at samples 127–130: the fields' 0 is right. The spec's premise
("the nut holds the string there") does not hold, so nothing is evaluated there (Decision 8).

Fixed: the reason text in `px2_twin/core/cycle_adapters.py` (the frames where latch_contact does not evaluate the
trigger group and names the nut) now says the string touches the nut, the nut is not latched yet, the teeth carry the
string, with the hand-over's force on the nut. Session 3 (merge failure): that text had dropped the words "not computed" which `tests/test_cycle_contract.py::test_contacts_not_evaluated_by_the_sim_say_so` (frozen, not edited) requires on nut-held placeholder frames; the text now ends "a latched sear reaction and break-away pull are not computed for this frame because the nut is not latched yet", which is true and keeps the check. TWIN-GAB4's handoff line 118 ("before the latch closes the channel
is absent") is right as written and is unchanged. Cycle peak: item 1 changes no force or field. The sear's
peak u was 0.352. With item 3's cable it is 0.406 (first latched frame, sample 130; held 0.391), in proportion to the
latched N_ns 503 → 581 N (`scratch/fix4/fe_peak.py`, the page's own `compute_fe_scales` on the new p2_sized timeline).

One inconsistency is left, as an idea. The NutV2 field is already loaded at samples 127–128 (u 0.459), because the
contract's `string_on_nut` force follows latch_contact's "nut" holder (draw_force's string force) while the hand-over
puts 0 N on the nut. That overstates the nut, so it errs on the safe side. The nut's peak is the same held value.

## Item 4: the strings round the cams to their attach points, end eyes (done)
`px2_twin/api/server.py cam_ends()` serves CAD-STR's string ends in the cam frame. They are read from
`docs/cad/CAD-STR/string_geometry.json`, Load configuration, and brought into the cam frame through CAD-STR's Load pose
(axle (−65.0747, 84.2725), φ 175.0747°, `docs/established/CAD-STR.md`):
- **primary**: Path_EndPlus after the R32.836 track arc (the R9.836 turn, then the straight to the eye's throat), and
  Path_EyePlus round the R3.559 end post (centre (12.721, 7.770) in the cam frame);
- **cable**: Path_EyeH1 round the R7.682 H1 post (centre (−7.870, 20.710)).

`animate.js camEnd()` draws each one as its own tube (`tube:end:<string>`), from the served track's anchor end (index 0,
where the cam wrap and the string model's wrap end) to the throat, then the teardrop round the post (tangent legs, arc
round the far side). It is placed by the same cam pose, side mirror and string plane as the wrap. The wrap tubes are
not touched, so their length check against the string model (`test_string_wrap.py`, 0.5 mm) still applies to them.
`V.ends()` reports the numbers.

How the CAD path fits the twin's tracks (`scratch/fix4/ends_check.py`, cam frame):

| | track anchor end | CAD path there | handled as |
|---|---|---|---|
| CAD R32.836 arc vs served primary track | | 0.07–0.69 mm off along the arc | (the twin's track is the served cord, 0.164 deeper, on cam D) |
| primary end, p2_sized | (0.439, −32.343) | CAD arc end 0.716 mm away | CAD tail shifted onto the track end, the shift faded to 0 at the throat (34.60 mm on) |
| primary end, p2_pick / strbal | (0.439, −32.507) | 0.559 mm | same |
| cable end, p2_sized | (−5.311, 9.198) | CAD throat 4.12 mm away (11.8 mm from the H1 post centre, CAD 12.0) | the eye starts at the track end (the model's anchor) |
| cable end, p2_pick / strbal | (−5.500, 9.526) | 3.97 mm | same |

The twin's cable track runs on round the disc about 4 mm past where the CAD cable leaves it for H1. A straight back to
the CAD throat would fold the cable back on itself, so the H1 eye starts at the model's anchor (Decision 9). The end
post circles clear the tracks (primary post edge 13.5–13.7 mm from its track, H1 post 3.8–4.1 mm from the disc track).

Checks (stated 0.5 mm): end start = wrap end (0 by construction: both are the track's index 0 under the same pose); eye
points on the post circle (0 by construction); one check added to `px2_twin/web/3d/test_string_wrap.py` (`end_join`,
`eye_on_post` ≤ 0.5 mm over every sample, 4 ends seen). The wrap angle and drawn-on-track checks are the existing
ones (unchanged). Browser run (session 2, p2_pick, every sample, both sides): `end_join` 2e-14 mm, `eye_on_post` 3e-14 mm, 4 ends seen; the existing wrap checks still pass (cam wrap vs string model 0.020 mm, knob loop 0.003 mm, knob join 0.0003 mm, 6 wrap tubes visible) (`audit_out/string_wrap_browser.json`).

## Decisions
1. **Item 0: correct the drawing now, keep the sim post (item 3 stopped).** Alternatives were (a) to wait for item 3
   and leave the line wrong, or (b) to draw the eye round the sim post and leave it 11 mm off the knob. The CAD knob
   and its eye are certain (mesh = CAD to 0.0003 mm). The line is now drawn on them and the direction difference
   (≤ 4.6°) is reported.
2. **The post is the knob centre, not a tangent point.** The eye turns about the knob, so the straight span always
   points at the knob centre and leaves at the throat. A point post at the centre gives exactly that line. The cable
   length counts from the knob centre, as CAD-STR and TENS-OPT do. The 14 mm to the throat is a constant inside
   the cable length.
3. **Item 3 (session 1, superseded by the coordinator's option (c), Decision 7): the trial keeps the cable length.** The spec says "re-read the post"; changing the cable length too
   would be a new design choice. The result crosses `bolt_energy_floor_target`, so per the spec the post is not
   switched and the choice goes to Gabriel (card).
4. **Item 0b: copy TWIN-COCK's machined curve into p2_sized.** This is the same value and source as p2_pick. The
   alternative was to change the sim's brace rule for every build, which would disturb p2_pick's checked results.
5. **Item 5: rescale the committed field rather than re-solving.** The block is linear elastic, so u = vm /
   allowable exactly. A re-solve on Winder would give the same vm.
6. **Item 2: cache rather than precompute.** The answer depends on the request and the build's answer, so a key on
   both is exact. Precomputing every build × bolt × EA would cost more than it saves.
7. **Item 3 (session 2): the cable is sized to today's full-draw limb strain (0.749 %), −3.30 mm.** The coordinator's
   rule was "size it the way the tensioner study did". TENS-OPT set the cable by the full-draw strain (to 0.770). The
   alternatives were: (a) TENS-OPT's own target, 0.770 %, which puts the limb on its limit; (b) keep the latched force
   (315 N), cable change about −0.2 mm, floor about 10 J, fails; (c) keep the brace cable tension (82 N), beyond −3.7 mm,
   strain above 0.758 % and rising toward the limit. Matching today's strain keeps the limb's margin exactly where it
   was, and lands within 0.01 mm of TENS-OPT's own −3.29 at this knob. The cost is a stiffer draw (full draw +15 %,
   hand force +6 N), all under its limits.
8. **Item 1: correct the text, evaluate nothing.** The spec assumed the nut holds the string at 127–129. The frames show
   the nut still turning shut and the sear not engaged, and the hand-over model has the teeth carrying the string. Forcing
   the sear equilibrium there would put a load on a part that does not carry one (DESIGN_LOCK 0: rethink a premise the
   evidence disproves). The alternative was to make the contract's holder follow the hand-over (teeth until 2.60). That
   changes `string_holder` and the force arrows in many samples that tests and specs index, for a label only, so it is
   left as an idea.
9. **Item 4: the cable's H1 eye starts at the model's track anchor, not the CAD throat.** The twin's cable track goes
   about 4 mm further round the disc than the CAD's cable. A straight back to the CAD throat makes a hairpin. Starting
   the eye at the anchor keeps one smooth cable on the post. The primary's CAD tail (34.6 mm) is drawn as the CAD has
   it, shifted 0.56–0.72 mm at its start onto the twin's track end.
10. **Item 4: the string ends are separate tubes.** Putting them into the wrap tubes would change those tubes' lengths
    and break their check against the string model, which is a test change the spec does not allow.
11. **Item 0b: snap one sample to the stow curve entry instead of changing the blend.** The other fix, blending the
    cushion angle along the slot, has to be ported to both `playback.js` and the motion check. Snapping keeps the sample
    count and indices; only that sample's u moves, by less than half a grid step, and only on the smooth timeline the
    viewer plays.
12. **Item 0b: p2_pick_strbal opens on the current mesh.** It had no entry in `meshes/index.json` and fell back to the
    11-15 export, which was drawn before the stow and the cushions existed. Its tuck, slot and axis numbers on the current
    mesh equal p2_pick's (it differs from p2_pick only in the cam's mass in the shot). The alternative was to report
    "mesh only" and leave the selector showing an untucked lever on that build. Gabriel asked for every selectable build.
13. **Item 3: switch despite the cam field at 154 gr.** The coordinator's stop rule names the hard checks and the floor.
    All hard checks pass, the floor is 12.03 J and the design-lock hard limits hold (nut force at E40 about 419 N at
    full draw and 456 N at the rear stop against 600 N; strain 0.749 %; hand 85.4 N). The cam's u ≈ 1.12 at a 154 gr
    shot is the physical bow's load (the CAD's knob with the cable TENS-OPT sized), not a twin artefact. Keeping the old
    post would hide it. It is reported first in the verdict and goes to the cam owner.
14. **Item 3: the cable to make is the CAD's cable (157.58 / 165.58 mm), not a 3.38 mm cut (audit round, 12-12).** The
    twin's −3.38 mm only brings the twin's cable to the CAD's (TENS-OPT's −3.29 is already in the CAD). Alternatives:
    (a) tell Gabriel a relative −3.38 mm, which on the CAD cable gives about 0.81 % strain, over the 0.77 % hard limit;
    (b) change the CAD cable by −0.7 mm to match the twin exactly; (c) keep the CAD cable and take the 0.7 mm up at the
    Tensioner. Chose (c): no CAD change, inside the Tensioner's 0–2.6 mm slot, and the 0.77 % limit stays 0.93 mm of
    take-up away.

## Tests
Session 1:
- `tests/test_line_endings.py tests/test_fe_trig.py`: 11 passed (after item 5); with `tests/test_fe_live.py`: 18 passed.
- `tools/twin_motion_check.py --cock` on p2_sized, before / after the stow curve (`audit_out/twin_motion/p2_sized_{before,after}.json`).

Session 2:
- `tests/test_line_endings.py tests/test_fe_trig.py tests/test_twin_motion_check.py tests/test_build_cache_key.py
  tests/test_string_model.py`: 28 passed.
- `px2_twin/web/3d/test_string_wrap.py` (browser, carries the item 0 and item 4 checks): 1 passed.
- `tests/test_twin_ui.py -k "mechanism or cam_frame"` (server.py's mechanism_geometry with cam_ends): 2 passed.
- `tools/twin_motion_check.py` (cock + hand-over) on p2_sized, p2_pick, p2_pick_strbal: all PASS (item 0b table).
- p2_sized build with the new post and cable: 48 PASS, 6 WARN, 1 FAIL (`latch_convergence`, the same on main).

Session 3:
- `tests/test_cycle_contract.py tests/test_line_endings.py tests/test_fe_trig.py`: 45 passed, 1 skipped (the merge failure `test_contacts_not_evaluated_by_the_sim_say_so` passes).

## Next steps
Nothing is left in this task's acceptance. Follow-ups outside it are in the result block's ideas: the cam H1 root at a
154 gr shot (u about 1.12 with the CAD-true cable), and the NutV2 field loaded at 127–128 while the teeth hold the string.
