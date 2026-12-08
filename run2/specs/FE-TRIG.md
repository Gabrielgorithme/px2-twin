# Spec for FE-TRIG:CalculiX FE of the latch: nut, sear, pins and trigger halves, with the nut-sear contact

Added 2026-12-06 by the coordinator. Tier 3. Verification, no CAD change. **The nut is frozen** (bought D2, 58-61 HRC,
bore Ø3.02, DESIGN_LOCK §3): any fix goes on the other parts.

### Why
The latch's margins are thin and come from hand and 2D models: nut riser R1.0 776.5 MPa vs 1000 static / 763.5
fatigue (600 N, μ 0.30; `docs/trigger_nut/tn_final.json`); nut-sear line contact (sear nose = Ø3×10 hardened dowel on
the nut's flat catch face, 6.40 mm line) 2883 MPa at 1.3 mrad tilt, ≤ 2901 over the tolerance runs, vs 3000
(`docs/handoffs/TRIG-CHK1.md`), failing above about 1.5 mrad; sear pivot pin 834 MPa vs 1200 static / 700 fatigue at
600 N (`docs/handoffs/TRIG-HW.md` §5); trigger cheek shear-out 256.6 vs 290.4 MPa (TRIG-MFG). A 3D check with real
contact on the real radii has never been done.

### Work
1. Geometry from real-radius sources (step 0): nut `PX2_TriggerNut_D2-steel.step` (the ordered part: never edited),
   `TriggerLeft/Right.step`, the nose dowel `3x10 Dowel.step` (it is **not** in the twin's mesh export: place it at
   B(-192.13, 15.19) from the CAD-D4 snapshot and say how it was placed), the sear and the three pivot pins (Ø3 h6,
   L 24) extracted from the assembly STEP or built as `py` geometry from `data/cad_snapshots/2026-12-03_CAD-D2_sear.json`,
   `2026-12-04_CAD-D4_latch.json`. Positions in frame B from the latch sim (`px2_twin/sims/latch_contact`), latched
   pose.
2. Split into sub-models that fit 3 GB, each loaded by the latch sim's forces (never re-derived): (a) nut + nose dowel
   + nut pin, with **real contact** nose-on-catch-face (`fe.contact`, μ 0.15 and 0.30; slave = the dowel); (b) sear +
   nose dowel + sear pin + roller axle; (c) trigger halves + trigger pin + release block. Loads: 517 N nominal and 600 N
   limit at the nut, μ(nut-sear) 0.15 / 0.30 (TRIG-FIX: N_ns 826.6 / 872.3 N at 517, 959.3 / 1012.4 N at 600; N_st
   300.2 / 327.5 / 348.6 / 380.3 N; directions in `docs/trigger_hw/hw_twin.json`). Check each sub-model's equilibrium,
   and max |disp| (the LimbClamp lesson: one-way contact without anti-tipping support let the part tip 44.8 mm).
3. Contact: the FE contact pressure peak against the analytic Hertz values (1908-1994 MPa at 0 mrad, 600 N); then a
   tilt sensitivity at 0.69 mrad (TRIG-HW's real chain) and 1.3 mrad (the effort row's). The 3000 MPa allowable is a
   contact-pressure allowable for ≥ 58 HRC steel: compare like with like.
4. Convergence: the two-density check at every reported peak; sharp inside corners listed as not converging with their
   values, never quoted as stresses.
5. Compare with the existing numbers, spot by spot (nut riser R1.0, blend, catch face, tip; sear boss and bore; pin
   bending for nut, sear, trigger pins; trigger cheek shear-out and pivot bore bearing; release-block Ø1 dowel). Table:
   FE, existing, ratio, margin (allowable named: D2 1000 static / 763.5 fatigue, pins 1200 / 700, 7075-T6 503 / 290.4
   shear, sear 4140 655 `assumed`). Explain every gap above 15 %. Note: the twin's `parts.json` tags the pivot pins and
   release block as aluminium; they are hardened steel: use steel and say so.
6. Any failing spot: no CAD change and no resize study (Gabriel 12-08: nothing is resized until the twin is complete;
   he decides then). Report it plainly at the top of the handoff: part, spot, case (517 / 600 N), stress against the
   allowable, the load at first yield. A latch failure is a safety item: say so in the summary so the coordinator
   tells Gabriel at once.
7. Fields for the twin (format v1.1, registered in `data/fe_fields/manifest.json` so `python -m tools.fe export-all`
   rebuilds them cleanly): nut, sear, the three pins, both trigger halves, release block, per load case
   (`case_group` `latched`). Contact sub-models use `"scaling": {"mode": "none", ...}` (never scaled); linear elastic
   sub-models use `"scaling": {"mode": "linear", ...}` on the governing nut/sear load channel.

### Time and memory
As FE-CAM: ≤ 3 GB per script, Winder, contact cases re-run per load (never scaled), handoff after the first
sub-model, at most about 12 solves per session.

### Output
`docs/handoffs/FE-TRIG.md` (plain summary: does the latch hold 600 N with margin on the real 3D parts?), the table,
## Decisions; scripts and results in `docs/fe/trig/`; fields in `data/fe_fields/<part>/` registered in
`data/fe_fields/manifest.json`; new `tests/test_fe_trig.py` checks the committed results without solving (convergence or
not-converging list, equilibrium, the nut STEP's SHA equals the ordered file's).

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
