# Spec for FE-CAM:CalculiX FE of the cam on its real radii, latched, shot peak and dry fire

Added 2026-12-06 by the coordinator. Tier 3. Verification, no CAD change.

### Why
The cam's margins come from in-house FE coefficients on an R0.2 post root and R0.2 H1 boss root
(`px2_twin/effort/rows.json`, sources `docs/as_size/cam_post_fe_r02.json`, `cam_h1_fe_r02.json`). They say:
- normal shot, 154 gr at E40 (AS-SIZE-FE setting (c)): post root 512 MPa (margin 0.98), H1 boss root 541 MPa (0.93)
  against 7075-T6 Sy 503 (`docs/handoffs/AS-SIZE-FE.md` L57-60): **at or just over yield in a normal shot**;
- dry fire (DRY-PAST, EA 300 kN, knob (b): Tp 1757 N, Ts 3443 N, axle 4505 N): post root margin 0.47, H1 boss root
  0.49, lobe 0.66 (`docs/handoffs/DRY-PAST.md` §3); DRY-PAST recommends large resizes (post R4.0 → R5.2 ...) that are
  not done. Gabriel's rule (DESIGN_LOCK §2): survive one dry fire with no yield.
Once already, in-house FE was 5× off (AS-SIZE's Tensioner). Before anyone resizes the cam, the reference solver on
the real geometry must say whether these margins are real.

### Work
1. Geometry: one cam (`LeftCam`; `MirrorLeftCam` is its mirror: say so after checking the two volumes/bounding boxes
   agree). Use the real radii: `docs/fe/inputs/LeftCam.step` (step 0), checked against the CAD (volume 6170.655 mm³,
   17.34 g, `data/cad_exports/2026-12-04_TWIN-1C_cam/cam_mass_properties.json`; fillets R0.2 post roots, R1.0 Fillet1,
   R1.49 Fillet4, R1.5 lug, R2.5 groove bottom: `docs/cad/CAD-A.md`, `docs/handoffs/CAD-FIX.md`). If the STEP predates
   a cam change, say which and use the newer source. Never the faceted GLB for stress at a fillet.
2. Loads and supports from the existing sims, never re-derived: string (Tp) on the primary post as a cord bearing
   (`fe.bearing`), cable (Ts) on the H1 post, the axle reaction on the Ø10 bore as a frictionless pin (`fix ... cyl=`),
   with each case's own cord directions from the sim (the effort rows reuse the shot direction for static draw,
   "assumed": define the latched direction properly).
   - **latched full draw** (E35 and E40; BAL-04: Tp 179.8 / Ts 501.5 / axle 680 N at E35; STR-03 Ts 501 at full
     draw, 640 at the rear stop, E40). Use the sized-string build if STR-MODEL is merged (`p2_sized`), else `p2_pick`,
     and say which;
   - **shot peak** (154 gr: E35 Tp 679 / Ts 1311 / axle 1702; E40 (c) Tp 848.5 / Ts 1829.8 / axle 2297.9);
   - **dry fire** (DRY-PAST (b), EA 300: Tp 1757 / Ts 3443 / axle 4505 N; worst of (a)/(b)/C; also EA 1200 at (b)
     as the band's top: Tp 3616 / Ts 7284).
   Check equilibrium (support reaction = applied) in every case.
3. Convergence: the built-in two-density check at every reported peak. A sharp inside corner (no CAD radius) is
   reported as **not converging** with its three values, never as a stress (field contract above). An R0.2 root is a
   real radius: mesh it (`refine` with h ≤ R/4) and converge it.
4. Compare with the existing numbers, spot by spot: post root, post groove, lug/pillar, H1 boss root, H1 groove,
   Ø6.97 hole wall, H1 lobe, bore (bearing, shear-out, 1.0 hub-groove wall). Table: FE, in-house, ratio, margin on
   503 (shear-out 290.2). Explain every gap above 15 % (mesh, radius, load direction, boundary conditions, model).
   Dry fire: if yield is predicted, plasticity (`material ... "plastic"`) for the permanent set, labelled.
5. If a spot fails at the shot peak or in the dry fire: **no CAD change and no resize study** (Gabriel 12-08: "Let's
   not resize anything right now. After the twin is complete I'll see for myself what I want to resize and how.").
   Report the failing spot plainly: where, which case, stress against 503, the load at first yield, and the plastic
   permanent set if yield is predicted. Do not compute fix options; the time goes into correct fields for the twin.
6. Write fields for the twin: `map_to_twin` per case, both cams (the mirror by reflection, checked), field contract
   v1.1 (`not_converged`, `case_group`, `allowable_name`, `"scaling"`), and register all cam fields in
   `data/fe_fields/manifest.json` so `python -m tools.fe export-all` rebuilds them cleanly from the FE cache. Linear
   elastic cases populate `"scaling"` (`"mode": "linear"` with governing load channel & `ratio_check`, or
   `"mode": "superposition"` unit-load `Tp`/`Ts` basis if `Ts/Tp` shifts >15% across bolt weights/phases); plastic
   dry-fire cases use `"mode": "none"`.

### Time and memory
≤ 3 GB per script, FE on Winder (`where="winder"`), linear cases solved once and scaled only if flagged linear;
plastic or contact cases re-run per load. Write the handoff after the first case. At most about 10 solves per
session; the cache makes reruns free.

### Output
`docs/handoffs/FE-CAM.md`: plain summary for Gabriel (does the cam yield in a normal shot? in a dry fire?), the
comparison table, ## Decisions. Scripts and results in `docs/fe/cam/`. Fields in `data/fe_fields/LeftCam/` and
`MirrorLeftCam/`, registered in `data/fe_fields/manifest.json`. New `tests/test_fe_cam.py`: checks the committed
results (no solve): every reported peak converged or listed as not converging, equilibrium within 1 %, labels, field
`glb_sha256` = the loaded mesh set.

## Shared field contract
`tools/fe.map_to_twin` writes `data/fe_fields/<part>/<case>.json` + `.vm.f16` + `.u.f16` (one value per GLB vertex, GLB
primitive order, frame B, `glb_sha256`, `governing_peak`, `allowable_MPa`, label `simulated`). Added by these tasks
(format "px2.fe_field" v1.1, additive, v1.0 files stay readable):
- `"not_converged": [{"where": "<feature>", "at_B": [x,y,z], "radius_mm": r, "vertices": [i, ...],
  "values_MPa": [coarse, mid, fine], "note": "sharp inside corner: value grows with mesh refinement"}]`;
  the viewer never colours those vertices as a value (it marks them), and no report quotes them as a stress.
- `"case_group"`: `"latched" | "shot_peak" | "dry_fire"` so the viewer can pick the case for the twin's phase.
- `"allowable_name"`: e.g. `"7075-T6 Sy 503 MPa (rows.json)"`. The allowable is the one the effort rows use for that
  part (`px2_twin/effort/rows.json`, `rows_hand.json`), named.
- `"scaling"`: `"linear"` (`channel`, `ref_load_N`, `ratio_check`, `valid_u_max`), `"superposition"` (unit-load basis),
  or `"none"` (nonlinear contact/plastic — never scaled in the twin).
- Repeatable export: register every study in `data/fe_fields/manifest.json` so `python -m tools.fe export-all` rebuilds
  all fields from the FE cache in seconds whenever `TWIN-EXP2` / `CAD-SYNC` updates meshes; a field whose `glb_sha256`
  no longer matches is shown as stale, never painted on the wrong vertices.
