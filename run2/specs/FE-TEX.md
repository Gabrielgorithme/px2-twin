# Spec for FE-TEX:the 3D view colours each part by its FE stress / allowable, with a legend and a toggle

Added 2026-12-06 by the coordinator. Gabriel's goal tonight: FE stress of the cams and the trigger, shown on the parts
in the twin.

### Why
Today a part has one colour (its effort u from hand rows, `effort.js`). FE-CCX now writes per-vertex stress on the
twin's own meshes (`data/fe_fields/`), so the view can show where in the part the stress sits. FE-CAM and FE-TRIG fill
the fields for the cams and the latch, in parallel with this task.

### Work
1. Serve the fields: nothing serves `data/fe_fields` today (`px2_twin/api/server.py` mounts only `/web`). Add a small
   read-only endpoint (list + one field: JSON head and the two f16 arrays), refusing paths outside `data/fe_fields`.
   Auto-discover any part/case folders under `data/fe_fields/` so future studies (`FE-CAM`, `FE-TRIG`, etc.) appear
   with zero viewer code changes.
2. Repeatable, efficient FE-to-twin pipeline:
   - Add a declarative manifest (`data/fe_fields/manifest.json`) and one CLI command (`python -m tools.fe export-all [--mesh-set <name>]`)
     that maps every registered study from the FE cache (`C:\PX2work\fe_cache\<key>`) onto the active twin mesh set
     (`data/fe_fields/<part>/<case>.json` + `.vm.f16` + `.u.f16`, including mirrored parts) without re-solving.
   - Incremental and idempotent: skip fields whose `glb_sha256` and FE cache key already match; rebuild all fields in
     seconds after any new CAD mesh export (`TWIN-EXP2` / `CAD-SYNC`).
   - Document `manifest.json` and `export-all` in `docs/fe/CALCULIX.md`.
3. Live parameter extrapolation from pre-baked linear FE (no re-solving in the twin):
   - Extend field format `px2.fe_field` v1.1 with a `"scaling"` block (detailed below: `"linear"`, `"superposition"`
     multi-load basis hook for parts like cams where `Tp`/`Ts` ratio varies, and `"none"` for nonlinear studies).
   - **Backend-computed scale factors** (keeps `effort.js` rule that the page computes no stress): add a lightweight API
     endpoint (or field on the timeline/FE response) where Python computes for each registered FE part the live scalar
     multiplier `scale = F_live / ref_load_N` (or superposition weights) from the current twin build/parameters (bolt
     mass, dry fire, string EA, timeline phase/sample), returning `scale`, `live_load_N`, `ref_load_N`, `status`
     (`"exact"` | `"scaled"` | `"past_yield"` | `"ratio_drift"` | `"not_scalable"`), and a short plain reason.
   - **Fast client update (<1 ms):** the viewer fetches `.u.f16` once per part/case and applies the backend-supplied
     scalar `scale` (`u_live = u_baked * scale`) through `EFFORT_STOPS` / `OVER_LIMIT` so dragging the bolt-mass
     slider or switching dry-fire/EA updates the 3D stress map live without re-running FE or re-downloading meshes.
   - **Honesty guards:** nonlinear fields (`scales_linearly: false` or `scaling.mode: "none"`) are never scaled
     (`"baked at <ref_load_N> N (nonlinear — not scaled)"`); linearly scaled fields pushed past yield (`u_live > valid_u_max`)
     colour red (`OVER_LIMIT`) and show `"linear extrapolation past yield"`; secondary load-ratio drift past `tol`
     flags `"approximate (load ratio shifted)"`.
4. Viewer: an "FE stress" colour mode next to Effort / Materials (`ws_v/a/va_look.js`, `overlays.js` "stress",
   `effort.js`), per-vertex colours on parts that have a field for the shown case; parts without one keep today's
   effort or material colour (state which). The colour scale is the effort scale (`EFFORT_STOPS`, u 0..1, `OVER_LIMIT`
   above 1) so FE and effort read the same; `not_converged` vertices drawn with a distinct mark (not a value colour)
   and named in the part panel. The page computes no stress (rule in `effort.js` header): it applies only the
   backend-supplied `scale` to stored `u`.
5. Case choice: follow the twin's phase (latched → `latched`, shot → `shot_peak`, dry-fire switch → `dry_fire`) with a
   manual override; the legend names the case, the allowable, the baked vs live load (and scaling status), and "simulated".
6. Re-export the MidPlateV2 demo field with 7075-T6 (455 MPa, MID-BR D1) and MID-BR's pick case (the FE-CCX auditor:
   the demo uses 6061 276 MPa and an old case) via the new `manifest.json` + `export-all` pipeline (populate `"scaling"`
   so it scales live with the driving load). Use the FE cache; do not re-solve if the cache has it.
7. Toggle in the More menu and a URL flag; remembered like the other looks. Works with TWIN-EDGE's outlines (their
   colour follows the part colour: check the outline still shows on a per-vertex coloured part).
8. Read v1.1 of the field contract below; v1.0 files stay readable.

### Checks (numbers, no screenshots for Gabriel)
- For the demo part: colours read back from the scene at the governing-peak vertex and at 3 other vertices match
  `effort.js` colour of the stored u; the legend's top value equals `governing_peak.twin_u`.
- Repeatable pipeline check: running `python -m tools.fe export-all` twice is idempotent and fast (second run skips
  up-to-date fields, no solver invoked).
- Live parameter extrapolation check: changing bolt weight (e.g. 154 gr vs 250 gr) changes the backend scale factor for
  a linear field in exact proportion to `F_live / ref_load_N`, updates the 3D scene colours (checked numerically, no
  screenshots), refuses to scale a `mode: "none"` (nonlinear) field, and flags `past_yield` when scaled above `u = 1.0`.
- Frame time with FE colours on vs off (desktop, 375 px phone emulation).
- Viewer self-tests from PowerShell; browsers closed in a `finally`.

### Output
`docs/handoffs/FE-TEX.md`: plain summary, how to turn it on, ## Decisions. Field format v1.1 (including `"scaling"`)
and `manifest.json` / `export-all` documented in `docs/fe/CALCULIX.md`.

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
- `"scaling"`:
  - `{"mode": "linear", "channel": "<sim force key>", "ref_load_N": <float>, "ref_source": "<case>", "ratio_check": {"other_channel": "...", "ref_ratio": <float>, "tol": 0.15} | null, "valid_u_max": 1.0, "note": "..."}`
  - or `{"mode": "superposition", "basis": [{"channel": "...", "ref_load_N": <float>, "tensor_f16": "..."}], ...}` (multi-load linear-elastic hook for parts like cams where load ratios vary)
  - or `{"mode": "none", "note": "nonlinear contact/plastic — baked at ref load"}`.
- Repeatable export: register every study in `data/fe_fields/manifest.json` so `python -m tools.fe export-all` rebuilds
  all fields (including mirror parts) from the FE cache in seconds whenever `TWIN-EXP2` / `CAD-SYNC` updates meshes;
  a field whose `glb_sha256` no longer matches is shown as stale, never painted on the wrong vertices.
