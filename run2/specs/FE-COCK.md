# Spec for FE-COCK: CalculiX FE of cocking, carriage, and lever metal plates on Winder, mapped to the twin

Added 2026-12-06 by the coordinator. Tier 3. Verification and twin FE fields only — **no CAD change**.

### Why
The twin already tracks effort rows in `px2_twin/effort/rows.json` and `rows_hand.json` for the cocking mechanism's main metal plates:
- `SliderBody_OutPlateV2#1` + `MirrorSliderBody_OutPlateV2#1` (`slotted_body_plates`, 6061-T6 `Sy 276 MPa`)
- `PlateSliderV3#1` + `PlateSliderV3_M#1` (`carriage`, 7075-T6 `Sy 503 MPa` — `CAR-W` bent plate design)
- `SliderSpacer#1` (`carriage`, 7075-T6 `Sy 503 MPa`)
- `PlateArm#1` + `PlateArm_ M#1` (`lever`, 7075-T6 `Sy 503 MPa`)
- `PlateMidarmV2#1` + `PlateMidarmV2_M#1` (`midarm`, 7075-T6 `Sy 503 MPa`)

Adding CalculiX 3D FE fields for these parts completes the structural cockpit view of the cocking/carriage train alongside `MidPlateV2` (`FE-TEX`), cams (`FE-CAM`), latch (`FE-TRIG`), and bow (`FE-BOW`).

### Work
1. **Solve on Winder (`where="winder"`):** Winder is reached transparently from the sandbox via `tools/fe/ccx.py`'s queue runner (`_winder_queue`). Never hardcode `where="local"` except for <5 s local debug probes. Keep script memory ≤ 3 GB.
2. **Geometry in frame B:**
   - `SliderBody_OutPlateV2`: use `docs/fe/inputs/SliderBody_OutPlateV2.step` (real radii, aligned to `SliderBody_OutPlateV2#1` in frame B) and mirror for `MirrorSliderBody_OutPlateV2#1`.
   - `PlateSliderV3#1` / `PlateSliderV3_M#1`, `SliderSpacer#1`, `PlateArm#1` / `PlateArm_ M#1`: closed solids verified in `px2_2026-12-04/px2.glb` (`tools/fe` `geometry={"part": ...}`), using STEP from `C:\Users\gabri\OneDrive\PX2\STEP\PX2_2026-12-05_b.STEP` if any local fillet check needs curved geometry.
   - `PlateMidarmV2#1` / `PlateMidarmV2_M#1`: twin GLB is `closed=False` — extract the closed solids from `C:\Users\gabri\OneDrive\PX2\STEP\PX2_2026-12-05_b.STEP` (already in `agy_cli_add_dirs`) via `gmsh`'s OCC import and verify volume/alignment against the twin node before mapping onto its GLB vertices.
3. **Loads and boundary conditions from existing sims (never re-derived):**
   - Pull governing cocking/draw forces and reactions from `carriage_statics` (`px2_twin/sims/carriage_statics`, `docs/handoffs/CAR-W.md`, `MID-BR.md`, `TWIN-12.md`) and match `effort_timeline.sample_loads` channels (`slot_front_N`, `slot_rear_N`, `hook_N`, `midarm_N`, `hand_N`).
   - Check force/moment equilibrium (< 1% error) and two-density convergence (`converge=True`) on every solved part; flag any singular sharp internal corner in `not_converged` instead of quoting it as a finite stress.
   - Where left/right symmetry holds (`OutPlateV2`, `PlateArm`), solve one side on Winder and map both sides with `mirror_y=True` (verify mirror equivalence); where asymmetric or distinct (`PlateSliderV3` vs `PlateSliderV3_M`, `PlateMidarmV2` vs `PlateMidarmV2_M`), check whether one-sided or both need separate solves.
4. **Linear scaling & repeatable export:**
   - Compare spot-by-spot against `rows.json` and `rows_hand.json` (allowables named verbatim).
   - Export `px2.fe_field` v1.1 (`case_group: "latched"`, appropriate `"scaling": {"mode": "linear", "channel": ..., "ref_load_N": ..., "ratio_check": ..., "valid_u_max": 1.0}`) into `data/fe_fields/<part>/`.
   - Register every field in `data/fe_fields/manifest.json` and verify `python -m tools.fe export-all` is idempotent from `C:\PX2work\fe_cache` without calling `fe.solve`.

### Checks (no solving in tests)
- `docs/handoffs/FE-COCK.md`: plain summary for Gabriel, spot-by-spot table vs `rows.json` / `rows_hand.json`, and `## Decisions`.
- `tests/test_fe_cock.py`: checks the committed results and `data/fe_fields/` JSON/`f16` files without running CalculiX (equilibrium, convergence or `not_converged`, `glb_sha256` match, scaling block validity).
- All files UTF-8 with LF endings (`tests/test_line_endings.py`). **Do not edit any SolidWorks or CAD files.**
