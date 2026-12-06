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
2. Viewer: an "FE stress" colour mode next to Effort / Materials (`ws_v/a/va_look.js`, `overlays.js` "stress",
   `effort.js`), per-vertex colours on parts that have a field for the shown case; parts without one keep today's
   effort or material colour (state which). The colour scale is the effort scale (`EFFORT_STOPS`, u 0..1, `OVER_LIMIT`
   above 1) so FE and effort read the same; `not_converged` vertices drawn with a distinct mark (not a value colour)
   and named in the part panel. The page computes no stress (rule in `effort.js` header): it shows `u` as stored.
3. Case choice: follow the twin's phase (latched → `latched`, shot → `shot_peak`, dry-fire switch → `dry_fire`) with a
   manual override; the legend names the case, the allowable, the load, and "simulated".
4. Re-export the MidPlateV2 demo field with 7075-T6 (455 MPa, MID-BR D1) and MID-BR's pick case (the FE-CCX auditor:
   the demo uses 6061 276 MPa and an old case). Use the FE cache; do not re-solve if the cache has it.
5. Toggle in the More menu and a URL flag; remembered like the other looks. Works with TWIN-EDGE's outlines (their
   colour follows the part colour: check the outline still shows on a per-vertex coloured part).
6. Read v1.1 of the field contract above; v1.0 files work too.

### Checks (numbers, no screenshots for Gabriel)
- For the demo part: colours read back from the scene at the governing-peak vertex and at 3 other vertices match
  `effort.js` colour of the stored u; the legend's top value equals `governing_peak.twin_u`.
- Frame time with FE colours on vs off (desktop, 375 px phone emulation).
- Viewer self-tests from PowerShell; browsers closed in a `finally`.

### Output
`docs/handoffs/FE-TEX.md`: plain summary, how to turn it on, ## Decisions. Field format v1.1 documented in
`docs/fe/CALCULIX.md` (one short section).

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
- Fields belong to one mesh set (`px2_2026-12-04` today). When TWIN-EXP2 re-exports, `map_to_twin` is re-run from the
  FE cache; a field whose `glb_sha256` no longer matches is shown as stale, never painted on the wrong vertices.
