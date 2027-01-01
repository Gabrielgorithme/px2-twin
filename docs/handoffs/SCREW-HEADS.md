# SCREW-HEADS: three places can go flush with stock screws; the front limb holder comes out stronger than today

## Result (session 1, 2027-01-01)
Status: needs_human (new look and CAD change, a few euros of screws). No CAD file changed; sizes for a CAD task come after his yes.
- **The part he means is `FrontLimbHolder`** (it holds the TPU pads, `LimbCushion`). Its M4 heads stand out 4.0 mm, and the pads' studs 3.6 mm beside them.
- **Front holder, flush:** two M3 x 10 countersunk, plate 7 mm instead of 6, same countersink round the pads' studs. Hardest pad: **u 0.73** (today 0.82), 330 / 334 MPa at two
  densities; weakly tightened 0.75. Screw 0.76 in 10.9. Highest point 3.0 mm lower.
- **Rear holders, flush:** countersunk **fails** (u 1.43: the cones jam and take the pull meant for the pin). Low heads in a deeper seat, plate 1 mm thicker: dry fire u 0.58 at most (today 0.58),
  25 000 shots u 0.70 (0.71 on the coarser mesh) (today 0.61). Highest point 2.0 mm lower.
- **Front end of the bow body, flush both sides:** one M3 x 25 countersunk threaded into the right outer plate, nut gone. Hand check u 0.61; thin spot 0.58 mm at the plate's edge.
- Six other proud places stay, one line each in `docs/screws/LIST.md`.
- **Time matters for one thing:** the cut list lets him cut the riser halves and the rear holders now. The riser's four front holes (M4 or M3) and the rear holders should wait for his answer.

Auditor first: `docs/screws/front_flush.py` (what differs from FEWER-SCREWS' model), then `rear_flush.py` `:low`, which leaves out the extra 1.0 mm of plate.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Heads standing out: front holder / rear holder / body head / body nut | 4.0 / 3.0 / 3.0 / 2.4 mm | - | - | read from the CAD export (mesh 0.05) | `docs/screws/heads.json` |
| Pad studs out of the front holder | 3.6 mm | - | - | same | export, `LIST.md` |
| Front holder proposed, hardest pad, between the holes | 334 (330) MPa, push 844 N | 460; target 0.85 | **0.73 (0.72)** | simulated, two densities | `docs/screws/front_flush.json`, `p7c` |
| Same, screws weakly tightened (1.6 kN) | 343 MPa | 460 | 0.75 | simulated, one density | same |
| Same at today's 6 mm plate | 431 / 462 MPa | 460 | 0.94 / 1.00 | simulated | same, `m3r` |
| Same, 25 000 shots | 250 to 334 MPa | 338 for 0 to max | 0.72 | hand (Goodman) on simulated | here |
| M3 x 10, 10.9, 1.5 N.m, bending and twist | 717 MPa | 940 | 0.76 | hand on simulated, friction 0.10 to 0.20 assumed | `docs/screws/hand.json` |
| M3 swing per shot / thread in the riser | +-15 / 83 MPa | 81 / 265 | 0.18 / 0.31 | hand on simulated | same |
| Clamp left under the worst push, weakly tightened | 0.9 kN | 0 | does not open | simulated | `front_flush.json` |
| Rear holder, countersunk, dry fire, under the front head | 656 MPa | 460 | **1.43, fails** | simulated, one density | `docs/screws/rear_flush.json`, `dry:2600:100LR30` |
| Rear holder, low heads, dry fire, 2.5 kN clamp | 238 (239) MPa | 460; target 0.85 | 0.52 (0.52) | simulated, two densities | same, `:low` |
| Same, 3.8 to 4.2 kN clamp | 265 MPa | 460 | 0.58 | simulated, one density | same |
| Same, 25 000 shots, behind the rear head | - | target 0.85 | 0.70 (0.71) | simulated, two densities; Goodman | same |
| M4 x 10 low head 10.9: stress / head | 594 MPa / 4.2 kN | 940 / 7.3 kN | 0.63 / 0.58 | hand on simulated | `hand.json` |
| Body M3 x 25: screw / thread in 2 mm / thin spot with factor 3 | 447 / 131 / 283 MPa | 940 / 265 / 460 | 0.48 / 0.49 / 0.61 | hand, friction and factor assumed | `hand.json` |

Loads, pad stiffness and the limb's place are FEWER-SCREWS' and HOLDER-PINHOLE's, unchanged. Shapes: `FrontLimbHolder` drawn in the model equals his STEP to 0.001 mm3.

## Decisions
- 2027-01-01 Decided: work from today's export, no SolidWorks call; why: it is the last whole-bow read, and `HandleWoodRight` was open unsaved in SolidWorks.
- 2027-01-01 Decided: M3, not M4, for the front holder; why: the screws are 8.0 mm apart, M4 heads are 8.0 across. Moving the holes leaves no edge.
- 2027-01-01 Decided: 7 mm plate, pads' side unchanged; alternatives 6 mm (u 0.94 to 1.00), 6.5 mm (u 0.82, one density); why: margin for about 2 g a side, pad keeps its height.
- 2027-01-01 Decided: pads' studs flush too; why: with the screws gone they would be the only bumps left.
- 2027-01-01 Decided: rear holders get low heads, not countersunk; why: the joint has to slide on the pin, a cone holds it.
- 2027-01-01 Decided: the M4 x 30 at the body's rear stays; why: 2.5 mm of metal under it, and HANDLE-SKIN is redrawing that surface.
- One read-only subagent read the screw shop's pages (prices not checked by a second read).

## Next steps
After his yes: write the size tables for a CAD task (holder, pad stud, riser's four front holes, rear holder, pin 12.5 instead of 12, slot master's `FrontBolts` and right outer
plate), the changed lines of `screws_from_kits.csv` and `shopping_list.csv`, and the press-test line in `docs/mfg/CUT_GATE.md` (765 N belongs to today's holder).

## Open for Gabriel
Are you okay for sinking these screw heads flush, for cleaner looks? Picture: `docs/cards/SCREW-HEADS_heads.png`.
