# CAD-RESYNC-RISER: the twin has the R6 riser corner and the tensioner's broken low edge

## Result (session 1, 2026-12-30)
Status: ready.
- **Read back, read-only:** 136 parts, 0 rebuild errors, his 212 SolidWorks files identical before and after. Guard PASS. Against the 12-29 read only RiserStock, RiserLeft, RiserRight and Tensioner differ, and no part moved.
- **`cad_stale`: no live file behind its CAD; `merge_problems` empty; no picture marked "older shape"** (91 fields checked).
- **Riser, dry fire at the string's pull alone:** u 0.67 at the window corner by the body and 0.67 at the neighbour window's corner, two meshes each (simulated). The Effort row reads 0.67, was 0.91. Shot 0.38, was 0.48. About 0.80 ringing, in the note.
- **Tensioner:** the rear corner stays at u 0.78 (dry fire). The low edge has two new rows, yield 0.57 and fatigue 0.23 with the arm following at once. Ringing makes it 0.97 and 0.73, and past yield in 2 of 30 dry fires (15 of 30 with the cable 0.5 degree low): in the notes, known, left as is.
- Limits, allowables and design loads are unchanged. No CAD was saved.
- Auditor first: the dry-fire picture's reference load (Decisions), then the 1331 MPa hold mark left out of the riser's pictures.

## Numbers
All stresses simulated on assumed inputs, linear. Limits 460 MPa (yield) and 338 MPa (25 000 cycles). Files in `docs/cad/CAD-RESYNC-RISER/` unless named.

| Quantity | Value | Label | Source |
|---|---|---|---|
| Riser dry fire, corner by the body, two meshes | 306.7 / 307.6 MPa, u 0.67 | simulated, two densities within 0.3 % | `riser_solve.json` dry_a, dry_b |
| Same, neighbour window's corner (tension) | 308.9 / 307.3 MPa, u 0.67 | simulated, two densities within 0.5 % | dry_a, dry_d |
| Load of those, per limb | along 2190 N, post 449, cushion 591, rear holder 0; 80 % on the 10 mm pin | simulated | `docs/dryfire/swing/posts/load.json` |
| 10 mm pin's hole, smooth push (reads high) | 352.8 MPa, u 0.77; 0.55 in contact on the old shape | simulated | dry_a; POST-SWING |
| Riser latched / shot, picture's worst (front 5 mm pin's hole) | 161.9 / 192.6 MPa, u 0.48 / 0.57 | simulated, two densities within 0.2 % | `riser_solve.json` |
| Riser shot row, both corners at the limb root's push | 101.4 / 107.4 MPa at clamp 1451 N; u 0.38 at 1720 N | simulated, two densities | `docs/ballistics/shot_ring/root.json`, R6 |
| Tensioner rear corner, joint in contact, 5050 N | 356.4 / 357.1 MPa, u 0.78 | simulated, two densities | `docs/cad/TENSIONER-EDGE-CAD/fe.json` |
| Tensioner low edge, same solve | 259.4 / 260.5 MPa, u 0.57 | simulated, two densities | same |
| Tensioner pictures, arm alone, dry fire | rear corner 316, low edge 270 MPa | simulated, one density | `tensioner_solve.json` |
| Mass, RiserLeft / RiserRight / Tensioner | 97.10 / 97.10 / 80.16 g (were 96.67 / 96.67 / 80.18) | CAD, not weighed | `sw_export.json` |
| Mesh set `px2_2026-12-30` | 212 parts; 209 keep their 12-29 triangles | - | `mesh_set.py` |

Notes only, no new study: `cam_h1_hole_wall_cf` (0.995 at 5050 N, 1.02 at 5162 N, accepted mark) and `cam_post_neck_fatigue` (margin 1.47; 1.35 every swing counted; 1.18 to 1.25 ringing against 1.3, not settled).

### Tests edited, old -> new
| Test | Change | Why |
|---|---|---|
| `test_effort.py` riser pins | shot 0.48 -> 0.38, dry fire 0.91 -> 0.67; tensioner 0.44 and 0.78 the same | R6 corner |
| `test_effort.py` source of the riser check | R3 studies -> RISER-CORNER-CAD `fe.json` and SHOT-RING `root.json`, R6 | the old studies are of the old shape |
| `test_effort.py` source of the tensioner check | 359 -> 357.1 MPa, TENSIONER-EDGE-CAD `fe.json` | new shape |
| `test_effort.py` design table | riser and tensioner read from this task's `effort_src.json`; part map 12-29 -> 12-30 | same |
| `test_fe_export.py`, `test_fe_pick.py` | mesh set 12-29 -> 12-30 | new set |
| `test_fe_bow.py`, `test_fe_riser.py` | tensioner and riser solve keys from this task's files | new solves |
| `test_field_shape.py` | one case added: on the 12-29 set the three new parts count as another shape | new set |

No limit changed. The riser's dry-fire comparison allows 0.0016 in u, where the other rows allow 0.0006: the row is one solve at the nine-in-ten pushes (308.9 MPa), RISER-CORNER-CAD's is nine in ten of 30 runs' stresses (309.4 MPa).

## Decisions
- 2026-12-30 Decided: the dry-fire picture's reference load is 4080 N at the limb ends, not the 4380 N solved at their root; why: the twin scales the picture by the push at the limb ends, and 4380 would have drawn it 7 % under its Effort row.
- 2026-12-30 Decided: 3 mm round (-306.2, 17.8, 23) is left out of the riser's pictures; why: 1331 MPa at the edge of the model's rigid hold, where stress has no limit. RISER-CORNER-CAD judged it a support effect, not proven.
- 2026-12-30 Decided: unchanged parts keep their 12-29 triangles; why: the mesher does not repeat itself, and re-meshing would have moved 82 other pictures for nothing.
- 2026-12-30 Decided: pictures keep their names, edited in place, the old ones in `data/fe_fields/_archive/CAD-RESYNC-RISER_superseded`; why: nothing that names them has to change.
- 2026-12-30 Decided: the latched and shot pictures keep CAD-RESYNC-BOW's pushes, with 80 % on the 10 mm pin (60 % before); why: POST-SWING's correction.
- 2026-12-30 Decided: the low edge is a yield row and a fatigue row at the value without ringing; alternative, the ringing value as the row; why: the spec, and every other row is made so. The notes carry 0.97 and 0.73.

## Next steps
None for this task. Not run here: the browser tests of the twin's page (`test_twin_honest.py` ran into my 580 s limit on a cold cache; three of its tests, those that read rows, loads and pictures, then passed alone; `test_toy_fe.py`, `test_fe_tex.py`, `test_limb_root_twin.py` were not started); the whole suite at merge runs them.
