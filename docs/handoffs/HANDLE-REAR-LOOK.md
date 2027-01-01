# HANDLE-REAR-LOOK: today's handle kept, bow piece flows into it, hollow closed, soft strip all round the seam; sizes ready for the CAD

## Result (session 4, 2027-01-01)
Status: ready. No CAD file and no twin file touched.
- **Gabriel's yes (01-01, through the coordinator):** "Yes smooth it and add the tpu layer", then "TPU layer of the handle should go all around to fill the visible gap". Pictures: `docs/cards/HANDLE-REAR-LOOK_final.png` (today against new), `_seam.png` (strip, all sides).
- **Shape:** bow piece's ends take the handle side's own outline; grip halves carried up in their own side plane, seam 0.4 to 0.5; wood tip smoothed; one printed soft strip round the whole seam, one band in front. Sizes per feature: `docs/handles/rear/CAD.md`; solids: `docs/handles/rear/step/`.
- **Bow piece: u 0.70 at most** (0.65 on the finer mesh), at the edge of the model's own hold, a sharp line the real bow does not have. Away from it u 0.48 or less.
- **Grip halves, key and lip: as today.** Handle down: left half u 0.71, right 0.65, key 0.74, lip 0.75 (today 0.71, 0.66, 0.75, 0.75; a coarser mesh gives 0.72, 0.69, 0.77, 0.75). Folded: 0.48, 0.20, 0.55; unchanged long link 0.59. The earlier 2975 MPa spot was my filler, 0.03 proud of the key slot's flank; fixed, gone.
- **Strip:** one piece, closing push about 9 N at the hand (hand calculation), held by four snap pegs, two hand-drilled holes and a dab of glue.
- **Needs its own yes:** the ripple in the upper wood is in today's CAD surface; redrawn on a copy, last row of the picture, separate item in `CAD.md`.
- **Corrected:** the earlier claim that the bow piece's ends press on the bow with their low edge is wrong. Nothing stands behind them beyond 9.2 sideways, low down, today or new.
- **Mark 2 ("not machinable")** is on the bow piece; which corner was never confirmed. Most likely the low bevel of the slot, filed by hand until now: it is square in the new shape. 2 mm and 4 mm flat cutters leave nothing standing on that part, nothing is left to file.
- Audit first: `halves_final5.json`, `balance.json`, `fold_keep_soft.json`.

## Numbers
| Quantity | Value | Limit / target | u | Label | Source file |
|---|---|---|---|---|---|
| Bow piece, folded and turned, two densities | 322, 298 MPa | 460 | 0.70, 0.65 | simulated, 8 % apart at the held edge | `docs/fe/handle_rear/fe.json` |
| same, away from the held edge | 197, 199 MPa | 460 | 0.43 | simulated, two densities | same |
| Bow piece, folded, pulled back | 217, 222 MPa | 460 | 0.48 | simulated, two densities | same |
| Bow piece's outer ends, worst case | 80.6 MPa | 460 | 0.18 | simulated, two densities (78.6, 80.6) | same |
| Bow piece, cocking | 0.40 x knock | 338 | 0.38 | hand calculation | same |
| Supports of the bow piece against its load | 0.00 % off | 2 % | - | simulated | `balance.json` |
| Left grip half, knock, handle down, finer and coarser mesh | 328, 333 MPa | 460 | 0.71, 0.72 | simulated, 2 % apart | `halves_final5.json`, `halves_final5c.json` |
| Right grip half, same | 298, 319 MPa | 460 | 0.65, 0.69 | simulated, 7 % apart: not within 5 % | same |
| Key, same | 342, 352 MPa | 460 | 0.74, 0.77 | simulated, 3 % apart | same |
| Lip of the hook, same | 345, 343 MPa | 460 | 0.75, 0.75 | simulated, 1 % apart | same |
| Left / right half, key, long link, folded | 219 / 91, 254, 273 MPa | 460 | 0.48 / 0.20, 0.55, 0.59 | simulated, one density | `halves_final5.json` |
| Metal at the strip's two drilled holes | 0.9 MPa | 460 | 0.006 | simulated, one density, x 3 by hand | `pegs.json` |
| Fold, 47 positions: new overlap | none | none | - | simulated, exact meshes | `docs/handles/rear/fold_keep_soft.json` |
| Halves to key, least (today) | 0.048 (0.048) mm | as today | - | same | same |
| Strip against what moves past it | 0.013 mm3 at most | free | - | same, closed shape | `fold_gasket.json` |
| Closing push from the strip, at the hand | about 9 N | reasonable | - | hand calculation, 98A 120 MPa assumed, factor 2 | `gasket.json` |
| Seam opening while folding, rear / middle / front of the wood | 0.4/0.6/0.8 mm at 0.5 % of the way, 9/12/16 at 10 % | hand not pinched | - | simulated geometry; closes as today's seam does, now on a soft lip | session output only |
| Left by a 2 mm cutter: halves / bow piece | 0.2 / 0 mm3 | 0 | - | simulated, 0.2 voxels | `reach_keep_soft_*.json`, `reach_keep.json` |
| Left by a 3 mm cutter on the woods (today) | 12.9, 22.1 (11.8, 21.0) mm3 | as today | - | same | `reach_keep_soft_HandleWood*.json` |
| Hollow in the upper wood's face, today's CAD | 0.04 to 0.15 mm | - | - | simulated, exact face | `waves_cheek.json` |

