# KNOB-B-CAD change log: the cable knob with a flush screw, and the drawn cables (2027-01-01)

Backup: `OneDrive/PX2/_backups/PX2_backup_2026-12-31_CAD-HASH-2027_run2.zip`. Tested; every CAD file in it equal to his CAD before the edit (two old `Quotes/TriggerNut` drawings are not in it; not touched).
Rehearsed on copies, then the same scripts once on the real files (`apply.py`). Picture: `docs/cards/KNOB-B-CAD_before_after.png`.

## Files (SHA-256, first 12)
| File | Before | After |
|---|---|---|
| `Assemblies/A. Handles.SLDASM` | 35dbd5a338ce | c157a55241d5 |
| `Components/CableKnob.SLDPRT` | e073f9dbce8a | eae1b5c2f7ef |
| `Components/Tensioner.SLDPRT` | 869af023bb59 | b31c12b51b85 |
| `Components/Strings/LoadCableM_ext.SLDPRT` | 0855dab17571 | 5ded84d099a9 |
| `Components/Strings/LoadCableP_ext.SLDPRT` | 580dd049509d | 5f5075b1393d |
| `Components/Strings/PreloadCableM_ext.SLDPRT` | 79d7b096029d | 2549f6049e9e |
| `Components/Strings/PreloadCableP_ext.SLDPRT` | e2436f964467 | c0601ac2664f |
| `Fasteners/M6/M6x10 Countersunk.SLDPRT` | new | e452f5ababe5 |

Moved, not deleted: `M8 Nut`, `M8 Washer`, `M8x12 Shoulder` from `Fasteners/M8/` (now empty) to `_archive/KNOB-B-CAD_2027-01-01/Fasteners/M8/`. The 235 others compared are byte-identical, `PX2.SLDASM` and `NutV2` included.

## Trees
- **Tensioner.** `Hole_D` in `Sketch_KnobSlot` 10.1 -> 6.4, same centre. `Chamfer_Slot` (the old hole's edge break) out. New between `Cut-Extrude1` and `Mirror1`: `Plane_KnobAxis`, `Sketch_KnobSeat`, `Cut_KnobSeat`, one turned cut for the D13 hole, the seat and the edge breaks. `SpigotHole_R` 6.5, `SpigotHole_L` 5.6, `HoleCorner_R` 0.5, `TopBreak_W` 0.6, `Seat_R` 6.8, `Seat_A` 45, `EaseLow_R` 3.6, `EaseTop_R` 3.2, `Ease_H` 1, arm faces `ArmTop_Y` 4 and `ArmUnder_Y` 14. His outer chamfers untouched. 80.16 -> 78.69 g.
- **CableKnob.** `Sketch_Knob` corrected: **`Floor_D` 16.6 is the size**, rim and foot follow it. `Groove_Z` 2, `Groove_R` 1.5, `Knob_H` 4.5, `Foot_Step` 0.5, `Spigot_R` 6.5, `Spigot_L` 5.4. `Sketch_Bore`: `Bore_R` 3.2, `Bore_L` 1.4, `Tap_R` 2.5, `Tap_L` 8.6. `Chamfer_KnobTop` 0.3, `Chamfer_SpigotEnd` 0.7, `Fillet_SpigotRoot` 0.4. Configurations `Default` (16.6), `Floor_17.0` to `Floor_19.0`; the old ones are out.
  Spigot and hole are both drawn D13.0: the play (0.02 at most) is a cutting instruction, in the string sheet.
- **M6x10 Countersunk.** A copy of his M6x20, length and head changed (`Screw_L` 10, `Head_H` 3.55). Thread drawn as a plain cylinder.
- **A. Handles.** The eight mates of the old knob, screw, washer and nut out. In: `Concentric_Knob_Hole`, `Coincident_Knob_Arm`, `Concentric_Screw_Knob`, `Coincident_Screw_Seat`. They hang on spigot, foot, tap hole and seat, none of which changes with the knob's size. The other side is his `MirrorComponent1`.
- **Cables.** `Plane_KnobGroove` at z 21 (was 20, `Groove_Height`). `Path_EyeKnob`: `Eye_R` 9.78 (was 7.48), `Throat_L` 23.5 (was 14), `Knob_X`, `Knob_Y`. `Path_SpanFree`: one straight 3D line to the cam, climbing 0.11 degree. The cam's end is untouched. The eye is drawn for the 16.6 knob; for another size set `Eye_R` to Floor_D / 2 + 1.48.

## Checks on the saved files
`check_before.json`, `check_after.json` (errors, places, gaps, overlaps), `proof_output.txt` (sketch and edit tests), `compare.py` (shape against the solved STEP), `hashes.py` (files). Results: `docs/handoffs/KNOB-B-CAD.md`.

## Undo
Put the seven files back from the zip, move the three M8 files back to `Fasteners/M8/`. `M6x10 Countersunk` can stay, nothing else uses it.
The cable generator (`string_paths.py`, `string_geometry.py`) now gives this knob eye by default; `string_geometry.json`, which the twin reads, is still the old one until the next CAD resync.
