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
- The nut never carries more than its latched load (328.3 N, 375 N at E 40, limit 600 N). The carriage never carries
  more than at the rear stop. No margin drops: nothing fails.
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
  origin), sliced at the string height z_C 18.8-19.8: rear face x_C -1.30 (-1.42 at the notch bottom z_C 18.8) from
  |y| 3.9 to 4.5, then a round to the side face at |y| 6.0 fitting **R1.5** within 0.04 mm (|y| 5.25 / 5.5 / 5.75: mesh
  -1.077 / -0.879 / -0.634, circle -1.099 / -0.918 / -0.629). Kink (4.5, 2.836) with the served offset 1.336. The rear
  face is vertical within 0.12 mm over z_C 18.8-19.8: the teeth do not hold the cord's height.
- **Nut**: `string_seat.seat("nut")` (|y| 3.3125, R0.5 -> kink (2.8125, 1.836)); latched seat x -183.135 (build), groove
  deepest point z 25.0831 (CAD, latch_contact); the r2.25 groove leaves the cord 0.914 mm of play; pivot (-185.9867,
  16.0), turn axis -y. Over-close at the rear stop from latch_contact's frames (4.631° for p2_pick).
- **Served cord**: STR-SIZE's offset 1.336 (band 1.25-1.423).

Per pose (carriage centre-run x = rear pin + hx): contact set, the 3D half path (exact arcs, centre run level, straight
in z to the cam track z 25.51), tension Tp from draw_force (carriage kink at the carriage x with the string shortened
by the detour dL over the nut, STR-SEAT's model; or the nut kink when the teeth have left), force on each support
Tp (t_out - t_in) per half, the nut's torque about its pivot (+ = pushing it open, the sear holds it). The transitions
(nut touch, nut on sear, teeth release) are solved exactly and are poses of the table.

**Table (as-built teeth, E 35, step 0.25 mm; d = carriage x - latched x):**

| d mm | phase | Tp N | teeth N | nut N | nut share | nut torque N.mm | strain % |
|---|---|---|---|---|---|---|---|
| -3.19 (rear stop) | teeth | 190.63 | 358.47 | 0 | 0 | 0 | 0.789 |
| -0.74 | nut touches (turning, 4.63° -> 0) | 183.9 | 343.9 | 0 | 0 | 0 | 0.771 |
| 0 | nut on the sear | 182.0 | ~341 | 0 | 0 | 0 | 0.767 |
| 0.31 | teeth + nut | 181.33 | 274.92 | 63.37 | 0.19 | 573.5 | 0.765 |
| 1.06 | teeth + nut | 180.04 | 162.38 | 173.04 | 0.52 | 1569.6 | 0.762 |
| 2.06 | teeth + nut | 178.99 | 81.77 | 251.17 | 0.75 | 2279.2 | 0.759 |
| 3.06 | teeth + nut | 178.33 | 41.54 | 289.73 | 0.88 | 2629.5 | 0.758 |
| 4.06 | teeth + nut | 177.88 | 19.53 | 310.48 | 0.94 | 2818.0 | 0.758 |
| 5.56 | teeth + nut | 177.40 | 1.68 | 326.83 | 0.995 | 2966.5 | 0.758 |
| 5.81 (teeth release) | nut | 177.34 | 0 | **328.33** | 1 | **2980.2** | 0.758 |

Full tables: `audit_out/str_hand/sweep_teeth_{0.5,0.25}.json`, `sweep_sliders_0.5.json`, `compare.txt`, `sens.json`.
The nut's vertical force stays under 1.1 N; the cord rides at most 0.06 mm up the groove (z 25.144 at d 0.06).

## 3. Converged and cross-checked

- **Pose step**: each pose is solved exactly (no step in the physics). The table the twin and latch_contact interpolate:
  0.5 mm vs 0.25 mm differ by at most 3.3 N in the support forces (1.0 % of 328 N), 0.035 N in Tp, 30 N.mm in torque;
  the build uses 0.25 mm (interpolation error about 4x smaller, under 1 N).
- **Contact tolerance** 1e-9 vs 1e-6 rad: identical to 0.01 N and 0.001 mm. Groove fixed point to 1e-11 rad.
- **End points**: latched end 328.33 N, Tp 177.34 N = STR-SEAT's established nut-held force at the latched x (328.3 N);
  torque 2980.2 N.mm vs latch_contact's cad_seat 328.33 x 9.0831 = 2982.3 N.mm (0.07 %, the 1.1 N vertical part and
  the contact point on the groove). Rear-stop start = draw_force's teeth state (same solver).
