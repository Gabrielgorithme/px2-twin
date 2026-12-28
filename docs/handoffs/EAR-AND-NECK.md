# EAR-AND-NECK: both weak spots have a shape under 0.85; the lever's neck stays over yield only for a snap-back with the body clamped

## Result (session 1, 2026-12-28)
Status: ready.
- **Bracket ear** (small sheet bracket that holds the bolt arm): bend it up along its whole side (18.15 + 5 mm) instead of the front 5.65 mm. No slot, no sharp corner beside the bend; the low part 9 high, an R3 step up to the tall part, inside radius 2.5 = the true bend radius. Same 2.5 sheet, 5052-H32. Worst dry fire, 280 N at the ear's middle: **u 0.62, 0.59, 0.53 at three densities** (120, 114, 102 MPa, falling as the mesh gets finer; front screw head as a real body), was 1.16 off the corner and 2.9 in it.
- **Lever's middle arm, neck by the rear pin:** 0.5 mm more on its back (R25 → 25.5), R40 → R60 on to the elbow, both halves. Lever snapping back with the crossbow in hand (1670 N): **u 0.75 / 0.79 at two densities**, was 0.92 / 0.97.
- **What is left: 2708 N is not under yield.** That is the crossbow clamped so it can't jump. 560 / 590 MPa in a point, about 500 beside it (u 1.09), against 460. It needs about 3 mm more metal (hand estimate); the folded arm has 1.2 mm of room there, 0.70 after this change.
- **FEWER-SCREWS' neck figure (592 MPa, u 1.29) was too low:** eye clamped, coarse mesh. On its pin, today's neck reads 687 MPa, u 1.49, at the same 2708 N.
- Two caveats, below: the neck's very highest point is a sharp corner of the drawing whose reading grows with the mesh; the bolt arm's M2 hinge screw bends before the ear sees 280 N.
- Both edits are in `docs/cad/FEWER-SCREWS/bracket_edit.py` and `midarm_edit.py`, named sizes, **never run**. No CAD changed.
- Auditor first: the hold `half` in `midarm.py` (one half, eye on its pin), and the zones in `ear.py` (0.5 mm off the screw heads, as FEWER-SCREWS).

