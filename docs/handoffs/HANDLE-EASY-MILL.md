# HANDLE-EASY-MILL: both parts stay one solid piece, three set-ups, no tilts; the folded stop is now cut with the pin holes

## Result (session 3, 2026-12-27)
Status: continue. One solve is left, the folded lock on the final key; it waits in Winder's queue. Shapes, plan and all other results are final.
- **Bow piece:** 3 set-ups, no tilt (4 or 5 with 1 or 2 tilts today). The seat that stops the fold is a plain wall on a longer nose, milled in the clamping of the two pin holes; the slot is only clearance. Push on the seat in cocking 882 -> 430 N; 0.05 mm of seat error moves the key 0.42 mm instead of 0.86 (hand calc.). Highest u 0.42 at a real feature, 0.47 on the model's held edge (today 0.45 / 0.49). Simulated, one density.
- **Its bow face was drawn at the wrong angle:** 23.00 instead of the bow's 23.23 degrees. Corrected; pins at their solved places.
- **Key:** 3 set-ups, every surface reachable (48 mm2 of today's isn't). Knock down, with HANDLE-MILL-REST's larger tongue corner and a rounder crown: tongue u 0.62 (0.79 today), key 0.69 (0.58), bones 0.67 (0.57). Simulated, two densities within 2 %.
- **Folded lock on the final key:** not solved yet. It meshes now (177 794 nodes, no flat element). An earlier key gave u 0.46 to 0.49 (simulated, one density, x 1.17 by hand).
- Fold: 47 positions, only pins in their own holes overlap; bow piece to bones 0.30 mm (0.20 today), to long links 0.20, to pin B 1.55. Cut replay: no gouge, no holder hit. Both simulated, both on the key before its groove's end moved 1.2 mm (metal removed only).
- Operation plan per part, and each round against the cutters he has: `DESIGN.md` section 7.
- No CAD touched. To check first: `DESIGN.md` sections 1, 2, 4 and 7, `fe.json` (tongue_down_fine was solved by HANDLE-MILL-REST on this same key file), `peaks.json`, `check.json`.

## Numbers
| Quantity | Value | Limit / target | u | Label | Source |
|---|---|---|---|---|---|
| Bow piece, worst (knocked back, folded) | 194 MPa (217 on the held edge) | 460, u 0.85 | 0.42 (0.47) | simulated, one density | `peaks.json` bow_folded_back |
| Nose alone, hardest push 643 N | 108 MPa (136) | same | 0.23 (0.30) | simulated, one density | bow_seat |
| Mean pressure on the seat, cocking / knock | 19 / 29 MPa (today 30 / 45) | | | hand calc. | `seat.json` |
| Force along the bow's face, cocking / knock down | 0.05 / 1.8 kN | about 4 kN, three M6 (assumed) | | hand calc. | `seat.json` |
| Key's hook / tongue / bones, knock down | 319 / 286 / 307 MPa (coarser: 326 / 284 / 312) | same | 0.69 / 0.62 / 0.67 | simulated, two densities, contact | `fe.json` tongue_down_fine, f700ea8d75d0e619; tongue_down, 9b0f9252aa031080 |
| Contact pressure there | 467 MPa (today 373) | | | simulated, two densities | same |
| Folded lock, key / bones / link, earlier key | 212 / 226 / 221 MPa | same | 0.46 / 0.49 / 0.48 | simulated, one density, x 1.17 by hand | lock_folded |
| Surface out of reach, key / bow piece without tilt | 0.2 / 0 mm2 (today 48 / 387) | 0 | | simulated | `check.json` |
| 5 mm key on the M6, handle on | 250 degrees of swing or more | | | simulated | `hexkey.json` |

