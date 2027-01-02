# PLATE-BAR-FIT: the two middle plates clear the cable bar, redrawn in Gabriel's own sketch and saved

## Result (session 3, 2027-01-02)
Status: ready.
- **Saved in his CAD:** `SliderBody_MidPlateV2` and its mirror, nothing else (262 files compared by hash; bar and `NutV2` unchanged).
- **Overlap with the bar: 3.43 mm3, 0.54 mm deep -> 0** in each plate, Load and Preload. Least gap 0.30 mm, up to 0.56 at the bar's own hollow (accepted by the coordinator, 10:46).
- **How:** `Sketch13` redrawn: flat, round R3.8, ramp, round R4.2, flat, all tangent, one size `Gap` = 0.3. `Fillet7` is out, it only rounded the old edge. No feature added, 0 errors, fully defined.
- **Bow, both configurations:** 0 errors, no part moved or turned, no new or larger overlap at the bar or the plates. No other clash between the bar and the six body plates.
- **Strength beside the edge:** u 0.61 -> 0.59 (target 0.85), solved on the copy; the saved part has the same volume and the same edge.
- **The 0.3 mm step under the bar at x -222.6 is a leftover, not meant.** The old bar runs smoothly through that spot; the optimised shape (`Tensioner_final.step`) has the step, 0.24 to 0.27 mm, and `Skin_Arms` carried it into his CAD. My reading: it is where the optimised arms met the mount that was kept. Not edited here.
- **Lists:** `CUT_GATE.md` row and `MACHINING_NOTES.md` up to date: plates cut from older files hit the bar.
- **The twin still shows the old plates:** CAD-RESYNC-FIT (queued) brings them in; `derived.json` and `geometry.json` keep the old hashes until then.
- Picture: `docs/cards/PLATE-BAR-FIT_before_after.png`. Auditor first: `check.json`, `applied.json`, `gap.json`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file (`docs/cad/PLATE-BAR-FIT/`) |
|---|---|---|---|---|---|
| Overlap, each plate, old -> new | 3.43 -> 0 mm3 | 0 | ok | simulated, from CAD | `check.json` |
| Least gap, left / right, SolidWorks, saved files | 0.298 / 0.298 mm | 0.3 | ok within 0.05 | simulated, from CAD | `check.json` |
| Widest gap, at the bar's hollow | 0.56 mm | even 0.3 | accepted | simulated, from CAD | `gap.json` |
| Plate volume, each | 12 625.62 -> 12 627.26 mm3 | as rehearsed | same | simulated, from CAD | `applied.json` |
| Gap to the cross screw M4x30 | 1.24 -> 2.06 mm | none | more room | simulated, from CAD | `check.json` |
| Gap to the riser screw M4x12 above the rear flat | 1.95 -> 1.75 mm | none | no touch | simulated, from CAD | same |
| Gap to the riser halves | 8.6 -> 8.5 mm | none | no touch | simulated, from CAD | same |
| Moving parts over the firing cycle to the plates here | 0.25 -> 0.25 mm (trigger halves) | as before | same | simulated motion | `cycle.json` |
| Same, to the metal the redraw added | 2.75 mm | none | no touch | simulated motion | same |
| The edge, 600 N latched, old / new | 207.5 / 198.4 MPa; finer 207.4 / 199.2 | 338 (fatigue, assumed) | 0.61 / 0.59 | simulated, two densities | `strength.json` |
| The edge, lever at the rear stop, old / new | 32.2 / 32.7 MPa | 338 | 0.10 / 0.10 | simulated, one density | same |
| The edge, carriage load, old / new | 5.3 / 5.1 MPa | 338 | 0.02 / 0.02 | simulated, one density | same |
| Plate's governing spot, web behind the guide's pocket | u 0.84, not solved again | 0.85 | 200 mm away | simulated | POCKET-RIM-CAD |

`cycle.json` uses the twin's mesh set of 1 January (rear) and leaves the strings out. The handle was read down, as both configurations open; folded was not read.

`sketch_quality`, `Sketch13` as saved: defined yes, 13 segments, 10 dimensions, 0 odd values, 0 bare points, 0 default names, editable yes, **agent standard no** (the tool doesn't print why; I think it is the sketch's own default name, which is his).

| `edit_test` (on the copy) | Old -> new | Volume change | Came back | ok |
|---|---|---|---|---|
| `Gap` | 0.3 -> 0.4 mm | -10.55 mm3 | yes | yes |
| `Bar_Crown_R` | 4.5 -> 5.0 mm | -0.13 mm3 | yes | yes |
| `Bar_Ramp_A` | 140.5 -> 141 deg | -0.25 mm3 | yes | yes |

`patch_audit` on the saved part: 13 rows, all older features; none names `Sketch13`, `Cut-Extrude8`, `Fillet5` or `Fillet6`.

## Decisions
- 2027-01-02 Decided: redraw inside `Sketch13`, replacing session 1's two nudged sizes; why: Gabriel 10:24, no piled-on features.
- 2027-01-02 Decided: flat, round, ramp, round, flat; alternatives: one R11.7 round that shares the bar's centre (opens to 0.99 mm), a wave under the hollow (two more rounds, still 0.53); why: the evenest with the fewest lines.
- 2027-01-02 Decided: the rear flat rises 0.2 mm; why: an even gap from flat to flat.
- 2027-01-02 Decided: strength with loads that pass this edge, against 338 MPa (fatigue), the stricter 7075 limit; why: the plate's last study holds it right there.
- 2027-01-02 Coordinator 10:46: yes to the edge as on the copy, 0.56 mm at the hollow is fine, bar unchanged.
- 2027-01-02 Decided: save only if the volume equals the rehearsal within 0.05 mm3; it did (12 627.264).

## Next steps
None here. CAD-RESYNC-FIT takes the new plates into the twin.
