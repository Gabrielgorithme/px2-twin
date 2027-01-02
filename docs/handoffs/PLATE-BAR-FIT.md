# PLATE-BAR-FIT: the plate's edge is redrawn in Gabriel's own sketch on a copy; one spot can't be even because of the bar, so his CAD waits

## Result (session 2, 2027-01-02)
Status: needs_human. **Nothing in his CAD was changed or saved** (plate 76f71ffe, mirror cef848ee, bar 6bccc96a, read again at the end).
- **The clash is real:** 3.43 mm3, 0.54 mm deep in each middle plate, at x -224.6, z 14.3 (session 1). No other clash between the bar and the six body plates.
- **Redrawn, on a copy, as he asked:** `Sketch13` holds the bar's underside as construction lines; the plate's edge runs under it as flat, round R3.8, straight ramp, round R4.2, flat, all tangent. One size, `Gap` = 0.3, drives it. The old curve and its offsets are gone, and so is `Fillet7`, which only rounded that edge. 0 errors, fully defined, 29 -> 28 features.
- **Gap 0.30 mm from the rear flat to x -222.6 and under the front flat. Between them it opens to 0.56 mm** (over 0.35 from about x -224 to -217). The bar makes that: a 0.3 mm step at x -222.6, then a hollow that rises 0.27 mm above the bar's own front flat. A plate line that follows the hollow with two more rounds still has 0.53 mm at the step. His go-ahead says to come back in that case.
- The plate's rear flat (x -249 to -227) goes up 0.2 mm (z 13.0 -> 13.2), so the gap is 0.3 there too instead of 0.5. Nothing else in the bow is near it (Preload).
- **Strength beside the edge:** u 0.61 -> 0.59 (target 0.85), two meshes within 1 %.
- Auditor first: `gap.json`, `strength.json`, `edit.py`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file (`docs/cad/PLATE-BAR-FIT/`) |
|---|---|---|---|---|---|
| Overlap today, each plate | 3.43 mm3, 0.54 mm deep | 0 | clash | simulated, from CAD | `gap.json` |
| Least gap, redrawn, left / right | 0.298 / 0.298 mm | 0.3 | ok within 0.05 | simulated, from CAD | `gap.json` |
| Widest gap, redrawn | 0.56 mm at the hollow | even 0.3 | 0.26 over | simulated, from CAD | `gap.json` |
| Plate volume | 12 625.62 -> 12 627.26 mm3 | none | | simulated, from CAD | SolidWorks, copy |
| The edge, 600 N latched, old / new | 207.5 / 198.4 MPa; finer 207.4 / 199.2 | 338 (fatigue, assumed) | 0.61 / 0.59 | simulated, two densities | `strength.json` |
| The edge, lever at the rear stop, old / new | 32.2 / 32.7 MPa | 338 | 0.10 / 0.10 | simulated, one density | same |
| The edge, carriage load, old / new | 5.3 / 5.1 MPa | 338 | 0.02 / 0.02 | simulated, one density | same |
| Plate's governing spot, web behind the guide's pocket | u 0.84, not solved again | 0.85 | 200 mm away | simulated | POCKET-RIM-CAD |

Nearest parts to this plate in Preload: cross screw M4x30 1.23 mm, riser screw M4x12 1.95 mm above the rear flat (1.75 after), riser 8.7 mm.

`sketch_quality`, `Sketch13` on the copy: defined yes, 13 segments, 10 dimensions, 0 odd values, 0 bare points, 0 default names, editable yes, **agent standard no** (the tool doesn't print why; I think it is the sketch's own default name, which is his).

| `edit_test` | Old -> new | Volume change | Came back | ok |
|---|---|---|---|---|
| `Gap` | 0.3 -> 0.4 mm | -10.55 mm3 | yes | yes |
| `Bar_Crown_R` | 4.5 -> 5.0 mm | -0.13 mm3 | yes | yes |
| `Bar_Ramp_A` | 140.5 -> 141 deg | -0.25 mm3 | yes | yes |

`patch_audit`: no row names `Sketch13`, `Cut-Extrude8`, `Fillet5` or `Fillet6`; the 13 rows are older features. `flat_mill_check` along the thickness: no line from this edge.

## Decisions
- 2027-01-02 Decided: redraw inside `Sketch13`, replacing session 1's two nudged sizes; why: Gabriel 10:24, no piled-on features.
- 2027-01-02 Decided: flat, round, ramp, round, flat; alternatives: one R11.7 round that shares the bar's centre (opens to 0.99 mm), a wave under the hollow (two more rounds, still 0.53); why: the evenest with the fewest lines.
- 2027-01-02 Decided: the rear flat rises 0.2 mm; why: an even gap from flat to flat.
- 2027-01-02 Decided: stop before his file; why: his go-ahead was for an even gap, and the bar prevents it at one place.
- 2027-01-02 Decided: strength with loads that pass this edge, against 338 MPa (fatigue), the stricter 7075 limit; why: the plate's last study holds it right there.

## Next steps
After a yes to (a):
1. Backup: `PX2_backup_2027-01-02_TENS-BAR-CAD_run2_round2.zip` if the CAD is unchanged. Run `edit.py`'s `redraw(d)` once on `SliderBody_MidPlateV2`, as `rehearse.py` does on the copy; expect 12 627.26 mm3 and 0 errors; save. Open the mirror, rebuild, save.
2. PX2, Load and Preload: 0 errors, no part moved, overlap bar to plates 0, gap as in `gap.json`; all other hashes unchanged. Not checked yet: whether a mate holds a face of this edge.
3. `docs/mfg/CUT_GATE.md` row "Middle body plates" (its hashes 67367131 / 3ca2750b are already older than today's files), note in `MACHINING_NOTES.md`, change log, snapshot.
4. Twin mesh: with CAD-RESYNC-FIT if still queued, else one line to the coordinator.
After (b): the bar's hollow (`Skin_Arms`) is a task of its own, then `Bar_Ramp_A` and `Bar_Crown_R` are fitted again.
Scripts: `slice.py` (needs `scratch/pbf/bar.step`, a STEP of the bar), `gap.py`, `strength.py` (cached), `card.py`.

## Open for Gabriel
Are you okay for the new plate edge with one wider spot, so the bar stays as it is? Picture: `docs/cards/PLATE-BAR-FIT_redraw.png`.
