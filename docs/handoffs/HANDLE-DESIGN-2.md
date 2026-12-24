# HANDLE-DESIGN-2: wood grip on two metal bones, finished; every part holds with u 0.58 or less

## Result (session 3, 2026-12-24)
Status: ready.
- One finished shape, down and folded: `docs/handles/fold/option2/` (`DESIGN.md`, STEP, GLB, stills, `motion.gif`, `lock.gif`). Lock: the catalogue's Thumb bolt. No CAD touched.
- **No custom steel parts** (Gabriel 12-24, through the coordinator): bolt and pads are now 7075. Bought steel is used in stock lengths.
- **Strength, knock 55.4 N m (assumed), limit 460 MPa:** highest is the base and hub, grip down, u 0.58 (simulated, converged). Lock: bones u 0.45, bolt u 0.43 down; 0.36 / 0.38 folded (simulated, one density). Cocking u 0.33 at most.
- **The old lock figures (u 0.87 and 1.13) were a model fault:** the face picker was a 600 mm cylinder, so the contact stopped at r 15.7 instead of running to the ribs' front. The solves that never ended had the bolt start clear of the wall and float off; it now starts 0.004 mm into it.
- The rising 285 MPa on the folded base was the end of a held strip. By contact on the bow: 220 MPa, converged.
- Clearances rechecked on the final bodies: 22.2 mm to the arm's sweep, no overlap over 0.5 mm3 except the 8 mm pin in its own hole (0.93). Slip zone unchanged.
- Open: bare 7075 on 7075 needs grease; its wear is not simulated.

Audit first: `fe.py` (`wall`, `pair_case`, `block_case`), `solids.py` (`bolt`, `rib_root`).

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source |
|---|---|---|---|---|---|
| Bones, lock down / folded | 207 / 164 MPa | 460 | u 0.45 / 0.36 | simulated, one density | `4ffa825a2fa653a7`, `9fa8b90b73a6273f` |
| Bolt (7075), lock down / folded | 199 / 173 MPa | 460 | u 0.43 / 0.38 | simulated, one density | same |
| Base and hub, grip down | 265 MPa | 460 | u 0.58, cocking 0.33 | simulated, converged | `56c051d675f54ce0` |
| Base and hub, folded, on the bow | 220 MPa | 460 | u 0.48, cocking 0.28 | simulated, converged | `d6c439437b167123` |
| Bones at the over-folding stop | 153 MPa | 460 | u 0.33 | simulated, converged | `360ad9f0de472843` |
| Give at the grip end under the knock, 7075 / steel bolt | 0.12 / 0.10 mm | - | - | simulated, before the R1.1 | `4c385b73052f2793`, `569e45cd9a382ccd` |
| Base and hub / folded grip to the arm's sweep | 22.2 / 27.6 mm | 2 mm | + 20 mm | geometry | `numbers.json` checks |
| Slip zone, corners 0.2 / 0.1 mm | 2.45 to 3.55 / 2.5 to 3.3 mm | as small as possible | - | simulated | `numbers.json` lock |
| Wedge out against greasy friction, 23.6 N m | 97 against 223 N | holds | x 2.3 | hand calc. | same |
| Metal over / under the front groove | 3.89 / 6.13 mm | card 3.0 | - | geometry | `dims.json` |
| Mass in / out | 332 / 343 g | - | - | geometry | `numbers.json` |

## Decisions
- 2026-12-24 Decided: Thumb bolt instead of the Button; alternatives Button 2; why: its two side plates are this option's bones, only two pads show, no ear behind.
- 2026-12-24 Decided: bones as wide as the oval, so they show as two metal lines; alternative buried bones; why: that is the option's idea, and it needs no thin wood.
- 2026-12-24 Decided: bolt and pads in 7075, greased (reverses the C45 bolt); why: Gabriel 12-24 through the coordinator, "no custom steel parts"; it is also stronger here, and bolt and pads weigh 38 g less.
- 2026-12-24 Decided: the crown of the wood widens to 44 mm under the bow; alternative a separate shelf; why: one shape is both the taper and the stop for the hand.
- 2026-12-24 Decided: no finger scallops; why: folded they press into the palm.
- 2026-12-24 Decided: 150° kept, and the cheeks above z -24 not slimmed; why: 130 to 165° feels the same; four M4x30 bolts go through the cheeks.
- 2026-12-24 Decided: stop screws 0.5 mm proud and the base's lower edge R3; why: the tail's R5 round cut 10 mm³ into the base.
- 2026-12-24 Decided: R0.8 along the front groove's floor, 0.9 mm off the bolt's ribs, R2.5 between hub and base foot; why: sharp inside corners gave false peaks and would crack.
- 2026-12-24 Decided: FE solves run outside the shared slot, only the STEP building inside it; why: a solve just waits for Winder and blocked one of two places.
- 2026-12-24 Decided: the bolt's front ribs run on beside the hub, 6.6 mm wide and 3.4 mm high; alternatives a larger floor round, a thicker neck; why: the hub pushed on an overhanging nose, which put 1.5 times the force on the edge of the groove. Narrower than the nose, so a cutter from the side reaches everything.
- 2026-12-24 Decided: R2.5 where the hub runs into the plate, three edges; alternative leave it sharp; why: a sharp inside corner, 450 MPa and rising with a finer mesh.
- 2026-12-24 Decided: lock solved without friction and with the loaded wall only; alternative friction 0.1 on both walls; why: far fewer steps, and the other wall never touched in the first contact solve.
- 2026-12-24 Decided: front ribs start at r 10.3 instead of 11.5, and R1.1 between ribs and nose; alternative none needed for strength; why: spreads the load, and that corner was sharp. No clash, same tools.
- 2026-12-24 Decided: dowels 8x24 and 5x20, set screws M5x8; why: lengths sold as they are, nothing to shorten.
- 2026-12-24 Decided: folded base solved by contact on the bow's flat face; alternative the held strip; why: the 285 MPa that kept rising sat at the end of the strip, not on the part.


## Next steps
None. The coordinator asks Gabriel; CAD tasks come only after his answer.
- History: `docs/handoffs/_log/HANDLE-DESIGN-2.md`.
