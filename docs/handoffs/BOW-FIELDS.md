# BOW-FIELDS: all 91 stress pictures are on today's shapes; the lever pivot's edge is not short

## Result (session 1, 2026-12-29)
Status: ready.
- **The one part over 0.85 on its new shape: the cam in a dry fire, u 1.30** (598 of 460 MPa, elastic, foot of the cable groove, 5050 N; meshes 602 / 598). Not new: 598 before Gabriel's dot too. It is the small permanent mark on the cams he accepted (rule 28); no fix proposed. Its string post (u 1.65 elastic at the dry fire's string pull) is a strength row with no picture, not solved again here. Simulated.
- **No picture is marked "older shape" any more.** The 16 were solved again on the 12-29 CAD; nothing finished could be mapped for them except the release block's own field, kept. Every other new picture is at u 0.59 or less.
- **Lever pivot, bore edge (rear stop): u 0.69, not 0.87.** The 402 MPa was one node of the 0.3 mm mesh. At 0.15 / 0.1 mm the highest is 301 / 316 MPa (+4.8 %), no node over 391 (u 0.85), and an elastic-plastic run has no plastic strain. No shape change needed. It is squeeze under the pin; the largest pull is 153 MPa, u 0.45 on fatigue 338. Simulated.
- Middle arms: the masked corner (160 / 167 MPa) is gone, nothing is hidden there now. Outer plate: reads higher, 135.9 instead of 117.5, because its real peak is no longer masked.
- No CAD edit; SolidWorks not used.

Auditor first: `docs/fe/bow_fields/geom.py` (right-side parts are the left export mirrored, with their own screw holes), `pivot.json`, the test pins under Decisions.

## Numbers
All simulated (CalculiX, quadratic tetrahedra); geometry from the 12-29 CAD exports. MPa. Allowable 460 (7075-T6 yield) unless said. Files: `docs/fe/bow_fields/results.json`, `fe.json` (cams), `pivot.json`.

| Picture | Before | Now | u | Meshes |
|---|---|---|---|---|
| Lever arm, left, rear stop | 84.1 | 70.5 | 0.15 | last pass +0.1 % |
| Lever arm, right, hand's peak | 125.2 | 122.8 | 0.27 | last pass +1.7 % |
| Middle arm, left / right, rear stop | 125.7 / 126.5 (corner 160 / 167 masked) | 114.1 / 113.5 | 0.25 | last pass +2.1 / +0.3 % |
| Outer plates, latched, rear stop | 117.5 (flank masked) | 135.9 | 0.30 | last pass +0.2 % |
| Spacer, hand's peak | 2.2 | 2.2 | 0.008 on 276 | sharp modelled corner marked, 2.5 |
| Sear, latched 600 N | 270.6 | 270.4 | 0.59 | two densities, 270.9 / 270.4 |
| Trigger half, left / right, 600 N | 224.9 / 227.0 | 227.9 / 227.1 | 0.50 / 0.49 | two densities, +3.4 / -1.2 % |
| **Cams, dry fire 5050 N** | 598.0 | **598.1** | **1.30** | two densities, 602 / 598 |
| Cams, shot 190 gr | 170.8 | 172.2 | 0.37; 0.51 on fatigue 338 | one density |
| Cams, latched | 68.5 | 68.3 | 0.15 | one density |

| Lever pivot, crank bore edge, 644 N, limb E 40, rear stop | 0.3 mm | 0.15 mm | 0.1 mm |
|---|---|---|---|
| Highest von Mises | 402, one node, unloaded side | 301 | 316 (+4.8 %) |
| At 0.1 to 0.2 mm under the skin | - | 301 | 311 (+3.2 %) |
| At 0.05 to 0.1 mm under | - | 295 | 316 (+7.1 %) |
| Largest tension | 136 | 149 | 153 |
| Nodes over 391 MPa (u 0.85) | 1 | 0 | 0 |

The part's highest value settles within 5 %; the thinnest layers taken one by one move up to 7 %, and u stays far under 0.85 either way.
Von Mises 316 against fatigue 338 would read 0.93, but fatigue needs pull and this spot is squeezed on all three axes (-349 / -60 / -12 MPa at the 316 spot). The contact pressure's own peak still moves with the mesh (2343, 1880, 550): do not quote it.

Checks: `field_shape check` "91 fields: every shape is the part shown"; export 16 done, no error; `mesh_edges` 10 of 10 check lines pass. The mirrored right parts' volumes are within 0.08 % of the CAD and the twin's vertices within 0.001 mm of the solids.

## Decisions
- 12-29 Decided: keep each study's loads, holds and mesh rule; change only the solid.
- 12-29 Decided: right arm and right middle arm = the left CAD export mirrored, with their own screw holes; why: only the left is exported, and the twin's right parts lie on the result.
- 12-29 Decided: arms meshed with curvature 3 and local balls instead of 8; why: 8 ran the mesher over 2.8 GB on the new 0.3 mm rounds.
- 12-29 Decided: outer plate on the CAD's own solid instead of the twin's facets; why: the slot flank settles, so no mask.
- 12-29 Decided: cam shot and latched on one density (u under 0.6); dry fire on two.
- 12-29 Decided: SHOT-SWING is not merged, so the cam pictures do not carry the string's second swing after a shot (post, u 0.74 fatigue, CAD-RESYNC-BOW). That stays its own row.
- 12-29 Decided: sear and trigger fields are named `_saved_1229` (`manifest.d/BOW-FIELDS.json`); the others keep their names. Old files: `data/fe_fields/_archive/BOW-FIELDS_superseded/`.
- 12-29 Decided: the cam's strength rows now read the new solves beside the old, the largest counts (`effort_src.json`, `rows.json`); four rise: post lug +3.3 %, hole wall +1.5 % (dry fire u 0.99, 0.98 before: under yield, over the 0.85 target), cable foot +0.2 % (yield and fatigue). The string post's neck was not solved with the dot for the dry fire's string pull; at the shot's load it reads the same (131.7 MPa).
- 12-29 Test edits, old -> new, all following the new solves:
  - `test_field_shape.py`: list of allowed older shapes, 12 parts -> empty; `test_view_mesh.py`: `OLDER_SHAPE` -> empty; `test_fe_pick.py`: sear label "older shape" -> none.
  - `test_fe_cock.py`: outer plate pin 24b75513765727be, flank masked, 137.86 quoted -> 41fc07aec8bffb47, nothing masked, 135.9; the temporary shape-mismatch allowance of CAD-RESYNC-BOW removed (stricter).
  - `test_fe_trig.py`: names `_1224` / `_1222` -> `_1229`, sear numbers read from `bow_fields/results.json`; `test_fe_cam.py`: keys from `bow_fields/fe.json`.

## Next steps
None.
