# TWIN-FIX4: knob cable, lever tuck on p2_sized, release block 503, and the cable post question

Branch `run2/TWIN-FIX4`. Spec `run2/specs/TWIN-FIX4.md`. Frame B, mm, N, J, deg. Default build `p2_sized`, 250 gr,
EA 222.5 kN, the smooth timeline the viewer plays (n 241 + ring-down, 326 samples).

## Plain verdict
- **The cable at the knob (Gabriel 12-11 21:10): fixed in the display.** The cable now leaves the knob from the
  point where its eye closes (the throat, 14.0 mm from the knob centre, on the line to the cam), at the eye's CAD
  height (z 20.0, the middle of the knob groove). The eye loop and the straight cable are one cable on the knob
  groove, both sides, every frame. The knob in the twin's mesh sits where the CAD has it (0.0003 mm).
- **The cable post in the simulation is a decision for Gabriel (needs_human).** The simulation still pulls the cable
  from the old knob place (11.1 mm away, from before CAD-A3 moved the knobs). Moving it to the CAD knob with the same
  cable makes the bow 16 % weaker (stored energy 14.55 → 12.22 J, 250 gr bolt 39.9 → 36.7 m/s). One check,
  `bolt_energy_floor_target`, then drops under its limit (11.72 → 9.94 J, limit 11.0). The spec says to stop there,
  so the twin's numbers are unchanged. See the card in the result block and item 3 below.
- **Lever not tucking, sliders off the rear grooves (Gabriel 12-11 21:15): one cause, fixed in the simulation.**
  TWIN-COCK gave the stow simulation the curve as machined on `p2_pick` and `p2_pick_strbal` only. `p2_sized`, the
  front page since TWIN-FIX3, still placed the curve from its brace, about 5 mm short. Before the fix, the lever
  stowed at −16.60° against the CAD's −7.01°, with the pins and cushions up to 4.97 mm off their slots. `p2_sized`
  now has the same machined curve. Its stow crank margin goes from 6.05 to 1.09 mm (limit 1.0): this is the CAD
  geometry's own value, the same one TWIN-COCK found on p2_pick. After the fix the lever tucks to −7.003° (CAD
  −7.013°), and every pin and cushion stays within 0.018 mm of its slot centreline (tuck PASS, paths PASS). One
  check still fails by a hair: at a single in-between frame where the carriage starts to tilt, the front cushion is
  turned 1.18° from the slot (limit 1.0°). That is how the frames fall at the start of the curve, not a wrong
  position (see item 0b).
- **Release block allowable 1000 → 503 MPa (7075-T6), done.** The twin's field now colours the block on 503 MPa. The
  peak goes from u 0.161 to 0.320, i.e. 160.8 MPa against 503. The two authorised lines of `tests/test_fe_trig.py`
  were changed and pass.
- **`/api/fe_fields/scale` is cached (item 2).** A repeated request no longer recomputes.
- **Not done in this session: item 1 (sear load at samples 127–130) and item 4 (main string to its post, end eyes).**
  Findings and next steps are below.

Options added: none. The default view is unchanged except the corrected cable leg at the knob. That correction is
allowed by DESIGN_LOCK 1 ("corrections where the twin shows something wrong") and Gabriel named it.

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

**Honest label.** Until item 3 is decided, the drawn leg (throat → cam) and the sim's leg (post → cam) differ in
direction by up to 4.59° (brace 3.7°, latched / launch 4.5–4.6°). The cable force arrows still follow the sim's leg.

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
indices across tests and specs depend on, so it is in Next steps and the 1.0° limit is unchanged.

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
p2_pick and p2_pick_strbal already carry the machined curve (TWIN-COCK passed on p2_pick). The check on p2_sized "after" is
recorded below. One motion check takes 28.5 min on this PC under the merge load, so the p2_pick and p2_pick_strbal
re-runs are in Next steps.

