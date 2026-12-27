# FRONT-SAFE: no screw left near a limb, a dot that shows a swapped cam, cap screws in 12.9 only, at their limit in a dry fire

## Result (session 2, 2026-12-27)
Status: ready. **No CAD file changed.** Three edit scripts wait for SMALL-EDITS-CAD; they pass the static check of `tools/cad_rehearse.py` and **have never run in SolidWorks**.
- **Cushion:** today's M3x8 stops 1.4 to 1.6 mm from the limb; an M3x10 from the kit overlaps it in every pose. A closed hole alone does not stop an M3x10, so the screw goes: hole closed, a printed stud snaps into the holder's present hole. Stiffness 8 % under today's (simulated).
- **Cams:** each fits the other side turned over, with no overlap, and the string then runs about 4.1 mm low. No free shape guard found (reasoned). Gabriel's dot: 4 wide, 0.6 deep, margin 1.64 in a dry fire and 4.7 in a shot. It makes the swap obvious, not impossible.
- **Cap screws, the thin margin:** up to 3640 N each in a dry fire. In 12.9 the pull and twist give u 0.78. **Add all the bending from the leaning cap and the screw's skin reaches u 0.93 to 1.00 with today's clamp, 0.88 to 0.94 with the one-piece clamp: over the 0.85 target, just at yield.** 10.9 goes over yield (1.17), 8.8 already without bending (1.34). Breaking is further off (12.9: 0.74, bending left out). A normal shot is fine: 0.58 with bending. So 12.9, 1.2 N·m, blue threadlocker, paint line, new screws after a dry fire.
- **Post nuts:** handed to RETAINER-FLAT, unfinished when read (6e76268c).
- **Relaxing without a press:** in the string sheet with conditions; judged on paper, not tried.
- **Sheets:** bench sheet section 8, string sheet section 8, cap screw grade in the order lists.

Auditor first: `cap_joint.py` (stiff cap, friction 0.10 to 0.20 assumed, bending beside u and not in it) and the unsolved instants in `cushion_gap.json`.

## Numbers
Files are in `docs/cad/FRONT-SAFE/` unless named.

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| M3x8 tip to limb: rest / full draw / shot / dry fire | 1.63 / 1.44 / 1.42 / 1.38 mm | no contact | - | simulated, cushion 26 to 50 MPa assumed | `cushion_gap.json` |
| Same, instants the root model did not solve (some shot, 5 to 13 % of dry fire) | at least 0.69 mm | no contact | - | statics bound | same |
| M3x10 tip to limb | -0.37 to -0.62 mm; bound -1.31 | no contact | overlaps | simulated | same |
| Cushion stiffness: today / hole closed / with stud | 38.7 / 33.1 / 35.7 N per 0.1 mm | today's | -8 % | simulated, linear, one density | `cushion_fe.json` |
| Stud to nearest part checked | 9.6 mm | - | - | simulated, cocked pose only | `stud.json` |
| Swapped cam: overlap / outline difference / string height | 0 mm3 / 0.0 / about -4.1 mm | - | - | simulated on solids | `cam_dot.json` |
| Dot, dry fire: 93.5 MPa x 3 | 281 MPa | 460 | margin 1.64 (≥ 1.3) | simulated, two densities; factor 3 assumed | same |
| Dot, shot, 25 000 cycles: 24.1 MPa x 3 | 72 MPa | 338 | margin 4.7 (≥ 1.3) | same | same |
| Dot hidden from above | cam 240 to 250 deg from cocked | seen at rest and cocked | - | simulated on solids | same |
| Pull per cap, dry fire: today / one-piece clamp | 3300 / 2910 N | - | - | simulated | `cap_load.json` |
| Pull per cap, shot | 1020 / 886 N | - | - | simulated | same |
| Highest screw pull, dry fire | 3640 / 3400 N | - | 12.9: 0.78 / 0.77; 10.9: 0.91 / 0.90; 8.8: 1.34 / 1.32 | hand, on simulated load; no bending | `cap_joint.json` |
| Same with all the bending at the skin (179 to 307 MPa today) | 1096 / 1029 MPa | 1100 yield (12.9) | 12.9: 1.00 / 0.94; 10.9: 1.17 / 1.09 | hand, elastic, simple sum, stiff cap (upper value) | same |
| Highest screw in the shot, bending added | 643 / 625 MPa | 1100 | 0.58 / 0.57 | hand | same |
| Clamp thread, 2.9 mm in 7075, dry fire | - | 0.85 | u 0.69 / 0.65 | hand | same |
| Cap screw fatigue, 25 000 cycles | - | 0.85 | u 0.29 / 0.25 | hand | same |
| Sideways load on a cap in the shot, against friction | 634 to 656 against 326 to 755 N | friction holds | not at the low end | simulated / assumed 0.2 | same |
| Strap run at 250 / 240 axle to axle | 85 to 107 / 112 to 140 N | cord 100 kg | - | hand | `relax.json` |
| Limb strain under the strap at 240 | 0.45 % | 0.77 % | - | hand | same |

