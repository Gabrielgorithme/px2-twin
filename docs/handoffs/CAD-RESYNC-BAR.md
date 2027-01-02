# CAD-RESYNC-BAR: the new cable bar is in the twin

## Result (session 1, 2027-01-02)
Status: ready.
- **The twin shows his saved bar**, mesh set `px2_2027-01-02`, with the stop block's lip (STOP-LIP-CAD). `cad_stale` is clean and no picture is marked "older shape".
- **Only two parts changed shape** in a whole read of the bow: `Tensioner` and `StopBlock98A`. Nothing moved, no rebuild error, his files untouched.
- **Bow 2045.9 -> 2018.8 g** (from CAD, not weighed); the bar 78.7 -> 51.5 g.
- **Cable in the knob's groove** through the whole cycle and Play, both sides: 0.001 mm deep at most (limit 0.1).
- **Nothing new touches the bar.** Older clash still there: each `SliderBody_MidPlateV2` cuts 3.43 mm3 into its underside (4.07 before; TENS-BAR-CAD).
- **Bar, dry fire u 0.91** at the knob hole's edge, accepted by Gabriel 2 January 2027. Shown as it is; the quiet mark gives the number, the picture's note the acceptance.
- **New finding: this bar bends the knob's screw more.** Dry fire u 0.57 -> 0.84, just under the 0.85 target. It is one node at a sharp corner of the model; averaged over the worst element, 0.48 here. TENS-TOPO did not report it. BAR-TOP-LOAD should read it at 5350 N.
- Auditor first: the screw's row, the pins below, `data/cad_sync/records/2027-01-02_resyncbar.json`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Parts / instances read | 135 / 209, both reads | same | ok | from CAD | `docs/cad/CAD-RESYNC-BAR/compare.json` |
| `Tensioner` volume | 28 001.8 -> 18 344.4 mm3 | none | | from CAD | same |
| `StopBlock98A` volume | 166.7 -> 173.4 mm3 | none | | from CAD | same |
| Hole's edge, 5050 N | 417 MPa (403 / 416 / 417, three meshes) | 460 | 0.91 | simulated | `effort_src.json`, from `docs/tens_topo/judge.json` |
| Hole's seat in a shot, fatigue | | 338 | 0.58 (0.55 on this bar, one density; never under the old row) | simulated | `effort_src.json` |
| Corner, lower edge, ringing | 396 MPa | 460 | 0.86 (0.90 with frequencies 3 % off) | simulated, two meshes | same |
| Corner, top edge, ringing | 376 MPa | 460 | 0.82 | simulated, two meshes | same |
| Arm, 30 shots | | 338 | 0.49 (0.57 with frequencies 3 % off) | simulated, two meshes | same |
| Knob's screw, 5050 N | 788 MPa worst node, 455 element mean | 940 | 0.84 / 0.48 | simulated, one screw mesh, four solves | same |
| Knob's screw, shots | 44.5 MPa half swing | 256 | 0.17 (0.12) | simulated, one density | same |
| Bar alone, corner top, dry / shot / latched | 352 / 106 / 68 MPa | 460 / 338 / 338 | 0.77 / 0.31 / 0.20 | simulated, two meshes within 1.2 % | `bar_alone.json`, `bar_alone_h1p6.json` |
| Solved bar to the twin's bar, farthest | 0.17 mm | 0.5 | ok | simulated | `mesh_edges`; the halves differ by 0.13 |

Least gaps to the bar over the cycle (`gaps.json`, simulated, twin meshes), mm: bolt holder bracket -0.03 and handle sides 0.02 / 0.06 (mounting faces; bracket overlap 0.0 mm3 in CAD), `SliderBody_MidPlateV2` 0.18 / 0.23, `MidPlate2` 0.27, outer plates 0.31, M3x8 0.42 (was 1.52), cables 0.53, sear 0.78 (was 0.60), stop block with its lip 1.57 (was 1.06). Sear to lip 0.36 (STOP-LIP-CAD).

Pins, old -> new (`test_effort.py`, each explained by the new bar; no check removed or loosened):

| Pin | Old | New |
|---|---|---|
| Tensioner, design shot | 0.63 | 0.67 (straight line; the solve at 1520 N reads 0.55) |
| Tensioner, dry fire | 0.78 | 0.91 |
| Tensioner, fatigue | 0.58 | 0.58 |
| Knob's screw, dry fire | 0.57 | 0.84 |
| Knob's screw, shot swing | 0.12 | 0.17 |

Tests: each targeted file was run once on its own or in a small group while working, all pass; the whole list was not run together (the orchestrator does). Also pass: `test_fe_bow`, `test_fe_export`, `test_field_shape`, `test_fe_cam`, `test_twin_honest`, `test_effort_timeline`, `test_latch_margin`, `test_cad_contact`, `test_twin_partmap`, `test_bolt_carriage`, `test_twin_api`, `test_view_mesh`, `test_fe_tex`, `test_knob_cable`. `test_view_mesh.py` no longer exempts the Tensioner from its position limits: stricter.

## Decisions
- 2027-01-02 Decided: the bar's three pictures come from a linear solve of the saved bar alone, as before; TENS-TOPO's contact and ringing solves cannot be scaled with the cable.
- 2027-01-02 Decided: those solves mesh the rounded edges (six elements a turn). Without it the flat elements stood up to 0.6 mm off the part, over the 0.5 mm check.
- 2027-01-02 Decided: two contact solves added, the screw's squeeze and 1520 N; TENS-TOPO solved 5050 N only and the shot rows need them.
- 2027-01-02 Decided: ringing is counted in the two corner rows, at nominal arm frequencies; the 3 % off values are in their notes.
- 2027-01-02 Decided: the screw's rows were raised though the spec names only the bar's; leaving 0.57 would have been wrong. The knob's rows stay: 1.5 % on the same mesh.
- 2027-01-02 Decided: the stop block's strain rows stand; the lip is on its back, and its own solves read lower.
- 2027-01-02 Decided: the latch margin study was not solved again. Its key changed only through the lip in the export, which it does not read; keys rewritten with its own `--post`, same result.
- 2027-01-02 Decided: the bar's twin mesh is made at 0.25 rad, about 32 000 triangles instead of 67 000.

## Next steps
None for this task. For BAR-TOP-LOAD: read the knob's screw at 5350 N with a finer mesh at the corner under its head (about 0.89 by scaling, not solved).
