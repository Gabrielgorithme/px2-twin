# LEVER-LAND: a lever let go right after the click overloads the body's plates; kept in the hand it doesn't

**Superseded: "the hand-over kick is covered" (`run2/lock/7_order_and_later.md`, 12-16, from TOY-STOP).** That covers the lever's own arms, not the body it lands on.

## Result (session 3, 2026-12-28, after audit rework 1)
Status: ready. A study: no CAD change, no edit script. No simple shape cures it (the spec's stop). The question is with the coordinator, for Gabriel.
- **Let go at the click (1.25 J at the folded place): about 580 to 660 MPa of 460, yield u 1.3 to 1.4.** With 2 % damping (assumed) about 500 MPa, u 1.1. Simulated.
- **Fatigue, 25 000 cycles: u 2.0 to 2.7, 1.3 to 1.35 with 2 % damping.** Counted with the back-swing and the real signs, at the worst node of each plate away from the touch.
- **Why:** the front of the body hangs on slim bars, 170 mm long, between the slots. The landing throws it up 6 to 7 mm and the bars bend at their ends.
- **Worst spots:** middle plate, front end of the straight slot, top corner (x -15.5, z 8.9); outer plate, rear end of the upper slot (x -165.8, z 15.1) and bottom corner of the straight slot's front end (x -16.2, z 2.9).
- **Safe:** hand on the lever until it stops pushing, about 6 cm at the grip (hand calculation): no kick left. Let go after 3 cm (0.25 J) it holds: yield u 0.6, fatigue u 0.78 to 0.87 (0.5 with damping). After 4 cm (0.1 J): fatigue u 0.52 to 0.56.
- **The 1.25 J is not measured.** It assumes slot friction 0.2; 0.3 to 0.1 gives 1.02 to 1.48 J. Gravity (up to 0.2 J either way) is left out.
- **Not in the model:** yielding (over 460 the MPa are elastic, the lasting bend is unknown), friction in the joints, the hand holding the bow (rear held rigid). The dent under the lever's edge is not resolved.
- Changed: one line in the bench sheet (section 6) and in Play's lever note (the "!" beside the stow-stop energy).

Auditor first: `swing.py` / `swing.json` (rebuilt: tensile maximum, every node, two meshes), then `solid.json` against the flat model.

## Numbers
Files in `docs/fe/lever_land/`. "Flat": plane-stress transient model of one side, no damping unless said. For the same energy the 3D stress is 0.94 (middle plate) and 0.99 (outer, upper slot) of the flat one, from the last two rows. The Result's MPa for yield have that in; its fatigue u and the rows don't.

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| First touch | 0.45 deg past folded, x -7.7 to -6.3, z 0, middle and outer plate together | - | - | from CAD (12-07 sweep); outlines the same on the 12-27 mesh set | `docs/established/TOY-STOP.md` |
| Energy at the folded place | 1.25 J (1.02 to 1.48 for friction 0.3 to 0.1; 1.714 without) | - | - | simulated, reduced model, friction assumed | same |
| 1.25 J, largest stress, middle / outer; mesh 0.35, then 0.25 mm | 618 / 613; 682 / 658 MPa | 460 | 1.34 / 1.33; 1.48 / 1.43 | simulated, flat | `swing.json` |
| 1.25 J, fatigue stress (0 to peak equivalent), same order | 686 / 723; 693 / 896 | 338 | 2.03 / 2.14; 2.05 / 2.65 | same, Smith-Watson-Topper on the tensile maximum | same |
| Same, upper bound: compression counted as tension (a spot squashed past yield is left in tension) | 808 / 821; 869 / 904 | 338 | 2.39 / 2.43; 2.57 / 2.67 | same, bound, not the estimate | same |
| 1.25 J, 2 % damping: largest; fatigue | 534 / 487; 456 / 437 | 460; 338 | 1.16 / 1.06; 1.35 / 1.29 (upper bound 1.93 / 1.81) | same, damping assumed | same |
| 0.25 J: largest; fatigue | 286 / 277; 268 / 294 | 460; 338 | 0.62 / 0.60; 0.79 / 0.87 | same | same |
| 0.25 J, mesh 0.25 mm: largest; fatigue | 280 / 282; 264 / 270 | 460; 338 | 0.61 / 0.61; 0.78 / 0.80 | same | same |
| 0.25 J, 2 % damping: fatigue | 172 / 184 | 338 | 0.51 / 0.54 | same, damping assumed | same |
| 0.1 J: largest; fatigue | 188 / 178; 176 / 189 | 460; 338 | 0.41 / 0.39; 0.52 / 0.56 | same | same |
| Middle / outer at 1.02, 1.484, 1.714 J | 640 / 556, 711 / 654, 749 / 788 | 460 | 1.39, 1.55, 1.71 | same, first 4 ms | `study.json` |
| Inputs varied once at 1.25 J: lever edge 60 to 600 kN/mm, gap 0.30 to 0.60 deg, front masses x 0.5 to 1.5, no guide, softer rear hold | 613 to 684, worst of the two spots | 460 | 1.33 to 1.49 | same | same |
| Cures at 1.25 J: soft pad; outer plates 3 mm; rounder slot end | 531 to 581; 568; 683 | 460 | 1.15 to 1.26; 1.23; 1.48 | same | same |
| Lower edge beside the touch, 1.25 J | 450 to 850, 1150 on the 0.25 mm mesh: local, grows with a finer mesh, moves with the assumed edge stiffness | 460 | local dent, not resolved, left out of the rows above | same | `study.json`, `swing.json` |
| Push along the mid arm, both sides, 1.25 / 1.484 J | 1570 / 1670 N; 1.25 J with a pad 1230 to 1330 | - | - | same | same |
| Kick left if let go after 0 / 20 / 30 / 40 / 62 mm at the grip | 1.25 / 0.59 / 0.25 / 0.08 / 0 J (friction 0.1: 1.48 / 0.69 / 0.30 / 0.10 / 0) | - | - | hand calculation on the simulated hand-over table (1.73 J of string work), recomputed here | table: `toy_latch` pack, p2_sized |
| Check, 100 N up on one side: rise, flat / 3D | 6.15 / 5.68 mm | - | - | simulated, 3D two densities (161k, 237k nodes, 0.1 % apart) | `solid.json`, first key 8450dd10eec6e20d |
| Same: middle / outer worst spot, flat / 3D | 460 / 416; 391 / 373 MPa | - | - | same | same |

**Precision.** The 3D solve is converged. The transient model is not within 5 %: at 1.25 J the two meshes differ by 10 % in the middle plate's largest stress and by 24 % in the outer plate's fatigue, because the peaks ride on fast ringing. All those cases are past the limits on both meshes, so it decides nothing. At 0.25 J the middle plate agrees within 2 %, the outer plate's fatigue differs by 8 % (u 0.87 and 0.80), both under 1. `study.json`'s "finer mesh" row has no recorded mesh size; use `swing.json`.

**LEVER-RING's 2708 N** is the same event at another place: the push along the mid arm, both sides, 1.484 J, on a body that can't move. With the body free to jump it is about 1670 N. The 1.7 to 2.2 kN per plate was the touch force; both assumed a stiffer body. Scaled by force (hand calculation), the crank holes' edges drop from 782 and 877 MPa to about 480 and 540 (u 1.05 and 1.18, local), with a pad to about 0.9 and 1.0. A pad helps the holes and the touch, not the plates.

LEVER-MAGNET's strip pocket is in the 3D solves and is not a worst spot. No pad and no moved touch, so its gaps stand.

## Decisions
- 2026-12-28 Decided: transient model in the plates' plane with a 3D static check, not a 3D transient; why: the body's swing decides, and the two agree within 10 %.
- 2026-12-28 Decided: no shape proposed; alternatives pad, 3 mm outer plates, rounder slot end; why: yield alone needs a third less stress, the best gives 14 %. The slots are the carriage's path, and the lever lies 1.7 mm under the lower bar.
- 2026-12-28 Decided: fatigue judged with the back-swing, on the tensile maximum (Smith-Watson-Topper), at every node except the touch and the clamped rear holes; why: 338 MPa is for 0 to peak. Corrected after the audit: the first version counted compression as tension and looked at two spots only; that is now a labelled upper bound.
- 2026-12-28 Decided: the bench line says "until it stops pushing (about 6 cm)", from the coordinator's side study (`C:/PX2work/scratch/ahead/LEVER-KICK/AHEAD.md`); why: it says when the hand matters, and its table was recomputed here with the same result.
- 2026-12-28 Coordinator: the question to Gabriel is taken over by the coordinator; this task closes as a study.

## Next steps
None here. `run2/lock/7_order_and_later.md`'s "covered" is the coordinator's to correct (workers don't write `run2/`). Rerun: `study.py` (about 50 min), `swing.py` (three commands in its first lines, about 50 min), `solid.py today 1.0 0.7` (cached), `picture.py`. The picture is `docs/cards/LEVER-LAND_jump.png`.
