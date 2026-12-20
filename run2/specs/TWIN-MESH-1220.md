# TWIN-MESH-1220: the design build p2_sized on today's CAD mesh set px2_2026-12-20, every FE field mapped onto it (coordinator 12-20)

Added 2026-12-20 by the coordinator (FE-SEAR-1219's card, option (a)). Tier 3, `needs_sw: false`.

## Why
The twin's design build `p2_sized` is drawn on `px2_2026-12-17` (`px2_twin/web/3d/meshes/index.json`, `builds`). That
set holds SEAR-BUSH's old sear: 19.9 % of the new sear's surface is more than 0.1 mm off, up to 2.33 mm
(`C:\PX2work\run2_state\cards\FE-SEAR-1219_mesh.png`), and the slider plates with pin D in its old place and no backer
slot. CAD-RESYNC-1219 (merged c8ebea2b) built `px2_2026-12-20` from Gabriel's current CAD (SEAR-CAD's approved sear,
pin D moved in the six slider plates, the MidPlateV2 backer slot, StopBlock98A and BackerBar7075; viewer check pose
0.098 mm, 237 parts, part map `px2_twin/web/3d/twin/partmap_px2_2026-12-20.json` built for p2_sized) but left the
builds where they were (its Decision 3): the FE fields carry the 12-17 GLB's hash, `tests/test_fe_pick.py` /
`tests/test_fe_export.py` name the 12-17 set, so re-pointing alone would show stale fields or edit tests. This task
does the switch properly, so FE-SEAR-1219 and FE-PLATES-1219 solve and export on the CAD that is built.

## Scope
- **p2_sized moves to px2_2026-12-20.** `cad_sync.TWIN_BUILD` stays `p2_sized`; `tools/fe/twin.mesh_set_info()` then
  returns the new set and `export_all` maps onto it.
