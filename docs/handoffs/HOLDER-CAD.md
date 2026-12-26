# HOLDER-CAD: the stronger rear limb holders are in his CAD, with a steel pin instead of the middle screw

## Result (session 1, 2026-12-26)
Status: ready. Saved in his CAD, both sides; 0 rebuild errors in A. Riser and PX2, both configurations.
- **Holder:** 6 mm thick (was 5), 1 mm longer in front, rear round R2 (was R5), two Ø4.3 screw holes and one Ø8 pin hole. 27.7 -> 35.0 g each. The riser's middle
  tapped hole is Ø8 too. The pin is a **stock Ø8 x 12**, no cutting.
- **Dry fire on the saved shape: worst spot u 0.85**, at the pin hole's mouth: exactly the 0.85 target, no yield (simulated). M4 in 12.9: u 0.43.
- **Front end to riser 0.89 mm, to limbs 3.57 mm at rest** and 2.84 mm at 1.8 x the full-draw load. Limit to park: 0.5 mm.
- **An error of mine, found and fixed in this session:** the first save (09:41) put the right holder and its pin 0.69 mm off their holes, with 0 rebuild errors.
  SolidWorks' mirror centres a copy on a loose bounding box. The right holder is now mated to its own holes; all six axes read 0.0000 mm off. Its name in the
  tree is now `RearLimbHolder-3` (was -2).
- 12.9 and threadlocker: in the holder's `AssemblyNote` property and in the order list.
- **Open:** no French price for the pin; the riser's first thread edge reads u 1.05 in the model, as in HOLDER-SHARE (see Numbers).

Picture, old against new: `docs/cad/HOLDER-CAD/old_new.png`. Auditor first: `docs/cad/HOLDER-CAD/CHANGE_LOG.md` (trees, hashes, `sketch_quality`, `edit_test`,
`patch_audit`), then `docs/dryfire/holder_cad/results.json`.

## Numbers
Limits: 276 MPa holder (6061-T6), 460 MPa riser (7075-T6). Friction 0.1 and preload assumed. FE = CalculiX, HOLDER-SHARE's model on the CAD export.

| Quantity | Value | Limit / target | u or margin | Label | Source |
|---|---|---|---|---|---|
| Dry fire, pin hole's mouth, real H7/m6 fit | 225 / **235 MPa** (31.0 k / 48.4 k nodes) | 276; target u 0.85 | 0.81 / **0.85** | simulated, two densities 4 % apart; the fine one on the saved shape, the coarse one with a lip round R1.0 instead of R0.95 | `holder_cad/results.json` |
| Same, with twice the real play (HOLDER-SHARE's 0.01 mm) | 236 / 238 MPa | 276 | 0.86 / 0.86 | simulated, two densities | same |
| Same play, a pin cut to 11 mm from an 8 x 24 | 229 MPa | 276 | 0.83 | simulated, one density | same |
| Dry fire, rear screw seat's rim | 221 MPa | 276 | 0.80 | simulated | same |
| Shot, 1608 N, worst (rear edge) | 209 MPa | 276 | 0.76 | simulated, one density | same |
| Dry fire, M4 front / rear in 12.9 (in 8.8) | - | - | 0.41 / 0.43 (0.71 / 0.74) | simulated | same |
| Pin carries, dry fire | 2730 N, 295 MPa in the pin | hardened steel | - | simulated | same |
| Riser at the pin hole / at the screw holes | 336 / 375 MPa | 460 | 0.73 / 0.81 | simulated | same |
| Riser, first thread edge (threads bonded in the model) | 484 MPa, strain under 0.01 % | 460 | 1.05 | simulated, not judged: an edge the model makes | same |
| Front end to riser | 0.889 mm | 0.5 | +0.39 mm | read from CAD, both sides, both configurations | change log |
| Front end to limbs, CAD at rest / loaded | 3.82 / 3.57 mm | 0.5 | +3.07 | read from CAD, both sides | change log |
| Same in the limb model: full draw / x 1.5 / x 1.8 | 3.27 / 2.99 / 2.84 mm | 0.5 | +2.34 | simulated; the load factors for the ringing are assumed | `limb_room.json` |
| Pin to limbs / to screws | 2.60 / 4.08 mm | 0.5 | - | read from CAD, both sides | `readback_clearance.json` |
| Holder to top handle, left / right | 10.9 / 11.0 mm | 0.5 | - | read from CAD | same |
| Thread in the riser, M4 x 8 | 4.15 mm | 4 | +0.15 mm | computed from the drawn sizes | - |
| Limb strain at full draw, holder round 4 x 15 -> 4 x 16 | 0.9740 -> 0.9748 % | - | no real change: old against new on the frozen 11-29 build (512 N), not today's bow, so not to be read against 0.77 % | simulated | `limb_room.json` |

- The limb's swing back after the shot was not solved; it takes the limb away from the holder's round.
- **Machining:** `flat_mill_check` gives the same 6 FAIL and 2 INFO before and after, all on his existing lip corners. New work: a Ø8 hole through 11 mm in two parts,
  milled Ø7.8 together, then reamed H7 (T01 set). The finished part is 10.35 mm
  tall (was 9.35), so 10 mm plate no longer does: 12 mm.

## Decisions
- 2026-12-26 Decided: stock 8 x 12 pin, not half of an 8 x 24; why: no hardened steel to cut, 238 against 229 MPa on the same fit. 8 x 10 was not solved: less length in the riser.
- 2026-12-26 Decided: judge the pin hole with the real H7/m6 play (0.009 mm on the diameter); why: HOLDER-SHARE's model had twice that. Both are in the table.
- 2026-12-26 Decided: the hole's mouth chamfer stays 0.1 mm; why: 0.3 mm gives 246-268 MPa, worse.
- 2026-12-26 Decided: the limb-side round grows to 4 x 16; alternative: a step under the longer front end; why: same limb contact, no new corner.
- 2026-12-26 Decided: lip depth follows the thickness by an equation, lip inner round R0.95; why: a later thickness change no longer breaks the part.
- 2026-12-26 Decided: the right holder leaves the mirror and gets the left one's three mates; alternative: the mirror's other alignment settings, tried, same error; why: it can
  no longer drift when the part changes.
- 2026-12-26 Decided: pin 0.2 mm under the outer face; it stands 0.2 mm proud inside the riser's pocket, 2.6 mm from the limbs.

## Next steps
Coordinator, after the audit (the guard also lists 16 other parts: their files are unchanged since the 12-25 backup, so they are earlier tasks' edits):
```
python -m tools.cad_sync accept RearLimbHolder "8x12 Dowel" --by HOLDER-CAD --record data/cad_sync/pending/2026-12-26_holdercad.json
```
1. RiserLeft and RiserRight pass the guard (-0.9 % mass), nothing to accept. Close `2026-12-26_holdercad.pending.json` only once the other 16 parts are accepted too.
2. Next twin resync: mesh set, and the holder's and riser's stress fields. `cad_stale` flags two governing rows, `riser_window_end` and `riser_window_end_fatigue`,
   because the riser files changed.
3. Read a French price for P43 when ordering. The Excel list is regenerated; the old one is `_backups/SHOPPING_LIST_2026-12-14_before_HOLDER-CAD.xlsx`.
