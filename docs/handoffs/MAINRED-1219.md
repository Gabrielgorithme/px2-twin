# MAINRED-1219: main red on test_toy_shot_pack.py and test_fe_move.py (12-19)

- **test_toy_shot_pack.py** failed because the 154 gr `Ts_N` peak now sits exactly on a 10 us record (7.930 ms) and was stored at that column's 0.01 N rounding (1533.29 vs the sim's 1533.2855); fixed by storing every on-record sim peak unrounded in `toy_shot_pack._build_series` (code only, test unchanged).
- **test_fe_move.py** failed because the twin no longer showed MidPlateV2's corner FE peak on the 12-17 plates (twin 101.48 vs FE 135.78 MPa, check false) and the pinned numbers were from the 12-14 solve; fixed by running the unchanged peak check on the display mesh the viewer actually colours (the FE peak node is one of its vertices), regenerating the stale `_check` data, and updating the three pins with Gabriel's 12-19 approval.
- **tools/fe/test_fe.py** (targeted, red on main since LIMB-TWIN's 12-17 fields, not from this branch): the cam dry-fire
  field's 9.49 % check-2 miss was an interpolation bug, fixed here (3.56 %); the Sear (0 matching points), the
  TriggerReleaseBlock (6) and the old 12-07 mid-plate study test need a re-solve, an accuracy tag or a test edit: parked.

## 1. Toy shot pack
`_peak_knots` now delegates to `_split_peaks`, which returns the between-record knots (as before) and the on-record peaks
as (record index, sim value). `choose_samples` passes the latter to `_build_series`, which writes the sim's unrounded value
at that stored index (all eight peak kinds: Tp, Ts, pin, clamp, cam, Ts min, stop and stroke peaks). Those records are
always kept (`_forced` keeps every on-record peak time), so the value is always written. The tolerance loop and the
manifest's `replay_error` run on the stored series as before.

### Cold p2_sized build time and remedy (proposal only; no timeout, budget or marker changed)
Measured 12-19 on this PC (busy: my FE re-export, the check-data run and other agents' sessions ran at the same time):
- **Cold** (no `scratch/twin_cache` entry for the p2_sized key `ab42c2c6...`, the state after LIMB-TWIN changed the build's
  inputs): the whole file took 2913 s (48.5 min), 8 passed; the first test's fixture setup took 2680 s. Of that,
  `run_build` took 2237 s (from its `timings_ms`): **latch_contact 2120 s (95 %)**, draw_force 59 s, shot_dynamics 40 s,
  hand-on-hooks 13 s, the rest < 5 s. The ring-down stretch table then took about 220 s (cache file times 15:21:14 ->
  15:24:57). On a quieter PC the previous p2_sized key (12-18 night) logged 420 s for `run_build` (latch_contact 347 s),
  so the PC load multiplies it by about 6.
- **Warm** (cache present, `scratch/mainred/time_toy.py`): `SERVICE.warm` 26 s (run_build 0.2 s from disk, family_setup
  13 s, Fields 4 s), `run_setting` 154 gr 5.6 s (simulate 1.0 s, ring-down 4.4 s), build_pack 1.4 s, attach_bow 2.7 s,
  the dry fire 2.3 s: **40 s for every module fixture**. The test calls add about 2.5 min on a busy PC (rerun_shot 89 s).

Why it is cold in the suite: the run_build disk cache is keyed on the build's inputs, so the first suite run after any
merge that touches them recomputes everything; and this file never gets the suite's shared engine nodes
(`PX2_TWIN_NODE_CACHE`), because its endpoint test uses `monkeypatch` (only to swap `P._PACKS`, not a sim) and the
`node_cache.PATCH_WORDS` rule turns sharing off for the whole file.

Proposed remedies (not done; they touch the orchestrator, conftest or the test file, which are Gabriel's or the
coordinator's call):
1. **Warm-up before the suite** (recommended): `run2.py` runs `SERVICE.warm("p2_sized")` and `SERVICE.warm("p2_pick")` once
   on the merged tree before the test shards start, filling `scratch/twin_cache/` (and the node cache). Every twin test
   file then starts warm (about 40 s here instead of 45 min); the cost is paid once per build-input change, outside any
   per-file timeout.
2. Move `test_endpoint_bakes_caches_and_reports_grid_progress` into its own file, so the seven other tests get shared
   nodes (latch_contact computed once per suite run by whichever file needs it first).
3. Longer term, make latch_contact itself cheaper (95 % of a cold build); a separate task.

## 2. MidPlateV2 corner peak (both plates)
The viewer draws a field that has a display mesh on that mesh (`fe_stress.js` `ensureFieldData` / `detailLevel`: the full
level on a desktop, the lite level on a small screen or software renderer), not on the GLB vertices. The display mesh is
the FE surface nodes, so the FE peak node (2.280, 6.200, 10.714) is one of its vertices (0.0003 mm away), showing 135.75
MPa in the f16 file (135.78 in the FE). Only the GLB-vertex check said otherwise: the nearest GLB vertex is 0.131 mm away,
past the `fe_node` lift's one-element rule (0.077 mm), so nothing was lifted and the highest local GLB vertex (0.255 mm
away) became the reported peak, and that value fed the colour scale and the "Baked peak" readout.

Fix in `tools/fe/twin.py` `map_to_twin`: for an `fe_node` field with a display mesh, **only when the GLB check fails**,
check 1 is run unchanged on the display-mesh vertices (not_converged regions masked the same way): the nearest one must be
within the same lift distance rule (`<= min(1.0, h_peak)`), the highest unmasked one within 3 mm must be the nearest one to
within one element, its value within 5 %. The governing peak then comes from that vertex (`sampling:
"display_mesh_vertex"`, `check.peak_check_mesh: "display_mesh"`), and the GLB numbers stay in the check (`glb_*`), with the
lite level's local peak. No check, tolerance or distance rule changed; no value is raised.

| plate | before (GLB) | after (display mesh) |
|---|---|---|
| SliderBody_MidPlateV2 | 101.48 MPa, u 0.223, gap 0.124 mm > 0.077, -25.27 %: both false | 135.78 MPa, u 0.2984, gap 0.000 mm, -0.00 %: both true |
| MirrorSliderBody_MidPlateV2 | same | same |

FE 135.78 MPa (simulated, fe_key 37470a4b), allowable 455 MPa (7075-T6 Sy): u 0.2984, margin 70 %.
Other fields: of the 91 fields only these two and MidPlate2 `latched_517_mu030` (x2) failed the check; MidPlate2 has no
display mesh, so the new branch never runs for it (unchanged). Every passing field takes the old path. The moving
textures, display mesh and `.vm/.u` files of MidPlateV2 were rewritten byte-identical (only the two JSONs changed).

Lite level (phones): the lite display mesh holds only the FE corner nodes; its highest vertex near the peak reads 108.83
MPa at 0.028 mm (recorded as `display_mesh_lite_peak_vm_MPa`). That is the lite decimation, the same for every field, and
out of this task.

## 3. Check data and pins
`python -m px2_twin.twin.checks.fe_move_check_data` rewrote `SliderBody_MidPlateV2/_check/moving_5samples.{f32,json}`
on the 61,450-vertex display mesh (was 58,838, the 12-14 mesh); the test's live_u comparison passes (atol 1e-6, peak within
2e-4). `export_all` on the mini-manifest writes both plates on the first call and nothing on the second (the test's step);
`tests/test_fe_export.py` passes. Running the real manifest entry with `force=True` rewrote only the two field JSONs.

Pins in `tests/test_fe_move.py` (Gabriel 12-19 ~14:40, "Yes, update it (Recommended)", `run2/lock/5_test_edits.md`):
`fe_vm_MPa` 121.27 -> 135.78, `twin_vm_MPa` 121.27 -> 135.78, `twin_u` 0.2665 -> 0.2984. The twin value lands on the FE
peak (0 mm, 0.0 %), inside the "within one element" condition of the approval.

## tools/fe/test_fe.py: red on main, not from this task (session 2, 12-19 17:16)
The orchestrator sent the task back because `tools/fe/test_fe.py` (in the targeted list) fails twice. Both failures
reproduce with main's `tools/fe/twin.py` swapped in (run 17:2x, same error), so they come from LIMB-TWIN's 12-17 data,
not from this branch. The background full suite never listed this file (`run2_state/MAIN_RED.md`), so it was not known.
Picture: [docs/cards/MAINRED-1219_fetest.png](../cards/MAINRED-1219_fetest.png).

`test_fe_field_demo_export` stops at three LIMB-TWIN fields, one after the other:
1. **LeftCam / MirrorLeftCam `dry_fire_EA300_b_plastic`: fixed here (real bug).** Check 2 (twin vertex vs the FE node it
   coincides with, limit 5 %) read 9.49 %. Cause: after the rotate_B placement the twin vertices sit up to ~1 um off the
   FE surface, and `interpolate` picked, for a point outside every tet, the tet with the largest min barycentric; that
   coordinate scales with tet size, so a large tet 7.5 um away beat the small tet whose corner node was 0.6 um away
   (208.8 vs node 230.8 MPa). Now a point that coincides with an FE node (< 1 um, check 2's own definition) and lies
   outside every tet goes to the nearest tet in distance (a tet with that node as a corner is always within d_nn).
   Points inside a tet and points farther off the FE surface are untouched (a first try that applied it to every outside
   point moved coarse-chord vertices by up to 85 MPa away from the 12-14 field: rejected). Re-exported both cam fields:
   check 2 9.49 -> 3.56 % (Mirror 9.49 -> 3.30 %), p95 1.22 -> 0.76 %; 237 / 221 vertices move, at most 21.9 MPa;
   against the unrotated 12-14 field (same FE, matched vertices above 20 % of peak) the vertices more than 5 % off drop
   14 -> 6 (Mirror 18 -> 9); governing peak 573.14 -> 573.32 MPa (FE 559.8, simulated). The other 89 fields are not
   re-exported (unchanged on disk); the change can only move rotate_B fields' near-node vertices on a later export.
2. **Sear `L2_latched_600N_mu030_4140`: 0 matching points** (needs 20, or 1 when tagged approximate). It is FE-TRIG's
   solve of the old CAD-D2 sear mapped on SEAR-BUSH's reshaped sear (`cad_glb_mismatch`, "TEMPORARY ... SEAR-CAD
   re-solves it"). No code fix: needs SEAR-CAD's re-solve, or a decision on the field.
3. **TriggerReleaseBlock `L2_latched_600N_mu030_O1_D2`: 6 matching points** (needs 20). Re-placed by rotate_B
   (b5ae3fe4), so few twin vertices still coincide with FE nodes within 1 um; its 6 agree to 0.01 %, median vertex-to-FE
   0.000 mm, peak check true. Needs an "approximate" tag (Gabriel's per-field decision, DESIGN_LOCK 3) or a re-solve.

`test_twin_not_converged_masking_and_manifest_staleness` maps the 12-07 MidPlateV2 study `0be9d9e0` (geometry
`mesh_set: px2_2026-12-07_final` in its log) onto the default mesh set, which LIMB-TWIN moved to the 12-17 plate: the
display-mesh self-check rightly stops it (FE corner 1.11 mm off the twin surface, limit 0.1 mm). A scratch copy of the
test with only `mesh_set="px2_2026-12-07_final"` added to its `part_mesh`, two `map_to_twin` and four `export_all` calls
passes unchanged otherwise (`scratch/mainred/test_nc_ms.py`). That is a test edit, not authorised here, so not made.

## Decisions
1. **Peak check on the display mesh, only as a fallback when the GLB check fails.** Alternatives: add a GLB vertex at
   the peak (changes the twin mesh, every field's vertex order and the locked look); widen the lift window (forbidden);
   switch every display-mesh field to the display-mesh check (would change the other fields' governing peaks). Chosen
   because it reports what the viewer really draws, keeps every check and tolerance, and leaves every passing field as it
   was.
2. **On-record peaks written as the sim's value at their stored record** rather than adding them as knots (a knot at
   an existing record's time would duplicate a time on the axis).
3. **`tools/fe/test_fe.py::test_twin_not_converged_masking_and_manifest_staleness` left failing, not changed**: see the `tools/fe/test_fe.py` section above.
4. **Interpolation fix kept, scoped to points coinciding with an FE node.** Alternatives: leave the cam fields failing
   (a real mapping error, 9.49 % at a node); apply the nearest-tet rule to every outside point (rejected: it moved
   coarse-chord vertices up to 85 MPa away from the 12-14 field). Chosen because it fixes a demonstrable error and moves
   the field closer to the unrotated reference, and leaves every inside point and every other field file as it was.
5. **Parked for the rest of `tools/fe/test_fe.py`** (Sear, TriggerReleaseBlock, the 0be9d test's mesh set): each needs a
   test edit, an accuracy tag or a re-solve, which this task's acceptance does not authorise. See the card.
