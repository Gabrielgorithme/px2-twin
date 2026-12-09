# STR-HAND: the string's hand-over from the carriage teeth to the nut, one continuous contact phase

Frame B, mm, N. Build `p2_pick` (E 35 GPa as built; E 40 values scaled x40/35 as STR-SEAT did). No pictures: every
check is a number.

## Plain summary (for Gabriel)

- You were right: the hand-over is not a switch. On the new carriage it goes in four steps as the carriage comes
  forward from the rear stop: (1) only the teeth hold the string; (2) the nut, which closed a little too far (4.6°),
  meets the string and is pushed open by it onto the sear, carrying nothing (0.69 mm of carriage travel); (3) the nut
  holds the middle of the string while the teeth still hold its outer parts: the string runs from the nut's edge
  diagonally out to the teeth's rounded corners, and the nut's share climbs from 0 to 100 % over **5.8 mm** of carriage
  travel; (4) the teeth leave the string and the nut holds it all (328.3 N).
- The nut never carries more than its latched load (328.3 N, 375 N at E 40, limit 600 N). While the teeth still hold
  the string's outer parts, the string climbs 0.4 mm from the nut's groove up to the teeth's notch, which pushes the
  nut up by up to 78 N early in the transfer (it helps hold the nut shut; the total force stays below the latched one).
  The carriage never carries more than at the rear stop. No margin fails.
- On the new teeth (cord leaves at |y| 6, R1.5 round, read from the CAD export) the transfer is 3x shorter than STR-SEAT's
  estimate on the old |y| 10 slider edge (16.5 mm), and the rear-stop load on the teeth is 358.5 N, not 387.4 N.
- The twin now draws the string from this model, on the teeth from the start of cocking, and shows per sample which
  parts touch it and the force on each.
- One thing for later (not done here, it touches the whole draw): the draw simulation still puts the string on the old
  |y| 10 edge while cocking. That is conservative (+8 % rear-stop force). Moving it onto the teeth is listed in ideas.

## 1. Functions and numbers (rule 8a, before the work)

| what uses the holder | where | before STR-HAND |
|---|---|---|
| latch_contact holder | `sims/latch_contact/sim.py` `_LatchSim.relax` | 2D string point; holder switches slider -> nut in one frame when its point touches the nut (sample 127 in the twin, 5 frames before the CAD contact) |
| draw_force hand-over | STR-SEAT `scratch/seat/handover.py` (not committed) | corner model, |y| 10 sharp slider edge, nut 0 -> 329.6 N over 16.5 mm (STR-SEAT section 5) |
| seat function | `core/string_seat.py` `seat_for`, `seat_at_rear_pin` | sliders or nut by phase/holder, no mixed state |
| twin seat channel and drawing | `core/cycle_adapters.py` `_sm_handover` (TWIN-SNAP) | taut cord over both kink arcs, sliders at |y| 10; `string_seat*` scalars; no forces in the hand-over |
| latch / nut checks | latch_contact checks, `f_string_N` = 328.3 N latched (build) | unchanged by the hand-over |

## 2. The model: `px2_twin/core/string_handover.py`

Geometry (labels: from CAD; assumed where stated):
- **Teeth as built**: TWIN-EXP2's mesh set `px2_2026-12-07_final`, PlateSliderV3/_M in the carriage frame (rear pin
  origin), sliced at the string height: rear face x_C -1.30 at z_C 19.5 from |y| 3.9 to 4.5, then a round to the side
  face at |y| 6.0 fitting **R1.5** within 0.04 mm (|y| 5.25 / 5.5 / 5.75: mesh -1.077 / -0.879 / -0.634, circle
  -1.099 / -0.918 / -0.629). Kink (4.5, 2.836) with the served offset 1.336. In x-z the face is a concave notch
  (|y| 4.45: x_C -2.785 / -1.777 / -1.366 / -1.289 / -1.327 / -1.563 / -1.818 at z_C 18.0 / 18.3 / 18.9 / 19.2 / 19.8 /
  21.0 / 21.6): it holds the cord at the carriage seat z (zs 25.5, B).
