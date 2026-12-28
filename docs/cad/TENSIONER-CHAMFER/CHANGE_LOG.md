# TENSIONER-CHAMFER-CAD: his chamfers are back on the Tensioner, 2026-12-28

**Saved in his CAD 12-28 about 12:17**, on Gabriel's "add the chamfers back in". Rehearsed first on a copy of the part and of the whole bow in this PC's SolidWorks (Winder's did not answer), then the same script once on his file.
Old against new: `cad_old_new.png` (his 7 December part, before, now), `cad_whole_bow.png`. Edit: `apply.py` (stages before, part, after) with `tensioner_edit.py`; it saves only if the part equals `rehearsal.json`.
Backup: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-28_TENSIONER-CHAMFER-CAD_run2.zip` (tested). Of 263 CAD files only `Tensioner.SLDPRT` changed. Hashes: `data/cad_snapshots/2026-12-28_TENSIONER-CHAMFER-CAD.json`.

Tensioner 29050.2 -> 28507.9 mm3, 81.6 -> 80.1 g, same outside box. 0 errors and 0 warnings in `Tensioner`, `A. Handles` and `PX2` (Preload and Load); 288 parts, none moved. The assemblies were opened read-only and not saved.

| Visible edge | Before | Now |
|---|---|---|
| Top edge of middle, root, arms, rear corners, block | bare except the middle's front | 1.0 x 45 deg, one unbroken run |
| Arms out wide, top / underside | bare / 1.0 | 2.0 on both faces, fading to 1.0 at the root |
| Knob holes, 0.5 x 45 deg | one top edge missing | all four edges |
| Shallow pocket under the middle | 1 mm deep | gone (its corner was the most stressed spot) |

## Tree
| Feature | |
|---|---|
| `Cut-Extrude7`, its `Sketch13`, `Fillet_Pocket` | deleted: the pocket is not cut any more, nothing fills it |
| `Chamfer_Slot`, `Chamfer1` | made again under their names, `Edge_W` 0.5 and 1.0; `Chamfer1` holds 73 edges (41 before) |
| `Plane_ArmTop`, `Sketch_WideEdge`, `Cut_WideEdgeTop`, `Cut_WideEdgeUnder`, `Mirror_WideEdge` | new: the 2.0 edge, one sketch for both faces, a chamfer pass |

Features 23 -> 24 (planes and sketches not counted). Full tree before and after: `rehearsal.json`.

## What the edit script got wrong, found on the copy
- SolidWorks refuses `Chamfer1` with the top edges in the body's own order and takes the same edges in their order along the outline.
- Both fade arcs were drawn the long way round; the lean and the lower cut's start side were the wrong way.
- Three sketch lines ending in one named point broke `sketch_from_intent`: one helper line left out.
- The summed edge length check was dropped: the API's length is short on some elliptic edges. It checks for one unbroken run of 43 edges instead.

## The four climbs at the root: solved again
SolidWorks' chamfer is 1.0 mm where the faces meet at 90 deg and opens to 1.9 mm where they meet at 127 deg. The first design's STEP (`Tensioner_chamfer.step`, OpenCASCADE) stayed near 1.0 there. Angle-distance and distance-distance give the same solid in SolidWorks, so no setting matches it.
Largest difference: 0.78 mm at the climbs, 0.005 mm elsewhere (`distance.json`). So SolidWorks' own shape, `Tensioner_cad.step`, was solved the same way before his file was touched, and passes: `docs/dryfire/parts/chamfer.json`, cases `cad_light*`.

## Checks
| `sketch_quality` | Defined | Segments | Dimensions | Odd | Bare points | Editable | Agent standard |
|---|---|---|---|---|---|---|---|
| Sketch_WideEdge | yes | 18 | 13 | 0 | 0 | yes | yes |

| `edit_test` (on the copy; all came back, 0 errors) | Tried | Volume change, mm3 |
|---|---|---|
| Nose_Ri@Sketch_WideEdge | 12.0 -> 11.8 | -71.2 |
| Fade_Z@Sketch_WideEdge | 24.1 -> 24.6 | +3.1 |
| Edge_W@Chamfer1 | 1.0 -> 0.9 | +20.6 |
| Edge_W@Chamfer_Slot | 0.5 -> 0.6 | -7.4 |

| `patch_audit`, features of this edit | mm3 | Sure | Why it stays |
|---|---|---|---|
| Chamfer1 | 280.8 | look | his own chamfer |
| Cut_WideEdgeUnder | 109.1 | look | the other face of the same edge, from the same sketch |

No "yes" row. `inventory_diff`: only the pocket's round and its four faces are gone. `flat_mill_check`, y: 9 rounds of his root (R1.5, R3.95, R12) that need a ball cutter; none is on a feature of this edit.
`python -m tools.inside_corners --axis y`: 18 marks, the 14 from before the edit and 4 new ones, all "leaning", none sharp or small. The new ones are creases of 3 to 4.4 deg in the rear edge's chamfer, 1 mm tall, where the climb starts and ends (x 30.7, z 16.6 and x 32.4, z 22.9, both sides). A 45 deg chamfer mill rounds them off by itself; the first design's STEP did not have them.

Saved part against the solved STEP: 0.003 mm (`distance.json`, saved_vs_solved).
