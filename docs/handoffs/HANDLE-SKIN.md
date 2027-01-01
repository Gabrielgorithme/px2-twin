# HANDLE-SKIN: one clean surface for the skin under the bow, approved, sizes ready for the CAD task

## Result (session 2, 2027-01-01)
Status: ready. Gabriel said yes (16:32, "Yes, put it in").
All numbers simulated geometry; no CAD file was opened or changed. **Nothing has been tried in SolidWorks.**
- **New: `docs/handles/skin/CAD.md`**: sizes, features that go, change or come, order of cuts. With it `docs/handles/skin/cad/`: the skin as a cutting solid and as a sheet, in each part's own axes.
- **The waves of the metal strip are made in `HandleStock`** (loft `Cut_RearFlow`), not in HandleLeft/Right. The CAD task changes six files, not the five its spec names.
- **Base checked**: the bow piece saved last (HANDLE-REAR-CAD) is the same solid the skin was drawn on; the four other files have the hashes of the last CAD read.
- **Sizes tried outside SolidWorks**: woods within 0.04 of their targets on the skin (0.07 at a hidden corner), metal strip same volume, bow piece's ends slivers of 0.04 or less (without bevel and foot round).
- **Two faults of session 1's targets mended**: a 0.075 ledge on the metal at x -267.3 (now 0.04 or less, at x -269.7); the woods' low rear edge stood 0.11 too far back, against the bow piece.
- **A drawn, editable surface looks possible**: seven lines along the handle instead of nine across it: 0.012 to 0.043 mm off, 0.3 to 4.0 deg (calculated; depends on how SolidWorks ends a loft).
- Faults found, faces left alone, proposal: session 1, in `docs/handoffs/_log/HANDLE-SKIN.md`.
- Auditor first: `CAD.md`, `cad.py`, `check.json`, `against.json`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Kink, handle metal to upper wood | 0.02 deg most (today 56.5 most, 2.2 middle value) | 0.1 deg | met | simulated | `docs/handles/skin/check.json` |
| Kink, bow piece to upper wood | 0.12 mean, 0.25 most deg (today 7.7, 12.3) | 0.1 deg | over by this reading, which carries meshes on across the 0.12 seam where the skin bends most; both sides are cut from the same patch | simulated | same |
| Kink, bow piece to handle metal | 0.11 deg middle value; 12.5 at half-width 10.7, where the bow piece's R2 foot round begins (today 10.5) | 0.1 deg | met but for the round, which is meant | simulated | same |
| Step, metal to wood / bow piece to wood | 0.003 / 0.003 mm (today 0.26 / 0.11) | flush | | simulated | same |
| Slope reversals along the handle, 9 lines | 1, top line 2 (today 3 to 7) | 1 = the flare | | simulated | same |
| Turn of the skin across the strip | 3.9 deg wood, 2.2 deg metal (today up to 8.9) | none | lower wood untouched | simulated | fit report, session only |
| Upper wood's skin to today | +0.56 at x -298 (fills the ledge), -0.94 at the rear low corner x -313 | 0.5 mm aim | over on 1 to 2 % of spots | simulated | `against.py` before the hidden round; `against.json` now also counts that round |
| Bow piece's skin to today | +0.32, -0.82 at the same corner (larger round) | 0.5 mm aim | over on 1 % | simulated | `docs/handles/skin/against.json` |
| Metal strip's skin to today | +0.18, -0.43; -0.78 on the hidden round | 0.5 mm aim | met where it shows | simulated | same |
| Least wood over the metal corner behind it | 1.40 mm | 1.33 mm, his thinnest today | +0.07 | simulated | `check.json` |
| Wood on the flat side | 3.5 mm | 3.4 today | +0.1 | simulated | `check.json` |
| Fold, 47 positions | no pair of 105 differs from the approved shape | no new contact | not run again: since then the parts only lost material, but for 0.04 at x -269.7 | simulated | `fold.json` |
| Front end of the metal strip, x -268, 1.5 tall at the joint | turn of 6 to 7 deg | none | as today, 5 to 10 deg there; his `Cut_Roll` starts there | simulated | session only |
| Bow piece to risers, least gap | 0.32 mm (today 0.33) | free | | simulated | session only |
| Left standing by a ball/flat cutter R1.5 | bow piece 0.71 mm3 (today 0), wood 0.26, both specks at round ends; metal 476 in hidden pockets, as today | none | | simulated, 0.2 mm voxels | `reach_*.json` |

## Decisions
- 2027-01-01 Decided: one patch over woods, metal strip and bow piece ends; alternative: woods only; why: the strip and bow ends carry the same waves, and a seam between old and new skin would show.
- 2027-01-01 Decided: the crease runs the whole length with a soft turn 0.8 mm each side; why: it is today's line, without its jump.
- 2027-01-01 Decided: wood, metal and bow piece share one flat side (half-width plane y 23.5); the left wood and the bow piece stood 0.1 inside; why: they are meant to be flush.
- 2027-01-01 Decided: a hidden R2.7 round on the metal corner under the upper wood (half-width 20.0, height 5.7, x -313 to -298), the wood filling it; alternative: accept 0.65 mm of wood at the rear; why: geometry first, same set-ups, ball end mill R2.5.
- 2027-01-01 Decided: the middle plate stays as it is; its lower edge keeps today's small wave beside the clean metal strip (step up to 0.26 mm).
- 2027-01-01 Decided: in front the skin ends where it meets his `Cut_Roll`, which stays; alternative: stop it at x -267.3; why: that left a ledge of 0.075.
- 2027-01-01 Decided: the skin goes to the CAD as a cutting solid first, drawn lines second; why: the solid is exact; the drawn one is editable but depends on SolidWorks.

## Next steps
None here. HANDLE-SKIN-CAD: `docs/handles/skin/CAD.md`, and add `HandleStock` to its list of files.
Rebuild: `build.py master.json OUT`, `cad.py PART OUT`, `mesh.py`, `check.py SET`, `against.py SET`, `lines.py` in `docs/handles/skin/`. They need build123d (`C:/PX2work/wt2/w1/scratch/ocp` on PYTHONPATH) and today's meshes (`scratch/skin/m/base`).
