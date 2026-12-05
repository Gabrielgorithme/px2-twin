# STR-SEAT: the string rides on the wide carriage sliders while cocking, then on the narrow nut

**For Gabriel, in plain words.** You were right. While you cock, the string sits on the two carriage side plates,
20 mm apart. Once the nut holds it, it sits on the nut, 6.6 mm wide. On the plates the string is pulled about 18 %
harder: the string pushes 387 N on the plates at the rear stop (203 N of tension in each half), against 328 N
on the nut once latched. The limbs bend a little more too (0.81 % against 0.76 %). The
sims already had this for the carriage loads. Now one function decides the seat, and the twin draws the string on the
plates, the hand-over, and the string resting on the nut. Using the real served string instead of the CAD's 3 mm
cylinder moves the numbers by less than 1 %. No margin fails. The string sizing had taken the lower nut figure for the
cocked string; it is 9 % higher on the plates and still passes. Bringing the carriage seat in next to the nut (CAR-W)
takes about 10 % off every cocking load.

All numbers: E 35 GPa, build `p2_pick`, `simulated` on assumed inputs (limb E, served offset), nothing measured.
Frame B, mm, N. No SolidWorks, no CAD edit, the nut untouched.

## 1. Functions (rule 8a), with numbers before and after

| # | function | before STR-SEAT | after |
|---|---|---|---|
| F1 | Carriage seat: the plates hold the string from brace through full draw to the rear stop and back to the hand-over | sims: draw_force `hook_points` / `overtravel_points` bent at y 10.0, arc r 1.5 (Ø3 cord) | one seat function: plate outer faces \|y\| 10.000, sharp edge, served cord (arc r 1.336). Twin draws the string there; its per-sample values stay `points` (§7) |
| F2 | Nut seat once latched: the frozen NutV2 holds the string until the shot | (3.5236, r 1.5): the 12-01 CAD sketch on a 6.8 mm NutV2, Ø3 cord | side faces \|y\| 3.3125 (6.60-6.65 ground), R0.5 roll-out, served cord: kink 2.8125, arc r 1.836 |
| F3 | Hand-over sliders → nut | instantaneous in latch_contact's holder switch; load not computed | computed (§5): 0 → 329.6 N on the nut over 16.5 mm of forward carriage travel, monotonic |
| F4 | Twin drawing of the string | arc at the 11-29 sketch kink y 5.352 on every seat | arc on the seat of the sample (plates' outer edges, or the nut's roll-out); per-sample seat channel |
| F5 | String sizing inputs (STR-SIZE) | static rear-stop primary 213 N at E 40 (BAL-04's Tp 186.8 on the nut kink × 40/35) | 232.1 N at E 40 on the sliders (203.0 × 40/35); §6 |

## 2. What each sim assumed for the seat before (stated plainly)

| where | seat it used | at which poses |
|---|---|---|
| `draw_force` `points` (engine, presets) | y 5.352, r 1.5: the 11-29 CAD string sketch. No part sits there (CAD-11) | brace → full draw. **Unchanged** (frozen reference runs) |
| `draw_force` `points` in `p2_pick` | y 3.5236, r 1.5 (CAD Load string of 12-01, NutV2 6.8 wide, Ø3 cord). Effectively "the string on the nut" | brace → full draw, and the latched probe |
| `draw_force` `hook_points`, `overtravel_points` | y 10.0 (outer face of `plates_sliders.plate_y_band`), r 1.5 | brace → full draw, full draw → rear stop |
| `carriage_statics` | `points` for its main rows, `hook_points` / `overtravel_points` for the hook-held and rear-stop rows | all |
| `slider_beam.per_slider` | the three carriage_statics lists, one path each | all |
| `latch_contact` | constant force `points[-1].hook_N`: the full-draw force on the `points` holder (333.9 N in `p2_pick`) | approach → trigger pull |
| `shot_dynamics` | nut-held energy probe at y 3.5236, r 1.5 (BAL-04); nock 1.25 for the shot family | shot start |
| `bolt` | sharp corner at 3.5236 (STR-11 `holders.nut_asbuilt`) for the slack at release | release. **Unchanged** (ideas) |
| `string_opt.positions` (STR-09 report script) | holders 5.352, 3.5236, "frozen nut" 3.25 + 0.1236, hook band 8.1 / 9.05 / 10.0 | report only. **Unchanged** |
| twin cycle (`core/cycle_adapters.py`) | `points` while cocking, so it showed nut forces on the carriage; the rear-stop samples were outside its range (no string or carriage forces). String drawn bent at y 5.352 | all |
| STR-SIZE (`data/string_spec.json`) | offsets per seat 1.336 (served centre); static rear-stop primary 213 N at E 40 taken on the nut kink | sizing |

## 3. The seat function

`px2_twin/core/string_seat.py`, the only place the seat geometry lives:

- `seat("sliders")`: PlateSliderV3 / _M. The cord bears on the hook notch (faces \|y\| 8.1-10.0) and leaves at the outer
  face \|y\| **10.000** round a **sharp** edge (CAD-11 `2026-12-01_cam_grooves_hooks.json`). Kink **10.000**, arc r
  **1.336**. Width 20.0.
- `seat("nut")`: the frozen NutV2. Side face \|y\| **3.3125** (CAD-D1 face check, 6.60-6.65 ground), Fillet4 **R0.5**
  roll-out. Kink **2.8125**, arc r **1.836**. Width 6.625.
- The served cord comes from `data/string_spec.json` (STR-SIZE). Centreline offset **1.336** (band 1.25-1.423), served
  Ø 2.673. Where the cord turns round an edge of radius r_e, its centreline is an arc of radius r_e + offset. That arc
  is exactly draw_force's kink model.
- `seat_for(phase, holder)`: sliders in `draw` and while latch_contact says the carriage holds the string; nut once it
  says the nut does, and in `stow` and `trigger_pull`; None at brace, with the string free, and in the shot.
  `seat_at_rear_pin(x, latched, rear_stop)` gives the same answer by carriage pose.
- **Width is a parameter (CAR-W):** `seat("sliders", edge_y_B=..., edge_r_mm=...)` or, in a build definition,
  `string_seat.sliders_edge_y_B / sliders_edge_r_mm`. `narrow_carriage_seat(gap, r)` is the comparison case of §4.

**Who reads it:**
- `twin/build.py`: draw_force `points` and the latched probe on the nut, `hook_points` / `overtravel_points` on the
  sliders (new draw_force arguments `points_seat`, `hook_seat`, `kink_r`). Defaults are bit-identical, checked on the
  frozen preset and a kink run.
- Through those lists: carriage_statics, slider_beam, and latch_contact (new optional `f_string_N`: the nut-held force
  at the latched x).
- shot_dynamics' nut-held energy (`nut_kink_r`), when a definition sets `shot_nut: "seat"`. Neither build does
  (decision 12): both shots keep BAL-04's nut kink, and the seat's nut-held energy is in
  `summary['build']['seat']['nut']['latched']['dU_J']`.
- The twin cycle: per-sample seat channel `string_seat`, `string_seat_width_mm`, `string_seat_edge_y_B`,
  `string_seat_kink_y_B`, `string_seat_kink_r_mm`, and the string shape drawn on the seat's arc.
- `animate.js` `drawTube` records the seat on the primary string's tube.

## 4. Before / after (and a carriage seat next to the nut, for CAR-W)

"Narrow carriage" = CAR-W comparison, **assumed**: the carriage seat edge at the nut's side face + 0.5 mm per side
(\|y\| 3.8125, 7.6 mm wide), with an R0.5 edge like the nut's. A sharp edge that close would cut the served cord. Same
string, nut, shot. A 1.0 mm gap or an R1.0 edge moves its rows by under 1 % (`scratch` runs: rear stop 351.6 / 347.5 N).

| quantity (E 35) | before | after | Δ | narrow carriage | Δ vs after |
|---|---|---|---|---|---|
| **String on the sliders** at the rear stop (2 Tp cos), N | 388.0 | 387.4 | −0.15 % | 348.8 | **−10.0 %** |
| on the sliders at full draw, N | 370.7 | 370.2 | −0.15 % | 333.7 | −9.9 % |
| **peak primary Tp** (sliders, rear stop), N/half | 203.3 | 203.0 | −0.12 % | 186.7 | −8.1 % |
| **peak cable Ts** (sliders, rear stop), N | 560.1 | 559.5 | −0.11 % | 518.2 | −7.4 % |
| nut at full draw (`points[-1]`), N | 333.9 | 331.1 | −0.83 % | = | |
| **nut at the latched x −183.135**, N | 331.1 | 328.3 | −0.83 % | = | |
| latched Tp / Ts, N | 178.5 / 498.3 | 177.3 / 495.2 | −0.65 / −0.61 % | = | |
| **nut at the hand-over, peak**, N (§5) | not computed | 329.6 | | = | |
| limb strain, rear stop on the sliders, % (bending / + membrane) | 0.812 / 0.819 | 0.812 / 0.819 | −0.04 % | 0.781 / 0.788 | −3.7 % |
| limb strain, full draw on the sliders, % | 0.793 | 0.793 | 0 | 0.763 | −3.8 % |
| limb strain, full draw on the nut (`draw_strain` row), % | 0.763 | 0.761 | −0.33 % | = | |
| hand force, peak over the travel, N | 92.4 | 92.2 | −0.13 % | 83.2 | −9.8 % |
| rear stop: midarm C / front slot N1 / rear slot N2, N | 564.5 / 419.1 / −167.5 | 563.7 / 418.5 / −167.3 | −0.15 % | 507.5 / 376.8 / −150.6 | −10.0 % |
| **rear pin** bending, loose / stiff (`rear_pin_bending_*`), MPa | 189.7 / 85.2 | 189.4 / 85.0 | −0.2 % | 170.5 / 76.6 | −10 % |
| carriage pin bending at the rear stop, MPa | 71.2 | 71.0 | −0.3 % | 64.0 | −9.9 % |
| **iglidur** worst flank, rear stop (per_slider, front 2x2), MPa | 18.35 | 18.32 | −0.15 % | 16.49 | −10.0 % |
| iglidur rear-stop flank (carriage_statics rows), MPa | 12.81 | 12.79 | −0.16 % | 11.51 | −10.0 % |
| **latch_contact force** F_string, N | 333.9 | **328.3** | **−1.68 %** | = | |
| latch: N nut-sear / N sear-trigger at latch, N | 533.7 / 193.4 | 524.8 / 190.1 | **−1.67 / −1.71 %** | = | |
| latch: trigger pull peak, N | 11.59 | 11.46 | **−1.12 %** | = | |
| latch: nut-sear Hertz, MPa (limit 3000) | 1414.4 | 1402.6 | −0.83 % | = | |
| latch: sear break, deg | 3.682 | 3.709 | +0.74 % | = | |
| stored energy, full draw on the nut, J | 15.237 | 15.108 | −0.84 % | = | |
| **energy at the shot** (nut-held, latched), J | 15.068 | 14.941 | −0.84 % | = | |
| bolt speed 154 / 250 / 400 gr, m/s | 50.32 / 41.22 / 33.28 | 50.16 / 41.09 / 33.16 | −0.31 / −0.33 / −0.35 % | = | |
| shot peaks 154 gr: Tp / Ts / axle, N | 668.4 / 1321.8 / 1740.7 | 663.8 / 1312.7 / 1728.6 | −0.69 % | = | |
| shot peaks 400 gr: Tp / Ts / axle, N | 264.7 / 542.8 / 710.8 | 268.4 / 547.3 / 716.8 | **+1.38** / +0.84 / +0.85 % | = | |
| dry fire: nock v / Tp / Ts / axle | 123.60 m/s / 861.9 / 1704.5 / 2230.5 N | 123.24 / 859.0 / 1698.9 / 2223.3 | −0.29 to −0.33 % | = | |

**Shot rows** (energy at the shot, bolt speeds, shot peaks, dry fire): the "after" column is the shot run with its
nut-held energy on the nut seat (`string_seat.shot_nut: "seat"`). The twin's `p2_pick` shot keeps BAL-04's nut kink
(decision 12), so its shot still shows the "before" column (15.068 J, 50.32 / 41.22 / 33.28 m/s). On the nut seat the
energy is 14.941 J (simulated), the same number the build reports as `summary['build']['seat']['nut']['latched']['dU_J']`.

**Twin samples:** the twin's per-sample values are still draw_force `points` (on the nut seat in p2_pick), so they
moved like the nut rows above (−0.83 %). For example the latched sample (pull-away end, x −182.863) went from 329.6 to
326.9 N. While cocking they are the nut-seat curve, not the sliders: 172.5 → 171.0 N at the end of the draw segment,
where the sliders give 191.1 N (+11.8 %). The rear-stop samples still carry no string or carriage values (outside the
`points` range), as before. §7 and decision 5 say why.

**Moved by more than 1 %:**
- latch_contact's force and its contact forces and trigger pull (−1.1 to −1.7 %). It now gets the nut-held force at
  the latched x, not the full-draw force.
- The 400 gr shot's Tp peak (+1.38 %), with the shot on the nut seat. Its peak is the stop peak after departure, and it
  does not scale with energy. The twin's shot keeps the before value (decision 12).
- STR-SIZE's static primary input (+9 %, §6).

Everything else moved under 1 %.

## 5. Hand-over to the nut

The nut catches the string at x −183.135. The carriage then moves forward by δ:
- The cord runs from the nut's edge (\|y\| 3.31) straight to each plate's outer edge (\|y\| 10.0). It never touches
  the plate's inner face.
- The limbs see the sliders state with the string shortened by that detour.
- The nut takes 2·Tp·sin α, α being the cord's turn at the nut edge.

Solved with draw_force at 15 values of δ (corner model). Script `scratch/seat/handover.py`; numbers recorded here.

| δ mm | 0 | 2 | 4 | 8 | 12 | 15 | 16 | release ≈ 16.5 |
|---|---|---|---|---|---|---|---|---|
| Tp, N | 193.5 | 188.7 | 185.4 | 181.5 | 179.4 | 178.3 | 178.0 | 177.9 |
| nut, N | 0 | 108.1 | 190.3 | 278.5 | 313.4 | 325.7 | 328.5 | **329.6** |
| sliders, N | 367.0 | 248.4 | 158.8 | 61.4 | 20.8 | 5.3 | 1.5 | 0 |

The nut's load rises monotonically to its latched value. The corner model and the arc model differ by 0.4 %, so the
peak is 329.6 N, against 328.3 N latched. **The nut never carries the sliders' higher force.** The transfer takes about
16.5 mm of forward carriage travel. latch_contact still switches holder in one frame (its own model), and the twin
shows that switch.

## 6. Margins

| margin | limit | after | margin | change |
|---|---|---|---|---|
| Nut / latch, peak string force (DESIGN_LOCK 2: at E 40, judged at full draw and at the rear stop) | ≤ 600 N (517 nominal) | rear stop on the sliders 387.4 × 40/35 = **442.8 N** (governs; full draw on the nut 331.1 × 40/35 = 378.4 N). Information: the nut itself peaks on the hand-over, 329.6 × 40/35 = 376.7 N | **157 N (26 %) to 600; 74 N (14 %) to 517** | was 381.6 (full-draw force only) |
| Latch nut-sear contact | 3000 MPa | 1402.6 | 1597 MPa | −0.83 % |
| Trigger pull | 15-45 N | 11.5 N (latch sim's model, `simulated`; TRIG-CHK1's 36-39 N are the governing pulls) | within the cap | −1.1 % |
| **Limbs**, full draw on the nut (DESIGN_LOCK 2, `draw_strain`) | 0.77 % | 0.761 % | 0.009 % | −0.33 % |
| **Limbs**, rear stop on the sliders (`draw_strain_rear_stop`, docs/established/TWIN-CHK.md: WARN above 0.77, FAIL above 1.5) | 1.5 % (WARN above 0.77) | 0.812 % (0.793 % at full draw on the sliders) | 0.688 % | unchanged, WARN as established |
| Rear pin bending, loose | 500 MPa | 189.4 | 311 MPa | −0.2 % |
| Carriage pin bending at the rear stop | 500 MPa | 71.0 | 429 MPa | −0.3 % |
| iglidur W300 worst flank, rear stop | 60 MPa static (30 target) | 18.32 | 41.7 MPa (11.7 to target) | −0.15 % |
| iglidur rear-stop cushion (carriage_statics flank row) | 60 MPa | 12.79 | 47.2 MPa | −0.16 % |
| Hand force | ≤ 120 N | 92.2 | 27.8 N | −0.13 % |
| **STR-SIZE static primary** at the hook notch (realised 2085 N) | creep ≤ 10 % of strand sum | **232.1 N** at E 40 (was 213): SF 9.77 → **8.98**, held 3.8 % → **4.2 %** of 5560 N | | **+9 %** load |
| STR-SIZE static primary at the nut groove | | 202.7 N at E 40: SF 10.3 | | |
| STR-SIZE static cable | | 639.4 N at E 40 (STR-SIZE used 640) | | 0 |
| STR-SIZE shot, 154 gr E 40 (target 2.5) | | loads follow the shot peaks (−0.69 %): primary SF 2.95 → 2.97, cable 3.10 → 3.12 | | |
| STR-SIZE dry fire at EA hi (target 1.5, DESIGN_LOCK 21) | | loads −0.33 %: primary 3.20 → 3.21, cable 2.56 → 2.57. At EA 1200: 1.33 / 1.08, unchanged within rounding | | |

**No margin fails.**

The limbs on the sliders (0.793 % at full draw, 0.812 % at the rear stop) are above 0.77 % on every cocking. That was
already the case and was audited as a WARN (TWIN-CHK). STR-SEAT does not change it. The narrow carriage seat brings
them to 0.763 % at full draw (under 0.77) and 0.781 % at the rear stop.

**Sensitivity (rule 2, one input at a time, `scratch/seat/sens.py`):**

| input | range | latched nut force | rear stop on sliders | verdict |
|---|---|---|---|---|
| served offset | 1.25 / 1.423 (1.336) | −0.07 / +0.07 % | −0.08 / +0.08 % | negligible, checked |
| nut width | 6.60 / 6.65 | −0.02 / +0.02 % | 0 | negligible, checked |
| the seat geometry itself (old Ø3 kinks → served seats) | | −0.83 % | −0.15 % | the table above |
| which plate edge the cord leaves (outer 10.0 vs inner 8.1) | | | −3.1 % | the CAD says outer (sharp edge); kept |
| narrow carriage gap 0.5 / 1.0 mm, edge R0.5 / R1.0 | | | 348.8 / 351.6 / 347.5 N | under 1 % between them |

## 7. Twin

- **Seat channel** in every sample: `string_seat` ("sliders", "nut" or null), `string_seat_width_mm` (20.0 / 6.625),
  `string_seat_edge_y_B`, `string_seat_kink_y_B`, `string_seat_kink_r_mm`, all labelled.
- **String drawing:** on the sliders, the centre run plus an arc of r 1.336 round each plate's outer edge. On the nut,
  an arc of r 1.836 round the R0.5 roll-out. The legs run to the cam tangent points of draw_force `points` at that
  string x.
- **Values are unchanged in kind:** every per-sample number is still draw_force / carriage_statics `points` at that
  string x (on the nut seat in p2_pick). On the sliders they are 0 % at brace to about 11 % low while cocking, and absent
  at the rear stop, as before. The sliders' own values are in the sims (`hook_points`, `overtravel_points`, the
  carriage_statics hook and rear-stop rows, slider_beam's paths) and in §4. Why they are not shown per sample:
  decision 5 and ideas.
- The hand-over appears where latch_contact switches holder: the seat channel goes from "sliders" to "nut", and the
  string's drawn turn moves in from the plates' edges to the nut's roll-out.
- In the viewer only `drawTube` changed (TWIN-UI4 owns the rest). It reads the sample's seat channel and keeps it on
  the primary tube (`tb.seat`, `mesh.userData.seat`). The shape it draws already carries the seat.
- Screenshots (`docs/strings/STR-SEAT/`, made by `seat_stills.py`, readouts in `seat_stills.json`):

| still | what it shows |
|---|---|
| `seat_1_cocking_on_sliders_plan.png` | cocking (u 0.40), the string on the plates' outer edges, seat sliders, 20 mm |
| `seat_2_near_full_draw_on_sliders_plan.png` | near full draw (u 0.46), seat sliders |
| `seat_3_handed_to_nut_plan.png` | just handed over (u 0.533), seat nut, 6.625 mm: the turn is at the nut's roll-out |
| `seat_4_resting_on_nut_plan.png` | carriage stowed forward (u 0.70), string resting on the nut |

At the rear-stop samples the viewer shows the string shape held from the last sample (translucent, amber), because
`points` stops at full draw. That is as before; ideas.

## 8. Seams and limits

- The rear-stop string x differs between latch_contact (−185.44, its own seat offset) and carriage_statics /
  draw_force (−186.32 = rear stop + carriage.hx). That is TRIG-13's open seat offset, and it is not changed here. The
  sims' rear stop on the sliders is 387.4 N.
- latch_contact's R14 convergence rule fails by **one bisection quantum** (0.000244 deg) at most string forces. Tried:
  326, 327.5, 329, 330, 331.09, 332.5, 335, 340 and 378 N fail; 328.33, 333.87 and 350 N pass.
  - The half-step run's latched pose differs slightly, and its break lands one lattice step later.
  - It passes on this build at 328.3 N, the force the physics asks for. The full-draw force on the nut seat (331.1 N)
    would show a FAIL.
  - It is fragile: a later small change of the string force can flip it. Not fixed here (no rule edit); in ideas.
- The cam groove offset (1.336 vs 1.5), the string mass and EA are STR-MODEL's. The shot family keeps BAL-04's nock
  kink and Ø3 pitch.
- `p2_pick_strbal` (the STR-03 / BAL-04 reproduction) has the same seats in its sims and keeps BAL-04's nut kink for
  its shot. Its STR-03 summary keys are solved on STR-03's own holders, so it still reproduces both to 1e-6 / 1e-3.

## Decisions

1. **The seat geometry is the served cord on the CAD's edges, in one module** (`core/string_seat.py`): sliders
   (10.0, r 1.336), nut (2.8125, r 1.836).
   - Alternatives: keep the Ø3 kinks; or the nut's face at 3.25 + 0.1236 (positions.py / shot_dynamics' rule).
   - Why: Gabriel asked for the served string (12-05), and the CAD reads give the edges. The change is under 1 %.
