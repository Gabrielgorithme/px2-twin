# PAD-TURN: the four rear-pin pads are the right way round, and one corrected mate keeps them so

## Result (session 1, 2026-12-27)
Status: ready.
- **Saved in his CAD:** `A. Slider.SLDASM` (one mate corrected in place) and `PX2.SLDASM` (Preload's stored pose). No part touched, no mate added.
- **All four pads right** as opened from disk, after three rebuilds in Preload and in Load, after switching back, and at each of 45 steps from stowed
  to the rear stop and back (on a copy). 0 errors after a rebuild.
- **Cause:** PX2 stores one carriage pose per configuration; only **Preload** was turned, since the save of 12-11 09:42 (CAD-GAB3 session 1, which made
  Preload solve again: likely trigger, not reproduced). Not since 12-25, as the spec supposed: the 12-25 mesh set was right because the twin reads Load.
  It could turn because no mate told the two ways round apart: turned by hand on a copy, the pads stayed turned with no error.
- **Fix:** `RearPin_TravelLimit` measured to a point on the pin's own axis; it now measures plane to plane, with a fixed facing. The same test now
  brings the pads back. Travel unchanged: rear stop at pin B -183.52.
- **A new flip is reported** by `cad_sync` on every CAD read (it now also looks at Preload, 5.5 s more, and stops), by `tools/pad_room.py`
  (exit 1), by `PLATE-CAD/check.py --cad`, and by a test on every mesh set the twin draws.

Check first: `docs/cad/PAD-TURN/flip_test.json`, `travel.json`, `tools/cad_sync.py` (`turned_pads`).

## Numbers
| Quantity | Before | Now | Limit | Label | Source (`docs/cad/PAD-TURN/`) |
|---|---|---|---|---|---|
| Pads turned: Preload / Load | 4 / 0 | 0 / 0 | 0 | measured in CAD | `backups.json`, `places.json` |
| Rear stop, rear pin in frame B | -183.52 mm | -183.52 | -183.52 | measured in CAD | `edit.py`, `travel.json` |
| Middle pads into their slot's end, whole travel | 2.0 mm | 0.03 (touching, stowed end) | touch | simulated on CAD triangles, 2 mm steps | `room_MidPlateV2.json` |
| Outer pads, same | 1.0 mm (cut off by the pad's thickness) | 0.03 (stowed end) | touch | same | `room_OutPlateV2.json` |
| Largest move of any other part, Preload and Load | - | under 0.001 mm | 0.001 | measured in CAD | `places.json` |
| The sear roller's 9 loose needles | - | 0.05 / 2.9 mm round their axle | none: free rolling | measured in CAD | `places.json` |
| Slowest carriage step | - | 4.3 s | 60 s | measured | `travel.json` |

"Before" overlaps are GUIDE-PAD's. No sketch or feature was made or edited, so there are no `sketch_quality`, `edit_test` or `patch_audit` rows.

## Decisions
- 2026-12-27 Decided: re-point the existing travel limit to two planes; alternatives: a new Parallel mate (one more mate beside the path mate, the pair that
  looped the solver on 12-03), turning the pads in PX2 only (CAD-GAB2's fix, which did not last); why: one mate corrected, none added.
- 2026-12-27 Decided: save PX2 too; why: its stored Preload pose would show the pads turned on opening until the first rebuild.
- 2026-12-27 Decided: leave the needles where the solver put them; why: they roll freely, and every earlier rebuild moved them too.
- 2026-12-27 Decided: `cad_sync` stops on a turned pad instead of noting it; why: the twin would take a rear stop 2 mm off.
- 2026-12-27 Decided: rehearsed on copies in this PC's SolidWorks and applied by `apply.py`, not `cad_rehearse.py`; why: the travel and flip tests and PX2's second save
  don't fit that tool. The same `edit.py` ran on the copy and on his files; hashes checked against the backup before, all 211 CAD files compared after.

## Next steps
For the coordinator, after the next CAD read (no part file changed; these only moved or turned in place, within noise or freely):
`python -m tools.cad_sync accept SearNeedle M4x14 PlateSliderV3 PlateSliderV3_M --by PAD-TURN`
Not run here. The other refusals that read will show belong to PLATE-CAD, GUIDE-LUG, GUIDE-PAD, HOLDER-CAD and MOUNT-TAKEUP.
Copies left for clean-up: `C:/PX2work/cad_scratch/pad_turn` (about 3 GB).
Not done: the full `pad_room` run over all parts (stopped at 10 min); the two slot plates were run instead.
