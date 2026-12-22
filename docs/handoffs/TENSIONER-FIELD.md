# TENSIONER-FIELD: MARGIN-SWEEP rows replaced; the twin field waits for the viewer's new Tensioner mesh

## Result (session 1, 2026-12-22)
Status: needs_human (for the coordinator: task order).
- **Done:** `docs/margin_sweep/REPORT.md` has no stale Tensioner row left. New rows, simulated, on his 12-22 part, knob (b):
  190 gr fatigue u 0.456 on 338 MPa; dry fire u 0.747 / 0.806 / 0.865 on 460 MPa at 3005 / 3245 / 3481 N.
- **Not done: no field was exported.** The twin still shows the old-shape, knob (c), 154 gr Tensioner fields.
- **Why:** the viewer's mesh set `px2_2026-12-21` has the Tensioner from before his R3.5 fillet and TENSIONER-CORNER's
  R3 / R1.5 corner. Its vertices are up to 0.96 mm off the solved part, at the corner that governs. `map_to_twin` would record
  1.01 mm (its own nearest-tet measure) against 0.5 mm in `test_fe_export.py` and `test_fe_bow.py`, and
  `build_display_surface` refuses the display mesh (0.58 mm against 0.1 mm).
- CAD-RESYNC-NEXT makes the new mesh. It is still todo and is not in this task's `deps`.
- The spec names TENSIONER-FILLET-REJUDGE's solve. TENSIONER-CORNER superseded it: 114.3 MPa/kN now, 133-134.5 then.
- Checked: his live `Tensioner.SLDPRT` is SHA-256 b286aa92291e, the file TENSIONER-CORNER saved.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Corner peak, 1 kN of cable | 114.3 MPa | 5 % convergence | -0.7 % | simulated, converged | fe_cache 9e4bed245bf73766 |
| Shot 190 gr, 1349 N | 154 MPa | 338 fatigue | u 0.456 | simulated | docs/tens_resolve/corner/results.json |
| Dry fire 3005 / 3245 / 3481 N | 343 / 371 / 398 MPa | 460 yield | u 0.747 / 0.806 / 0.865 | simulated | same |
| Twin vertices off the solved surface, corner solve | 0.96 mm | - | - | computed | docs/cards/TENSIONER-FIELD_mesh.py |
| Same, as `map_to_twin` measures it | 1.01 mm | 0.5 mm (tests) | fails | computed | `twin.interpolate` |
| Same measure, superseded fillet solve | 0.11 mm | 0.5 mm | fits | computed | fe_cache c74edf0df4d58fe7 |

## Decisions
- 2026-12-22 Decided: use TENSIONER-CORNER's solve, not the one the spec names; why: the acceptance asks for the current part.
- 2026-12-22 Decided: no export with `allow_cad_mismatch` and no wider 0.5 mm limit; why: that weakens a check at the governing spot.
- 2026-12-22 Decided: no export of the fillet solve, though it fits the old mesh; why: it reads 17 % high on a part that is gone.
- 2026-12-22 Decided: no new mesh set here; why: every part's field is tied to the set, and that is CAD-RESYNC-NEXT's work.

## Next steps
After CAD-RESYNC-NEXT is merged:
1. Check the CAD hash is still b286aa92291e and the new Tensioner mesh sits within 0.1 mm of solve 9e4bed245bf73766.
2. `manifest.d/TENSIONER-FIELD.json`: two entries on that key, `shot_peak` (allowable 338) and `dry_fire` (460), linear on `Ts_N`,
   `ref_load_N` 1000 (the solve is per kN), full part (no `sym_y`), display mesh on, `peak_to_nearest_vertex: "fe_node"`,
   the six knob balls as `not_converged`. Then `python -m tools.fe export-all`. Storage rounding is under 0.05 %.
3. Retire the three old entries. They are in `manifest.json`, which the spec says not to change, and `fe_stress.js pickSummary`
   takes the first field of a group, so an old one left in place can still be the one shown. p2_pick (set 12-14)
   still uses the old variants in `px2_2026-12-14/`: keep those.
4. The old latched field is the only one of its group, and the solve above has the brace cable direction, not the rear-stop one.
   One extra solve with the latched direction at knob (b) is needed, or the shot field is shown there, labelled approximate.

Coordinator's rulings needed for 2 and 3:
- `test_fe_bow.py` asks for the three old case names and for 460 MPa on every Tensioner field. A fatigue field at 338 fails it.
  Proposal: the new names, and 338 for the shot field only.
- Allow the three Tensioner entries to be removed from `manifest.json`.

## Open for Gabriel
Nothing he must decide. Card picture: `docs/cards/TENSIONER-FIELD_mesh.png`.
