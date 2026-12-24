# HANDLE-DESIGN-2: wood grip on two metal bones, finished; every part holds with u 0.59 or less

## Result (session 4, 2026-12-24, rework after the audit)
Status: ready.
- One finished shape, down and folded: `docs/handles/fold/option2/` (`DESIGN.md`, STEP, GLB, stills, `motion.gif`, `lock.gif`). Lock: the catalogue's Thumb bolt. No custom steel. No CAD touched.
- **No sharp upright inside corner left in any milled part, metal or wood: 0 found on the export** by the new `corners.py` (46 before, in the bones, bolt, core and base). Smallest: R1.1 in the bolt's spring slot; the rest R1.2 or more. Table in `DESIGN.md`, "Making it".
- Named by the audit: bones' back groove R3 (bolt's back corners R3 to match), bolt's waist R3, bolt room in the wood R3, windows really R5.
- Found by the script and fixed too: a 2 mm notch where the neck met the grip at the back (the neck now sinks slowly into the oval), the back ribs' front ends, hair steps on the bolt's nose, the corner under the base's thicker top (R8).
- **Hub into base plate:** no sharp edge left. R2.5 at the top and at the back of the bottom, shrinking to R0.8 between, because the bones turn past at 0.2 mm (side) and 0.5 mm (front).
- **Strength solved again on this shape,** knock 55.4 N m (assumed), limit 460 MPa: base and hub u 0.59 (highest, converged; 0.58 before), bones u 0.45, bolt u 0.40 (one density), folded 0.48 at most. Cocking u 0.34 at most. The lock solves have the neck's edge also rounded along the seam to the wood, 40 mm from the lock: the only difference from the final bone (the mesher stopped on that edge).
- Clearances and overlaps checked again on the final bodies: unchanged, 22.2 mm to the arm's sweep. Slip zone unchanged. Mass 336 g (343 g goes away).
- Open: bare 7075 on 7075 needs grease; its wear is not simulated.

Audit first: `corners.py`, `solids.py` (`root_rounds`, `bone`, `bolt`), `shape.py` (`rear_rib`, `neck_reach`).

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source |
|---|---|---|---|---|---|
| Sharp upright inside corners (over 25 deg, milled parts) | 0 (46 before) | 0 | - | geometry | `numbers.json` inside_corners |
| Bones, lock down / folded | 207 / 164 MPa | 460 | u 0.45 / 0.36 | simulated, one density | `87b48c1feadf743e`, `1e645544959ada1d` |
| Bolt (7075), lock down / folded | 184 / 179 MPa | 460 | u 0.40 / 0.39 | simulated, one density | same |
| Base and hub, grip down | 272 MPa | 460 | u 0.59, cocking 0.34 | simulated, converged | `7fd5372fdd7fd4d6` |
| Base and hub, folded, on the bow | 219 MPa | 460 | u 0.48, cocking 0.28 | simulated, converged | `f777a70c57866746` |
| Bones at the over-folding stop | 152 MPa | 460 | u 0.33 | simulated, converged | `cc7068fa06d080fc` |
| Give at the grip end under the knock, 7075 / steel bolt | 0.12 / 0.10 mm | - | - | simulated, session 3 shape | `4c385b73052f2793`, `569e45cd9a382ccd` |
| Base and hub / folded grip to the arm's sweep | 22.2 / 27.6 mm | 2 mm | + 20 mm | geometry | `numbers.json` checks |
| Slip zone, corners 0.2 / 0.1 mm | 2.45 to 3.55 / 2.5 to 3.3 mm | as small as possible | - | simulated | `numbers.json` lock |
| Wedge out against greasy friction, 23.6 N m | 97 against 223 N | holds | x 2.3 | hand calc. | same |
| Metal over / under the front groove | 3.89 / 6.13 mm | card 3.0 | - | geometry | `dims.json` |
| Mass in / out | 336 / 343 g | - | - | geometry | `numbers.json` |

## Decisions
- 2026-12-24 Decided: Thumb bolt instead of the Button; alternatives Button 2; why: its two side plates are this option's bones, only two pads show, no ear behind.
- 2026-12-24 Decided: bones as wide as the oval, so they show as two metal lines; alternative buried bones; why: that is the option's idea, and it needs no thin wood.
- 2026-12-24 Decided: bolt and pads in 7075, greased (reverses the C45 bolt); why: Gabriel 12-24 through the coordinator, "no custom steel parts"; it is also stronger here, and bolt and pads weigh 38 g less.
- 2026-12-24 Decided: the crown of the wood widens to 44 mm under the bow; alternative a separate shelf; why: one shape is both the taper and the stop for the hand.
- 2026-12-24 Decided: no finger scallops; why: folded they press into the palm.
- 2026-12-24 Decided: 150° kept, and the cheeks above z -24 not slimmed; why: 130 to 165° feels the same; four M4x30 bolts go through the cheeks.
- 2026-12-24 Decided: stop screws 0.5 mm proud and the base's lower edge R3; why: the tail's R5 round cut 10 mm³ into the base.
- 2026-12-24 Decided: R0.8 along the front groove's floor, 0.9 mm off the bolt's ribs; why: sharp inside corners gave false peaks and would crack.
- 2026-12-24 Decided: FE solves run outside the shared slot, only the STEP building inside it; why: a solve just waits for Winder and blocked one of two places.
- 2026-12-24 Decided: the bolt's front ribs run on beside the hub, 6.6 mm wide and 3.4 mm high; alternatives a larger floor round, a thicker neck; why: the hub pushed on an overhanging nose, which put 1.5 times the force on the edge of the groove. Narrower than the nose, so a cutter from the side reaches everything.
- 2026-12-24 Decided: R2.5 where the hub runs into the plate; alternative leave it sharp; why: a sharp inside corner, 450 MPa and rising with a finer mesh. Rework: carried on down both sides and under the plate, R0.8 where the bones pass; the plate's lower edge is R4.5 (was R3) to keep the 0.5 mm gap.
- 2026-12-24 Decided: R3 in the bones' back groove, the bolt's back corners and the wood's bolt room; alternative R1.9 as in front; why: one 5 mm cutter for all three, and the equal radii leave more air at full travel.
- 2026-12-24 Decided: the neck's back edge runs on past the step and sinks into the oval over 20 mm; alternative a round in the notch; why: one coherent line instead of a patch.
- 2026-12-24 Decided: the neck's R3 edge no longer follows the seam to the outer wood; why: metal and wood are flush there.
- 2026-12-24 Decided: lock solved without friction and with the loaded wall only; alternative friction 0.1 on both walls; why: far fewer steps, and the other wall never touched in the first contact solve.
- 2026-12-24 Decided: front ribs start at r 10.3 instead of 11.5, and R1.1 between ribs and nose; alternative none needed for strength; why: spreads the load, and that corner was sharp. No clash, same tools.
- 2026-12-24 Decided: dowels 8x24 and 5x20, set screws M5x8; why: lengths sold as they are, nothing to shorten.
- 2026-12-24 Decided: folded base solved by contact on the bow's flat face; alternative the held strip; why: the 285 MPa that kept rising sat at the end of the strip, not on the part.

## Next steps
None. The coordinator asks Gabriel; CAD tasks come only after his answer.
- History: `docs/handoffs/_log/HANDLE-DESIGN-2.md`.
