# HOLDER-SLIP: the rear limb holder yields a little in two thin places in a dry fire; 1 mm thicker and 1 mm longer in front fixes both when the three screws share the load

## Result (session 2, rework, 2026-12-25)
Status: ready (design only; a CAD task draws it after his yes, question below).
**In one line: with the real, slipping joint his holder as drawn yields in a dry fire: 0.22 % strain through the 1.45 mm wall ahead of the front screw (the worst spot) and 0.13 % at the thin edge behind the rear screw; the screws (12.9, u 0.60) and riser threads (u 0.40) hold.**
- A normal shot loads both too: front wall 233 MPa (u 0.85), rear edge 284 MPa with 0.05 % strain (u 1.03).
- **Proposed (`t1r2e`): 1 mm thicker outward (n 7.5 -> 8.5), front end 1 mm longer (x -28 -> -27), rear round R5 -> R2.** Dry fire, screws sharing: front wall 185 MPa, **u 0.67**
  (two sizes refined there, same value), rear edge 212, **u 0.77**, slot corner 172, **u 0.62**. Shot: 128 / 197 MPa, u 0.46 / 0.71.
- Over 0.85 there: only the rims where shanks press on the hole mouths (middle 336 MPa, 0.03 % strain; front 293 MPa, no strain).
- **Not covered: one screw touching alone.** With the others 0.1 mm loose (extreme), friction 0.1, it carries about 2330 N: M4 u 0.91, threads sideways 1.08 (assumed limit), its hole crushes 1.1-1.8 %, and the front wall yields again if it is the front one. No fix here; Next steps.
- The screws must be 12.9 (8.8: u 1.02 today, 1.11 proposed). The joint slips in every shot (0.02 mm): threadlocker on these three (reasoned).
Auditor first: `docs/dryfire/holder/scan.json` (every holder spot over u 0.80), then `variants.py` (`t1r2e`).

## Numbers
Simulated on assumed friction (0.1, worst), preload (3500 N per screw) and yield curves. Whole holder. u on yield 276 MPa (6061-T6) unless said.
| Quantity | Glued (FIELDS-TODAY) | Real joint, today | Proposed `t1r2e` | Source |
|---|---|---|---|---|
| Dry fire, **wall ahead of the front screw** (free face) | not read | yields, 0.221-0.233 % strain (3 meshes); 0.21 % refined there | 185 / 185 MPa, **0.67** | `docs/dryfire/holder/results.json` |
| Dry fire, edge behind the rear screw | 62 MPa | yields, 0.126-0.133 % (3 meshes) | 212 / 212 MPa, **0.77** | same |
| Dry fire, slot corner | 224 MPa, 0.81 | 227-231 MPa, 0.84 (3 meshes) | 172 / 172 MPa, **0.62** | same |
| Dry fire, former glued corners | 368-391 MPa, 1.42 | 94-126 MPa, 0.46 | 71 MPa, 0.26 | same |
| Dry fire, rim of the holes under the shanks (contact) | - | middle 0.29 % strain (mesh a) | middle 0.03 %, front 293 MPa 0 %, rear 234 MPa 0.85 | `scan.json` |
| Shot 1608 N (E 40, older 154 gr load): front wall / rear edge | - / 55 MPa | 233 / 284 MPa, 0.85 / 1.03 | 128 / 197 MPa, 0.46 / 0.71 (one density) | `results.json` |
| Same, against 264 MPa at 25 000 cycles (assumed) | - | 0.88 / 1.07 | 0.49 / 0.74 | `shot.json` |
| M4 12.9 worst (middle), dry fire | - | 0.60 (8.8: 1.02) | 0.65 (8.8: 1.11) | `results.json` |
| M4 12.9, shot: amplitude against 302 MPa (assumed) | - | 51 MPa, 0.17 | 47 MPa, 0.15 | `shot.json` |
| Riser threads, middle: pull / sideways | - | 0.22 / 0.40 | 0.26 / 0.57 (1 mm less engaged) | `hand.json` |
| Hole bearing, middle (386 MPa, assumed) | - | 0.23 | 0.27 | `hand.json` |
| Friction carries, of 3920 N; movement | all; 0 | 970 N; 0.05 mm, comes back | 930 N; 0.034 mm | `results.json` |

