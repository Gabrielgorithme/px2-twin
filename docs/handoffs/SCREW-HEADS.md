# SCREW-HEADS: three places go flush with stock screws (Gabriel: yes to all three); sizes ready for the CAD task

## Result (session 2, 2027-01-01)
Status: ready. Gabriel said "All three places". No CAD file changed; the sizes are in `docs/screws/SIZES.md` for SCREW-HEADS-CAD.
- **The part he means is `FrontLimbHolder`** (it holds the TPU pads, `LimbCushion`). Its M4 heads stand out 4.0 mm, the pads' studs 3.6 mm.
- **Front holder:** two M3 x 10 countersunk, plate 7 mm instead of 6, same countersink round the studs. Hardest pad **u 0.73** (today 0.82), two densities. Highest point 3.0 mm lower.
- **Rear holders:** countersunk **fails** (u 1.43). Low heads in a deeper seat, face 1 mm further out. Solved again this session on the proposed shape at today's higher loads:
  ringing dry fire **u 0.72** (today 0.76 on the same mesh); 25 000 shots **u 0.67** at two densities (today 0.73). Highest point 2.0 mm lower.
- **Front of the bow body:** one M3 x 25 countersunk threaded into the right outer plate, nut gone. Hand check u 0.61; thin spot 0.58 mm at the plate's edge.
- Six other proud places stay, one line each in `docs/screws/LIST.md`.
- `docs/mfg/CUT_GATE.md` now holds back the riser's four front edge holes (M3, not M4), the rear holders, and the upper front hole of the body plates (2.5 through the stack).

Auditor first: `docs/screws/rear_flush.json` rows `ring:` and `shotnow:`, then `SIZES.md` parts 4 and 5 (the traps).

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Heads standing out: front holder / rear holder / body head / body nut | 4.0 / 3.0 / 3.0 / 2.4 mm | - | - | read from the CAD export (mesh 0.05) | `docs/screws/heads.json` |
| Front holder proposed, hardest pad, between the holes | 334 (330) MPa, push 844 N | 460; target 0.85 | **0.73 (0.72)** | simulated, two densities | `docs/screws/front_flush.json`, `p7c` |
| Same, screws weakly tightened (1.6 kN) | 343 MPa | 460 | 0.75 | simulated, one density | same |
| Same at today's 6 mm plate | 431 / 462 MPa | 460 | 0.94 / 1.00 | simulated | same, `m3r` |
| Same, 25 000 shots | 250 to 334 MPa | 338 for 0 to max | 0.72 | hand (Goodman) on simulated | here |
| M3 x 10, 10.9, 1.5 N.m, bending and twist | 717 MPa | 940 | 0.76 | hand on simulated, friction 0.10 to 0.20 assumed | `docs/screws/hand.json` |
| M3 swing per shot / thread in the riser | +-15 / 83 MPa | 81 / 265 | 0.18 / 0.31 | hand on simulated | same |
| Rear holder, countersunk, older dry fire, under the front head | 656 MPa | 460 | **1.43, fails** | simulated, one density | `docs/screws/rear_flush.json`, `dry:2600:100LR30` |
| Rear holder proposed, ringing dry fire, pin hole's mouth | 332 (327) MPa | 460; target 0.85 | **0.72 (0.71)** | simulated, two densities, 0.20 and 0.14 mm at the mouth | `rear_flush.json`, `ring:` `:low2` |
| Same at 0.30 mm | 398 MPa | 460 | 0.87, not converged | simulated | same |
| Today's rear holder, same load | 348 MPa (367 at 0.30 mm) | 460 | 0.76 (0.80) | simulated, 0.20 mm | `docs/screws/rear_today.json`, SHOT-RING |
| Rear holder proposed, 25 000 design shots, behind the rear head | - | target 0.85 | 0.67 (0.67) | simulated, two densities; Goodman | `rear_flush.json`, `shotnow:` `:low1` |
| M4 x 10 low head 10.9: tightening / head's pull in the ringing dry fire | 594 MPa / 4.6 kN | 940 / 7.3 kN | 0.63 / 0.63 | hand on simulated | `hand.json` |
| Body M3 x 25: screw / thread in 2 mm / thin spot with factor 3 | 447 / 131 / 283 MPa | 940 / 265 / 460 | 0.48 / 0.49 / 0.61 | hand, friction and factor assumed | `hand.json` |
| Front holder's volume, now / new | 2816.0 / 3580.2 mm3 | - | - | from his STEP | `docs/screws/sizes.py` |

Ring load 2689 N per limb (SHOT-RING), design shot 949 N; friction and clamp (2.5 to 2.7 kN) assumed. The nine part files behind the sizes still have their recorded hashes (checked 17:00).

## Decisions
- 2027-01-01 Decided: work from the export, no SolidWorks call; why: last whole-bow read, and his SolidWorks was in use. HANDLE-REAR-CAD since changed handle parts, not the handle's screws by its log; its heads were not measured again.
- 2027-01-01 Decided: M3, not M4, for the front holder; why: the screws are 8.0 mm apart, M4 heads are 8.0 across. Moving the holes leaves no edge.
- 2027-01-01 Decided: 7 mm plate, pads' side unchanged; alternatives 6 mm (u 0.94 to 1.00), 6.5 mm (u 0.82, one density); why: margin for about 2 g a side.
- 2027-01-01 Decided: pads' studs flush too; why: they would be the only bumps left. The printed pad doesn't change, its nose is cut flush.
- 2027-01-01 Decided: rear holders get low heads, not countersunk; why: the joint has to slide on the pin, a cone holds it.
- 2027-01-01 Decided: the M4 x 30 at the body's rear stays; why: 2.5 mm of metal under it, and HANDLE-SKIN redraws that surface.
- 2027-01-01 Decided: rear holder judged at SHOT-RING's loads, not the older dry fire; why: today's part is listed at 0.80 on them, so 0.58 compared old with new.
- 2027-01-01 Decided: press test limit stays 765 N; why: the limb posts wait for the same test.
- 2027-01-01 Decided: `CUT_GATE.md` edited though the spec doesn't list it; why: it told him he could cut these holes today.

## Next steps
None here. SCREW-HEADS-CAD draws it and changes the screw, shopping and bench lists (`SIZES.md` part 7). Picture he answered: `docs/cards/SCREW-HEADS_heads.png`.