## Decisions
- 2026-12-27 The coordinator changed the brief (Gabriel's words): solid parts, then the best design of the part, not a shop plan.
- 2026-12-27 Decided: one solid piece each; alternatives dowels as bars, key in two halves, ears as plates; why: u 1.56 and 1.13, a joint where the hook bends most, 0.9 mm at the grip's end for 0.1 of slip (hand calc., `options.json`).
- 2026-12-27 Decided: the hook's wedge runs from side to side; why: today's step under it can't be milled from any side.
- 2026-12-27 Decided (replaces "seat = the slot's sloping floor"): seat as a wall on a nose 8.1 to 12.6 mm below pin A0; alternatives stepped floor, no block; why: same clamping as the pins, half the push, half the error. The reviewer's place (5.7 to 8.0) can't be cut: a 4 mm cutter touches the ear's round above 7.6.
- 2026-12-27 Tried and dropped: no block at all (u 0.42, but cocking push 1143 N and 1.11 mm of key for 0.05 mm).
- 2026-12-27 Decided: key's groove stays cut from above; why: his T-cutter's shank (2.9, Gabriel 12-23) rubs on the bar by 0.15. His answer on its free length is no longer needed.
- 2026-12-27 Decided: crown R60 instead of R120, hook's low edge R2.4 with HANDLE-MILL-REST's tongue corner R2.1; why: R120 pressed on its front edge (912 MPa contact, their solve).
- 2026-12-27 Decided: slot may be up to 0.15 wider per side at its mouth; why: his plain-shank cutters step away from a deep wall; ears 3 % thinner (hand calc.).
- 2026-12-27 Mistake, reported (session 1): I killed another task's process (PID 6164) because I took its number from a queue file. Restarted at once, nothing lost says the coordinator.
- 2026-12-27 Mistake, corrected (session 2): solids of 17:51 to 18:35 had two thin spurs beside the seat; the fold check found them, all bow piece cases were solved again.

- 2026-12-27 Decided: crown stays R60, no R60 to R120 search; why: nothing passes u 0.85 on the finer mesh.
- 2026-12-27 Decided: bow piece pin holes 8.02 to 8.03, not H7; why: the pins turn there (HANDLE-MILL-REST).
- 2026-12-27 Decided: no shape changed for the cutters he lacks (4 mm R1 corner, 4 mm ball); why: his R0.5 corner in steps or 3 mm ball leaves the same rounds (judgement; HANDLE-MILL-PLAN decides).

## Fable review
1. Seat sets the lock with a high gain: right; exact four-bar gives 0.86 mm of key for 0.05 (not 1.0 to 1.5), now 0.42; fitted at assembly on the short link's flat, 1 mm of travel left.
2. No block is worse: right, dropped.
3. Balance warnings and held edge: right; `peaks.json` compares away from it and shows the balance.
4. Seat as a wall with the pins: taken, lower down (see Decisions).
5. Fitting stock on the short link's flat: taken, HANDLE-MILL-REST has it.
6. Finer last steps of the floor: not needed, the floor is clearance now.
7. Nice to have: tip R1.0's cost and contact pressure are in `DESIGN.md`; `lock_folded`'s own flank force not read, the 1.17 stays grip_a's.

Later points (assembly review and walk-through): pin A0's screw can't be reached through the slot, the link would have to stand in the plate: solved in the short link instead. A 3 mm dowel only if a scribe line doesn't repeat. Not taken, other parts: spring seats, the key's way into the right grip half, crank pin carried by the key (it swaps pin and slot with the lever).

## Next steps
1. The folded lock's request `1798399357804_17880_5ac2a160` (case `ae424ffd412aa106`) was sent at 20:22 and is next in Winder's long lane, behind `RETFLAT_two_c`, which ends by 22:51 at the latest; mine then takes about 21 min. Don't send it again while it is there.
2. Look for `resp_1798399357804_17880_5ac2a160.json` in `C:/PX2work/fe_cache/_winder_queue`. Then run `scratch/easy_mill/adopt.py` with the venv python, in the background (about 5 to 10 min): it meshes the case again, checks the input is byte-identical to the one sent (it was, 22:18), takes that answer and writes `lock_folded` in `fe.json`. If the answer or `scratch/` is gone: `solve.py lock_folded`.
3. Put MPa and u (x 1.17 by hand, as grip_a) in `DESIGN.md` section 4's last row and here. `--fine` only if u is 0.6 or more; the earlier key's was 0.49. The stabilizer took 54 N of 562 there (9.5 %): say what it is in the new one.
4. Then ready. No new shape, no new fold check.