## Numbers
CalculiX, elastic. Yield: 5052-H32 193, 7075-T6 460 MPa. Loads: 280 N (string's push on the bolt arm), 1670 N (LEVER-LAND), 2708 N (TOY-STOP, upper bound).
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Bracket new, front head pushes as a body: bend / plate / ear | 120, 114, 102 / 82, 80, 95 / 59, 61, 62 MPa | 193; 0.85 | **0.62, 0.59, 0.53** / 0.42, 0.41, 0.49 / 0.32 | simulated, three densities, 5 to 20 % apart; the peak sits where the 0.5 mm zone round the rear head starts | `docs/fe/fewer_screws/ear_results.json`, `-5:0:mid-head:1.1`, `:0.8`, `:0.65` |
| Same, both heads held rigid as in FEWER-SCREWS: plate and bend | 127, 113 MPa | 193 | 0.66, 0.59 | simulated, two densities (12 % apart) | same, `-5:0:mid:0.8`, `:0.55` |
| Metal 0.1 to 0.5 mm from a rigidly held head: today's two in line / new | 331 / 240 MPa (u 1.24) | - | not a margin: the hold's edge | simulated | `bracket_results.json` solve; `-5:0:mid:0.55` |
| Ear with a 3 mm slot, bent from x 5.6 / 7 / 10.25 | 265 / 300 / 359 MPa | 193 | 1.37 to 1.86: no | simulated, one density | `5.6:2.5:mid-free:0.7`; the other two early runs, not kept |
| Whole 280 N at the arm's real place, 6.25 beside the ear: bend / spring hole's rim | 182 / 466 MPa | 193 | 0.94 / 2.42, not reachable (below) | simulated, one density | `-5:0:arm:0.8` |
| Bracket volume | 1344.22 → 1460.34 mm³ | - | +0.3 g | model | `ear.py` |
| Room round the added metal: spring / bolt arm / sear swinging | 1.95 / 3.79 / 8.55 mm | 0 | free | simulated, rigid | `docs/cad/EAR-AND-NECK/ear_room.json` |
| Neck, 1670 N: today / new | 424, 447 / 345, 364 MPa | 460; 0.85 | 0.92, 0.97 / **0.75, 0.79** | simulated, two densities (0.2, 0.15 mm; 5 % apart) | `docs/fe/fewer_screws/neck.json`, `snapfree` rows |
| Same, more than 0.5 mm from that point, new | 295, 309 MPa | 460 | 0.64, 0.67 | simulated, two densities | same |
| Neck, 2708 N: today / new | 687 / 560, 590 MPa | 460 | 1.49 / 1.22, 1.28 | simulated | same, `snap` rows |
| Smaller step, +0.4 and R50, 1670 N | 368 MPa | 460 | 0.80 | simulated, one density | `half+0.4+50:snapfree` |
| Metal per half | +290 ± 8 mm³ (0.8 g) | - | at most 1.6 mm thicker, half way to the elbow | model | `midarm.py`, `thicker` |
| Room over the lever's whole swing: outer arm plate / arm spacer / trigger | 1.20 → 0.70 / 2.23 → 1.73 / 3.98 → 3.63 mm | 0 | free | simulated, rigid, as drawn | `docs/cad/EAR-AND-NECK/neck_room.json` |
| Trigger's room at the rear stop, toe / front / nose | 2.50 / 1.95 / 1.30, changed by 0.00 | 2.50 / 1.90 / 1.25 | as TRIGGER-TOUCH | simulated | same |

**The neck's highest point.** The round at the scallop's foot runs out into the plate's edge at (-38.8, 7.9, 0): a sharp corner in the drawing, so the reading climbs with a finer mesh and never settles. New neck at 1670 N: u 0.75, 0.79, 0.83 (0.06 mm), and 0.91 at 0.04 mm (from the 2708 N row). Today's shape climbs the same way (1.02 at 0.06 mm). The high spot is about 0.2 mm wide; 0.5 mm away the metal reads u 0.64 to 0.67 on every mesh. Break that edge by hand (0.2 to 0.3 mm).

**The hinge screw is the weak link, not the ear.** The arm hangs 6.25 mm beside the ear on an M2 screw. By hand an 8.8 M2 bends at about 118 N there, the spring hole's rim is then near u 0.77. A 12.9 would carry about 200 N and put the rim over yield: **buy it in 8.8, not 12.9.** Whether 280 N reaches the hinge was never shown (SMALL-PARTS' 833 N·mm on the stop screw suggests about 128 N). This task didn't change it: the tall part is today's.

## Pictures, old against new
`docs/cad/EAR-AND-NECK/bracket_ear.png` (bracket), `docs/cad/EAR-AND-NECK/lever_neck.png` (lever). Made by `pictures.py`.

## Decisions
- 2026-12-28 Decided: ear bent along the whole side; alternatives a milled slot (still over yield), 6061 or 7075 (at R = 1 x thickness they are likely to crack, handbook); why: lowest stress, same sheet, one bend, no slot to mill.
- 2026-12-28 Decided: the two screws in line stay (y 0); a front screw at y 2.5 puts the plate at u 0.93.
- 2026-12-28 Decided: drill and countersink the two screw holes after bending: the heads end 0.7 mm inside the bend's zone.
- 2026-12-28 Decided: neck +0.5 with R60; alternatives +0.4 / R50 (0.80 on the coarser mesh, about 0.84 on the finer: no margin), +0.7 (0.5 mm of room left, elbow round could not be modelled); why: least round step under 0.85 at both densities.
- 2026-12-28 Decided: the front screw head as a real body for the bracket's verdict; the rigid hold's edge gave 182 MPa 0.2 mm from the head. The zone "bend" now leaves out 0.5 mm round the heads as the plate's always did; the ring left out has its own row.

## Next steps
For POSTS-SCREWS-CAD, on a copy first: `midarm_touch_edit.py` (TRIGGER-TOUCH), then `midarm_edit.py`, and `bracket_edit.py`. Both pass `tools/cad_rehearse.py check`. Sketch-quality, edit-test and patch-audit tables come from that session: they need SolidWorks. Watch: his round at the arm's elbow must rebuild on the R60 (it did not fit at full size in my model); the bend's extrude direction is read and refused if unclear.