2. **The engine's preset runs keep their legacy holders.** draw_force, shot_dynamics and latch_contact defaults are
   bit-identical (checked). The seats enter through build definitions (`string_seat`).
   - Why: the presets are frozen reference rows with byte-identity tests, and the difference is under 1 %. The twin
     (p2_pick) is the Prototype 2 and gets the seats.
3. **Both p2_pick and p2_pick_strbal put their sims on the seats.** The STR-03 summary keys are solved separately on
   STR-03's holders, and both shots keep BAL-04's nut kink (decision 12).
   - Alternative: seats in p2_pick only. That breaks TWIN-1C's audited invariant "p2_pick differs from strbal only in
     the shot", and I may not edit that test.
   - Why: this keeps that invariant, keeps STR-03 / BAL-04 reproduced, and the STR-03 summary keys are the "before"
     column. Cost: one more draw_force solve per uncached build (about 11 s).
4. **latch_contact gets the nut-held force at the latched x (328.3 N), not the full-draw force.**
   - Why: at full draw the carriage holds the string, and the nut only ever holds it at the latched x. The hand-over
     never exceeds that value (§5).
   - Alternative: keep points[-1] (331.1 N on the nut seat). That is 0.8 % conservative and trips the one-quantum R14
     flake (§8). Stated plainly: the chosen value passes R14 by luck of the lattice, not by margin.
