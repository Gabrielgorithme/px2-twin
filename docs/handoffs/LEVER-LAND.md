# LEVER-LAND: a lever let go right after the click overloads the body's plates; kept in the hand it doesn't

**Superseded: "the hand-over kick is covered" (`run2/lock/7_order_and_later.md`, 12-16, from TOY-STOP).** That covers the lever's own arms, not the body it lands on.

## Result (session 3, 2026-12-28)
Status: ready. A study: no CAD change, no edit script. No simple shape cures it (the spec's stop). The question is with the coordinator, for Gabriel.
- **Let go at the click (1.25 J at the folded place): about 580 to 640 MPa of 460, yield u 1.3 to 1.4.** With 2 % damping (assumed) about 500 MPa, u 1.1. Simulated.
- **Fatigue, 25 000 cycles: u 2.3 to 2.4, 1.8 with 2 % damping.** Worse than session 2's 1.7 to 1.9: the body also swings back, which 338 MPa (0 to peak) doesn't count.
- **Why:** the front of the body hangs on slim bars, 170 mm long, between the slots. The landing throws it up 6 to 7 mm and the bars bend at their ends.
- **Worst spots:** middle plate, front end of the straight slot (x -15.5, z 8.9); outer plate, rear end of the upper slot (x -165.8, z 15.1).
- **Safe:** hand on the lever until it stops pushing, about 6 cm at the grip (hand calculation): no kick left. 0.1 J (let go after 4 cm) gives fatigue u 0.7. 0.25 J (3 cm) is on the limit: 1.0 to 1.1, 0.8 with damping. Session 2's "0.25 J holds, u 0.80" is withdrawn.
- **The 1.25 J is not measured.** It assumes slot friction 0.2; 0.3 to 0.1 gives 1.02 to 1.48 J. Gravity (up to 0.2 J either way) is left out.
- **Not in the model:** yielding (over 460 the MPa are elastic, the lasting bend is unknown), friction in the joints, the hand holding the bow (rear held rigid).
- Changed: one line in the bench sheet (section 6) and in Play's lever note (the "!" beside the stow-stop energy).

Auditor first: `swing.json` (back-swing, two meshes), then `solid.json` against the flat model.

## Numbers
Files in `docs/fe/lever_land/`. "Flat": plane-stress transient model of one side, no damping unless said. For the same energy the 3D stress is 0.94 (middle plate) and 0.99 (outer) of the flat one, from the last two rows. The Result has that in, the rows don't.

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| First touch | 0.45 deg past folded, x -7.7 to -6.3, z 0, middle and outer plate together | - | - | from CAD (12-07 sweep); outlines the same on the 12-27 mesh set | `docs/established/TOY-STOP.md` |
| Energy at the folded place | 1.25 J (1.02 to 1.48 for friction 0.3 to 0.1; 1.714 without) | - | - | simulated, reduced model, friction assumed | same |
| 1.25 J, largest stress, middle / outer, mesh 0.35 mm | 620 / 630 MPa | 460 | 1.35 / 1.37 | simulated, flat | `swing.json` |
| Same, mesh 0.25 mm | 683 / 629 | 460 | 1.49 / 1.37 | same | same |
| 1.25 J, fatigue stress with the back-swing, middle / outer; mesh 0.25 | 811 / 821; 873 / 827 | 338 | 2.40 / 2.43; 2.58 / 2.45 | same, Smith-Watson-Topper | same |
| 1.25 J, 2 % damping: largest; fatigue | 536 / 499; 654 / 613 | 460; 338 | 1.17 / 1.09; 1.93 / 1.81 | same, damping assumed | same |
| 0.25 J: largest; fatigue; fatigue with 2 % damping | 287 / 284; 359 / 363; 282 / 268 | 460; 338 | 0.62; 1.06 / 1.08; 0.84 / 0.79 | same | same |
| 0.25 J on mesh 0.25 mm: largest; fatigue | 280 / 290; 351 / 359 | 460; 338 | 0.61 / 0.63; 1.04 / 1.06 | same | same |
| 0.1 J: largest; fatigue | 189 / 183; 236 / 235 | 460; 338 | 0.41 / 0.40; 0.70 / 0.69 | same | same |
| Middle / outer at 1.02, 1.484, 1.714 J | 640 / 556, 711 / 654, 749 / 788 | 460 | 1.39, 1.55, 1.71 | same, first 4 ms | `study.json` |
| Inputs varied once at 1.25 J: lever edge 60 to 600 kN/mm, gap 0.30 to 0.60 deg, front masses x 0.5 to 1.5, no guide, softer rear hold | 613 to 684, worst of the two spots | 460 | 1.33 to 1.49 | same | same |
| Cures at 1.25 J: soft pad; outer plates 3 mm; rounder slot end | 531 to 581; 568; 683 | 460 | 1.15 to 1.26; 1.23; 1.48 | same | same |
| Lower edge beside the touch, 1.25 J | 450 to 850, local, moves with the assumed edge stiffness | 460 | local dent, not resolved | same | same |
| Push along the mid arm, both sides, 1.25 / 1.484 J | 1570 / 1670 N; 1.25 J with a pad 1230 to 1330 | - | - | same | same |
| Kick left if let go after 0 / 20 / 30 / 40 / 62 mm at the grip | 1.25 / 0.59 / 0.25 / 0.08 / 0 J (friction 0.1: 1.48 / 0.69 / 0.30 / 0.10 / 0) | - | - | hand calculation on the simulated hand-over table (1.73 J of string work), recomputed here | table: `toy_latch` pack, p2_sized |
| Check, 100 N up on one side: rise, flat / 3D | 6.15 / 5.68 mm | - | - | simulated, 3D two densities (161k, 237k nodes, 0.1 % apart) | `solid.json`, first key 8450dd10eec6e20d |
| Same: middle / outer worst spot, flat / 3D | 460 / 416; 391 / 373 MPa | - | - | same | same |

**Precision.** The 3D solve is converged. The transient model is not within 5 % at the middle plate (10 % between meshes): the peak rides on fast ringing. Every case at 1.25 J is past yield on both meshes, so it decides nothing. `study.json`'s "finer mesh" row has no recorded mesh size; use `swing.json` for that.

**LEVER-RING's 2708 N** is the same event at another place: the push along the mid arm, both sides, 1.484 J, on a body that can't move. With the body free to jump it is about 1670 N. The 1.7 to 2.2 kN per plate was the touch force; both assumed a stiffer body. Scaled by force (hand calculation), the crank holes' edges drop from 782 and 877 MPa to about 480 and 540 (u 1.05 and 1.18, local), with a pad to about 0.9 and 1.0. A pad helps the holes and the touch, not the plates.

LEVER-MAGNET's strip pocket is in the 3D solves and is not a worst spot. No pad and no moved touch, so its gaps stand.

## Decisions
- 2026-12-28 Decided: transient model in the plates' plane with a 3D static check, not a 3D transient; why: the body's swing decides, and the two agree within 10 %.
- 2026-12-28 Decided: no shape proposed; alternatives pad, 3 mm outer plates, rounder slot end; why: yield alone needs a third less stress, the best gives 14 %. The slots are the carriage's path, and the lever lies 1.7 mm under the lower bar.
- 2026-12-28 Decided: fatigue judged with the back-swing; why: 338 MPa is for 0 to peak, and the undamped body swings back to about 70 % of the peak.
- 2026-12-28 Decided: the bench line says "until it stops pushing (about 6 cm)", from the coordinator's side study (`C:/PX2work/scratch/ahead/LEVER-KICK/AHEAD.md`); why: it says when the hand matters, and its table was recomputed here with the same result.
- 2026-12-28 Coordinator: the question to Gabriel is taken over by the coordinator; this task closes as a study.

## Next steps
None here. `run2/lock/7_order_and_later.md`'s "covered" is the coordinator's to correct (workers don't write `run2/`). Rerun: `study.py` (about 50 min), `swing.py` (about 40 min), `solid.py today 1.0 0.7` (cached), `picture.py`. The picture is `docs/cards/LEVER-LAND_jump.png`.