- **STR-SEAT section 5 reproduced** with the model on STR-SEAT's seat (|y| 10 sharp edge): Tp within 0.4 N at every d
  (193.52 / 188.65 / 185.25 / 181.20 / 178.99 / 177.88 / 177.57 vs 193.5 / 188.7 / 185.4 / 181.5 / 179.4 / 178.3 /
  178.0); nut force within 2-8 N mid-transfer (exact arcs vs section 5's corner model); release at d 16.81 vs 16.5 mm,
  328.33 vs 329.6 N (section 5: corner vs arc differ 0.4 %).
- **Force continuity**: `tests/test_string_handover.py` on a self-consistent synthetic tension: no step at any contact
  change, teeth + nut force = 2 Tp x leg direction exactly.

**Sensitivity (rule 2, one input at a time; nut force at d 1.0 mm, transfer length):**

| input | range | nut at d 1.0 | transfer | verdict |
|---|---|---|---|---|
| base | | 165.67 N | 5.774 mm | |
| teeth round | R1.25 / R1.75 | 154.69 / 177.25 (-6.6 / +7.0 %) | 5.975 / 5.573 | moves the curve; no margin (end points unchanged) |
| teeth edge |y| | 5.9 / 6.1 | 171.74 / 159.92 (+3.7 / -3.5 %) | 5.529 / 6.019 | same |
| served offset | 1.25 / 1.423 | 166.88 / 164.48 (+0.7 / -0.7 %) | 5.632 / 5.917 | negligible, checked |
| groove play | 0 / 0.914 | 165.67 (torque -0.07 %) | same | negligible, checked |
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

TWIN_CHECK_RESULTS

## 6. Margins, before / after

| margin | limit | before | after | note |
|---|---|---|---|---|
| Nut / latch peak string force (E 40) | <= 600 N (517 nominal) | nut peak on hand-over 329.6 x 40/35 = 376.7 N | **375.2 N** (= latched; never above it) | -0.4 %; rear stop on the carriage still governs DESIGN_LOCK's 600 N row (442.8 N, unchanged in the build) |
| Nut string torque (opening, held by the sear) | latch checks at 328.3 N | 2982 N.mm (cad_seat) | peak 2980.2 N.mm at latched; 0 while the nut turns onto the sear | latch / sear checks unchanged |
| Carriage (teeth) peak | pins, iglidur sized at the rear stop | 387.4 N (sliders seat, build) | 358.47 N on the teeth as built; the hand-over only lowers it | build keeps 387.4 (conservative, +8 %) |
| Limb strain while cocking (Gabriel's accepted peak <= 0.81 %) | WARN above 0.77, FAIL 1.5 | 0.812 % rear stop (sliders) | 0.789 % rear stop on the teeth; hand-over 0.771 -> 0.758 % | under today's 0.81 % |
| Limb strain latched (0.77 %) | 0.77 % | 0.761 % (full draw on the nut) | 0.758 % at the latched x | margin 0.012 % |
| String static primary (STR-SIZE) | SF | 232.1 N at E 40 (sliders), 202.7 N at the nut | teeth 217.9 N at E 40 (Tp max, rear stop); nut 202.7 N | SF up on the teeth |
| Nut vertical / sideways load | | not modelled | <= 1.1 N up; y cancels | negligible |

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
4. **The teeth do not hold the cord's height** (vertical rear face in the mesh): the cord runs straight in z from the
   groove to the cam track, and sits in the groove's 0.914 mm play where the groove's normal is along its force.
   Alternative (first draft): cord pinned at the carriage seat z 25.5 at the teeth: it put up to 65 N vertically on
   the nut and a 20 N step at the teeth release, from a constraint the CAD does not have.
5. **The nut's return spring carries 0 N** while the cord pushes it from its over-closed angle onto the sear (no spring
   torque in the latch spec; assumed). The nut takes load only on the sear.
6. **The twin draws the draw phase on the teeth too** (smooth layer, `HANDOVER_PHASES` + "draw"), so the carriage seat
   does not change at the draw -> latch boundary (a |y| 10 -> 6 switch there would be a jump). The draw's forces stay
   draw_force's.
7. **Table step 0.25 mm** (interpolation under 1 N); poses themselves exact.

## Tests run

- `python -m pytest tests/test_line_endings.py tests/test_string_handover.py tests/test_string_seat.py`: pass.
- TESTS_TWIN
