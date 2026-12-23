# ARMSPACER-FIELD: the hand bar's colours are a solve of today's bar (2.66 MPa, u 0.010); no older-shape field left in the shape test

## Result (session 1, 2026-12-23)
Status: ready.
Decided: re-solved today's bar with the same force, face and clamps; fixed how the mesh picked the loaded face; both bars solved that way.
- **Old against new, same method:** 2.57 -> 2.66 MPa for the whole bar (+3.5 %), 2.31 -> 2.25 MPa inside the field's window. u stays about
  0.01 on 276 MPa: shortening the bar by 1.4 mm changes nothing that matters. All simulated.
- **The 2.87 MPa on record was partly a mesh effect.** The hand force went only on elements lying wholly inside the patch, so the rows at
  the clamped ends dropped out: 34 to 53 of the old bar's 66 mm2 carried it, depending on the mesh. Copied as it was, the case gave
  4.24 MPa on today's bar, with only 24 to 37 of 50 mm2 loaded. A finer mesh along the two ends now loads 92 to 94 % in every mesh.
- **Geometry:** `ArmSpacer.SLDPRT` in OneDrive hashes 603f79a9, as in the 12-22 inventory; twin mesh set px2_2026-12-22.
- Field, FE mesh overlay, manifest entry and shape row replaced; old field in `data/fe_fields/_archive/ARMSPACER-FIELD_superseded/`.
- `tests/test_field_shape.py`: the exception list is empty. `test_view_mesh.py`: the bar's position exemption is deleted too, it passes.
- Limit: the page's older builds (`p2_pick`, mesh set px2_2026-12-14) keep their own field files, here and for the Tensioner and trigger;
  the shape test covers the current build only.
- Auditor first: `case_1223` in `docs/fe/handle/armspacer_1223.py`, then the seven `not_converged` regions.

## Numbers
Hand force 105.4 N (E 40 hand peak), 6061-T6, 276 MPa yield. Files: `docs/fe/handle/fe_handle_results.json` (new solves,
`superseded_12_09`, `armspacer_oldbar_same_mesh_rule`); the whole-bar old value is cache key 59dd3267aeb4a49d.

| Quantity | Old bar | Today's bar | u today, target 0.85 | Label |
|---|---|---|---|---|
| Whole bar outside the pocket's floor corner and the clamped end edges (solver skips 1 mm there) | 2.57 MPa, clamped lip | 2.66 MPa, pocket rim | 0.0096 | simulated, +0.1 % / +2.7 % between densities |
| Inside the field's window (the registered field) | 2.31 MPa | 2.25 MPa, pocket wall | 0.0081 | simulated, +2.3 % / +0.3 % |
| Same window, load patch as in FE-HANDLE | 2.87 MPa | 4.24 MPa | 0.015 | simulated, loaded area set by the mesh: not used |
| Pocket floor corner, sharp in the model | 1.8 MPa | up to 4.8 MPa, still rising | 0.017 | simulated, not converged |
| Largest movement | 0.23 um | 0.16 um | - | simulated, within 5 % between meshes |

- The window leaves out the clamped 1.5 mm at each end and the top 1.1 mm, as in FE-HANDLE.
- The highest single vertex in the file is 6.19 MPa, on the clamped edge itself (support artefact; 4.88 in the old field).
- Force balance: 0.00 % error in every registered solve.

| Test edit | Old | New |
|---|---|---|
| `tests/test_field_shape.py`, `OLDER` | `ArmSpacer#1` | empty |
| `px2_twin/web/3d/test_view_mesh.py`, position exemptions | `ArmSpacer#1` listed | removed |

## Decisions
- 2026-12-23 Decided: finer mesh along the clamped ends; alternatives: keep the case as it was (the answer follows the mesh), pick faces by
  their centre (3 to 7 % of the force then sits on clamped nodes and leaves the force balance, limit 1 %).
- 2026-12-23 Decided: the pocket's sharp floor corner is marked as six not-converged regions; why: it grows with every refinement and a cutter
  leaves a radius there. The clamped-edge regions are dropped: that study now converges.
- 2026-12-23 Decided: two densities kept although one is enough at u 0.01; why: `tests/test_fe_handle.py` asks for it.
- 2026-12-23 Decided: same load case name and manifest entry, new key; why: one study, one place.
- 2026-12-23 Decided: `fe_handle.py` untouched and its `main()` not run; why: it would redo the mid-plate, registered since by later tasks.

## Next steps
None.