5. **The twin draws the seat but keeps its per-sample values on `points`.**
   - Tried first: switching the cocking samples to the sliders family (hook_points + overtravel_points). It works in
     the adapter, but `tests/test_twin_consistency.py` checks every draw_force and carriage_statics value against
     their `points` rows, and I may not edit that test.
   - The acceptance asks for the channel and the drawing, not the values, so the switch was beyond the task. It goes
     to ideas with the test change it needs.
   - The sliders' numbers are in the sims and in §4.
6. **The hand-over is computed, not added to latch_contact.**
   - Why: a corner model on draw_force (§5) answers the question "does the nut ever see more?". No. Changing the latch
     sim's holder logic is outside this task.
7. **CAR-W comparison seat:** nut face + 0.5 mm per side, R0.5 edge.
   - Alternatives: a sharp edge, which cuts the served cord; or a 1.0 mm gap (+0.8 %).
   - It is an assumption for the comparison, not CAR-W's design. CAR-W sets its own and drops it in through
     `sliders_edge_y_B`.
8. **STR-SIZE's files are not edited.** The static primary input it used (213 N at E 40) is on the nut kink; on the
   sliders it is 232 N, and its margins re-checked above still hold. STR-MODEL reads this handoff.
9. **The bolt sim's and positions.py's nut kinks are left.** They are a release-slack check and a STR-09 report, not
   the seat's loads (ideas).
