# HANDLE-DESIGN-4: option 4 "Bolster", two metal plates with maple, sliding bolt lock

## Result (session 1, 2026-12-24)
Status: ready.
- One finished option as real solids: `docs/handles/fold/option4/DESIGN.md` (one page), `model/bolster_down.step`, `bolster_folded.step`, stills and motion from the shared `render.py`, a cutaway motion of the lock, two directions not taken in `pictures/directions.png`. No CAD, no twin change.
- Fold 150°, 18° rake. Lock: the catalogue's Thumb bolt, corrected: as on its card the 6 mm plate wall over the groove reached 639 MPa, u 1.39 (simulated, two meshes). Now u 0.71 down, 0.65 folded, 0.47 at the stop and neck, 0.44 at the hub (400 N knock assumed; stresses simulated). The down case moved 10 % between its two meshes, not the 5 % asked; the near-identical shape before gave 0.67 at +4.5 %.
- 3D check on the drawn solids: no overlap locked, opening or swinging (every 5°); 28 mm to the arm's sweep (rule 2 mm).
- Slip zone 2.5 to 3.65 mm short of home at the grip's end; below that it slides home; the yellow mark is covered only at home.
- Weak points: pad for a right hand only; folded, the other hand opens it; grip to trigger 16.9 mm against about 20 (assumed); needs a wooden mock-up.
- Auditor first: `fe_check.py` (contact forces on the groove walls come from balance, not from contact) and `checks.json`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Plate over the bolt's groove, grip down, 400 N knock | 328 MPa | 460 yield, u 0.85 | **0.71** | simulated, two meshes, +10.0 % | `fe_check.json` |
| Same, folded, knocked open | 301 MPa | 460 yield, u 0.85 | **0.65** | simulated, two meshes, +0.1 % | `fe_check.json` |
| Stop root and neck, folded, knocked further | 216 MPa | 460 yield, u 0.85 | **0.47** | simulated, one density | `fe_check.json` |
| Hub notch, down | 199 MPa | 460 yield, u 0.85 | **0.43** | simulated, one density | `fe_check.json` |
| Hub notch, folded | 204 MPa | 460 yield, u 0.85 | **0.44** | simulated, one density | `fe_check.json` |
| Same as row 3, only one stop screw touching | 433 MPa | 460 yield | 0.94 | hand calc. (twice row 3) | `fe_check.json` |
| Worst part in cocking, 23.6 N·m, 25 000 times | 136 MPa | 338 fatigue | 0.42 | simulated, scaled from row 1 | `fe_check.json` |
| Groove walls, bearing in the knock | 207 MPa | 250 (guideline) | 0.83 | hand calc. | `sums.json` |
| Bolt, bending in the knock | 276 MPa | 460 | 0.60 | hand calc. | `sums.json` |
| Base's three M6 | - | 640 MPa | 0.32 | hand calc. | `sums.json` |
| Slip zone at the grip end, edges 0.2 / 0.1 mm | 2.5-3.65 / 2.55-3.4 mm | small, marked | - | simulated outline, friction assumed | `slip_zone.json` |
| Springs shut the bolt against | 0.48 / 0.41 / 0.30 N·m at friction 0.08 / 0.15 / 0.3 | - | - | hand calc. | `slip_zone.json` |
| Play left on the loaded side, grip end | 0.05 mm | - | - | geometry | `checks.json` |
| Distance to the arm's sweep | 28.1 mm handle, 22.3 hub | 2 mm | 20 mm | simulated sweep | `checks.json` |
| Smallest gap to the bow, swinging | 0.29 mm at 8° | no touch | - | geometry | `checks.json` |
| Room along the grip | 99.5 mm | 96 | 3.5 mm | geometry | `checks.json` |
| Girth | 112 to 121 mm | 95 to 117 | 4 mm over near the top | geometry | `checks.json` |
| Hand sliding to the hinge, 105 N | pushes the pad shut with 35 N | never open | - | hand calc. | `checks.json` |
| Mass, all / moving | 380 / 272 g | today 343 g | +37 g | geometry | `model/parts.json` |

## Decisions
- 2026-12-24 Decided: Bolster (plates and wood); alternatives an all-metal skeleton, a one-piece wooden tool handle; why: the load path is the visible shape and the hand still holds wood.
- 2026-12-24 Decided: lock = Thumb bolt; alternatives Hook 3, Button 2; why: flat, fits between two plates, and a sliding hand pushes it shut.
- 2026-12-24 Decided: bolt turned 4° further down, grooves 5 mm longer and 2.5 mm deep with a 1 mm corner radius, plates 7 mm; alternative steel plates; why: the card's own wall yielded (u 1.39) and geometry comes first.
- 2026-12-24 Decided: fold stop on two M5 set screws, R5 / R15 roots and an R5 undercut at the bow's corner; why: the coordinator's 07:25 finding; the two screws are set together within 0.1 mm.
- 2026-12-24 Decided: plates 3 mm thick under the wood (concept: 5 mm); why: the whole plate is solved with the wood carrying nothing in bending.
- 2026-12-24 Decided: shelf lowered so the trigger finger has 16.9 mm, not 11.2; why: about 20 mm is wanted (assumed); a mock-up settles it.
- 2026-12-24 Decided: the plate solves use straight-edged second-order elements, 18 per turn; why: gmsh stops on curved ones in the 1 mm groove radius.

## Next steps
None for this task. The coordinator shows the options to Gabriel; if this one is picked: wooden mock-up for shelf, trigger room and pad first.
