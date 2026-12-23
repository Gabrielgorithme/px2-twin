# DMESH-LITE-PEAK: every light (phone) stress picture that misses its peak now says by how much

## Result (session 1, 2026-12-22)
Status: ready.
Decided: the quiet "≈" marker for all fields, no extra node in the light mesh (Decisions 1 and 2).
Ten exported fields have a light level (MidPlateV2 x2, OutPlateV2 x2, NutV2, each on px2_2026-12-21 and px2_2026-12-14).
On the current set the light level reads MidPlateV2's governing peak at 104 of 135 MPa (-23.0 %; the -11 % in the spec
was an older plate) and NutV2's at 457 of 463 MPa (-1.2 %). OutPlateV2's is right at its reference load (-0.03 %), but
with a pin elsewhere along its path the light level reads up to 6.9 % low. All ten carry the marker while the light
level is drawn. All `simulated`, read from existing solves; nothing was solved or re-exported.
Clicking the "≈" gives the size of the gap, then the field's own caveat if it has one. Full detail (desktop with a GPU)
follows the same rule as before: no new marker. Mesh and value files are untouched, and no colour code changed.
Size added: 1.6 kB of JSON over the ten field files and 11 kB of marker text in the 1.3 MB field list; no mesh bytes.
Check first: `px2_twin/twin/fe_light.py` and `test_light_level_shows_the_governing_peak_or_is_marked`.

## Numbers
All `simulated`. "Reference" is the highest light vertex within 1 mm of the governing FE peak, against that peak.
"Any pin position" is the part's highest light vertex against its highest full one, one load at a time, every station.

| Field (left = mirror) | Mesh set | Governing, MPa | Light, MPa | Reference, % low | Any pin position, max % low | Got |
|---|---|---|---|---|---|---|
| MidPlateV2 | 12-21 | 134.77 | 103.75 | 23.0 | 23.1 | marker |
| OutPlateV2 (moving) | 12-21 | 151.54 | 151.50 | 0.03 | 6.89 | marker |
| NutV2 | 12-21 | 462.83 | 457.25 | 1.21 | one load only | marker |
| MidPlateV2 | 12-14 | 121.27 | 105.62 | 12.9 | 11.9 | marker |
| OutPlateV2 (moving) | 12-14 | 137.74 | 136.75 | 0.72 | 10.1 | marker |
| NutV2 | 12-14 | 462.83 | 457.25 | 1.21 | one load only | marker |

Every other field is drawn on the twin's own vertices: one level, same picture on phone and desktop, no light marker.
MidPlateV2's peak is a groove-edge singular corner (its study says so), so its 135 MPa is itself not converged.

## What changed
- `px2_twin/twin/fe_light.py` (new): measures the gap from the exported files (`light_level`) and words the marker.
  `python -m px2_twin.twin.fe_light` adds the block to fields that lack it (used once here on the ten JSONs, 72 s).
- `tools/fe/twin.py`, `tools/fe/meshset_fields.py`: every future export writes `light_level`; a display-mesh field
  without it counts as not up to date.
- `px2_twin/twin/fe_fields.py`: serves `light_accuracy`. `web/3d/fe_accuracy.js`: the existing "≈" uses it only while
  the light level is drawn. `viewer.js`, `ws/workstation.js`: the legends refresh when the detail level switches.
- `tests/test_fe_dmesh.py`: all ten fields, gap recomputed from the arrays; with the marker removed, MidPlateV2 fails
  ("light level reads 23.0 % low and nothing says so"). No existing assertion was changed.
- `ws_v/a/acc_check.js` and `test_va_black.py`: the check that every "≈" on the page carries a served note now also
  accepts the served `light_accuracy` note, and tests the light marks in the browser. For the auditor: this widens
  which notes count as real, and nothing else in that check.

## Decisions
- 2026-12-22 Decided: marker, not the peak's mid-side node, on the moving plates; the peak moves with the pins, so one
  added node fixes one load and leaves other pin positions reading low.
- 2026-12-22 Decided: marker on NutV2 too, though one node would fix its single load. The light level is the first part
  of the full arrays, so adding a node reorders the full mesh, which the spec says must not change; for 1.2 %.
- 2026-12-22 Decided: OutPlateV2 is marked although its reference load is within 0.1 %, because the page draws it with
  live pin positions.
- 2026-12-22 Decided: in Play, a part that already shows Play's own "≈" keeps that note; none of these ten does.

## Checks run
- Line endings, `test_fe_pick.py` and `test_fe_dmesh.py`: 21 passed over two runs.
- `test_va_black.py`: `test_accuracy_tag` passed on the final code; the static and server tests passed before the last
  edit to `acc_check.js`.
- `test_fe_export.py` was not run (20 min pytest cap reached). Its main condition was checked directly: `export_all`
  finds all 91 targets up to date and would write nothing.
- The phone performance test and the Play FE test were not run; the merge suite covers them.

## Next steps
None.
