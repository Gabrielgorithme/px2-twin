# BOW-FINER-CHECKS: the three spots hold on a finer mesh; the lever's snap-back does not open its hinge

## Result (session 2, 2026-12-29)
Status: ready.
All simulated. None of the three spots is over 0.85; no CAD was touched.
- **Rear limb holder** (part on the riser that holds the limb's rear), shot: u **0.66**, last two meshes 1.4 % apart.
- **Knob screw** (screw that clamps the cable knob), dry fire: u **0.60** instead of 0.71, last two meshes within 2 %.
- **Cable knob**, dry fire: u **0.63**, in the rope groove of today's Ø18 knob, two cut-out meshes 3.4 % apart. The old 0.65 (largest knob, bore rim) was the mesh: with a fine bore that knob reads 185 MPa, u 0.40.
- **Hinge of the cocking lever, let go at the click: the play does not grow** at the real force (1670 N, body free). Measured metal curve: no lasting dent the model can see (under 0.1 µm per hole). Pessimistic curve: at most 0.4 µm per hole, 0.001 mm at the hand and at the closer.
- **Session 1's growth (0.6 to 1.3 µm) was the reading, not the metal.** The same solve with metal that can never yield "grows" the same way, 0.60 to 0.99 µm in the arm and 0.35 to 1.02 in the plate: the pin re-seats by friction when the load comes off.
- **Why it stops:** half the stress swing of one slip is 306 MPa in the arm and 286 in the plate, against a first yield of 453 (measured curve; ratio **0.68**) or 376 (pessimistic; 0.81). Below 1, the metal settles after a bounded first yield. The arm's two meshes are 7.5 % apart (285, 306), far from 1 either way.
- **Upper bound (2708 N, a body that can't move):** 4 to 5 µm per hole after five slips on the pessimistic curve, slowing; not proven to stop.
- **The dented plate edge is the outer plate's, not the middle plate's.** BODY-PINS calls it the middle plate; the |y| 12.5 edge belongs to OutPlateV2 (read on the 12-27 mesh).

Auditor first: `docs/fe/BOW-FINER-CHECKS/snap.json` (`1670:el:0.2:2` beside `1670:cyc:0.2:4` and `1670:cyc:0.14:2`), `spots.json`; scripts beside them.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Rear holder, rear rim, element 0.70 / 0.62 / 0.22 mm | 0.653 / 0.654 / 0.663 (u) | 0.85 | 0.66 | simulated, two densities | `spots.json` holder |
| Knob screw, 0.6 mm above the nut corner, 0.5 / 0.25 / 0.12 mm (whole joint, 1.5 mm: 767) | 679 / 632 / 621 MPa; worst of the band at the last two 655 / 649 | 1080 (assumed) | 0.60 | simulated, two densities | screw |
| Knob screw, tension plus bending over its core, same | 524 / 516 / 519 MPa | 1080 (assumed) | 0.48 | simulated, two densities | screw |
| Cable knob Ø18, rope groove, whole arm 9.2 kN, 0.88 mm / cut-out 0.5 / 0.25 mm | 280 / 279 / 288 MPa | 460 | 0.63 | simulated, two densities | groove |
| Same knob, arm's end alone, 7.8 kN, bore at 0.5 / 0.32 mm | 205 / 226 MPa | 460 | 0.49 | simulated, 10 % apart, not governing | knob small |
| Largest knob Ø20.4, bore rim, 1.6 mm / fine bore 0.5 mm | 297 / 185 MPa | 460 | 0.40 | simulated, one density at the fine bore | knob, knob big 0.5 |
| Hinge, 1670 N, metal that never yields, 0.2 mm: "let off" reading, slips 1 / 2, arm; plate | 0.60 / 0.99; 0.35 / 1.02 µm | 0 if the reading were exact | reading error, up to 1.0; at 0.14 mm the first slip already reads 0.97; 0.99 | simulated, control | `snap.json` 1670:el:0.2:2, 1670:el:0.14:1 |
| Same, measured cyclic curve, 0.2 mm, slips 1 to 4, arm; plate | 0.56 / 0.59 / 0.57 / 1.03; 0.31 / 0.32 / 0.34 / 1.06 µm | must stop | at most 0.04 above the control's two readings | simulated, two densities | 1670:cyc:0.2:4 |
| Same, 0.14 mm, slips 1 / 2 | 0.59 / 1.01; 0.39 / 1.07 µm | must stop | at most 0.05 above the control | simulated, two densities | 1670:cyc:0.14:2 |
| Same, pessimistic curve, 0.2 mm, slips 1 / 2, less the control | 0.03 / 0.32; 0.30 / 0.39 µm | must stop | 0.4 µm per hole | simulated | 1670:soft:0.2:2 |
| Largest added-up plastic strain, measured curve: 0.2 mm, slips 1 to 4; 0.14 mm, slips 1 / 2, arm | 0.13 / 0.14 / 0.14 / 0.21; 0.19 / 0.28 % | - | one point, not converged | simulated | same |
| Stress ball (half the swing full, let off, no load), 1670 N, 0.2 / 0.14 mm, arm; plate | 285 / 306; 283 / 286 MPa | 453 measured first yield; 376 pessimistic | 0.68; 0.63 (0.81; 0.76) | simulated, two densities, arm 7.5 % apart, plate 1.3 % | 1670:el:0.2:2, 1670:el:0.14:1 |
| Hinge, 2708 N, pessimistic, 0.3 mm, slips 1 to 5, less its control, arm; plate | 3.0 / 3.6 / 3.8 / 4.3 / 4.4; 3.4 / 4.3 / 4.8 / 5.2 / 4.6 µm | must stop | slowing, not proven to stop | simulated, one density | 2708:soft:0.3:5, 2708:el:0.3:5 |
| Control at 2708 N, "let off" reading, slips 1 to 5, arm; plate | 0.9 / 1.0 / 1.0 / 0.9 / 1.3; 0.5 / 0.5 / 0.5 / 0.5 / 1.4 µm | 0 | reading error | simulated, control | 2708:el:0.3:5 |
| Stress ball at 2708 N, 0.3 mm, arm; plate | 511; 422 MPa | 453 (measured first yield) | 1.13; 0.93 | simulated, one density | same |
| Hinge pin, highest in any slip, 2708 / 1670 N | 837 / 634 MPa | 1300 | 0.64 / 0.49 | simulated | same |
| Play drawn at the hinge, on diameter, arm / plates | 0.05 / 0.006 mm | - | - | model fits | `docs/cad/BODY-PINS/pivot_geo.py` |

**From dent to play** (hand calculation): the arm's dent and the plate's add at the pin: at most 0.7 µm at 1670 N, pessimistic. A shift of the hinge shows 1.52 times at the hand bar (218 mm from the hinge, crank at 86.4 mm held still) and at most 1.0 times at the closer (crank): 0.001 mm at both. To compare: the play drawn in the arm's hole is 0.05 mm, the latch has 0.93 mm of carriage travel to spare (`docs/latch_margin/margin.json`).

**What these numbers can't show**
- Hinge: "let off" is read at 15 % load with the elastic part taken away; to fully unloaded the contact doesn't settle. That reading is wrong by up to 1.0 µm (1670 N) and 1.4 µm (2708 N), as the control shows; it depends on how the pin sat down, so the control is compared at the same seating (its first reading, or its second), not always at the same slip number. A dent far below that is "not seen", not "zero".
- The slip-by-slip solves cover 2 to 5 slips. "However often" rests on the stress ball (Melan's rule), which is proven without friction; the model has friction 0.1. Wear by rubbing is not in the model.
- Two solves were stopped by hand where the contact stopped settling (1670 N in the fourth let-off, 2708 N measured curve in the third slip); only finished slips are used.
- The pin sits in one 9 mm ring standing for the three body plates, held at 9 mm from the hinge.
- Screw: the thread corner itself is sharp in the model and rises with every mesh (1112 / 1410 / 1938 MPa); it stands for the first engaged thread and is not judged.

**Shape check:** PlateArm, CableKnob and RearLimbHolder have the hashes of the solved shapes. Tensioner, MidPlateV2 and OutPlateV2 changed since (chamfer and bracket screws; front pin). The change records don't name the hinge hole; it was read on the 12-27 mesh, not again on today's plates.

## Decisions
- 2026-12-29 Decided: hinge judged with kinematic hardening, on a pessimistic curve (376 MPa + 5000 x strain) and on the measured cyclic curve (453 + 18000, Meggiolaro and Castro); alternative isotropic; why: isotropic can't show a dent that keeps growing.
- 2026-12-29 Decided: a control with metal that never yields runs beside the hinge solves; alternative finer load steps on the pessimistic curve (started, stopped for this); why: the control shows directly what the reading alone produces.
- 2026-12-29 Decided: the verdict follows 1670 N (body free to jump, LEVER-LAND); 2708 N assumes a body that can't move and stays as the upper bound. Both are reported.
- 2026-12-29 Decided: crank holes not solved again; LEVER-RING's elastic-plastic push exists (plastic strain 0.7 % arm, 1.6 % mid arm, `docs/cad/LEVER-RING/pin_results.json`), and only one push, so their growth is not shown.
- 2026-12-29 Decided: cable knob read with the whole loaded bore refined; alternative only its lower rim; why: with that the peak jumped to the still coarse upper edge (143 against 546 MPa), so it was the mesh: flat element sides stood further off the round than the 0.025 mm play.
- 2026-12-29 Decided: no cure proposed (session 1 kept a steel bushing in reserve); why: the hinge doesn't open at the real force.
