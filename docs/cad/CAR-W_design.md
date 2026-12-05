# CAR-W design: carriage string seats next to the nut (for CAD-CARW to draw)

Study: `docs/carriage/CAR-W/` (`car_w_study.py` → `car_w_metrics.json`, figure `car_w_design.png`; FE `tooth_fe3d.py`,
`lane_fe.py`, `midplate_bridge_fe.py`, load `bridge_load.py`, screw joint `spacer_joint.py`). Handoff and checks: `docs/handoffs/CAR-W.md`.
Labels: CAD = read from the 2026-12-04 export (`data/meshes/px2_2026-12-04/px2.glb`) and CAD-11's C points; design =
chosen here. No SolidWorks was touched.

## Frames
- **C (carriage):** x forward, z up, origin on the rear pin axis, carriage upright (on the straight stroke, z_B = z_C + 6.0).
  CAD-11 points in C: rear pin (0, 0), front pin (20.0, 11.0), closer stub (5.3225, 11.0), M3 hole (5.6361, 23.5916).
- **y** is |y_B|. Everything below is drawn on `PlateSliderV3` (+y); `PlateSliderV3_M` (−y) is its mirror.
  Today the plate is 1.90 thick at |y| 8.10–10.00.

## What changes, part by part

| part | change |
|---|---|
| `PlateSliderV3` and `_M` | one part from **6.10 mm stock, \|y\| 3.90–10.00**: the old 1.90 plate ("lane", \|y\| 8.10–10.00) plus a **head** (\|y\| 3.90–8.10) above the string window and a **tooth** (\|y\| 3.90–5.90) under the head that the string wraps |
| `SliderSpacer` | narrowed: \|y\| ≤ 3.90 instead of ≤ 8.10 (7.80 wide instead of 16.20); same x-z outline; its hole becomes Ø2.7 at the new screw position (section 2a) |
| screw head–spacer–head | **M3x20 countersunk replaced by M2.5x16 ISO 4762 class 12.9** in a counterbore (section 2a, decision D5): no M3 head fits the 5.69 mm band above the string window |
| `SliderBody_MidPlateV2` and mirror | tuck-in groove needed for stowing (section 5): **draw only after the bridge follow-up** |
| `FrontSpacer` (both) | tuck-in pocket for the lane's new front corner (section 5) |
| everything else | unchanged: pins, bores, sliders, closer rod and bushings, slots, MidPlate2, nut, BoltGuide |

## 1. Lane (|y| 8.10–10.00, 1.90 thick): today's plate outline with three edits
Sketch on the plate's existing face sketch (edit the originating sketch, DESIGN_LOCK §6). Full outline, simplified to
0.15 mm, in `car_w_metrics.json → outlines_C.lane_after` (C, mm).
1. **String-leg window**, through the lane: z_C 17.60 to 21.20, open to the rear (it replaces the old notch mouth),
   closed at the front by the **post**, rear face x_C 12.50, **R1.8** at both front corners. The cord (Ø2.67, max 2.85)
   centred at z_C 19.389 clears the window by 0.364 (bottom) and 0.386 (top).
2. **Front-top extension** to keep the lane strong around the window (52.5 mm² added): new upper-front edge through
   C points (5.53, 26.89) → (12.00, 26.89) → (14.00, 26.20) → (18.40, 17.00), joining the old front edge;
   the old top edge from the rear up to (5.53, 26.89) is unchanged.
3. **MidPlate2 relief (the CAD-GAB2 rub, 0.47 mm):** the lane's lower-rear edge (bar edge and its R1.0 blend into the
   rear boss) is offset **0.50 mm** from MidPlate2's 60° face and R3.5 recess as they stand with the rear pin at the
   stop (B x −183.52). It removes 4.43 mm². Wall left around the Ø5 rear bore: **2.22 mm** (≥ 2.0).
   Points in `outlines_C.lane_after` between (−4.72, −0.49) and (−0.92, 4.69).

## 2. Head (|y| 3.90–8.10, 4.20 thick, one piece with the lane)
- x-z outline: the old plate's outline **above z_C 21.20**, from the rear hook (−4.29, 22.93) over the top to
  x_C 9.45, closed by the straight underside z_C 21.20 (`outlines_C.head_outer_xz`).
