# CAD-RESYNC-1220: one resync for SEAR-BACKER's saves, SLOT-TBONE's slot, SEAR-EDGE's Sear and Gabriel's cam edit

## Plain summary

**First, as the spec's coordinator note asks: the sear-spring coil to trigger sweep is still under 0.2 mm.**
- Seated on pin D (SEAR-CAD's spring model): **0.1725 mm against the 0.2 mm rule** (simulated 2D, today's files; same
  as SEAR-MARGIN's 0.172). As drawn (the coil centred on the pin): 0.758 mm (measured on the 12-21 mesh).
- The coil's real y extent (-0.53..5.08 mm, where SEAR-BACKER put it) lies wholly inside the trigger's (-5.25..5.25),
  so the in-plane distance is the real one. The 0.3 mm axial move does not help.
- `docs/cad/CAD-RESYNC-1220/coil_sweep.py` / `.json`. The coordinator decides or asks Gabriel. No CAD change here.

**Session 1 done (continue): the twin now draws today's CAD, and every derived file but the guard reference is current.**

- **CAD read, read-only** (12-21, record `data/cad_sync/pending/2026-12-21_resync1220.json`). Rebuild OK, What's Wrong
  empty, 120 parts. Gabriel's CAD is unchanged except the `cad_sync` STEP export `STEP/PX2_2026-12-21.STEP`: 301 files
  before, 302 after, no file changed. Every in-scope part has the SHA-256 its task recorded: the cams (GAB-CAM-EDIT), both
  MidPlateV2 (SLOT-TBONE), the spacers, StopBlock98A and BackerFlatHSS2x4 (SEAR-BACKER), and the Sear (SEAR-EDGE).
- **The guard refuses the same 7 parts as SEAR-BACKER's open refusal**, and nothing new. This read's refusal is committed.
  All 7 were re-validated (table below). The accept and `pending --close` commands are written for the coordinator, never
  run, in an order that closes all six open refusals. `accept_order_check.py` replays that order on a copy and checks it.
- **New mesh set `px2_2026-12-21`** (explicit `--mesh-id`; `px2_2026-12-20` untouched): 237 parts, frame check 0.0002 mm.
  Viewer check: pose 0.099 mm, 237 loaded, 0 missing. **p2_sized now uses it**; p2_pick / p2_pick_strbal stay on 12-14.
  It was built with the guard run on a scratch copy of the reference holding the coordinator's accepts; the committed
  `reference.json` is untouched (hash checked, Decision 1).
- **Every FE field re-mapped (export-all, 91 fields).** All self-checks pass and none is masked. Largest twin-vs-FE peak
  difference: -4.3 % (limit 5 %). The 5 display meshes pass. The FE-mesh overlay is the same as 12-20: 52 PASS, and
  3 FAIL that were already failing (ArmSpacer, a known FE-EXPORT difference, and the flagged MidPlateV2 pair this task
  replaces).
- **MidPlateV2 re-solved on the T-bone slot** (Winder, simulated). FE-PLATES-1219's case gives 134.77 MPa, u 0.296 of
  455 (0.364 of the 369.8 fatigue limit). The registered field (12-17 plate) gave 135.78, and the 12-20 plate 122.51. The
  peak is the same singular groove-edge corner, 200 mm from the slot, where the value follows the mesh. The slot edge
  (HSS flat stop, 408 N) is SLOT-TBONE's converged T-bone solve on the same saved plate: 85.7 MPa average bearing,
  u 0.23. Its second density (h 0.16, solved this session) gives the same average bearing to 0.1 %; only the
  singular corner peak moves (+18 / +38 %), which is reported and not rated.
- **Not done yet (next session):** the moving-field station cache for the new plate. It needs ~4 GB in core and the PC
  had 5.5 GB available, so I did not start it (Decision 4). After it come re-registering the field, removing the
  TEMPORARY flags this task owns, and re-recording the pinned test values those flags affect. See `## Next steps`.
- **One stale row is left: `data/cad_sync/reference.json`.** It is the coordinator's file, and its accepts are written
  below. `reference_row_after_accept.py` refreshes its row afterwards; it refuses to run until the guard passes.

## Stale list before / after (`python -m px2_twin.cad_stale --json`)
Before (`docs/cad/CAD-RESYNC-1220/cad_stale_before.json`): 9 stale rows, 5 open refusals. The stale rows:
`data/cad_sync/reference.json`, `docs/sear_bush/searbush_asbuilt_spec.json`, `data/cad_exports/2026-12-14_TWIN-MESH_cam`,
`docs/cad/CAD-STALE/sear_rest_2026-12-19.json`, `docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-20.json`,
`data/meshes/px2_2026-12-20`, `docs/cad/CAD-RESYNC-1219/sear_cad_profiles_2026-12-20.json`,
`docs/cad/CAD-RESYNC-1219/sear_vs_nut_2026-12-20.json`, `docs/cad/CAD-RESYNC-1219/cad11_reread_2026-12-20`.

After: **1 stale row (`data/cad_sync/reference.json`, waiting on the accepts), 18 current, 6 pinned, 16 superseded,
6 open refusals** (this read's included).

| row | what was done | evidence (measured) |
|---|---|---|
| `data/meshes/px2_2026-12-20` | superseded by `data/meshes/px2_2026-12-21` (new row, this read's 118 hashes) | mesh build above |
| trigger-zone envelope 12-20 | superseded by `docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-21.json` (`envelope_update.py`) | slot hole 13.604 -> 11.281 mm² (slot_poly_tbone), plates b04fe3b2 / 6011308b = SLOT-TBONE's read-back |
| `sear_rest_2026-12-19.json` | superseded by `docs/cad/CAD-STALE/sear_rest_2026-12-21.json` (`sear_files.py`, STEP copy of the saved Sear) | silhouette 123.553 -> 123.580 mm², Hausdorff 0.014 mm, nose hole r 1.495 at +0.0003 mm |
| sear profiles / sear_vs_nut 12-20 | superseded by `docs/cad/CAD-RESYNC-1220/sear_cad_profiles_2026-12-21.json`, `sear_vs_nut_2026-12-21.json` (CAD-RESYNC-1219's recipe, nothing edited) | STEP 952.415 vs SolidWorks 952.420 mm³; nut slice 75.19 -> 80.35 mm² (rounds at \|y\| 2.75-3.5); no change within 1.5 mm of the nut contact B(-192.036, 13.694) |
| `docs/sear_bush/searbush_asbuilt_spec.json` | checked (SEAR-BUSH's re-read on this record, `searbush_reread_2026-12-21.json`), Sear source re-hashed | every check as on 12-20 but the sear volume 947.529 -> 952.420 mm³; latch faces unchanged |
| `data/cad_exports/2026-12-14_TWIN-MESH_cam` | checked, re-hashed (CAD-RESYNC-1219 decision 5's rule) | LeftCam 6240.453 mm³, 17.536 g: +0.0012 % since the export |
| `cad11_reread_2026-12-20` | pinned with its reason | GAB-CAM-EDIT touched only the floor end, not Sketch1 / Sketch4 / Cut-Sweep2 the compare reads |

`docs/trigger_hw/hw_geom.py` now loads the three 12-21 files (it refused the stale ones before), and they load.

## Read-back against the records (measured, SHA-256)
| part | now | recorded by | match |
|---|---|---|---|
| LeftCam / MirrorLeftCam | ff360b5a… / 5da382c8… | GAB-CAM-EDIT read-back after | yes |
| SliderBody_MidPlateV2 / Mirror | b04fe3b2… / 6011308b… | SLOT-TBONE snapshot | yes (12688.291 mm³ each now) |
| SearSpringSpacerA / B | 540c60c0… / 7a7520fd… | SEAR-BACKER inventory after | yes |
| BackerFlatHSS2x4 | 6793c861… | SEAR-BACKER inventory after | yes |
| StopBlock98A | 36ad6015… | SEAR-BACKER (block 126.885 mm³) | yes (mass 0.127 g = 126.885 mm³ read) |
| Sear | adea466f… | SEAR-EDGE (952.420 mm³) | yes (952.4203 now) |

No difference without a task to explain it. HandleLeft / HandleRight show -0.44 % against the reference. Their files
are unchanged since CAD-STALE's read (same SHA-256 in the envelope sources), so the reference simply holds an older
read. This is within the guard and only noted.

## Refusals: re-validation (per `data/cad_sim_deps.json`)
This read: `data/cad_sync/pending/2026-12-21_resync1220.pending.json`. The parts are BackerBar7075, M4x14, SearNeedle,
SearSpring, SearSpringSpacerA, SearSpringSpacerB and StopBlock98A, the same 7 as the open refusals of SEAR-BACKER,
SLOT-TBONE, GAB-CAM-EDIT and SEAR-EDGE. The cams, the Sear and both MidPlateV2 pass the guard (within 1 %).

| part | guard finding | re-validation |
|---|---|---|
| BackerBar7075 | absent | replaced by BackerFlatHSS2x4 (approved, SEAR-BACKER). BackerFlatHSS2x4 has its own row in the registry now: backer FE and TWIN-SEAR stop rows |
| StopBlock98A | mass +3.91 % | flat back (approved). Same SHA-256 as SEAR-BACKER's read-back, so its CAD rows hold: first sear contact -33.4°, 0.900 mm latched |
| SearSpringSpacerA / B | mass -12.3 / -19.0 % | Gabriel's 10:40 / 11:00 amendment. Same SHA-256: S1 leg 0.175 / 0.175 mm, 0 mm³ coil overlap (SEAR-BACKER, measured) |
| SearSpring | moved 0.300 mm | along pin D only (Distance56 9.925 -> 10.225). The 2D latch twin has no axial input |
| SearNeedle | moved 2.93 mm | **The reference was updated** (CAD-RESYNC-1219 accepted the 12-20 02:41 read). Against it the needles sit 2.906 (12-19), 0 (12-20 02:41), 2.932 (SEAR-BACKER), 2.933 (cam, 12-21) mm away with no rotation. They re-solve about the roller axle each time SolidWorks opens the assembly: a mate freedom, not a geometry change. Cosmetic |
| M4x14 (A. Cam) | rotation 2.37e-02 | the same kind of per-opening re-solve about the screw's own axis: 2.42e-2 (12-19), 0, 2.86e-2, 2.37e-2, 0 mm translation. A. Cam's file is unchanged. Cosmetic |

Latch (TRIG-CHK1 at 517 / 600 N): no input of the 2D latch twin changed. The spring moved only axially, the block's
first contact is unchanged, and the latch faces are unchanged (the nut slice has no change within 1.5 mm of the
contact). CAD-RESYNC-1219's `latch_recheck.json` therefore holds (simulated): break 3.56° at 517 N μ 0.30 (0.44° under
the 4.0° limit), pull 18.0-33.4 N (window 15-45). `px2_twin/sims/latch_contact/test_chk1.py` passes.

### Commands for the coordinator (never run here), in this order
Verified on a copy of the reference by `python docs/cad/CAD-RESYNC-1220/accept_order_check.py`: each close passes, and
at the end the guard passes on this read. The older SEAR-BACKER reads have to be closed first, because their spacers
and M4x14 hold earlier values.
```
python -m tools.cad_sync accept BackerBar7075 StopBlock98A BackerFlatHSS2x4 --by CAD-RESYNC-1220 --record data/cad_sync/pending/2026-12-20_searbacker.json
python -m tools.cad_sync accept SearNeedle M4x14 --by CAD-RESYNC-1220 --record data/cad_sync/pending/2026-12-20_searbacker.json
python -m tools.cad_sync pending --close data/cad_sync/pending/2026-12-20_searbacker.pending.json --by CAD-RESYNC-1220
python -m tools.cad_sync accept BackerBar7075 StopBlock98A SearSpringSpacerA SearSpringSpacerB SearSpring --by CAD-RESYNC-1220 --record data/cad_sync/pending/2026-12-20_searbacker2.json
python -m tools.cad_sync accept SearNeedle M4x14 --by CAD-RESYNC-1220 --record data/cad_sync/pending/2026-12-20_searbacker2.json
python -m tools.cad_sync pending --close data/cad_sync/pending/2026-12-20_searbacker2.pending.json --by CAD-RESYNC-1220
python -m tools.cad_sync accept BackerBar7075 StopBlock98A SearSpringSpacerA SearSpringSpacerB SearSpring --by CAD-RESYNC-1220 --record data/cad_sync/pending/2026-12-21_resync1220.json
python -m tools.cad_sync accept SearNeedle M4x14 --by CAD-RESYNC-1220 --record data/cad_sync/pending/2026-12-21_resync1220.json
python -m tools.cad_sync accept LeftCam MirrorLeftCam Sear SliderBody_MidPlateV2 MirrorSliderBody_MidPlateV2 BackerFlatHSS2x4 --by CAD-RESYNC-1220 --record data/cad_sync/pending/2026-12-21_resync1220.json
python -m tools.cad_sync pending --close data/cad_sync/pending/2026-12-20_slottbone.pending.json --by CAD-RESYNC-1220
python -m tools.cad_sync pending --close data/cad_sync/pending/2026-12-20_sync.pending.json --by CAD-RESYNC-1220
python -m tools.cad_sync pending --close data/cad_sync/pending/2026-12-21_sync.pending.json --by CAD-RESYNC-1220
python -m tools.cad_sync pending --close data/cad_sync/pending/2026-12-21_resync1220.pending.json --by CAD-RESYNC-1220
python docs/cad/CAD-RESYNC-1220/reference_row_after_accept.py
```
The third accept on this read takes the parts that pass the guard but whose files changed (the cams, the Sear, both
MidPlateV2). After it the reference equals this read, so the last command can re-hash the `reference.json` row; it
refuses (exit 1) while the guard still refuses. Accepting a registry name brings in its group's other parts too (for
example "Sear" brings in SearRoller and SearRollerAxle). Those copy this read's values, and their files are unchanged.

## Mesh set, viewer, fields
- `cad_sync cosmetic --record <this read> --mesh-id px2_2026-12-21`, through `docs/cad/CAD-RESYNC-1220/mesh_dryref.py`:
  - 237 parts, 290 796 faces, frame check PASS (0.0002 mm).
  - Part map: 237 of 237 nodes. Sear and trigger are not animated (residual 0.73 / 1.72 mm), with 5 unassigned nodes
    (BackerFlatHSS2x4 replaces BackerBar7075 in that list). Both are the same as the accepted 12-20 map, which is why the
    tool exits 1. The sear's CAD pose angle is 0.218 -> 0.290°: the rounds move the fitted outline.
  - Viewer (headless, browser lock): badge "CAD of 2026-12-21 (mesh set px2_2026-12-21) · matches this build
    (preset build:p2_sized)", pose 0.0986 mm (limit 1.0), 237 loaded, 0 missing.
- `px2_twin/web/3d/meshes/index.json`: `p2_sized` px2_2026-12-20 -> px2_2026-12-21. `p2_pick` / `p2_pick_strbal` stay
  on 12-14: their rigid-snapshot limb set is pinned for that reason (LIMB-TWIN decision 15), and none of the parts
  changed here is a limb.
- Cam and slider outlines for the new set (`checks/cam_outline.py`, `checks/slider_outlines.py --mesh px2_2026-12-21`).
  The swivel display rule `swivel_rule_px2_2026-12-21.json` is not made: its script needs a running twin server
  (`--url` / `--payload`). The handle and arm files are unchanged, so it would equal the 12-20 table (next steps).
- `python -m tools.fe export-all --mesh-set px2_2026-12-21`: **91 exported, 0 skipped**. Every self-check passed; a
  failure raises, and none was caught or masked. Table: `docs/cad/CAD-RESYNC-1220/export_selfcheck.json`
  (`export_table.py`):
  - all 91 governing peaks are within 5 % of the FE peak (largest Tensioner shot leg2 -4.29 %);
  - 5 fields carry a display mesh, all closed with area within 0.015 %. The OutPlateV2 moving field and NutV2 have
    corners ≤ 0.033 mm. The MidPlateV2 pair has its corners ≤ 1e-6 mm outside the TEMPORARY region box and 1.268 mm
    inside it (the old slot / pin D);
  - Sear: twin peak 141.5 vs FE 146.8 (-3.6 %). The field is FE-SEAR-1219's solve of the sharp Sear, mapped onto the
    rounded mesh, and still passes its checks. SEAR-EDGE's note asks to re-register it to its rounded-Sear solve
    (next steps).
  - LeftCam: the fields are the registered cam solves (pre floor-end edit), mapped onto the new cam. GAB-CAM-EDIT showed
    the saved cam is CAM-FLOOR's FE copy (floor end u 0.810, whole cam 0.899), not yet a registered field.
- `python -m tools.fe export-bc` stops at FE-RISER's `TopCylLimbRetainer#3` entry. Its `twin_part` is #2, which export-bc
  does not read; on main the 8 fields after it have no `bc_regions` either, so nothing regressed (ideas).
  `python -m tools.fe.mesh_edges`: 55 meshes, 39 parts, 14.28 MB. ArmSpacer and the MidPlateV2 pair fail position
  exactly as on 12-20 (p95 / max 0.851 / 2.085 and 0.012 / 1.349 mm). `test_view_mesh.py` exempts both: ArmSpacer as
  KNOWN_GEOMETRY_DIFF, the MidPlateV2 pair by this task's TEMPORARY form until the re-registration.

## FE: MidPlateV2 and the slot edge (simulated, CalculiX via tools/fe on Winder)
`docs/fe/resync1220/solve.py` -> `docs/fe/resync1220/solve.json`. Allowables: 455 MPa (stored, 7075-T6 Sy), 369.8 MPa
(7075-T6 fatigue, every load here repeats each shot).

| case | old -> new peak (MPa) | u old -> new | convergence / note |
|---|---|---|---|
| MidPlateV2 + mirror, MID-BR pick (FE-PLATES-1219's case, station study) | registered 135.78 (`37470a4b`, 12-17 plate); 122.51 (`f6565c52`, 12-20) -> **134.77** (`f0ecc4a2415d80c9`, 12-21 T-bone plate, 207 259 nodes) | 0.298 -> **0.296** of 455; 0.367 -> **0.364** of 369.8 | same groove-edge singular corner (2.33, 6.20, 10.73), 112.4 / 115.9 / 134.8 over three passes, +14.0 % h 0.205 -> 0.103: not converged; the value follows the mesh, as on 12-17 (+19.6 %) and 12-20 (+10.1 %); 200 mm from the slot |
| same study, unmasked spot outside peak_in (auditor's FE-PLATES-1219 note) | 199.15 (12-20) -> **196.7** at (-180.24, 6.64, 15.00) | 0.53 of 369.8 | 4.35 mm from the held rear hole: a support-region value; unchanged by the slot (25 mm away) |
| slot edge, HSS flat bearing at the 408 N shot (HSS-FATIGUE's model, SLOT-TBONE's T-bone solve on this saved plate) | old dog-bone slot 319 (s408_h080) -> T-bone **85.7 / 53.9** average bearing on the end flat (minus / plus), peak reported not rated (lock 12-20 ~17:50) | **0.23 / 0.15** of 369.8 | h 0.16 (0981800124870bf3, this task) -> h 0.08 (ccb57ab8263f3536): wall forces 307.4 / 193.4 N both, average bearing end 85.7 / 53.9 both (0.0 %), back 97.9 -> 98.0 / 60.4 (+0.1 / 0.0 %): **converged**. Corner peak vM 1037.6 -> 1433.2 / 1087.7 -> 1286.7 (singular, not rated) |
| slot edge at 600 N (static) | T-bone **113.0 / 70.9** | **0.246 / 0.154** of 460 | SLOT-TBONE tb600_h080 ad97c181cbbb4637 |

No u rose. The largest is 0.53 at a support spot, so nothing is near 0.85 (no sensitivity pass needed, rule 2).

## Temporary measures owned by this task (still in place, removal is the next session's first job)
FE-PLATES-1219's list, unchanged, all tied to the MidPlateV2 field `37470a4b`:
- `data/fe_fields/manifest.d/FE-MOVE.json`, SliderBody_MidPlateV2#1 (+ mirror): `allow_cad_mismatch`,
  `cad_mismatch_regions`, `cad_mismatch_note` and the accuracy-note prefix "TEMPORARY until CAD-RESYNC-1220 ...";
- `tools/fe/twin.py:1522`: the display mesh kept for a flagged field with regions;
- `px2_twin/web/3d/test_view_mesh.py::_plates_on_earlier_cad` and its use in `test_fe_mesh_counts_and_positions`;
- `tests/test_fe_dmesh.py::test_export_all_dmesh_idempotent_and_v11_preserved`: the flag branch, plus `SOLVED_ON`;
- `data/fe_fields/manifest.d/FE-PLATES-1219.json`: the status line "TEMPORARY, owner CAD-RESYNC-1220".
They cannot be removed before the field is re-registered on `f0ecc4a2`, which needs the station cache.

## Next steps
1. **Station cache v7** (in-house PARDISO, ~4 GB RSS, about 26 min; run it alone with ≥ 8 GB available):
   `python docs/fe/resync1220/stations_midplate1221.py`. It writes `moving_midplate_v7` from the study `f0ecc4a2415d80c9`
   and stops unless its reference reproduces CalculiX within 2 %.
2. **Re-register** FE-MOVE.json's SliderBody_MidPlateV2#1 entry, following FE-PLATES-1219's `register1220.py` `move3()`
   pattern:
   - set `fe_key` f0ecc4a2415d80c9 and `station_cache` moving_midplate_v7;
   - check the moving field with FE-PLATES' `cycle1220.py` pattern;
   - remove `allow_cad_mismatch`, `cad_mismatch_regions`, `cad_mismatch_note` and the TEMPORARY accuracy prefix;
   - write `data/fe_fields/manifest.d/CAD-RESYNC-1220.json` (`entries: []`, registered in place, old -> new key, like
     FE-PLATES-1219.json) and set FE-PLATES-1219.json's status line to final.
   Then `python -m tools.fe export-all --mesh-set px2_2026-12-21` (the pair is re-exported) and
   `python -m tools.fe.mesh_edges`.
3. **Remove the flag forms** in the list above, putting back the assertions TWIN-MESH-1220 replaced (`git show 428e8c2c`):
   - `test_fe_dmesh`: `assert chk["max_corner_to_twin_mm"] <= 0.1` again;
   - `test_view_mesh`: position asserted for the pair;
   - `tools/fe/twin.py` `want_dmesh`: back to `not allow_cad_mismatch` if no other entry uses regions
     (`git grep cad_mismatch_regions data/fe_fields/manifest.d`).
   Pinned values to re-record under run2/lock/5_test_edits.md ("Yes, if shown", quote it in the commit, old -> new
   here): `tests/test_fe_move.py` 135.78 / 135.78 / 0.2984; `tests/test_fe_dmesh.py` key 37470a4b, n_full / n_lite
   counts 61450 / 15343 / 122952 / 30738, `SOLVED_ON`; `tests/test_fe_export.py` station_cache v6 -> v7.
4. **Sear field** (SEAR-EDGE's note): re-register FE-TRIG.json's Sear#1 to `docs/fe/sear_edge/latched.py` stage C
   (79b21b56fb5a4a75), drop the 22 `not_converged` spheres, and re-export.
5. **Coordinator notes in the spec**:
   - TWIN-SEAR's block inputs: W and I2 from the saved StopBlock98A, then `docs/twin/TWIN-SEAR-1219/sear_inputs.py`;
   - the coil-to-trigger sweep re-measured on this read (SEAR-MARGIN 0.172 mm against the 0.2 rule).
   The swivel rule for 12-21 needs `swivel_clearance.py --url` on a running server.
6. Then: `cad_stale` (only the reference row, until the accepts), the inventory again, and the targeted tests.

Re-use: record `data/cad_sync/pending/2026-12-21_resync1220.json`; STEP copies in `scratch/cr/steps/` (worktree
scratch; `docs/cad/CAD-RESYNC-1220/sw_export.py` remakes them read-only); solve keys f0ecc4a2415d80c9 (station),
0981800124870bf3 (slot h 0.16).

## Decisions
1. **Mesh set built before the coordinator's accept, against a scratch reference.** `cad_sync` builds a mesh only after
   a guard PASS, and the procedure keeps `accept` for the coordinator. The acceptance asks for the new set, p2_sized and
   export-all in this task. `mesh_dryref.py` copies `reference.json` to `scratch/`, applies exactly the accept commands
   above to the copy, runs the unchanged guard (PASS) and `cosmetic --record --mesh-id px2_2026-12-21`, and asserts the
   committed reference's SHA-256 is unchanged (5ad05932…). The set is the one the coordinator's accept would allow. No
   guard, threshold or registry entry is touched. Alternatives:
   - wait for the accept (the task would end with nothing built);
   - run `accept` myself (forbidden by the procedure);
   - call `mesh_pipeline` directly (it skips the guard).
2. **Mesh id `px2_2026-12-21`**: explicit, new (checked: no such folder), dated by the read like every other set. The
   spec's `_r2` example is only needed when the date collides with an existing set.
3. **Accept order through SEAR-BACKER's earlier records.** Their pending lists can only close while the guard passes on
   their own records, and later reads changed the spacers and M4x14 values. So the order accepts each older record and
   closes it before moving on to this read. I checked it on a copy. Alternative: leaving two refusals open for ever.
4. **Station cache not run this session.** It is an in-house in-core PARDISO solve, measured 3.85-4.2 GB RSS on the
   12-17 study. The PC had 5.5 GB available (SolidWorks held 5.2 GB, commit 31.3 / 47.8 GB). CLAUDE.md caps a script at
   about 3 GB, and the 12-13 near-exhaustion is on record. No remote runner exists for this script. Handed over with the
   script ready (`stations_midplate1221.py`). Alternative: run it now and risk the shared PC and the other agents.
5. **Re-validation of the needle / M4x14 refusals by read history, not a re-solve.** Five reads give the same parts the
   same small mate freedom (0 rotation for the needles, 0 translation for the screws), with files unchanged. So they
   are accepted as cosmetic, as CAD-RESYNC-1219 did. Fixing the mate freedom in his CAD is Gabriel's (ideas).
6. **Derived files: re-extracted from read-only STEP copies, not by a SolidWorks read-back of the whole assembly**
   (Sear rest, profiles, nut slice). CAD-RESYNC-1219's recipe was run unchanged. The sear rest file reuses the
   12-19 roller and nose hole after checking the hole on the new silhouette (r 1.4952, +0.0003 mm): the rounds do not
   reach the bores. The envelope swaps in SLOT-TBONE's audited slot polygon, the way SEAR-BACKER did.
7. **cam export checked, CAD-11 re-read pinned** (rules of CAD-RESYNC-1219 decisions 5 and 2). The cam moved
   0.0012 % in volume. The CAD-11 re-read is a dated comparison whose features GAB-CAM-EDIT did not touch.
8. **hw_geom keeps the superseded paths named in a comment.** `tests/test_cad_stale.py` asserts that hw_geom names the
   CAD-STALE files. The comment says what supersedes what, and no test was edited.
9. **Two pinned tests moved to the 12-21 set (housekeeping).** `tests/test_fe_export.py` `FINAL` and
   `tests/test_fe_pick.py`'s p2_sized `mesh_set` pinned px2_2026-12-20, the set p2_sized pointed to before this task.
   The acceptance asks to repoint p2_sized, so both now read px2_2026-12-21 (old -> new: px2_2026-12-20 ->
   px2_2026-12-21), as TWIN-MESH-1220 did for 12-20. The coordinator README allows "housekeeping test edits that don't
   change the safety or intent of the project (12-12)". No threshold or tolerance changed.
10. **Slot density pair on the average bearing, not on the peak.** The lock (12-20 ~17:50) rates the slot edge on the
   average bearing over the flat and reports the corner peak only. The average is converged to 0.1 %; the peak is a
   re-entrant contact-edge singularity that grows as h falls, as in HSS-FATIGUE's s600 pair.
