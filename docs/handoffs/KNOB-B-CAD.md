# KNOB-B-CAD: knob B and its flush screw are in his CAD, the drawn cables sit in the groove

## Result (session 1, 2027-01-01)
Status: ready.
- **Saved in his CAD, both hands:** the bar's round hole and screw seat, the separate knob with its spigot, the M6 x 10 from below. Shoulder screws, big washers and nuts are out. It looks like picture B.
- **The four cables sit in the groove:** mid-height z 21.00, 0.0015 mm off the floor. Overlap with knob, bar and screw 0, Load and Preload (before: 134 mm3 in the knob, 37 in the bar).
- **PX2 opens with 0 errors** in Load and Preload, handle down and folded. The one opening warning (`A. Slider`) was there before. No other part moved.
- **Shape against the solved STEP:** 0.015 mm at most (limit 0.02).
- 7 files changed, 1 new, 3 moved to `_archive/`, 235 byte-identical, the nut among them.
- String sheet, order list, tools list and "Can I cut it?" follow the new knob. Limit on play is 0.02 everywhere.
- **Not settled: no French shop page seen for the M6 x 10.** It is a standard ISO 10642 size, listed in 10.9 by sellers abroad.
- **The cables still overlap the cams by up to 4.0 mm3**, as before this task. Not touched: the cam end was out of scope.
- Auditor first: the eye's throat, 23.5 on the 16.6 knob but 25.2 on the Ø15 pin (Decisions), then `check_after.json`.

Picture: `docs/cards/KNOB-B-CAD_before_after.png`. Trees, hashes, undo: `docs/cad/KNOB-B-CAD/CHANGE_LOG.md`.
Backup: `OneDrive/PX2/_backups/PX2_backup_2026-12-31_CAD-HASH-2027_run2.zip`, tested, equal to his CAD before the edit.

## Numbers
Lengths mm. CAD rows are read from the saved files. Files in `docs/cad/KNOB-B-CAD/` unless named.

| Quantity | Value | Limit / target | Label | Source file |
|---|---|---|---|---|
| Bar against solved shape | 0.0149 | 0.02 | computed | `compare.py` |
| Knob 16.6 / 19.0 against solved shape | 0.0029 / 0.0032 | 0.02 | computed | `compare.py` |
| Cable to groove floor, all four | 0.0015 | on the floor | computed | `check_after.json` |
| Cable's eye height | z 21.00 | 21.00 +-0.05 | computed | `check_after.json` |
| Cable to bar / screw | 0.52 / 5.52 | no contact | computed | `check_after.json` |
| Cable to limb clamp, Load / Preload | 1.32 / 2.38 | as before | computed | `check_after.json` |
| Cable to main string at the cam, Preload | 1.68 | as before | computed | `check_after.json` |
| Knob / screw to the nearest other part | 22.7 / 21.9 | - | computed | `check_after.json` |
| Screw's face inside the arm | 0.25 | 0 or more | computed | `handles.py` |
| Cable's climb to the cam | 0.11 deg | small | computed | `cables.py` |
| Cable on Ø15 and Ø12 pins, shortest | 180.4 (was 178.6) | - | computed, cords assumed | `docs/strings/cable_length.json` |
| Cable taken up, 16.6 to 19.0 | 0 to 2.8 | 2.7 | computed, cords assumed | `docs/strings/knob_size.json` |
| Knob, dry fire, play 0.02 | u 0.80 | 0.85 | simulated (KNOB-B-CHECK) | `docs/dryfire/knob_b/results.json` |
| Bar's low rear edge, ringing (1.02 if it rings 3 % faster) | u 0.88 | 0.85, carried | simulated (KNOB-B-CHECK) | `docs/dryfire/knob_b/ring.json` |

Screw and knob overlap by 36.7 mm3: that is the thread, drawn as plain cylinders. The 1.68 is where cable eye and string cross on the cam (4.2 between tracks less both cord radii); the copies had read 5.86 there, a miss by the distance tool.

