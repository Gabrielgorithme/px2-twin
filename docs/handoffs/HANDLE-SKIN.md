# HANDLE-SKIN: one clean surface for the skin under the bow, waits for Gabriel's yes

## Result (session 1, 2027-01-01)
Status: needs_human.
All numbers simulated geometry; no CAD file was opened or changed.
- **Faults today** (stripes and bend maps on the bow): upper woods `HandleCheekLeft/Right` under the crease (ripples, a ledge 2 to 3.5 mm high at x -304 to -284, a crease that jumps 1.7 mm at the wood's front edge); the metal strip below them on `HandleLeft/Right` (x -313 to -293, wavy, and its front flare); the two lower ends of `HandleBowPiece` (about 8 deg turn where they meet the wood).
- **Good, left alone**: grip halves, side woods, middle wood, heel, flat sides, links.
- **Proposal**: one polynomial patch, 7 x 5 control heights (`docs/handles/skin/master.json`), and the flat side; all five parts are cut from it. Slope along the handle reverses once (the intended flare) where today it reverses 3 to 7 times; kink wood to metal 0.02 deg.
- **Picture**: `docs/cards/HANDLE-SKIN_clean.png`. Target solids: `docs/handles/skin/step/` (frame B).
- **Two limits of the proposal**: 1 to 2 % of the visible spots move more than 0.5 mm (where, in Numbers); **SolidWorks has not been tried** (HANDLE-REAR-CAD held it). Outside SolidWorks, a surface through 9 sections still misses the master by up to 0.17 mm and 1.7 deg, so "2 or 3 splines" does not hold it.
- Auditor first: `docs/handles/skin/check.json`, `against.json`, `fold.json`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Kink, handle metal to upper wood | 0.02 deg most (today 56.5 most, 2.2 middle value) | 0.1 deg | met | simulated | `docs/handles/skin/check.json` |
| Kink, bow piece to upper wood | 0.07 mean, 0.19 most deg (today 7.7, 12.3) | 0.1 deg | most is over; same patch on both sides, read from meshes 0.3 mm beside the seam where it bends most | simulated | same |
| Kink, bow piece to handle metal | 0.11 deg middle value; 12.5 at half-width 10.7, where the bow piece's R2 foot round begins (today 10.5) | 0.1 deg | met but for the round, which is meant | simulated | same |
| Step, metal to wood / bow piece to wood | 0.002 / 0.004 mm (today 0.26 / 0.11) | flush | | simulated | same |
| Slope reversals along the handle, 9 lines | 1, top line 2 (today 3 to 7) | 1 = the flare | | simulated | same |
| Turn of the skin across the strip | 3.9 deg wood, 2.2 deg metal (today up to 8.9) | none | lower wood untouched | simulated | fit report, session only |
| Upper wood's skin to today | +0.56 at x -298 (fills the ledge), -0.94 at the rear low corner x -313 | 0.5 mm aim | over on 1 to 2 % of spots | simulated | `against.py` before the hidden round; `against.json` now also counts that round |
| Bow piece's skin to today | +0.32, -0.82 at the same corner (larger round) | 0.5 mm aim | over on 1 % | simulated | `docs/handles/skin/against.json` |
| Metal strip's skin to today | +0.15, -0.43 | 0.5 mm aim | met | simulated | same, same remark |
| Least wood over the metal corner behind it | 1.40 mm | 1.33 mm, his thinnest today | +0.07 | simulated | `check.json` |
| Wood on the flat side | 3.5 mm | 3.4 today | +0.1 | simulated | `check.json` |
| Fold, 47 positions | no pair of 105 differs from the approved shape | no new contact | | simulated | `fold.json` |
| Bow piece to risers, least gap | 0.32 mm (today 0.33) | free | | simulated | session only |
| Left standing by a ball/flat cutter R1.5 | bow piece 0.71 mm3 (today 0), wood 0.26, both specks at round ends; metal 476 in hidden pockets, as today | none | | simulated, 0.2 mm voxels | `reach_*.json` |

## Decisions
- 2027-01-01 Decided: one patch over woods, metal strip and bow piece ends; alternative: woods only; why: the strip and bow ends carry the same waves, and a seam between old and new skin would show.
- 2027-01-01 Decided: the crease runs the whole length with a soft turn 0.8 mm each side; why: it is today's line, without its jump.
- 2027-01-01 Decided: wood, metal and bow piece share one flat side (half-width plane y 23.5); the left wood and the bow piece stood 0.1 inside; why: they are meant to be flush.
- 2027-01-01 Decided: a hidden R2.7 round on the metal corner under the upper wood (half-width 20.0, height 5.7, x -313 to -298), the wood filling it; alternative: accept 0.65 mm of wood at the rear; why: geometry first, same set-ups, ball end mill R2.5.
- 2027-01-01 Decided: the middle plate stays as it is; its lower edge keeps today's small wave beside the clean metal strip (step up to 0.26 mm).

## Next steps
After his yes:
1. SolidWorks on copies, lane free: import the patch as a surface (STEP, or `IModeler.CreateBsplineSurface` from `master.json`) and cut the parts from it. Compare with a boundary surface of 9 sections (`docs/handles/skin/lines.json`). Neither is tried yet.
2. Write `docs/handles/skin/CAD.md`: lines, sections, named sizes, order of cuts; targets are `docs/handles/skin/step/`.
3. Base the CAD task on HANDLE-REAR-CAD's finished files: it is changing the bow piece now.
Rebuild: `build.py master.json OUT`, `mesh.py`, `check.py SET`, `against.py SET`, `card.py SET` in `docs/handles/skin/`. They need build123d (`C:/PX2work/wt2/w1/scratch/ocp` on PYTHONPATH) and today's meshes in `scratch/skin/m/base`.

## Open for Gabriel
Are you okay for changing the skin under the bow (upper woods, metal strip, bow piece ends) to this clean one, for purpose no more waves? Picture: `docs/cards/HANDLE-SKIN_clean.png`.