- **Nut**: `string_seat.seat("nut")` (|y| 3.3125, R0.5 -> kink (2.8125, 1.836)); latched seat x -183.135 (build), groove
  deepest point z 25.0831 (CAD, latch_contact); the r2.25 groove leaves the cord 0.914 mm of play; pivot (-185.9867,
  16.0), turn axis -y. Over-close at the rear stop from latch_contact's frames (4.631° for p2_pick).
- **Served cord**: STR-SIZE's offset 1.336 (band 1.25-1.423).

Per pose (carriage centre-run x = rear pin + hx): contact set, the 3D half path (exact arcs; centre run level in the
nut groove; climbing to the teeth notch z on the straight between nut and teeth; then straight to the cam track z
25.51), tension Tp from draw_force (carriage kink at the carriage x with the string shortened
by the detour dL over the nut, STR-SEAT's model; or the nut kink when the teeth have left), force on each support
Tp (t_out - t_in) per half, the nut's torque about its pivot (+ = pushing it open, the sear holds it). The transitions
(nut touch, nut on sear, teeth release) are solved exactly and are poses of the table.

**Table (as-built teeth, E 35, exact poses; d = carriage x - latched x; `audit_out/str_hand/final_rows.json`):**

| d mm | phase | Tp N | teeth N (x) | nut N (x) | nut N (z, up) | nut share | nut torque N.mm | strain % |
|---|---|---|---|---|---|---|---|---|
| -3.185 (rear stop) | teeth | 190.63 | 358.47 | 0 | 0 | 0 | 0 | 0.789 |
| -0.743 | nut touches, turning 4.63° -> 0 onto the sear | 184.01 | 344.14 | 0 | 0 | 0 | 0 | 0.772 |
| 0 | nut on the sear | 182.07 | 339.93 | 0 | 0 | 0 | 0 | 0.767 |
| 0.31 | teeth + nut | 181.45 | 277.57 | 60.99 | 78.26 | 0.18 | 330.8 | 0.765 |
| 1.06 | teeth + nut | 180.13 | 165.46 | 170.16 | 60.01 | 0.51 | 1374.4 | 0.762 |
| 2.06 | teeth + nut | 179.06 | 84.02 | 249.07 | 44.25 | 0.75 | 2136.1 | 0.760 |
| 3.06 | teeth + nut | 178.39 | 43.07 | 288.31 | 34.58 | 0.87 | 2520.1 | 0.758 |
| 4.06 | teeth + nut | 177.92 | 20.60 | 309.50 | 28.23 | 0.94 | 2730.7 | 0.758 |
| 5.774 (teeth release) | teeth + nut -> nut | 177.37 | 0.60 | 327.79 | 21.37 | 0.998 | 2916.5 | 0.758 |
| after release (latched) | nut | 177.34 | 0 | **328.33** | 1.1 | 1 | **2980.2** | 0.758 |

The vertical force on the nut comes from the cord climbing from the groove (z 25.08) to the teeth notch (z 25.5) on
the short straight between them; it is largest when that straight is shortest (start of the transfer) and drops from
21 N to 1.1 N when the teeth leave the cord (contact lost in plan and height together). It points up and lowers the
nut's opening torque. The resultant on the nut stays below the latched 328.3 N at every pose (99 N at d 0.31).
Coarser sweeps: `audit_out/str_hand/sweep_teeth_{0.5,0.25}.json`, `sweep_sliders_0.5.json` (first z model, straight
to the cam: same x forces within 3 %), `compare.txt`, `sens.json`.

## 3. Converged and cross-checked

- **Pose step**: each pose is solved exactly (no step in the physics). The table the twin and latch_contact interpolate:
  0.5 mm vs 0.25 mm differ by at most 3.3 N in the support forces (1.0 % of 328 N), 0.035 N in Tp, 30 N.mm in torque;
  the build uses 0.25 mm (interpolation error about 4x smaller, under 1 N).
- **Contact tolerance** 1e-9 vs 1e-6 rad: identical to 0.01 N and 0.001 mm. Groove fixed point to 1e-11 rad.
- **End points**: latched end 328.33 N, Tp 177.34 N = STR-SEAT's established nut-held force at the latched x (328.3 N);
  torque 2980.2 N.mm vs latch_contact's cad_seat 328.33 x 9.0831 = 2982.3 N.mm (0.07 %, the 1.1 N vertical part and
  the contact point on the groove). Rear-stop start = draw_force's teeth state (same solver). Transitions solved
  exactly: nut touch d -0.743, on the sear d 0, teeth release d 5.774 mm.