### `sketch_quality`
| Sketch | Defined | Dimensions | Odd, no reason | Editable | Agent standard |
|---|---|---|---|---|---|
| Tensioner `Sketch_KnobSlot` | yes | 3 | 0 | yes | yes |
| Tensioner `Sketch_KnobSeat` | yes | 12 | 0 | yes | yes |
| CableKnob `Sketch_Knob` | yes | 7 | 0 | yes | yes |
| CableKnob `Sketch_Bore` | yes | 4 | 0 | yes | yes |
| LoadCableP `Path_EyeKnob` | yes | 4 | 0 | yes | yes |

The other three cables were drawn by the same script; this tool was run on one.

### `edit_test` (changed, put back, shape came back, 0 errors)
| Dimension | Tried | Volume, mm3 |
|---|---|---|
| `SpigotHole_R` / `SpigotHole_L` | 6.5 -> 6.6 / 5.6 -> 5.5 | -46.25 / +20.11 |
| `Seat_R` / `Hole_D` / `Hole_X` | 6.8 -> 6.9 / 6.4 -> 6.5 / 57 -> 56.5 | -23.05 / -0.53 / 0 |
| **`Floor_D`** / `Spigot_L` | 16.6 -> 18 / 5.4 -> 5.3 | +182.42 / -13.27 |
| `Knob_H` / `Tap_L` | 4.5 -> 4.6 / 8.6 -> 8.5 | +30.17 / +1.96 |
| `Eye_R` / `Throat_L` / `Groove_Height` | 9.78 -> 10.2 / 23.5 -> 24 / 21 -> 20.5 | +11.6 / +4.28 / 0 |

Knob sizes 19.0, 17.8 and 16.6 switched in `A. Handles`: 0 errors, knob and screw stay put.

### `patch_audit`
CableKnob: none. Tensioner: no row for this task; five older "look" rows (`Boss-Extrude2`, `Boss-Extrude3`, `Cut_CornerPass`, `Chamfer1`, `Cut_WideEdgeUnder`). Full output: `proof_output.txt`.

## Decisions
- 2027-01-01 Decided: `Chamfer_Slot` deleted; why: it broke the edges of the old Ø10.1 hole, which is gone. His outer chamfers stay.
- 2027-01-01 Decided: spigot and hole both drawn Ø13.0; why: the 0.02 is a fit by hand, written in the string sheet, not a shape.
- 2027-01-01 Decided: the cable's eye is drawn for the 16.6 knob, its radius a named dimension beside the knob; why: a link to the knob's configuration would tie four loose files to it. For another size, set `Eye_R`.
- 2027-01-01 Decided: string sheet says the eye closes at 23.5 on the 16.6 floor, **25.2 on the Ø15 pin**; why: closed at 23.5 on the pin it is 3 mm too short and has 0.3 of slack over the largest knob in place of 3.4.
- 2027-01-01 Decided: shortest cable 180.4 (1.8 longer, as specified); the 23.5 eye alone gives 1.7; why: the 0.1 falls on the long side.
- 2027-01-01 Decided: knobs need 12 mm plate, not 6; why: 9.9 tall with the spigot. Order list and cut sheet say so.
- 2027-01-01 Decided: M6 x 10 left without a price or link; the M8 lines leave the totals (-6.24 in parcel H, -3.58 in the kit list).
- 2027-01-01 Decided: his Excel copy of the order list rebuilt by `make_xlsx.py`; it was cell for cell the generated one. The old copy is in `OneDrive/PX2/_archive/KNOB-B-CAD_2027-01-01/`.
- 2027-01-01 Decided: generator and length scripts follow the new knob, `string_geometry.json` stays; why: the twin draws its cable from it and still has the old knob's mesh.

## Next steps
None here. For the next CAD resync: meshes, `string_geometry.json`, and the knob's eye in `docs/strings/str_size.py` / `data/string_spec.json` (still Ø15.0, throat 22), all together.