## Decisions
- 01-01 Decided: geometry is today's STEP export placed with the 12-28 `places.json`, middle plate as trimmed in `run2/PLATE-TRIM-CAD`.
- 01-01 Gabriel: none of A, B, C, nor the hybrid; today's version, bow piece flowing into the upper handle, lower gap filled; then wood smoothed and the soft strip, all round.
- 01-01 Decided: filler flat in the half's own side plane, rear edge parallel to the bow's face; a rear edge curved forward left a new step in front of the link.
- 01-01 Decided: bow piece's top corner keeps clear of the riser (0.33) instead of flush with the handle, which touches the riser there.
- 01-01 Decided: the key's slot runs on through the new metal in the same four flanks. My first filler hung 0.03 below the lip's flank: 2975 MPa there.
- 01-01 Decided: strip without a groove (no cutter in the shop makes a 1 mm one): snap pegs in milled pockets, two hand-drilled holes, a dab of glue. Alternatives: a hole every 9 mm (too much hand work), glue only (must be cut off to replace).
- 01-01 Decided: strip in one piece laid on from above, so no joint; in front one level lip, not a fill that follows each step.
- 01-01 Decided: squeeze 0.1 with the 98A on the shopping list; up to 0.2 with 95A or softer.
- 01-01 Decided: solves recorded as `solved_not_exported` in `data/fe_fields/manifest.d/HANDLE-REAR-LOOK.json`; the twin shows today's parts until the CAD is changed.
- 01-01 Found: the ripple in the upper wood is in today's CAD surface. Redrawn on a copy with the edges kept (`cheek.py`, `step/proposal/`); a separate item in `CAD.md` that needs its own yes.

Left for the CAD task: the strip's STL is its closed shape; the free shape (flap, rib, `Squeeze` 0.1) is drawn from the table in `CAD.md`. No strip has been printed or tried.

Build: `PYTHONPATH=scratch/ocp python -W ignore docs/handles/rear/shapes.py keep halves bow smooth soft`, then `seam.py`, `gasket.py`, `fold.py keep_soft`, `fold_gasket.py`, `reach.py keep_soft 1.0` (`PART=HandleBoneLeft`), `fine.py PART now|new`, `card_final.py`, `card_seam.py`. Halves: `REAR_SHAPE=final5 python docs/fe/handle_rear/halves.py downK_left_5 foldedK_left_5 --spot`. New worktree: copy `scratch/rear` and `scratch/ocp` from this one.
