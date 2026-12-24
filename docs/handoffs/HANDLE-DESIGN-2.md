# HANDLE-DESIGN-2: wood grip on two metal bones is drawn, checked for clearance and pictured; its lock is not proven strong yet

## Result (session 1, 2026-12-24)
Status: continue.
- One finished shape, down and folded: `docs/handles/fold/option2/` (`DESIGN.md`, STEP, GLB, stills, `motion.gif`, `lock.gif`). Lock: the catalogue's Thumb bolt, not the Button.
- Grip 28.4 to 29.5 mm wide (47.1 today), 111 to 119 mm around, 98.5 mm free for the hand. 366 g in for 343 g out.
- 22.2 mm to the arm's sweep (rule 2). No overlap over 0.5 mm³ in any pose tried, except the 8 mm pin in its 8 mm hole.
- Slip zone 2.45 to 3.55 mm short at the grip end, both positions, friction 0.08 to 0.3 (simulated, catalogue engine). 105 N along the grip pushes the bolt shut.
- **Not closed: strength.** Groove floor of the bones u 1.48 (down) and 1.36 (folded), bolt u 3.2 at the knock, both right at a load patch I made too short (3.4 mm, the bolt really touches along about 9). Needs a contact solve, then maybe a shape change. The stop side is fine: u 0.31.
- Base and hub: not solved on the final shape (the first try had flat elements, the fixed shape was still in Winder's queue). Run `fe.py block_down block_folded` first.
- Coordinator's stop finding: covered. R5 on the base side, R15 on the other, R5 at the bow's corner; solved 140 MPa, u 0.31.

Audit first: `fe.py` (`bone_case`: load patches), `check.py`, the wood under the bolt in `core_side`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file (`docs/handles/fold/option2/`) |
|---|---|---|---|---|---|
| Bones at the over-folding stop, knock 55.4 N·m | 140 MPa | 460 | u 0.31 | simulated, converged | `fe.json` bone_stop, `1e1077c6031df1f4` |
| Bones, grip down, groove floor r 21 to 25 | 680 MPa | 460 | **u 1.48**, cocking 0.86 | simulated, converged, patch too short | bone_down, `b48275c6c4dba844` |
| Bolt at its rib | 1170 MPa | 370 (C45) | **u 3.2** | simulated, at the load patch | bolt, `177ef989b68c28a4` |
| Bones, folded, lower groove floor | 624 MPa | 460 | **u 1.36**, cocking 0.79 | simulated, not converged (+16 %), patch too short | bone_folded, `b416bb262152c26c` |
| Base and hub, grip down | not solved on this shape | 460 | card u 0.67 | hand calc., card | - |
| Base and hub, folded | not solved on this shape | 460 | card u 0.67 | hand calc., card | - |
| Base and hub / folded grip to the arm's sweep | 22.2 / 27.6 mm | 2 mm | + 20 mm | geometry | `numbers.json` checks |
| Large hand, folded, to bow / limb holders | 25.3 / 13.2 mm | - | - | geometry | same |
| Slip zone, corners 0.2 / 0.1 mm | 2.45 to 3.55 / 2.5 to 3.3 mm | as small as possible | - | simulated | `numbers.json` lock |
| 105 N towards the hinge | 28 N closing | must not open | - | hand calc. | same |
| Wedge out against greasy friction, 23.6 N·m | 97 against 327 N | holds | × 3.4 | hand calc. | same |
| Metal over / under the front groove | 3.19 / 5.43 mm | card 3.0 | - | geometry | `dims.json` |

## Decisions
- 2026-12-24 Decided: Thumb bolt instead of the Button; alternatives Button 2; why: its two side plates are this option's bones, only two pads show, no ear behind.
- 2026-12-24 Decided: bones as wide as the oval, so they show as two metal lines; alternative buried bones; why: that is the option's idea, and it needs no thin wood.
- 2026-12-24 Decided: steel bolt (C45); alternative 7075, 34 g lighter; why: 7075 on 7075 can gall, and its sharp corners must last.
- 2026-12-24 Decided: the crown of the wood widens to 44 mm under the bow; alternative a separate shelf; why: one shape is both the taper and the stop for the hand.
- 2026-12-24 Decided: no finger scallops; why: folded they press into the palm.
- 2026-12-24 Decided: 150° kept, and the cheeks above z -24 not slimmed; why: 130 to 165° feels the same; four M4x30 bolts go through the cheeks.
- 2026-12-24 Decided: stop screws 0.5 mm proud and the base's lower edge R3; why: the tail's R5 round cut 10 mm³ into the base.
- 2026-12-24 Decided: R0.8 along the front groove's floor, 0.9 mm off the bolt's ribs, R2.5 between hub and base foot; why: sharp inside corners gave false peaks and would crack.
- 2026-12-24 Decided: FE solves run outside the shared slot, only the STEP building inside it; why: a solve just waits for Winder and blocked one of two places.

## Next steps
1. In `fe.py` replace the 3.4 mm wall patches by contact (`fe.contact`, mu 0.1): one bone and half the bolt, load on the nose. Down and folded. `bone_folded` failed once on an inside-out element at h 1.6; it is set to 1.7.
2. If u stays above 0.85: longer contact (ribs tight further along) and a larger round on the groove floor (R0.8 now, deeper groove only inside r 46, where the bone is 12.2 mm out). Turning the bolt won't help: the lower side has 5.4 mm of metal and is at the same stress. Then rebuild everything (`solids.py` without arguments) and run `check.py`, `lock.py`, `render.py`, `lock_motion.py`.
3. Fill the strength table in `DESIGN.md`, then status ready.
- Scripts: `solids.py`, `check.py`, `lock.py`, `lock_motion.py` through `kit/slot.py` with `PX2_SLOT=here`; one part at a time with `solids.py "bone left,bolt"`.
