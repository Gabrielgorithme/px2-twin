# LEVER-LAND: a lever let go after cocking overloads the body's plates; lowered by hand it doesn't

## Result (session 2, 2026-12-28)
Status: needs_human. No simple shape cures it (the spec's stop), so no edit script and no CAD change.
- **Let go after the catch (1.25 J at the folded place), the plates go over yield: about 580 to 640 MPa of 460, u 1.3 to 1.4; fatigue (338) u 1.7 to 1.9.** With 2 % damping (assumed) about 500 MPa, u 1.1 and 1.5. Simulated.
- **Why:** the front of the body hangs on slim bars, 170 mm long, between the slots. It gives 5.7 mm per 100 N a side. The landing throws it up 6 to 7 mm, and the bars bend at their ends. It is not a dent at the touch, and not the front slot's bottom end: the work ahead held the front, or the plate 15 mm behind the touch, so it could not see this.
- **Worst spots:** middle plate, front end of the straight slot (x -15.5, z 8.9); outer plate, rear end of the upper slot (x -165.8, z 15.1).
- **Lowered by hand it holds.** Up to 0.25 J left at the folded place (grip at 3.6 m/s) gives about 270 MPa, fatigue u 0.80. Under 0.06 J the lever does not reach the plates.
- **Tried, too little:** soft pad -6 to -14 %; outer plates 3 mm instead of 2, -8 %; rounder slot end, no gain. Needed: -37 % for yield at 0.85, -54 % for fatigue.
- The magnet's strip pocket is in the 3D solves; it is not a worst spot. No pad and no moved touch, so LEVER-MAGNET's gaps stand.

Auditor first: `solid.json` against the flat model (table), then the chain and contact terms in `land.py`.

## Numbers
Files in `docs/fe/lever_land/`. "Flat": plane-stress transient model of one side, one density, no damping unless said, first 4 ms. The 3D stress for the same energy is 0.94 of the flat one (last rows); the Result block has that factor in, the rows don't.

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| First touch | 0.45 deg past folded, x -7.7 to -6.3, z 0, middle and outer plate together | - | - | from CAD (12-07 sweep); outlines the same on the 12-27 mesh set | `docs/established/TOY-STOP.md` |
| Energy at the folded place | 1.25 J (1.02 to 1.48 for friction 0.3 to 0.1; 1.714 without) | - | - | simulated, reduced model | same |
| Middle plate, straight slot's front end, 1.02 / 1.25 / 1.484 / 1.714 J | 640 / 618 / 711 / 749 MPa | 460 | 1.39 / 1.34 / 1.55 / 1.63 | simulated, flat | `study.json` |
| Outer plate, upper slot's rear end, same | 556 / 614 / 654 / 788 | 460 | 1.21 / 1.33 / 1.42 / 1.71 | same | same |
| Worst of both at 0.5 / 0.25 / 0.1 J | 403 / 286 / 188 | 338 | 1.19 / 0.85 / 0.56 fatigue | same | same |
| 1.25 J with 2 % damping | 534 | 460 | 1.16 | same, damping assumed | same |
| Other inputs varied once: lever edge 60 to 600 kN/mm, gap 0.30 to 0.60 deg, front masses x 0.5 to 1.5, no guide, softer rear hold, finer mesh | 613 to 684 at the two worst spots | 460 | 1.33 to 1.49 | same | same |
| Lower edge beside the touch, 1.25 J | 450 to 850, local, moves with the assumed edge stiffness | 460 | local dent, not resolved | same | same |
| Force at the touch, one side, both plates | roughly 3 to 5 kN for microseconds; about 0.5 kN with a soft pad | - | - | same, depends on the assumed edge stiffness | same |
| Push along the mid arm, both sides, 1.25 / 1.484 J | 1570 / 1670 N; 1.25 J with a pad 1230 to 1330 | - | - | simulated, flat | same |
| Body's front, rise at 1.25 J | 6.5 mm | - | - | same | same |
| Check, 100 N up on one side: rise, flat / 3D | 6.15 / 5.68 mm | - | - | simulated, 3D two densities (161k, 237k nodes, 0.1 % apart) | `solid.json`, first key 8450dd10eec6e20d |
| Same: middle plate / outer plate worst spot, flat / 3D | 460 / 416; 391 / 373 MPa | - | - | same | same |

**LEVER-RING's 2708 N** is the same event at another place: the push along the mid arm, both sides together, TOY-STOP's 1.484 J case with a body that cannot move. With the body free to jump it is about 1670 N. The 1.7 to 2.2 kN per plate was the touch force; both assumed a stiffer body than his. Scaled by force (hand calculation), the crank holes' edges drop from 782 and 877 MPa to about 480 and 540 (u 1.05 and 1.18, local); with a pad to about 0.9 and 1.0. So a pad helps the holes and the touch, not the plates.

**Not in the model:** friction between parts, the pads bridging the slots, yielding itself (stresses are elastic, so "over yield" means some lasting bend, size not computed), the hand holding the bow (rear held rigid).

## Decisions
- 2026-12-28 Decided: transient model in the plates' plane with a 3D static check, not a 3D transient; why: the body's swing decides, and the two agree within 10 %.
- 2026-12-28 Decided: no shape proposed; why: the slots are the carriage's path, so the bars can't be thicker or bridged, and the lever lies 1.7 mm under the lower one.
- 2026-12-28 Decided: ask Gabriel, though the rule "lower it by hand" stands (12-16); why: that answer was given with the note that this kick was covered, and it is not.

## Next steps
- If (a): one line in the bench sheet and in Play's lever note. Nothing else.
- If (b): a design task for a friction washer at the lever's pivot: 0.4 to 0.6 N m (hand calculation: takes 1.25 to 1.71 J down to 0.25 J over 140 deg), which is 1.9 to 2.8 N at the grip, against the 120 N limit and 88 N today. The arms run 0.1 mm off the plates, so room must be found. It may also hold the lever folded, so look at it with LEVER-MAGNET.
- To rerun: `python docs/fe/lever_land/study.py` (about 50 min), `solid.py today 1.0 0.7` (cached), `picture.py`.

## Open for Gabriel
Are you okay for keeping "always lower the lever by hand after the catch" as the only protection of the body? Picture: `docs/cards/LEVER-LAND_jump.png`.
