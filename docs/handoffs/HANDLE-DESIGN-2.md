# HANDLE-DESIGN-2: wood grip on two metal bones; the lock is redrawn and much stronger, its last solves are still to run

## Result (session 2, 2026-12-24)
Status: continue.
- One finished shape, down and folded: `docs/handles/fold/option2/` (`DESIGN.md`, STEP, GLB, stills, `motion.gif`, `lock.gif`). Lock: the catalogue's Thumb bolt.
- **Cause of the weak groove found:** the hub pushed on a nose that overhung the groove. The bolt's ribs now run on beside the hub and carry the push directly.
- First contact solve of that idea, grip down, one density, contact 1.6 mm tall: bones u 0.87 (1.48 before), bolt u 1.13 (3.2 before). The contact is now 2.5 mm tall. **That final shape is not solved.**
- **Base and hub, final shape:** grip down 265 MPa, u 0.58, converged, after a sharp corner at the hub's top was rounded R2.5. Folded 285 MPa, u 0.62, **not converged** (+20 %) at the hub's underside against the bow.
- Clearances checked on the bodies: 22.2 mm to the arm's sweep, no overlap over 0.5 mm3 except pins in their own holes (0.52 to 0.94). Slip zone unchanged, 2.45 to 3.55 mm.
- `fe.json` marks each row as final or earlier shape.

Audit first: `fe.py` (`pair_case`), `solids.py` (`bolt`, `root_rounds`).

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source |
|---|---|---|---|---|---|
| Bones, grip down, earlier rib (9.1 out) | 400 MPa | 460 | u 0.87, cocking 0.51 | simulated, one density | `6426010e6e0d6dda` |
| Bolt, same solve | 418 MPa | 370 (C45) | **u 1.13**, cocking 0.59 | simulated, one density | same |
| Lock, folded | not solved with the new ribs | - | - | - | - |
| Base and hub, grip down, final shape | 265 MPa | 460 | u 0.58, cocking 0.33 | simulated, converged | `56c051d675f54ce0` |
| Base and hub, folded, final shape | 285 MPa, rising 20 % | 460 | u 0.62 so far | simulated, not converged | `d8047994ef65d63e` |
| Bones at the over-folding stop, older groove | 140 MPa | 460 | u 0.31 | simulated, converged | `1e1077c6031df1f4` |
| Base and hub / folded grip to the arm's sweep | 22.2 / 27.6 mm | 2 mm | + 20 mm | geometry | `numbers.json` checks |
| Slip zone, corners 0.2 / 0.1 mm | 2.45 to 3.55 / 2.5 to 3.3 mm | as small as possible | - | simulated | `numbers.json` lock |
| Wedge out against greasy friction, 23.6 N m | 97 against 223 N | holds | x 2.3 | hand calc. | same |
| Metal over / under the front groove | 3.89 / 6.13 mm | card 3.0 | - | geometry | `dims.json` |
| Mass in / out | 370 / 343 g | - | - | geometry | `numbers.json` |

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
- 2026-12-24 Decided: the bolt's front ribs run on beside the hub, 6.6 mm wide and 3.4 mm high; alternatives a larger floor round, a thicker neck; why: the hub pushed on an overhanging nose, which put 1.5 times the force on the edge of the groove. Narrower than the nose, so a cutter from the side reaches everything.
- 2026-12-24 Decided: R2.5 where the hub runs into the plate, three edges; alternative leave it sharp; why: a sharp inside corner, 450 MPa and rising with a finer mesh.
- 2026-12-24 Decided: lock solved without friction and with the loaded wall only; alternative friction 0.1 on both walls; why: far fewer steps, and the other wall never touched in the first contact solve.


## Next steps
1. `fe.py lock_down lock_folded bone_stop` (final shape). Stopped at the end of session 2 after 15 min without a result, no error seen. If the lock still runs over 20 min alone on Winder, go back to the settings that finished in 939 s: size 0.9, curvature 8, h 1.8, friction 0.1 (first contact solve, commit "bolt ribs run on beside the hub, contact solve of the lock").
1b. Folded base: find why the peak at (-319.1, 2.9, -7.6) rises (likely the edge where the hub's underside leaves the bow), round it or show it is only the model's edge, solve again.
2. Where u is 0.6 or more, solve the lock again with `pair_case(..., size=0.45)` for the second density. Target 0.85. If the bolt stays above it: longer or taller contact first.
3. If the shape changes: `shape.py`, `solids.py`, `check.py`, `lock.py`, `render.py`, `lock_motion.py`. The last three were last run before the hub's final round (stills) or are unaffected by it.
4. Fill the strength table in `DESIGN.md`, then status ready.
- History and stopped solves: `docs/handoffs/_log/HANDLE-DESIGN-2.md`. Scripts run through `kit/slot.py` with `PX2_SLOT=here`; `fe.py` runs outside it with `PYTHONPATH` set to the worktree.
