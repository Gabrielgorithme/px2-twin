# DRYFIRE-GAINS-DRAFT: four small shape gains for a dry fire, solved and rehearsed on copies; the holder and the knob (rope-wrap case) meet 0.85, clamp and Tensioner each keep a spot above it

## Result (session 1, 2026-12-23)
Status: ready.
Decided: one shape per part, all inside today's outer sizes. All numbers at the real cord's dry fire (cable 3481 N), on each part's own yield, `simulated`.
- **Cable knob:** countersink mouth 12.6 -> 11.8 mm. Lip u 1.01 -> 0.77 (rope wrap), 1.20 -> 0.95 (cos law, upper band). The screw head sits 0.4 mm higher.
- **Rear limb holder:** outer round R6 -> R5. u 0.87 -> 0.79.
- **Limb clamp:** axle bore 8.0 -> 8.5 mm deep, outer fillet R3 -> R8. Bore end u 1.09 -> 0.68-0.75 (two meshes), wall beside the slot 1.00 -> 0.95.
  **Still over yield, by calculation:** the limb slot's face over the bore, u 1.03 -> 1.02, a spot no earlier row had. At 0.3 mm depth it is 0.83.
- **Tensioner:** rear corner R3 -> R3.25, u 0.87 -> 0.79. **The knob slot's edge stays at 0.88**; a longer nose does not help (today's R10 407, R10.5 399, R11 417 MPa).
- Four edit scripts, each rehearsed alone on a copy: passed, zero rebuild errors. Nothing saved in his CAD on either PC.
Check first: the clamp's new spot, and the choice to leave the Tensioner's slot edge.

## Numbers
Old beside new in the same model at 3481 N. Yield 460 MPa (7075-T6), 276 (holder, 6061-T6). Target u 0.85, fail line 1.
| Quantity | Old | New | Label | Source |
|---|---|---|---|---|
| Knob lip, rope wrap, clamp 5.83 kN | 463 MPa, u 1.01 | 354, **0.77** | simulated, two meshes (new 333 / 354) | `docs/dryfire/gains/knob.json` |
| Knob lip, cos law, clamp 5.83 kN | 553, 1.20 | 436, **0.95** | simulated, two meshes (388 / 436, not within 5 %) | same |
| Same, read on the surface off flat elements: wrap / cos | 428 / 509 | 273 / 317 (0.59 / 0.69) | simulated, one density | same, `surface` |
| Knob, bottom edge of the cone under the rigid head | 578 / 654 | 731 / 855 | simulated, not converged (contact edge) | same, `lower_ring_MPa` |
| Rear holder, inner corner beside the limb | 240, 0.87 | 218, **0.79** | simulated, converged | `docs/dryfire/gains/results.json` |
| Clamp, bore end, tension | 502, 1.09 | 312, **0.68** (0.75 on the coarser mesh) | simulated, two meshes (new 343 / 312, not within 5 %) | same |
| Clamp, wall by the slot, z -9..-7 / z > -7 | 459 / 358, 1.00 / 0.78 | 437 / 338, **0.95 / 0.73** | simulated, two meshes (new 445 / 437) | same |
| Clamp, limb slot's face over the bore | 472, 1.03 | 468, **1.02** | simulated; two meshes (new 452 / 468) | same |
| Tensioner, rear corner | 398, 0.87 | 366, **0.79** | simulated; old converged, new on two meshes (363 / 366, the coarser one on the trial with the same corner and an R10.5 nose) | same |
| Tensioner, knob slot edge | 407, **0.88** | same metal, no change | simulated; the 18 faces the corner edit touches end 24 mm from the slot | same, `slot:old`; two meshes 3 % apart at 3245 N (`docs/established/TENSIONER-SLOT-NOSE.md`) |

Room and cutters (mesh distances in the export pose, `simulated`, `docs/dryfire/gains/clearance.json`):
| Part | Metal added | Nearest part | Cutter |
|---|---|---|---|
| Knob | cone 0.4 mm higher, lip 0.76 -> 1.04 mm | cable 1.00 mm (0.68 before), Tensioner 4.05 | his 90 deg countersink, 0.4 mm less deep |
| Holder | 0.42 mm on the outer round | M4x8 0.24 (screw in its own joint), riser 2.49, limbs 2.88 | same outside pass, R5 |
| Clamp | fillet up to 0.56 mm | axle end 0.49, ExtLimbClamp 0.78, limb 1.69 | bore: same tool 0.5 mm deeper; fillet: R8 outside round |
| Tensioner | under 0.1 mm in the corner | no closer than the R10.5 trial: handles 0.44, MidPlate2 0.76 | ball end mill, or a tool path at R3.25 |

Model limits: the clamp row is the elastic contact model of BOW-CAD with the pin's two ends held; freeing the blind end changes the
slot-face spot by 2 % at the shot (208 / 204 MPa). The 1700 MPa under the pin's edge is compression, the known mark, unchanged.
A 569 MPa reading at (18.96, -6.96, -17) sits on the model's own axial stop and is left out, old and new. The holder's readings at the
glued riser edge (up to 437) are left out the same way as in FE-RISER, old and new.

## Decisions
- 2026-12-23 Decided: knob mouth 11.8 mm; alternatives 12.0 (u 0.855 / 0.96 coarse) and 11.6 (0.746 / 0.887 coarse, no better than 11.8). The M6x20 still passes the nut by 1.0 mm.
- 2026-12-23 Decided: holder outer round R5; alternatives inner corner R1.9 (0.85) and slot round R2.5 (0.78, but touches the riser). Overall size unchanged; the round is 1 mm tighter to the eye.
- 2026-12-23 Decided: clamp bore 0.5 mm deeper rather than a bigger end round; R0.6 and a 1 mm deeper bore do not rebuild. The axle can drift 0.5 mm further in at each end.
- 2026-12-23 Decided: the clamp's slot-face spot stays. The 2.2 mm web is set by the axle's line and the limb slot; neither may move. In a dry fire a small surface mark there is possible by this elastic model.
- 2026-12-23 Decided: no longer nose on the Tensioner. It shows, and at R11 the peak only moves to the slot's other flank (417 MPa).
- 2026-12-23 Decided: Tensioner corner stops at R3.25; R3.3 breaks Fillet25.
- 2026-12-23 Decided: `docs/as_size_fe/knob_fe.py` got optional arguments (cone height, load pairs, field save), outside the spec's file list; its defaults still give the old row (463 MPa).

- 2026-12-23 Decided: the Tensioner corner's last adaptive pass was dropped. Winder crashed at 06:48 while running it (cause not known; the coordinator saw it hold 18.6 GB after the restart). Its first pass had finished and is what is quoted. All four rehearsals passed before the crash.

## Next steps
For DRYFIRE-GAINS (scripts, hashes, volumes: `docs/cad/DRYFIRE-GAINS/CHANGE_LOG.md`):
1. Replay `knob_edit.py`, `clamp_edit.py`, `holder_edit.py`, `tensioner_edit.py` one at a time with `tools/cad_rehearse.py replay DRYFIRE-GAINS-DRAFT ...`.
2. `MirrorLimbClamp` follows `LimbClamp`: open, rebuild, save, check its volume grew by about 28.6 mm3 (assumed; not rehearsed).
3. The torque window (step 6) uses the new cone: the head's seat keeps its width and sits 0.4 mm higher; the cone's bottom edge reads 27-31 % higher (contact edge, not converged).