- Underside z_C 21.20 = window top: the head sits over the string window, the string passes under it.
- The screw hole is in section 2a (it replaces CAD-11's M3 hole at (5.636, 23.592) and its countersink).

## 2a. Head–spacer–head screw (replaces the M3x20 countersunk)
Why: the hole sits between the window ceiling (z_C 21.2) and the top edge (26.89): a 5.69 mm band. The CAD's
countersink (Ø6.0 at the outer face of `PlateSliderV3_M`, 1.5 deep) breaks into the window and through the top edge
(wall −0.20), and no M3 head (Ø ≥ 5.5) fits flush or counterbored. A head standing proud of the outer face is not
possible either: in the stow swing the outer face passes 0.06 mm from IgliCoating and OutPlateV2 starts 0.5 outboard
(`spacer_joint_metrics.json → options_fit`).
- **Screw: M2.5x16 ISO 4762 socket head cap screw, class 12.9.** Thread and head oiled at assembly; **0.57 N·m**.
- **Axis at C (6.00, 24.00)**, along y (0.36 forward of CAD-11's M3; reason in the handoff, D5).
- `PlateSliderV3_M`: **Ø2.7 through**, and a **Ø4.8 counterbore 2.6 deep** from its outer face (|y| 10.0 → floor at
  |y| 7.40). The head's top sits at |y| 9.90, 0.10 below the face. Walls left by the counterbore: 0.40 to the window
  ceiling and 0.49 to the top edge in the lane (|y| 8.1–10); ≥ 0.33 to the head's sloping top edge in |y| 7.4–8.1.
  The head bears on the floor ring (Ø3.1–4.18), which is 0.64 from the nearest edge. Below the floor the Ø2.7 hole
  leaves ≥ 1.38.
- `SliderSpacer`: hole **Ø2.7** at the same x-z (walls ≥ 1.17; the head's bearing ring lies 0.43 inside its outline).
- `PlateSliderV3`: **M2.5 tapped through** (tap drill Ø2.05). Engagement 4.7 mm; the screw tip stops at |y| 8.6, inside
  the part.
- The counterbore floor corner may be sharp (it carries the head, not the plate's load path).

## 3. Tooth (|y| 3.90–5.90, 2.00 thick, hangs from the head)
- x-z: from the seat channel to **x_C 4.00** (front face), z_C **17.60** (bottom) to 21.20 (head underside).
  Bottom z_C 17.60 = 0.60 above the body top (z_B 23.0) over the whole upright stroke.
- **Seat channel** (where the cord sits, cut through the tooth and head along y): CAD-11's channel (R1.5 stadium along
  its axis, upper centre (−3.0253, 20.7268)) with the **lower arc centre raised along that axis to the CAD-09
  no-sliding seat, (−2.7851, 19.3888)**. Lower arc bottom z_C 17.889. The channel wall at cord height is x_C −1.285.
  `outlines_C.head_inner_xz` has the result.
- **String turning round: vertical R1.5** on the tooth's outer-rear edge, axis along z, centre **x_C 0.215, |y| 4.40**
  (tangent to the channel wall x_C −1.285 and to the outer face |y| 5.90). This is where each string leg leaves the
  carriage towards its cam: **|y| 4.40 instead of 10.00 today**.
- **Root fillets** (design-intent, they carry the strength numbers):
  - **R1.0** between the tooth's outer face, the R1.5 round and the channel wall on one side and the head underside
    (z_C 21.20) on the other (a floor fillet seen from the outer side). The served cord clears it by 0.21 mm at its largest
    diameter (2.85) where it wraps the round, and the head underside by 0.39: keep R1.0, not larger.
  - **R1.1** between the tooth's front face (x_C 4.00) and the head underside (x-z profile corner).
- Edge breaks R0.2–0.3 on every edge the cord can touch (channel edges at |y| 3.90 and 5.90).
- Inner face |y| 3.90 is flat and flush with the head's inner face.

## 4. Target gap to the nut and the clearances it was set by
- **Target gap per side: 0.575 mm** (tooth inner face |y| 3.90 vs the ordered nut's side face 3.30–3.325).
  Set by the BoltGuide wall above z_B 23.0 at |y| 3.40 (0.50 clearance), not by the nut.
- The string leaves the seat at **|y| 4.40 (round centre)**; the twin-equivalent kink (same string length with its R1.5
  construction) is **5.05**; the nut's own seat is 3.52. Today: 10.00.
- Over the whole stroke and nut angles (open 40–60° near the rear stop, latched): the nut stays inside |y| 3.325 at
  every angle, the tooth and head are outside 3.90; the head bottom is 0.60 above the body top.

## 5. Front tuck-in (secondary): what must change so the carriage stows
The stow swing (CAD kinematics, R17 arc to 104.1°, stowed tilt −55.2°) takes the tooth below the body top, through
the MidPlateV2 layer (|y| 3.50–7.50). Stowed top stays z_B 22.79 (limit 23.0): the stow pose itself does not change.
- **MidPlateV2 (both sides): groove from the inner face, |y| 3.50–6.20 (2.70 deep of 4.0)**, x-z = the tooth's swept
  area + 0.3 mm: **58.2 mm²**, a crescent along the top-front edge, B bounds x −24.3…+10.0, z 4.6…23.0; plus
  2.06 mm² through the outer layer (|y| 6.20–7.50) and the IgliCoating strip on it, near B x −9.7…+10.0, where the
  head's outer part passes.
- **FrontSpacer (both sides): pocket 34.1 mm²** for the lane's new front corner, B x 6.40…10.85, z 1.51…17.23,
  4.45 deep in x, across the lane band |y| 7.6…10.5; 1.15 / 1.33 mm from its screw holes.
- **Do not cut the MidPlateV2 groove as it stands.** It crosses the only bridge between MidPlateV2's top strip and its
  front block. With the groove, the bridge reaches 738 MPa under the full one-side load (41 N) and about 280 MPa with
  MidPlateV2's estimated share (15.5 N): over 6061's 240 MPa either way (handoff, check C5). A follow-up task must fix the
  bridge first (handoff, Decisions D4). CAD-CARW draws sections 1–4 and the FrontSpacer pocket; the MidPlateV2
  groove waits for that follow-up.

## 6. Checks for CAD-CARW after drawing
- Interference 0 over the stroke (stowed, catch, mid-stroke, full draw, rear stop B −183.52) and at nut angles 0–60°:
  tooth/head vs NutV2 ≥ 0.57 (|y|), vs BoltGuide ≥ 0.50, vs MidPlate2 ≥ 0.50 at the stop, head bottom vs body top 0.60.
- Wall around the Ø5 rear bore ≥ 2.0 (design 2.22).
- Screw joint (section 2a): counterbore walls ≥ 0.40 (lane) and ≥ 0.33 (head); screw head below the outer face
  (|y| ≤ 10.0); SliderSpacer hole walls ≥ 1.1.
- Mass: each plate gains the head and tooth, about 272 mm³ (0.76 g in 7075, density 2.81 `assumed`); the spacer
  loses about 260 mm³ in total.