## Item 3: the cable post from the CAD (stopped: one check crosses its limit)
The build definition can now carry `cable_post_B` (`build.py build_design`). No selectable build sets it. The trial
is p2_sized with `cable_post_B` = (−190.4962, ±38.4992), the CableKnob-1 centre (cad_read, CAD-A3), the post at the
knob centre (the eye pivots there, see item 0), and the same cable (`delta_Ls` from the build's own rule).
`scratch/fix4/post_trial.py`, table `scratch/fix4/post_table.py` → `audit_out/post_table.md`. All values `simulated`.

| Quantity / check | Before (post (−188.187, 27.677)) | After (CAD knob) | Limit | Status |
|---|---|---|---|---|
| Stored energy (nut seat) | 14.55 J | 12.22 J (−16.0 %) | — | |
| Full draw / latched force | 317.6 / 314.9 N | 315.0 / 311.7 N | — | |
| Bolt speed 154 / 250 / 400 gr | 48.47 / 39.94 / 32.36 m/s | 44.63 / 36.67 / 29.64 m/s | — | |
| Dry fire nock | 119.09 m/s | 110.45 m/s | — | |
| Brace cam angle (reference brace) | 278.7° | 265.7° | — | |
| `draw_brace_tension` / `draw_brace_cable_tension` | 31.6 / 82.3 N | 15.1 / 42.2 N | > 0 | PASS → PASS |
| `draw_strain` / `limb_strain_target` | 0.749 % | 0.674 % | 0.77 | PASS → PASS |
| `draw_strain_rear_stop` | 0.775 % | 0.702 % | 1.5 (WARN above 0.77) | WARN → PASS |
| `carriage_hand_force` (hooks) | 79.1 (81.6) N | 69.8 (72.2) N | 150 | PASS |
| `stow_crank_margin` (old stow rule) | 6.05 mm | 5.79 mm | 1.0 | PASS |
| `latch_nut_sear_stress` | 1374 MPa | 1367 MPa | 3000 | PASS |
| `latch_trigger_pull` | 11.2 N | 11.1 N | 45 | PASS |
| `shot_energy_bolt_floor` | 9.3 J | 7.78 J | 11.0 | WARN → WARN |
| **`bolt_energy_floor_target`** | **11.72 J** | **9.94 J** | **11.0** | **PASS → WARN** |
| Latch N_ns / N_st | 503.4 / 182.3 N | 498.2 / 180.4 N | — | |

Twelve more carriage, beam and pin checks move by under 4 % and stay far from their limits (`audit_out/post_table.md`).

**Why it weakens.** The knob at (b) is 2.9 mm closer to the cam along the cable. With the same cable, the brace is
slacker (brace cable tension halves), so the limbs start the draw with less preload. TENS-OPT chose (b) **together
with** a cable 3.70 mm shorter (`docs/tens_opt/slot_dial.json` row (b), `dLs` −3.698). The twin's cable was never
changed with it.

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

## Item 1: sear, trigger and release block at latch samples 127–130 (not done; findings)
p2_sized timeline (`scratch/fix4/probe_latch.py`):

| Sample | latch t (mm) | Holder (contract) | Seat channel | string_on_nut | nut_string_torque | nut_sear / sear_trigger contact |
|---|---|---|---|---|---|---|
| 126 | 1.59 | carriage | teeth | — | 0 | not evaluated |
| 127–130 | 1.85–2.65 | nut | teeth | 317.3 → 314 N | **0.0 N·mm** | **not evaluated (0 N)** |
| 131 | 2.91 | nut | teeth | 313.5 N | 0.0 N·mm | evaluated: 492.0 / 140.1 N |
| 132 | 3.53 | nut | nut | 313.5 N | 619 N·mm | 492.0 / 140.1 N |

The contract puts the string on the nut from 127. But latch_contact sets `latched` (and evaluates the equilibrium in
`move_to`) only from 131, and the seat channel and the hand-over check (theory and drawn) put the hand-over at 132.
So the samples are inconsistent with one another. Either the nut is loaded at 127–130 (and the sear carries about
490 N) or the teeth still hold the string there (and string_on_nut should be 0). Deciding which one needs latch_contact's contact
state at those frames. The fix has to keep the cycle peak 0.352. Next steps below.

## Item 4: main string to its attach point, end eyes (not done)
The CAD-STR paths are read (`LoadPrimaryString_ext` Path_EndPlus/Minus: line, R9.836, R32.836 (the track), R5.836,
R7.836 arcs, then Path_EyePlus round the R3.559 post; `LoadCableP_ext` Path_EyeH1 round H1 R7.682). They are in the
CAD's Load pose and still have to be brought into the cam frame. Next steps below.

## Decisions
1. **Item 0: correct the drawing now, keep the sim post (item 3 stopped).** Alternatives were (a) to wait for item 3
   and leave the line wrong, or (b) to draw the eye round the sim post and leave it 11 mm off the knob. The CAD knob
   and its eye are certain (mesh = CAD to 0.0003 mm). The line is now drawn on them and the direction difference
   (≤ 4.6°) is reported.
2. **The post is the knob centre, not a tangent point.** The eye turns about the knob, so the straight span always
   points at the knob centre and leaves at the throat. A point post at the centre gives exactly that line. The cable
   length counts from the knob centre, as CAD-STR and TENS-OPT do. The 14 mm to the throat is a constant inside
   the cable length.
3. **Item 3: the trial keeps the cable length.** The spec says "re-read the post"; changing the cable length too
   would be a new design choice. The result crosses `bolt_energy_floor_target`, so per the spec the post is not
   switched and the choice goes to Gabriel (card).
4. **Item 0b: copy TWIN-COCK's machined curve into p2_sized.** This is the same value and source as p2_pick. The
   alternative was to change the sim's brace rule for every build, which would disturb p2_pick's checked results.
5. **Item 5: rescale the committed field rather than re-solving.** The block is linear elastic, so u = vm /
   allowable exactly. A re-solve on Winder would give the same vm.
6. **Item 2: cache rather than precompute.** The answer depends on the request and the build's answer, so a key on
   both is exact. Precomputing every build × bolt × EA would cost more than it saves.

## Tests
- `tests/test_line_endings.py tests/test_fe_trig.py`: 11 passed (after item 5).
- `tests/test_line_endings.py tests/test_fe_trig.py tests/test_fe_live.py`: 18 passed (15:57 under the merge load, after all changes).
- Not run: `px2_twin/web/3d/test_string_wrap.py` (browser; carries the new item 0 check), `test_twin_api.py`, `test_twin1b.py`.
- `tools/twin_motion_check.py --cock` on p2_sized: before / after above (`audit_out/twin_motion/p2_sized_{before,after}.json`).

## Next steps
1. Gabriel's answer to the item 3 card.
   - **(a)** Nothing to do.
   - **(b)** Set `cable_post_B` {value [−190.4962, 38.4992], provenance "from CAD"} in `data/twin/builds/p2_sized.json`
     (the trial cache is `scratch/twin_cache/trial_sized_postb_4c629512…json`).
   - **(c)** Size the cable shortening that restores the brace (or the energy), then set it with the post. Check
     `limb_strain_target` (0.749 % now, limit 0.77).
2. Item 0b, the cushion axis at the curve entry: add a stow.tilt sample at the stow_progress where the front pin
   reaches x −15.2097 (`cycle_adapters.py` table ("stow","tilt") keys, `stow_keys`, and the timeline grid in
   `px2_twin/core/cycle.py`), or blend the cushion angle by the slot tangent at the blended pin in `playback.js`
   and `tools/twin_motion_check.py` alike. Then re-run `--cock` on p2_sized (about 5 min when the build is cached).
   Also item 0b on `p2_pick` and `p2_pick_strbal`:
   `python -m tools.twin_motion_check --build p2_pick --ea-kN 300` (and `--build p2_pick_strbal`), about 30 min each
   under load.
3. Item 1: in `px2_twin/sims/latch_contact/sim.py move_to`, find why `self.latched` turns on only at t 2.91 when
   holder is "nut" from t 1.85. Check `relax`'s `held` against the nut-string contact, and whether the string torque
   0.0 N·mm at 127–131 means the teeth hold the string. Then either evaluate `_eval_trigger_forces` there or make the
   contract's holder follow the seat. Check that the cycle peak 0.352 is unchanged. Then fix the reason text in
   `cycle_adapters.py` (around line 1043, "The nut already holds the string …") and TWIN-GAB4 handoff line 118.
4. Item 4: carry the CAD-STR Path_End*/Path_Eye* (Load config) into the cam frame through the CAD-STR Load cam pose
   (axle (−65.0747, 84.2725), φ 175.0747, `docs/established/CAD-STR.md`). Then extend `animate.js camWrap` past track
   index 0 to the end eye, and the cable to its H1 eye. Check on the groove (≤ 0.5 mm), wrap angle, eye on post.
5. Run `px2_twin/web/3d/test_string_wrap.py` (browser) for the item 0 check.
