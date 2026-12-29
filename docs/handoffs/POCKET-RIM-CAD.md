# POCKET-RIM-CAD: the right carriage plate clears the notch's edge

## Result (session 1, 2026-12-29)
Status: ready.
- **Saved in his CAD, 0 errors:** the front edge of the carriage's notch is 0.22 mm further out on both inner plates. One dimension: `Nose_X`, 14.2 to 14.0.
- **The tight spot, end of the fold, pushed 0.10: 0.163 mm,** was 0.073. With a 0.05 milling error about 0.11.
- **Smallest carriage-plate gap to an inner plate over the whole fold, pushed 0.10: 0.122** (limit 0.10), both sides: the tooth over the folding pocket's floor. It was there before.
- **The rim is the notch's, not the folding pocket's.** Its outline is drawn only in `SliderBody_SlotMaster`, so that file changed too, with the coordinator's yes (12-29). The other 212 CAD files are byte-identical.
- **Strength unchanged (simulated):** the thin web still governs at u 0.84 (9 in 10); before and after differ by less than 0.1 % there. The moved edge carries almost nothing.
- Bench sheet section 9 step 7: the 0.07 now reads 0.16.
- Auditor first: `edit_saved.json` (the five other parts fed by the master are the same solids), then `gaps_saved.json`.

CAD details, `sketch_quality`, `edit_test`, `patch_audit`: `docs/cad/POCKET-RIM-CAD/CHANGE_LOG.md`.

## Numbers
All gaps in mm, simulated, nominal CAD. Files are in `docs/cad/POCKET-RIM-CAD/`.

| Gap, carriage plate to inner plate | Before | Now | Source |
|---|---|---|---|
| Right plate's 1.0 round to the notch's edge, 104.1 degrees, pushed 0.10 | 0.073 | **0.163** | `gaps_saved.json` |
| Right plate, centred, 104.1 degrees, any place | 0.152 | 0.208 (now the tooth) | same |
| Spacer to the notch's edge | 0.279 | 0.499 | `gaps_copy.json` |

Every place still under 0.15 with the carriage pushed 0.10 (none when centred). Same on both plates, all of them the tooth over the folding pocket:

| Where on the inner plate (frame B x, z) | Fold, degrees | Gap | How read |
|---|---|---|---|
| (-10.9, 23.0) plate's top edge | 62 | **0.122** | SolidWorks |
| (2.2, 11.0) front end of the pocket | 104.1 | 0.123 | SolidWorks |
| (0.6, 13.3) | 103.5 | 0.128 | SolidWorks |
| (-8, 21.3) | 70 to 72 | 0.133 | mesh, 0.004 low |
| (-21.2, 22.9) | 35 | 0.135 | mesh |
| (-1.5, 16) | 96 | 0.138 | mesh |
| (-5, 19) | 80 to 86 | 0.140 | mesh |
| (-14.0, 21.2) | 55 | 0.146 | mesh |

These come from the pocket's depth, 2.65, which stays (its web is at u 0.84). The left plate was read with the r 0.75 round its cutter leaves. The flat of both plates runs at its designed 0.15 when pushed. The tape on the outer plates touches when pushed 0.10: that is its job.

| Stress, 100 N down on one plate, MPa | Before | Now | Finer mesh, before / now |
|---|---|---|---|
| Thin web, load at the front (governs, PLATE-CAD u 0.84) | 489.3 | 489.3 | 489.1 / 489.0 |
| Thin web's rear end, load in the middle | 427.9 | 427.9 | 457.7 / 454.4 |
| Notch's lower corner, highest of both loads | 330.0 | 331.8 | 326.8 / 324.9 |
| Moved edge | 5.3 | 5.8 | 5.3 / 5.1 |

Simulated, elastic, two densities (`fe.json`). The plate is linear, so u scales with these: 0.84 stays 0.84. The web's rear end moves 7 % between the meshes, the same before and after; its own u is 0.65.

## Decisions
- 2026-12-29 Decided: `Nose_X` 14.0; alternative 14.1; why: 14.1 leaves about 0.13 at the edge, the spec asks 0.15; 14.0 is round and clears a second place there too (0.142 before, at (7.3, 15.3)).
- 2026-12-29 Decided (coordinator, asked): change `SliderBody_SlotMaster`; alternative, a bevel on the plates; why: it corrects the original line instead of adding a feature.
- 2026-12-29 Decided: both inner plates change; why: the right one is a mirror of the left.
- 2026-12-29 Decided: PX2 and `A. Slider` not saved; why: they open clean with every part in place.

## Next steps
None for this task. The twin's inner-plate mesh follows at CAD-RESYNC-BOW.
