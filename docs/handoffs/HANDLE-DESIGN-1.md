# HANDLE-DESIGN-1: option 1, a slim all-aluminium folding handle close to today's look, drawn as solids

## Result (session 1, 2026-12-24)
Status: ready.
- `docs/handles/fold/option1/DESIGN.md` (one page), STEP down and folded, GLB, eight stills, `motion.gif`, and `lock.gif` (left half cut open). No CAD, no twin change.
- Two 7075 halves 28 mm wide replace plates, wood and block; one bracket (base plate, rib and disc) under TopHandle's three M6; Hook 3 redrawn with a separate tooth plate.
- Grip 28 x 35.5 to 40.3 mm, girth 108 to 118 mm, 99 mm for a 96 mm hand (simulated); today 47.1 mm wide, 148 to 168 mm round.
- No 3D overlap locked, opening or swinging every 5 deg; arm sweep 23.9 mm from the bracket, 30.1 mm from the folded handle (simulated).
- @@FEALL@@
- Slip zone 1.2 to 1.9 mm short of home, both positions (simulated, friction 0.08 to 0.3 assumed).
- New parts 396 g against 343 g that go away.
- Check first: the loads in `fe.py` (each part is solved alone with hand-balanced forces) and the 3D overlap list in `check.json`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
@@ROWS@@
| Tooth dowel 4 mm, bending in the knock | 1160 MPa | 1500 (assumed) | 0.77 | hand calc. | this file |
| Spare depth of the tooth | 2.18 mm | Hook 3: 1.9 | - | simulated | `check.json` |
| Thinnest wall of the halves | 1.5 mm, behind the blind pins | - | - | simulated | `check.json` |
| Hand sliding to the hinge, 105 N, on the lever | 1.1 N m, shuts | must not open | - | hand calc. | `check.json` |

Tooth dowel: 3650 N, half on each 3 mm cheek (6.5 mm from the middle), taken by the 10 mm tooth: 1825 x 4 = 7300 N mm over 6.28 mm3.

## Decisions
- 2026-12-24 Decided: aluminium halves right through; alternative wood on plates; why: no thin wood over the lock, and the slim width needs the room.
- 2026-12-24 Decided: Hook 3 with the tooth as its own plate; alternative one milled bar; why: no 2 mm cutter 9 mm deep, and a bad fit scraps one small plate.
- 2026-12-24 Decided: locking radius stays 15 mm; 17 mm would cut forces about 12 % but leave 97.5 mm for a 96 mm hand.
- 2026-12-24 Decided: round boss with an R1 foot round the folding pin, notch foot R2.5, tooth dowel moved to the line of force; why: first solves gave u 1.01 and 0.94 in the disc and 1.13 in the tooth plate.
- 2026-12-24 Decided: the hook's V holds both ways and a 6 mm dowel is the backup folded stop; no shoulder at the bow's lower corner, so the weak spot the coordinator reported (neck 575 MPa, two 4 mm plates) does not occur here. One dowel through both halves lands on one 14 mm pad, so left and right touch together.
- 2026-12-24 Decided: the pictures show the cheeks slimmed by an R26 round (47 to about 30 mm); a proposal, the handle works without it.
- 2026-12-24 Decided: fold 150 deg, as the comfort study says 130 to 165 feels the same.

## Open points for the CAD task
- Keeping the lever on its pin (soft threaded pin or shoulder screw) is not drawn. The spring is a shape, not sized.
- The tooth is loaded square to its flank or along the bar; play and edge contact are not solved.
- Printed mock-up for the 28 mm grip and the 0.7 mm scallops.
- The coordinator asks Gabriel with the four options side by side.