- **STR-SEAT section 5 reproduced** with the model on STR-SEAT's seat (|y| 10 sharp edge): Tp within 0.4 N at every d
  (193.52 / 188.65 / 185.25 / 181.20 / 178.99 / 177.88 / 177.57 vs 193.5 / 188.7 / 185.4 / 181.5 / 179.4 / 178.3 /
  178.0); nut force within 2-8 N mid-transfer (exact arcs vs section 5's corner model); release at d 16.81 vs 16.5 mm,
  328.33 vs 329.6 N (section 5: corner vs arc differ 0.4 %).
- **Force continuity**: `tests/test_string_handover.py` on a self-consistent synthetic tension: no step at any contact
  change, teeth + nut force = 2 Tp x leg direction exactly.

**Sensitivity (rule 2, one input at a time; nut force at d 1.0 mm, transfer length; teeth / offset / tolerance rows
run with the first z model, which gives the same x forces within 3 %):**

| input | range | nut at d 1.0 | transfer | verdict |
|---|---|---|---|---|
| base | | 165.67 N | 5.774 mm | |
| teeth round | R1.25 / R1.75 | 154.69 / 177.25 (-6.6 / +7.0 %) | 5.975 / 5.573 | moves the curve; no margin (end points unchanged) |
| teeth edge |y| | 5.9 / 6.1 | 171.74 / 159.92 (+3.7 / -3.5 %) | 5.529 / 6.019 | same |
| served offset | 1.25 / 1.423 | 166.88 / 164.48 (+0.7 / -0.7 %) | 5.632 / 5.917 | negligible, checked |
| groove ride-up (cord free in the r2.25 groove's 0.914 play vs held at its bottom) | ride / bottom | 173.69 vs 170.16 N at d 1.06 (+2.1 %), 71.0 vs 61.0 at d 0.31; torque 1510.8 vs 1374.4 | same | mid-transfer only, below the latched values; held at the bottom (Decision 8) |
| contact tolerance | 1e-6 / 1e-9 | 0 | 0 | negligible, checked |
| seat x (design hx -2.8 vs mesh rear face -2.636) | | 0 (shifts the whole stroke 0.16 mm) | 0 | negligible, checked |

## 4. One model, used by

- `latch_contact`: `attach_handover(out, table, hx)` puts on every frame `handover_phase`, `contact_set`,
  `string_Tp_N`, `F_carriage_string_N`, `F_nut_string_N`, `nut_string_torque_Nmm`, and the table on the output
  (`handover`); the build (`twin/build.py`, BUILD_VERSION 1.6.0) makes the table after latch_contact (nut over-close
  from its frames). Its `holder` stays its own 2D contact flag (tests/test_cycle_contract.py pins it); loads come from
  the model.
- seat function: `string_seat.contact_set_at(table, carriage_x)`.
- twin (smooth answer, `cycle_smooth.VERSION` 1.2.0): `_sm_handover` draws `string_handover.drawn_half` on the sample's
  carriage and nut poses (teeth as built), in draw, latch, stow and trigger_pull; channel scalars `string_contact_set`,
  `string_handover_phase`, `string_Tp_N`, `string_on_carriage_N`, `string_on_nut_N`, `nut_string_torque_Nmm` from the
  table (forward stroke; latched in stow and trigger_pull).

## 5. Twin motion check (tools/twin_motion_check.py, 250 gr, mesh px2_2026-12-07_final)

`PYTHONPATH=. python tools/twin_motion_check.py --mesh px2_2026-12-07_final` (smooth answer, 250 gr, EA 300 kN):

```
--- before (main: TWIN-SNAP's drawing, |y| 10 carriage seat)
jumps at stage changes: 0
hand-over check draw.draw (sample 91) -> stow.tilt (sample 187): 97 samples; fail 0
  worst contact step: sample 132 latch.pull_away: drawn 0.621 mm vs theory 0.414 mm
  smallest gap to a seat mesh: sample 135 latch.pull_away: nut -0.0402 mm
  worst deviation: sample 91 draw.draw: 0.183 mm
  hand-over sliders -> nut: theory at 132; drawn at 132
--- after (this branch: string_handover on the teeth as built)
jumps at stage changes: 0; inside a segment: 1 (release.release trigger 11.59 mm, TWIN-SMOOTH's sear break, unchanged)
hand-over check draw.draw (sample 91) -> stow.tilt (sample 187): 97 samples; fail 0 (jump 0, penetration 0, deviation 0)
  worst contact step: sample 132 latch.pull_away: drawn 0.621 mm vs theory 0.414 mm
  smallest gap to a seat mesh: sample 132 latch.pull_away: sliders -0.0151 mm at [-182.99, -3.707, 25.114]
  worst deviation: sample 91 draw.draw: 0.183 mm
  hand-over sliders -> nut: theory at 132; drawn at 132
```

Margins to the checker's thresholds (unchanged): step excess 0.207 / 0.5 mm, gap -0.015 / -0.10 mm (was -0.040),
deviation 0.183 / 0.25 mm. Two intermediate runs failed and drove Decisions 4 and 8 (cord 0.25 mm in the teeth notch's
lower lip with a straight-z cord; cord 0.304 mm off the groove's rest point with the ride-up model).

The channel (smooth answer) per sample, `audit_out/str_hand/channel_rows.txt`: rear stop (sample 120) teeth 358.5 N;
sample 132 (d 0.34) contact nut+carriage, teeth 272.3 N, nut 66.1 N, torque 380 N.mm; 133-137 nut 177.7 -> 313.2 N;
138 on, stow and trigger_pull: nut 328.3 N, 2979 N.mm. The nut-turning step (d -0.74 to 0, no load) does not show in
the twin's samples: the twin poses the nut from latch_contact, whose 2D string point leads the carriage seat by 0.88 mm
(TWIN-SNAP), so its nut is already on the sear when the drawn cord arrives; the drawing follows those poses.

The checker's one change: `SEAT_ALIAS = {"teeth": "sliders"}` (the twin names the carriage seat after the CAR-W teeth;
same part, PlateSlider). Thresholds and theory unchanged.

## 6. Margins, before / after

| margin | limit | before | after | note |
|---|---|---|---|---|
| Nut / latch peak string force (E 40) | <= 600 N (517 nominal) | nut peak on hand-over 329.6 x 40/35 = 376.7 N | **375.2 N** (= latched; never above it) | -0.4 %; rear stop on the carriage still governs DESIGN_LOCK's 600 N row (442.8 N, unchanged in the build) |
| Nut string torque (opening, held by the sear) | latch checks at 328.3 N | 2982 N.mm (cad_seat) | peak 2980.2 N.mm at latched; 0 while the nut turns onto the sear | latch / sear checks unchanged |
| Carriage (teeth) peak | pins, iglidur sized at the rear stop | 387.4 N (sliders seat, build) | 358.47 N on the teeth as built; the hand-over only lowers it | build keeps 387.4 (conservative, +8 %) |
| Limb strain while cocking (Gabriel's accepted peak <= 0.81 %) | WARN above 0.77, FAIL 1.5 | 0.812 % rear stop (sliders) | 0.789 % rear stop on the teeth; hand-over 0.771 -> 0.758 % | under today's 0.81 % |
| Limb strain latched (0.77 %) | 0.77 % | 0.761 % (full draw on the nut) | 0.758 % at the latched x | margin 0.012 % |
| String static primary (STR-SIZE) | SF | 232.1 N at E 40 (sliders), 202.7 N at the nut | teeth 217.9 N at E 40 (Tp max, rear stop); nut 202.7 N | SF up on the teeth |
| Nut vertical / sideways load | | not modelled | up to 78.3 N up at d 0.31 (resultant 99 N), 21 N at the teeth release, 1.1 N latched; y cancels | lowers the opening torque; resultant below the latched 328.3 N at every pose |

No margin fails. Nothing to escalate.

## Decisions

1. **One model in core (`string_handover`), the sims call it**, instead of a hand-over inside latch_contact's 2D relax
   loop. latch_contact is a 2D side-view sim with one string point: it cannot hold "nut in the middle, teeth outside".
   Alternative: a 3D string inside latch_contact (rewrites an audited 3400-line sim). Chosen: least disturbance.
2. **latch_contact's `holder` field is kept** as its own contact flag; the model's contact set and loads are added next
   to it. Alternative: overwrite `holder` from the model (breaks `tests/test_cycle_contract.py`'s pinned counts, which
   rule 6 forbids editing).
3. **Teeth as built from the CAD mesh (|y| 6.0, R1.5)** for the hand-over and the twin drawing; the build's draw
   (draw_force hook draw, rear stop) stays on STR-SEAT's |y| 10 seat. Alternatives: move the whole build onto the
   teeth (changes every draw-phase number, `test_pick_differs_from_strbal_only_in_the_shot`, `test_string_seat`; its
   own task), or run the hand-over on |y| 10 (not the as-built geometry). The |y| 10 draw is conservative (+8 % at the
   rear stop). The model reproduces section 5 when given that seat.
4. **The teeth's notch holds the cord's height; the cord climbs from the nut groove to it** on the straight between
   them, and sits in the groove's 0.914 mm play where the groove's normal is along its force. A first version let the
   cord run straight in z from the groove to the cam (I had sliced the teeth only over z_C 18.8-19.8, where the face
   looks vertical); the twin check found the cord 0.25 mm inside the notch's lower lip at sample 132, and slices over
   z_C 17.7-21.6 show a concave notch (bottom x_C -1.29 at z_C 19.3-19.5, lower lip -2.785 at z_C 18.0). The climb puts
   an upward force on the nut while the teeth still wrap the cord (it lowers the opening torque) and drops to the
   cam-slope value when they leave.
5. **The nut's return spring carries 0 N** while the cord pushes it from its over-closed angle onto the sear (no spring
   torque in the latch spec; assumed). The nut takes load only on the sear.
6. **The twin draws the draw phase on the teeth too** (smooth layer, `HANDOVER_PHASES` + "draw"), so the carriage seat
   does not change at the draw -> latch boundary (a |y| 10 -> 6 switch there would be a jump). The draw's forces stay
   draw_force's.
7. **Table step 0.25 mm** (interpolation under 1 N); poses themselves exact.
8. **The cord is held at the nut groove's bottom**, not free to ride up its 0.914 mm play. The ride-up model (groove
   normal along the cord's force, frictionless) lifts the cord up to 0.36 mm while the nut carries little, which put
   the drawn cord 0.304 mm from the CAD rest point at sample 132 (limit 0.25). A served cord's bending stiffness spreads
   a 1 mm climb, friction holds it, and the load effect is mid-transfer only (+2 % nut force at d 1.06, below the
   latched values). Kept as `GROOVE_RIDE` for the sensitivity.

## Tests run

- `python -m pytest tests/test_line_endings.py tests/test_string_handover.py tests/test_string_seat.py
  tests/test_twin_motion_check.py`: 25 passed.
- `tools/twin_motion_check.py` (section 5): exit 0.
- Not run here (heavy, the merge suite runs them): `px2_twin/twin/test_build.py`, the latch_contact package tests,
  `tests/test_cycle_contract.py`, `px2_twin/web/3d/test_motion.py`. latch_contact's run is unchanged (new optional
  fields only); the build adds the table after it.
