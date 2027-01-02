# PLATE-BAR-FIT: the clash is real, 0.54 mm deep; a small trim of the two plates clears it, waiting for Gabriel's yes

## Result (session 1, 2027-01-02)
Status: needs_human (part 1 done; nothing in his CAD was changed or saved).
- **Real.** Read in SolidWorks on today's files: bar `Tensioner` 6bccc96a, plates `SliderBody_MidPlateV2` 76f71ffe and mirror cef848ee. 3.43 mm3 in each plate, **0.54 mm deep** at x -224.6, z 14.3, over the plate's whole 2 mm (|y| 5.5 to 7.5), just under the cross screw. Read in Preload; TENS-BAR-CAD read the same in Load and Preload this morning on the same bar and plates.
- Bar and plates are fixed to each other in the bow, so it can't be meant as room for a movement. The plate's edge was drawn as a 0.2 mm offset of a curve (R13.25) that no longer matches the bar.
- **No other clash between the bar and the six body plates:** rear middle plates 0.20, outer plates 0.23 mm free, both sides.
- **Trim:** two sizes in his own `Sketch13`: `D7` 32 -> 32.75, `D2` 13.25 -> 11.9. The plate's round becomes R11.7, parallel to the bar's R12; the inside round stays R3.5 (his 4 mm cutter). Tried on a copy: 0 errors, same features. Least gap to the bar **0.30 mm**, both sides; 10.6 mm3 (0.03 g) off each plate.
- **Strength beside the edge:** u 0.61 -> 0.63 (target 0.85) with one side's whole latched push through this one plate (upper bound). Two meshes, within 1 %.
- Auditor first: `gap.json`, `strength.json`, and the holds in `strength.py`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file (`docs/cad/PLATE-BAR-FIT/`) |
|---|---|---|---|---|---|
| Overlap, each plate | 3.43 mm3, 0.54 mm deep | 0 | clash | simulated, from CAD | `gap.json`; volume read in SolidWorks |
| Least gap after the trim, left / right | 0.300 / 0.300 mm | 0.3 | ok | simulated, from CAD | `gap.json` |
| Plate volume | 12 625.62 -> 12 615.02 mm3 | none | | simulated, from CAD | SolidWorks, copy |
| Trimmed edge, 600 N latched, old / new | 207.5 / 209.9 MPa; finer 207.4 / 211.8 | 338 (fatigue, assumed) | 0.61 / 0.63 | simulated, two densities | `strength.json` |
| Trimmed edge, lever at the rear stop, old / new | 32.2 / 33.5 MPa | 338 | 0.10 / 0.10 | simulated, one density | same |
| Trimmed edge, carriage load of the plate's last study, old / new | 5.3 / 5.4 MPa | 338 | 0.02 / 0.02 | simulated, one density | same |
| Plate's governing spot, web behind the guide's pocket | u 0.84, not solved again | 0.85 | 200 mm away | simulated | POCKET-RIM-CAD |

On the copy, each put back: `D7` 32.75 -> 32.85, `D2` 11.9 -> 12.0, `Fillet7` 3.5 -> 3.4: all rebuild. `sketch_quality` of `Sketch13`: fully defined, editable yes, agent standard no (his sketch, default names).

Other overlaps of the bar, older and with handle parts, not body plates: `HandleMiddle` 3.24 mm3 (its rear face, 0.04 mm deep per DRYFIRE-PARTS-CAD), `HandleStock` 0.25 mm3; the M3 countersunk screws are in its threads (TENS-BAR-CAD `check.json`).

## Decisions
- 2027-01-02 Decided: two sizes, not one; `D7` alone (33.5) also clears 0.3 but takes more off and doesn't follow the bar.
- 2027-01-02 Decided: strength with loads that pass the trimmed edge (plate held behind it, or at the latch pins), beside the last study's load; why: the last study holds the plate's holes right there, so it reads almost nothing at this edge.
- 2027-01-02 Decided: u against 338 MPa (fatigue), the stricter of the two 7075 limits.

## Next steps
Only after his yes:
1. Fresh backup zip from the coordinator. In `SliderBody_MidPlateV2`, `Sketch13`: `D7` = 32.75, `D2` = 11.9, inside `quiet()`; give the sketch's dimensions names if that breaks nothing. Save; open the mirror, rebuild, save. Compare with `plate_after.step`.
2. PX2 read-only, Load and Preload: 0 errors, no part moved, overlap bar to plates 0, gap 0.30; all other hashes unchanged.
3. `docs/mfg/CUT_GATE.md` row "Middle body plates" (hashes), the plates' note in `MACHINING_NOTES.md`, change log, snapshot, `patch_audit`.
4. Twin: the plates' mesh goes with CAD-RESYNC-FIT if that is still queued, else one line to the coordinator.
Scripts: `slice.py` (needs `scratch/pbf/bar.step`, a STEP of the bar), `gap.py`, `strength.py` (cached), `card.py`.

## Open for Gabriel
Are you okay for trimming the two middle plates (flat plates of the body) under the cable bar, so both fit? Picture: `docs/cards/PLATE-BAR-FIT_trim.png`.