- **p2_pick and p2_pick_strbal stay on px2_2026-12-14.** LIMB-TWIN decision 15 (`docs/handoffs/LIMB-TWIN.md`): a part
  map has one limb-tip frame; on the 12-17 and 12-20 CAD it is TipGrip's (axle 10 mm from the s 212 end), p2_sized's
  crown + TPU limb. The rigid comparison builds (axle 40 mm from s 182) drawn on it would carry the tip clamps and the
  axle pin 30 mm from the cam (`test_cycle_contract`'s rule), and LIMB-TWIN decision 10 keeps them unchanged by
  definition. Their fields are TWIN-FE-PICK's 12-14 variants (`data/fe_fields/<part>/px2_2026-12-14/`), mapped on a
  GLB that does not change: leave them as they are. CAD-RESYNC-1219 Decision 3 notes the same.
- The 12-17 set and its files stay (never delete); nothing reads it as a build after this task.

## Job
1. **Read first:** `docs/handoffs/CAD-RESYNC-1219.md` (Decision 3, section 2), `docs/handoffs/LIMB-TWIN.md` (decisions
   15, 19-22 and session 4: how 91 fields were re-mapped 12-14 -> 12-17, the rigid re-placements with `rotate_B`, and the
   reshaped parts found too late), `docs/handoffs/TWIN-FE-PICK.md`, `tools/fe/twin.py` (`export_all`,
   `_is_up_to_date`, `map_to_twin`), `run2/lock/5_test_edits.md`, `run2/lock/7_order_and_later.md` (temporary measures).
2. **Classify every part that carries an FE field**, 12-17 mesh -> 12-20 mesh (measured): vertex-to-surface distance
   both ways (max, median, p95), volume, and the best rigid fit. Classes: *unchanged* (same shape and place: re-map),
   *rigid move* (same shape, moved or turned: re-place with `translate_B` / `rotate_B`, as LIMB-TWIN did), *reshaped*
   (re-solve, below). A quick read of `parts.json` (boxes, face counts) finds Sear#1 changed, SearStopSleeve#1 and
   StopDowel3x24#3 gone, BackerBar7075#1 and StopBlock98A#1 new, the sear spring group and needles moved, and nine parts
   with a few faces more or less and identical boxes (HandleLeft, TopHandle, RiserLeft, RiserRight, RiserClamp,
   RearLimbHolder ×2, PlateArm, PlateMidarmV2_M). The six slider plates keep their boxes and face counts but pin D
   moved 2.5 mm inside them: the box test cannot see that, the distance test must. Put the whole table in the handoff.
3. **Switch and re-map:** `index.json` `builds.p2_sized` -> `px2_2026-12-20` (`default` and the p2_pick lines
   unchanged), then `python -m tools.fe export-all` (and `export-bc`) from the FE cache: the same `fe_key`s, **no new
   solve for an unchanged or rigidly moved part**. Every kind of field follows: static, moving (`mv_*`), beam (FE-LIMB),
   display meshes and edge overlays (`data/meshes/px2_2026-12-20/`), bc regions. If a study's geometry reads the default
   set (`{"part": ...}` with no `mesh_set`) and would get a new key, pin that study's geometry to the set it was solved on
   rather than let it re-solve, and list it. If the p2_sized build bundle stores its mesh id or part map, regenerate it
   through its own builder, never by hand.
4. **Reshaped parts.** Expected: Sear#1 and the six slider plates (SliderBody_MidPlateV2 + mirror, SliderBody_OutPlateV2
   + mirror, SliderBody_MidPlate2 + _2). Their re-solves are other tasks', which run after this one:
   - Sear: keep LIMB-TWIN's TEMPORARY measure (`allow_cad_mismatch`, note, accuracy tag, the sear-only skip in
     `tests/test_fe_trig.py`), re-placed by best rigid fit on the 12-20 sear, the note naming FE-SEAR-1219 as the task
     that removes it. No new exemption for the sear.
   - Slider plates: if FE-PLATES-1219 has merged by the time you export, map its fields (solved on the 12-20 plates) and
     stop there. Otherwise report, per plate field, the distance from the moved pin D hole / backer slot to the field's
     governing spot and whether the exporter's checks pass on the 12-20 plate. A field that passes every check unchanged
     is re-mapped (say so). A field that fails one: **coordinator's approval given here, under Gabriel's 12-16
     temporary-measures rule (`run2/lock/7_order_and_later.md`)**: the same TEMPORARY measure as the sear (flag, note
     "solved on the plate before pin D moved; TEMPORARY until FE-PLATES-1219 re-solves it", the quiet ≈ marker), and in
     the tests only the checks of that flagged field assert the flag, note and tag instead (the form of LIMB-TWIN's sear
     skip). Nothing else: no tolerance, distance rule or matching-point count changed for any other field. List every
     flag and skip in the handoff under "Temporary measures (owner FE-PLATES-1219)".
   - A part outside this list that turns out reshaped: same treatment only if a queued task already owns its re-solve;
     otherwise park `needs_human` with the table row and one cheap picture.
5. **Numbers.** For every field: twin peak (MPa) and u against its allowable, old (12-17 export) -> new (12-20), with
   max vertex-to-FE and coinciding points. FE numbers (`fe_vm`, `fe_key`, FE peak) must not move on a re-map: if one does,
   stop and find why. A twin number that moves more than the new tessellation explains is a finding: say it plainly
   first. If a u rises or a margin shortens, say that first in the handoff.
6. **Tests and pins.** Hard-coded set ids follow the build (`FINAL` in `tests/test_fe_export.py`, the p2_sized line in
   `tests/test_fe_pick.py`, the pinned-set list in `tests/test_cad_stale.py`, comments and docstrings in
   `tests/test_fe_trig.py`, `tests/test_fe_dmesh.py`, `px2_twin/web/3d/test_view_mesh.py`, `tools/fe/twin.py`,
   `tools/fe/meshset_fields.py`): housekeeping (Gabriel 12-12). A pinned value re-recorded after the new mesh set falls in
   `run2/lock/5_test_edits.md` 12-13 "Yes, if shown": regenerated by the test's own recording path, old -> new in the
   handoff (count, largest change, why), that paragraph quoted in the commit, the coordinator checks it. MAINRED-1219's
   mid-plate corner pins in `tests/test_fe_move.py`: `fe_vm_MPa` 135.78 must stay; the twin values may follow only
   within "if shown" and the one-element rule; otherwise park `needs_human` with old -> new and one cheap picture.
   `tools/fe/test_fe.py::test_fe_field_demo_export` (the sear) stays FE-SEAR-1219's.