10. **The seat channel and the seat drawing appear only on builds whose sims ran on the seats** (p2_pick,
    p2_pick_strbal: draw_force `points` solved on the nut seat, kink 2.8125 / r 1.836). The engine's frozen presets keep
    the legacy hook-pin drawing (y 5.352) and carry no seat channel (`CycleModel._on_seats`).
    - Why: their draw_force still bends the string at the legacy holders (decision 2), so a seat there would draw a
      geometry their numbers do not use. `tests/test_cycle_contract.py` checks exactly that drawing on the frozen preset.
    - Alternative: draw the seat on every build. Rejected: it broke that audited test and misstated the presets.
11. **The nut-limit row is judged on the lock's basis: the rear stop on the sliders, 442.8 N at E 40.**
    - Why: DESIGN_LOCK 2 judges the 600 N (517 nominal) string limit at full draw and at the rear stop. The rear stop
      loads the carriage, not the nut, but the lock's basis is kept as the conservative figure: 387.4 × 40/35 =
      442.8 N, margin 157 N (26 %) to 600 and 74 N (14 %) to 517. Pass.
    - Alternative: judge on the hand-over peak the nut actually sees (376.7 N). Kept as information only; changing the
      basis of a hard limit is Gabriel's call, and the lock's basis passes anyway.
12. **Both shots keep BAL-04's nut kink (3.5236); p2_pick no longer puts its shot on the nut seat.** (Rework after the
    merge run.)
    - Why: with `p2_pick` on the seat and `p2_pick_strbal` on BAL-04's kink, the two shots differed in energy (14.941 vs
      15.068 J). That broke TWIN-1C's audited test "p2_pick differs from strbal only in the cam" at merge, and I may not
      edit it. Putting strbal's shot on the seat too would break the BAL-04 reproduction (−0.84 % against 1e-3).
    - The seat's effect on the shot is −0.84 % energy and −0.3 % bolt speed, under the 1 % line of this task. It is
      stated in §4 and in the build's seat summary (nut-held dU 14.941 J). The before values are the higher loads, so
      the margins in §6 hold on either.
    - Alternative: a second shot run per build on the seat. Rejected: about a minute per uncached build for a change
      under 1 %. A definition can still ask for it with `shot_nut: "seat"`.