**Geometry:** SHA-256 of nine part files compared with the records, all match: seven in `data/cad_sync/`, CableKnob in the MOUNT-TAKEUP snapshot, RearLimbHolder in HOLDER-PINHOLE's.

**Corrected against BENCH-FRONT's notes:** the clamp's cap holes are blind, 4.0 deep, so an M3x10 bottoms and leaves the cap loose (they said it ends 0.1 from the limb). With today's 6 mm rear holder an M4x12 reaches exactly the hole's floor, not 1 mm past it. Strap force is 85 to 107 N per run, not 45 to 60.

## Decisions
- 2026-12-27 Decided: no screw in the cushion, a printed stud instead; alternatives closed hole with M3x8 (an M3x10 still reaches the limb), a larger holder hole (more CAD); why: the only one where no screw can reach. It goes further than the spec's "close the hole", at no cost and with nothing to machine.
- 2026-12-27 Decided: Gabriel's dot, at (-16.5, 17.5) on the string side; alternative a shape guard: cam and gaps are symmetric, none found for free; why: 4.2 mm of metal there, low stress, his own 4 mm R0.5 cutter.
- 2026-12-27 Decided: cap screws 12.9 only in the order lists; alternative 10.9 (u 0.91); why: no shape change. With bending counted 12.9 has no margin left in a dry fire; it is accepted here because the bending comes from the cap leaning, so it eases once the skin gives (reasoned, not solved), and the screws are changed after a dry fire. A larger screw is the shape fix and needs a CAD change.
- 2026-12-27 Decided: don't retighten a glued cap screw, look at its paint line; why: turning it breaks the threadlocker.
- 2026-12-27 Decided: the strap method goes in the sheet; why: 107 N a side at rest, 3.3 J at most at 240. Conditions: never cocked, tape stops, second slack loop, stop at 240, eye protection. That he owns a ratchet strap is not confirmed, so cord and stick is written beside it.

## Next steps
None for this task. For SMALL-EDITS-CAD (1 to 4, 6) and the coordinator (5):
1. Order: `cushion_edit.py`, `asm_edit.py` (takes out the four M3x8 at the cushions; M3x8-1 may be the seed of a pattern or mirror, look first), then `cam_dot_edit.py` after any other LeftCam change.
2. Expected: cushion 1486.86 -> 1580.0 mm3 (`LimbCushion_new.step`), LeftCam 6899.473 -> 6892.570 mm3.
3. `sketch_quality`, `edit_test` and `patch_audit` rows come from that session: nothing here ran in SolidWorks.
4. Then lower the M3x8 count by 4 in the order lists and read the stud's clearance at rest.
5. Cap screws: to bring the dry fire under 0.85 with bending, look at M4 in place of M3, or a contact face that keeps the cap from leaning. Neither was worked out here.
6. Before printing four: print one stud, on its side, and try the snap. Its fit and strength are only estimated.
7. Merge: `docs/procurement/shopping_list.csv` conflicts with main (seen 12-27 23:33), only because row F04 (changed here) touches row F05 (changed on main). Keep F04 from this branch and every other row from main.
