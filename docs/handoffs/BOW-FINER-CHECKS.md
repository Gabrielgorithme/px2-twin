# BOW-FINER-CHECKS: the three spots hold on a finer mesh; the hinge dent stops at the real snap-back force

## Result (session 1, 2026-12-29)
Status: ready.
All simulated. Nothing is over 0.85 and no CAD was touched.
- **Rear limb holder** (part on the riser that holds the limb's rear), shot: u **0.66**, last two meshes 1.4 % apart.
- **Knob screw** (screw that clamps the cable knob), dry fire: u **0.60** instead of 0.71, last two meshes 0.9 % apart (1.7 % at its worst spot).
- **Cable knob**, dry fire: u **0.63**, in the rope groove of today's Ø18 knob, two cut-out meshes 3.4 % apart. The old 0.65 (largest knob, bore rim) was the mesh: with a fine bore that knob reads 185 MPa, u 0.40.
- **Hinge of the cocking lever, let go at the click.** At the real force (1670 N, body free) the hole ends 0.6 µm larger in the arm and 0.5 µm in the plate, and the dent **stops**: no growth over 1 µm in slips 2 and 3, on a pessimistic curve. Play added: about 0.002 mm at the hand, 0.001 mm at the closer.
- **At the upper bound (2708 N, a body that can't move) the dent is not shown to stop:** 4 µm after one slip, 6 µm after five, still growing 0.4 to 1.4 µm per slip and hole. That is up to about 0.004 mm at the hand per slip, so about 12 slips to add 0.05 mm, the play drawn in the arm's hole. The fine mesh gives 3 to 26 % more, so this case isn't converged. No cure needed at the real force; proposal under Decisions.
- **The dented plate edge is the outer plate's, not the middle plate's.** BODY-PINS calls it the middle plate; the |y| 12.5 edge belongs to OutPlateV2 (read on the 12-27 mesh).

Auditor first: `docs/fe/BOW-FINER-CHECKS/snap.json`, `spots.json`; scripts beside them.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Rear holder, rear rim, element 0.70 / 0.62 / 0.22 mm | 0.653 / 0.654 / 0.663 (u) | 0.85 | 0.66 | simulated, two densities | `spots.json` holder |
| Knob screw, 0.6 mm above the nut corner, 0.5 / 0.25 / 0.12 mm (whole joint, 1.5 mm: 767) | 679 / 632 / 621 MPa; worst of the band at the last two 655 / 649 | 1080 (assumed) | 0.60 | simulated, two densities | screw |
| Knob screw, tension plus bending over its core, same | 524 / 516 / 519 MPa | 1080 (assumed) | 0.48 | simulated, two densities | screw |
| Cable knob Ø18, rope groove, whole arm 9.2 kN, 0.88 mm / cut-out 0.5 / 0.25 mm | 280 / 279 / 288 MPa | 460 | 0.63 | simulated, two densities | groove |
| Same knob, arm's end alone, 7.8 kN, bore at 0.5 / 0.32 mm | 205 / 226 MPa | 460 | 0.49 | simulated, 10 % apart, not governing | knob small |
| Largest knob Ø20.4, bore rim, 1.6 mm / fine bore 0.5 mm | 297 / 185 MPa | 460 | 0.40 | simulated, one density at the fine bore | knob, knob big 0.5 |
| Hinge, 1670 N, pessimistic curve: hole larger after slips 1 / 2 / 3, arm; plate | 0.57 / 0.58 / 0.58; 0.36 / 0.34 / 0.49 µm | must stop | stops | simulated, one density (0.3 mm) | `snap.json` |
| Same, plastic strain, arm; plate | 0.45 / 0.48 / 0.50; 0.31 / 0.31 / 0.32 % | - | - | same | same |
| Hinge, 2708 N, pessimistic: hole larger after slips 1 to 5, arm | 3.9 / 4.6 / 4.8 / 5.2 / 5.7 µm | must stop | not shown to stop | simulated, element 0.3 mm | same |
| Same, outer plate | 3.9 / 4.8 / 5.3 / 5.7 / 6.1 µm | must stop | not shown to stop | same | same |
| Same, element 0.2 mm, slips 1 / 2, arm; plate | 4.4 / 5.8; 4.0 / 5.4 µm | - | 15 and 26 %; 3 and 11 % above the 0.3 mesh | simulated | same |
| Hinge, 2708 N, measured cyclic curve, slips 1 / 2, arm; plate | 1.1 / 2.0; 1.4 / 2.8 µm | must stop | not shown to stop | simulated, one density | same |
| Hinge pin, highest in any slip, 2708 / 1670 N | 837 / 537 MPa | 1300 | 0.64 / 0.41 | simulated | same |
| Play drawn at the hinge, on diameter, arm / plates | 0.05 / 0.006 mm | - | - | model fits | `docs/cad/BODY-PINS/pivot_geo.py` |

**From dent to play** (hand calculation): the arm's dent and the plate's add at the pin. A shift of the hinge shows 1.52 times at the hand bar (218 mm from the hinge, crank at 86.4 mm held still) and at most 1.0 times at the closer (crank). To compare: the latch has 0.93 mm of carriage travel to spare (`docs/latch_margin/margin.json`).

**What these numbers can't show**
- Hinge: "let off" is read at 15 % load with the elastic part taken away; to fully unloaded the contact doesn't settle. Two solves were stopped by hand where the contact stopped settling (1670 N in the fourth let-off, 2708 N measured curve in the third slip); only finished slips are used.
- The growth is seen over 3 to 5 slips. Nothing here was run for hundreds, and wear by rubbing is not in the model.
- The pin sits in one 9 mm ring standing for the three body plates, held at 9 mm from the hinge.
- Screw: the thread corner itself is sharp in the model and rises with every mesh (1112 / 1410 / 1938 MPa); it stands for the first engaged thread and is not judged.

**Shape check:** PlateArm, CableKnob and RearLimbHolder have the hashes of the solved shapes. Tensioner, MidPlateV2 and OutPlateV2 changed since (chamfer and bracket screws; front pin). The change records don't name the hinge hole; it was read on the 12-27 mesh, not again on today's plates.

## Decisions
- 2026-12-29 Decided: hinge judged with kinematic hardening, on a pessimistic curve (376 MPa + 5000 x strain) and on the measured cyclic curve (453 + 18000, Meggiolaro and Castro); alternative isotropic; why: isotropic can't show a dent that keeps growing.
- 2026-12-29 Decided: the verdict follows 1670 N (body free to jump, LEVER-LAND); 2708 N assumes a body that can't move and stays as the upper bound. Both are reported.
- 2026-12-29 Decided: crank holes not solved again; LEVER-RING's elastic-plastic push exists (plastic strain 0.7 % arm, 1.6 % mid arm, `docs/cad/LEVER-RING/pin_results.json`), and only one push, so their growth is not shown.
- 2026-12-29 Decided: cable knob read with the whole loaded bore refined; alternative only its lower rim; why: with that the peak jumped to the still coarse upper edge (143 against 546 MPa), so it was the mesh: flat element sides stood further off the round than the 0.025 mm play.
- 2026-12-29 Decided: no cure drawn. If a hinge ever feels loose: a thin steel bushing in the arm's and the outer plate's hinge hole (proposal, not drawn or sized). His present instruction, hand on the lever until it stops pushing, avoids the snap-back altogether.
