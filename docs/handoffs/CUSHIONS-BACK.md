# CUSHIONS-BACK: the ten plastic sliders lie along their slots again, and a resync can no longer lose them

## Result (session 1, 2026-12-23)
Status: ready.
Decided: the slider split now happens inside the part map tool (`tools/twin_partmap.py` `build_map`), so every CAD resync and every map made by
hand for a twin build has it; it is no longer a separate step to remember.
- **It was so on the served map** (`px2_2026-12-22`, and 12-20, 12-21): no slider parts, all ten rigid with the carriage, up to 55.1 deg
  off their slots and 2.00 mm into the plates.
- **Now**, read from the page's scene matrices: worst 0.113 deg in the timeline (743 poses) and in Play (531 lever poses, stow stop to
  rear stop); limit 1 deg.
- **A second error, hidden by the old check:** the two closer sliders were drawn 2.79 deg off even with their own part (and on 12-14 and
  12-17, which p2_pick draws). The tool took the slider's principal axis, and the one-sided cut of their flange leans it. It now takes
  the two flat flanks that run on the slot walls (-90.00 deg in the CAD, was -92.79). The old check read 0.11 deg because it measured with
  the same wrong axis.
- Independent check without any axis or centreline (`slot_overlap.py`, mesh sections): sliders enter the plates by at most 0.014 mm.
- The slider's turn is marked "display rule" in the part list, with the rule in the part panel on click. Colours, materials, camera,
  server angles: unchanged.
Auditor first: `slot_axis` and `faults` in `tools/twin_cushions.py`; the call at the end of `build_map`; `tests/test_twin_cushions.py`.

## Numbers
Angle to the slot, worst over the timeline (p2_sized, 250 gr) or Play; limit 1 deg. All: CAD mesh turned by simulated / derived poses.

| Sliders | Before, timeline | After, timeline | After, Play | Into the plate, before -> after | Source |
|---|---|---|---|---|---|
| Rear pin: 2x2 RearPin_D5 x2 | 55.1 deg | 0.000 deg | 0.000 deg | 2.00 -> 0.003 mm | `docs/twin/cushions_back/page_check.json`, `slot_overlap.py` |
| Rear pin: 4.3x0 x2 | 55.1 deg | 0.000 deg | 0.000 deg | 2.00 -> 0.002 mm | same |
| Front pin: 2x1 x2 | 48.9 deg | 0.026 deg | 0.026 deg | 1.08 -> 0.000 mm | same |
| Front pin: 2x2 x2 | 48.9 deg | 0.026 deg | 0.026 deg | 1.08 -> 0.014 mm | same |
| Closer rod: 2x1 Trimmed, and its mirror | 34.9 deg | 0.113 deg | 0.113 deg | 0.451 -> 0.000 mm | same |

"Before" angles: `tools/twin_motion_check.cock` with the sliders riding on the carriage, on the corrected flank axes. "Before" was not
re-measured in Play; the same map and drawing code serve both. "Into the plate" is over the timeline only.
The test on the old 12-22 map: 3 failed, 10 passed (no slider parts; map differs from a fresh split; the map step's parts missing). On the new
maps: 13 passed. `cad_sync`'s map step, run on the 12-22 mesh with its STEP conversion stubbed, reproduces the committed map with 0 differences.

## Decisions
- 2026-12-23 Decided: split inside `build_map`; alternatives: a line in the resync doc (that is how it was lost), or a call in `cad_sync`
  only (a map made by hand would still lose it).
- 2026-12-23 Decided: no slider found = the tool stops with an error, and `cad_sync` prints and fails on any slider fault; why: a renamed
  part must not silently go back to riding on the carriage.
- 2026-12-23 Decided: slider angle from its flat flanks, not its principal axis; alternative: keep it and leave the closer pair 2.79 deg
  off, outside the acceptance.
- 2026-12-23 Decided: rewrite all eight twin-build maps (12-04 to 12-22) with the tool, only their slider entries change; the 2026-11-15
  map (`cad_baseline`, drawn by no twin build) stays as TWIN-COCK left it, sliders on the carriage.
- 2026-12-23 Decided: mark the sliders "display rule" with the existing mark, plus one "Placement" row in the part panel on click (the
  handle swivel, already a display rule, gets the row too); why: the lock line for this task.

## Next steps
None.