7. **Records.** `data/cad_sync/derived.json`: `data/meshes/px2_2026-12-17` from "pinned (p2_sized's set, FE fields baked
   on it)" to superseded by `px2_2026-12-20`, with the reason; the 12-14 row stays pinned (p2_pick).
   `python -m px2_twin.cad_stale` exits 0 and lists no live file behind its CAD.
8. **Viewer check (numbers, no screenshots):** cad_sync's viewer check on `build=p2_sized` with no `mesh=` parameter
   (index picks 12-20): badge "CAD of 2026-12-20", pose ≤ 1.0 mm, 0 missing parts; FE stress mode: fresh fields on
   p2_sized at least the 12-17 count (`test_fe_pick.py` asks ≥ 91), stale ones listed by name and reason; p2_pick still
   on 12-14 with its fresh variants. Look locked (tag `twin-look-2026-12-09`): the default view is the same page with
   today's geometry; no option, panel or colour added; `test_perf.py` counters unchanged. Headless browsers through
   `browser_lock.py`, closed in a `finally`.

## Never
- Never re-solve a field whose part did not change; never relaunch a cached solve (Winder: one solve at a time).
- Never lower a limit, loosen a tolerance, a distance rule or a matching-point count, or keep a field on a mesh it was not
  mapped onto without its flag.
- No SolidWorks. Never delete: superseded files go to `_archive/` next to them.
- Do not touch `px2_twin/toy/` or the latch sim: TWIN-SEAR-1219 owns them (its trigger inertia reads `px2_2026-12-12` on
  purpose).

## Tests (run once at the end, one pytest at a time)
`tests/test_line_endings.py tests/test_fe_export.py tests/test_fe_pick.py tests/test_fe_dmesh.py tests/test_fe_trig.py
tests/test_cad_stale.py px2_twin/web/3d/test_view_mesh.py`, and `tests/test_fe_move.py` if a pin there moved.

Handoff: `docs/handoffs/TWIN-MESH-1220.md`, one plain line first, the class table, the old -> new table, the temporary
measures (if any) with their owner, and `## Decisions`.

## Coordinator note (12-20 ~11:45, second audit: cad_stale after SEAR-BACKER's saves)
- Step "`python -m px2_twin.cad_stale` exits 0" can no longer hold, and not because of this task: SEAR-BACKER saved
  SliderBody_MidPlateV2, MirrorSliderBody_MidPlateV2 (10:15), StopBlock98A (10:17), SearSpringSpacerA and B (10:46) in
  Gabriel's CAD, so on main `cad_stale` (11:07) lists `data/meshes/px2_2026-12-20`, `data/cad_sync/reference.json` and
  the 12-19 trigger-zone envelope as stale and exits 1; after SEAR-BACKER merges it also lists its two open refusals
  (`2026-12-20_searbacker`, `_searbacker2`). No test checks this (`tests/test_cad_stale.py` runs on temporary CAD folders;
  its one real-manifest test checks row shape only), and the merge does not run it.
- Done means here: no stale row caused by this task. Run `cad_stale` again at the end and put its output in the
  handoff: every stale row and open refusal it lists comes from SEAR-BACKER's 12-20 10:15-10:46 saves, owner
  CAD-RESYNC-1220 (the next phase builds the next mesh set). Replace the handoff's earlier "exit 0" line with that.
- Do not pin `data/meshes/px2_2026-12-20` or any other row to make it read clean: the set really is behind the CAD,
  and a pin could not make the command exit 0 anyway (the guard reference row and the refusals stay).