| One screw touches first, the other two with 0.1 mm play | that screw | holder | Label |
|---|---|---|---|
| today, friction 0.2, front / rear | 762 / 819 N, u 0.56 / 0.54 | front wall 0.05 % / none; rear edge 0.06 % / 0.05 % | simulated, coarse |
| proposed, friction 0.1, front | 2320 N, **u 0.91**; its threads sideways **1.08** (assumed limit) | **yields**: hole 1.75 %, front wall 0.26 % | simulated, one density |
| proposed, friction 0.1, rear | 2337 N, **u 0.88**; its threads sideways **1.04** | **yields**: hole 1.07 %; front wall 121 MPa, rear edge 241 (0.87) | simulated, one density |
| today, friction 0.1 | not solved, expect no better than proposed | - | - |

Riser, first thread's rim: 0.4-0.5 % strain in 0.1-0.4 mm3 (1.2 % with the front screw alone). It is the sharp edge of the bonded thread in the model; not converged, not judged.

| Other fixes tried, dry fire, friction 0.1 | front wall | rear edge | slot corner |
|---|---|---|---|
| R2 only | 0.21 % strain | 275 MPa, 0.004 % | 224 |
| R2 + rear screw 1 mm forward | 0.21 % | 262 MPa | 246 (0.89) |
| R5 + rear screw 1 mm forward | 0.26 % | 0.138 % | 254 |
| R2, rear screw without counterbore | 0.20 % | 202 MPa (hole rim 292) | 202 |
| 1 mm thicker, R5 kept | 298 MPa, 0.010 % | 273 MPa | 173 |
| 1 mm thicker + R2 (`t1r2`, my first pick) | **291 MPa, u 1.05: fails** | 216 MPa | 173 |
| **`t1r2` + front end 1 mm longer (`t1r2e`)** | **185 MPa** | **212 MPa** | **172** |
| Today's shape in 7075-T6 (`m7`, yield 460) | 365 / 364 MPa, 0.79 (two sizes) | 354 MPa, 0.77 | 227, 0.49 |

Room at the longer front end: riser 0.9 mm, limbs 2.0 mm; nothing else within 20 mm of the outer face (`room.py`, twin mesh px2_2026-12-25, export pose only). Mass +6.8 g per holder (computed).
Geometry: holder and riser CAD files' SHA-256 are the ones in `data/cad_sync/derived.json`.

## Decisions
- 2026-12-25 Decided: half model on the plane of symmetry, rear 40 mm of the riser, screws as plain 4.0 mm bars joined to the riser from 0.35 mm down; why: solver time.
- 2026-12-25 Decided: M4 judged on the thread section (8.78 mm2) with pull, bending and shear together. 12.9 is needed; HW-BUY already lists it.
- 2026-12-25 Decided (rework, replaces `t1r2`): 1 mm thicker, R2, and the front end 1 mm longer; why: geometry first, one part, no hole moved in the riser. In the model the front counterbore stays open ahead, as he drew it.
- 2026-12-25 Decided: M4x8 kept (4.15 mm of thread instead of 5.15); why: already on the list, threads at u 0.57 when the screws share.
- 2026-12-25 Decided: gmsh is not repeatable here, so a finished solve is read back from its folder (`run.py <case>@<folder>`), never re-run.
- 2026-12-26 Decided (merge rework): main itself failed `test_export_all_idempotent_from_cache`: STRING-SWING reworded the cam field's note in `CAD-RESYNC-LAST.json` (string 2630 -> 3100 N, neck 642 -> 757 MPa, u 1.40 -> 1.65) without re-exporting. This branch takes main's line and the exporter's own output for `LeftCam` and `MirrorLeftCam`: note text only, no stress value or test touched.

## Next steps
Open weakness, today and proposed: one screw carrying alone. Real play differences depend on how well the holder's and riser's holes line up (not measured).
When all three share, the holder moves 0.034 mm, so differences well under that even out (reasoned). To solve before or with the CAD task: tighter or match-drilled holes, or a Ø4 dowel
in the middle; and a front hole opened to about Ø4.3 so the front screw never carries (the rear-first case shows the front wall then stays at 121 MPa, but not a cure for the rear hole).
For the CAD task: both rear holders; check the 0.9 mm to the riser and the limbs' 2.0 mm over a whole shot; re-export the twin and the holder's fields.

## Open for Gabriel
"Are you okay for changing the two rear limb holders to 1 mm thicker, 1 mm longer in front and with a smaller round at the back, so the thin metal around the end screws stops bending?" Picture: `docs/cards/HOLDER-SLIP_edge.png`.
The other way: same shape, made in 7075 (costs the material); nothing in the holder reaches u 0.80 when the screws share, 364 MPa worst.
