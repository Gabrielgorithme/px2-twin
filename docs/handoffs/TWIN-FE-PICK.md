p2_pick showed no FE colours because LIMB-TWIN mapped all 91 fields onto p2_sized's mesh set (px2_2026-12-17) only; p2_pick (drawn on px2_2026-12-14) now reads its own mapping, the exports made on 12-14, so all 91 fields show on p2_pick again and none is stale, while p2_sized is unchanged.

# TWIN-FE-PICK: FE fields show on the p2_pick build again

## What was wrong (reproduced on main f7a95b90)

- `discover_fe_fields(build="p2_pick")`: 91 of 91 fields `stale: True` (glb hash of 12-17 against p2_pick's 12-14
  mesh). `build="p2_sized"`: 0 stale. So 91 fields were stale on p2_pick and fresh on p2_sized.
- The viewer skips stale fields, so test_perf's feActive on SliderBody_MidPlateV2#1 and test_fe_tex's browser self-test
  (MidPlateV2 display mesh, moving loads, cams, mirror) had nothing to paint on p2_pick.

## What changed

- **Option (b): each mesh set has its own field mapping.** `tools/fe/meshset_fields.py` writes, next to each field,
  the export that `export_all` made ON px2_2026-12-14: `data/fe_fields/<part>/px2_2026-12-14/<case>.json` plus every
  per-part file it names. Source: commit c3d7971e (main just before the LIMB-TWIN merge, the last state where the
  export targeted 12-14; audited and passing on main 12-15 to 12-18). The tool refuses any field whose meta, or display
  mesh, is not stamped with the current 12-14 px2.glb SHA-256 (c1e010cb11e4…): 91 written, 0 refused. The moving
  textures those fields use (mv_cd76ecc1af68, mv_05d340289e8b, …) are still in the tree, checked, not copied.
  Git storage: the 311 files are blobs already in history (zero new blobs except the 91 metas, which gain two keys).
- `px2_twin/twin/fe_fields.py`: `discover_fe_fields` serves a field from `<part>/<active mesh set>/` when the main
  field is stale on the active set AND the variant carries that set's current glb hash (`mesh_set_variant`). Its URLs
  point into that folder; the summary gets `meta_rel` and `mesh_set_variant` (source). `compute_fe_scales` reads the
  variant meta through `meta_rel`. The FE catalogue signatures (`fe_fields_signature`, server `_fe_files_signature`)
  include the variant folders.
- **p2_sized unchanged:** its `/api/fe_fields` answer is byte-identical to the HEAD code's (JSON compared, 1 294 417
  bytes, both for build=p2_sized and no build).

## Stale-field list, p2_pick vs p2_sized

| | p2_pick stale | p2_sized stale |
|---|---|---|
| before (main f7a95b90) | 91 / 91 | 0 / 91 |
| after | 0 / 91 | 0 / 91 |

**Fields that legitimately differ between the two builds (33 of 91 show another study on p2_pick; reason: p2_pick's
12-14 mesh holds the earlier part, or p2_pick runs the rigid limb root):**

| Field(s) | p2_pick (12-14) | p2_sized (12-17) | Why they differ |
|---|---|---|---|
| 25mm_Limb ×4: brace, dry_fire, latched E35/E40, shot_peak (20) | 12-09 rigid-clamp FE-LIMB (35ca6f13, 9eda061a, 01135e8d, 853f550b, b92614e2), caveat "stress model from before your 12-14 edit" kept | crown + TPU re-solve on the 12-17 limb (79907078 …) | p2_pick runs the rigid root (LIMB-TWIN decision 10) on the 12-14 limb |
| EccentricBush ×2 | 3ff12e6e (D6.5 bush) | 18938a2e (D6.0) | TRIG-STOCK bush change is in 12-17 only |
| SliderBody_MidPlateV2 + mirror | FE-MOVE2 b7aa265e (12-07 plates) | 37470a4b (12-17 plates) | STOPS-CAD / TRIG-STOCK holes are in 12-17 only (volume 12 691.3 vs 12 699.1 mm³) |
| SliderBody_OutPlateV2 + mirror: latched, moving (4) | e6f80d90, 02c10a05 | aa3c84f4, 384dd522 | PLATE-FIX plate in 12-17 only (7 858.3 vs 7 870.0 mm³) |
| SliderBody_MidPlate2 ×2 | 73f635ec | 39e2c89b | PLATE-FIX plate (8 115.9 vs 8 129.1 mm³) |
| Tensioner ×3 | 8ce0ce4f, e1b4d0d0, 727a516f | d57d0e71, 8c8c95f4, e2fa1165 | T6 wing in 12-17 only (15 598 vs 19 775 mm³) |

One more differs by tag only: **Sear** shows the same study (5a451636) on both; on 12-14 it is the sear FE-TRIG solved,
so it carries no tag there; p2_sized keeps "made on the earlier sear". The other 57 are the same study on both builds,
each mapped onto its own build's mesh.

## Decisions

1. **Option (b), not (a).** (a) needs p2_pick's limb on the 12-17 part map, whose single limb-tip frame is TipGrip's
   (axle 10 mm from s 212); rigid p2_pick's is axle 40 mm from s 182, so the tip clamps and axle pin would sit 30 mm off
   the cam and break `test_cycle_contract`'s tip-frame rule, or p2_pick would have to leave the rigid root that pins it
   to strbal (`test_pick_differs_from_strbal_only_in_the_shot`, `test_reproduces_str03`). LIMB-TWIN decision 15's
   reason still holds (12-14 limb 1 117 vertices, 12-17 limb 1 970, reshaped). Nothing in cycle, part map or physics
   changed here.
2. **The 12-14 mapping is the exporter's own 12-14 export (git c3d7971e), not a new rigid re-placement of today's
   12-17 fields.** The spec suggested re-placing the 12-17 fields onto 12-14 with LIMB-TWIN's per-part fits. Measured
   here: no FE part has the same tessellation in the two GLBs (vertex and face counts or order differ for all 43), so
   a field cannot be reused vertex by vertex; it must be re-mapped. The c3d7971e files ARE that mapping onto 12-14,
   made by `export_all` with its checks and run by main's tests for four days, and for the 33 fields above they hold
   the study solved on the very part the 12-14 mesh shows (and the rigid-root limb p2_pick runs), which a re-placed
   12-17 field would not. Alternative kept open: rerun `export_all` with `mesh_set_info("px2_2026-12-14")` for the
   58 unchanged studies; same studies, same mesh, and it would need the old studies registered again for the 33.
3. **A variant keeps the accuracy tag its study had at c3d7971e** (written into the variant meta) and never inherits
   today's registry tag, which describes today's study on the 12-17 part (e.g. the sear's "made on the earlier sear").
   The limbs' 12-14 caveat and MidPlateV2's b7aa265e slow-slide tag come back with their fields.
4. **Variants live in `<part>/<mesh set>/`**: the main discovery globs `<part>/*.json` only, so nothing else sees them;
   the public path guard already allows that depth and still refuses `_` folders. A variant is used only when its glb
   hash equals the active set's, so a later 12-14 GLB change makes it stale again rather than wrong.
5. No test edited, no threshold changed, build not switched. New test: `tests/test_fe_pick.py`.
6. **The self-test's moving-bytes lookup reads the viewer's own key (session 2).** The only real failure left on warm
   caches was `moving.lite_ok` with `moving_lite_ratio` 0: the self-check section 9f found no moving file set at all.
   Cause, in main's viewer code and not in the field: LIMB-TWIN (58de2143) put `coarse2` into `fe_stress.js`'s
   moving-texture cache key, and fe_check.js 9f still built the old key without it, so the lookup missed on every build
   (p2_sized's split coarse files included). Fix: one function `mvSetKey(urls)` in `fe_stress.js`, used by the cache
   and, through `fe.mvSetKey`, by 9f. The coarse2 slot is written only when the coarse texture is split, so an unsplit
   set (p2_pick's 12-14 MidPlateV2) keeps its pre-LIMB-TWIN key. Alternatives: patch only the 9f string (two places
   that can drift apart again), or only the cache key (fixes p2_pick, leaves p2_sized's lookup broken). No assertion,
   threshold or ratio in the check changed: it now measures the bytes it was written to measure.

7. **Session 3 (merge failure 12-19 07:24, `p2_sized did not warm` twice): a cold cache, not the field code.** Any
   .py edit under `px2_twin/{core,twin,sims,effort}` changes `build._code_fingerprint`, so the merged tree's builds have
   a key no cache holds (main + this branch: p2_sized `65625bab19792b8428b3d866`, p2_pick `993d13eb8b5d61b136055c30`;
   main alone: `52a2cdfbd47a883ceab60efd`, `635bd87be3b0f995dd0880f3`, pre-warmed by the orchestrator in
   `run2_state/twin_build_cache`). The targeted run at merge reads `wt2/merge/scratch/twin_cache`
   (`targeted_shared_builds` off, no pre-warm for targeted runs); its p2_pick got built there (07:11) but a cold
   p2_sized takes about 1100 s to 3400 s against the fixture's 600 s (`WARM_TIMEOUT_S`), and the killed server keeps
   nothing. Known gap, logged by eight tasks in `run2_state/IDEAS.md` since 12-15. The variant lookup has to live in
   `discover_fe_fields` (acceptance line 3), so the key cannot stay main's. Chosen: merge main into this branch
   (0f47cb3b, no conflict; the tree is now the one the orchestrator tests), build p2_sized for key 65625bab once
   (`python -m px2_twin.twin.build p2_sized`), and copy that content-addressed entry (the build JSON and its ring
   table, same bytes the server would compute) into `wt2/merge/scratch/twin_cache`, beside the p2_pick entry the
   merge run made itself. No test, threshold, wait, fixture or orchestrator file changed. Alternatives: move the
   lookup outside `px2_twin/twin` (impossible without editing `fe_fields.py`, which is fingerprinted); a monkeypatch
   from `px2_twin/api` (hides the change from the function the acceptance names); hand in ready unchanged (fails a
   third time the same way). Limit: if main merges another .py change under those four folders first, the key moves
   again and the merge run needs the cold build again.

8. **Session 4 (merge conflict with main 2a9b9a16, TWIN-FE-CACHE): kept both sides in `_fe_files_signature`.**
   Main made the 10 s memo key start with the resolved fields and meshes folders (a folder switch re-reads at once);
   this branch added the `*/px2_*/*` glob so a re-exported mesh-set variant file changes the key. The merged function
   uses main's folder-keyed memo and `fe_dir`/`mesh_dir` names with this branch's extra glob. Alternatives: take main's
   side (variant files would not invalidate the FE scale cache) or ours (loses TWIN-FE-CACHE's real server fix).
   Main's merge touched no .py under `px2_twin/{core,twin,sims,effort}`, so the build keys stay those of decision 7
   (p2_sized `65625bab…`, p2_pick `993d13eb…`), both already warm in `wt2/merge/scratch/twin_cache`.

## Rebuild

    python -m tools.fe.meshset_fields --rev c3d7971e --mesh-set px2_2026-12-14 [--check]

## Files

- `tools/fe/meshset_fields.py` (new), `px2_twin/twin/fe_fields.py`, `px2_twin/api/server.py` (signature glob)
- `data/fe_fields/*/px2_2026-12-14/` (91 fields, 311 files)
- `tests/test_fe_pick.py` (new)

## Tests (session 1, 12-19)

- Passed: `tests/test_cad_sync.py` 23; `tests/test_cycle_contract.py` + `tests/test_line_endings.py` +
  `tests/test_fe_pick.py` 40 passed, 1 skipped (test_cycle_contract l.864, the TWIN-5 sim-version skip, as on main);
  `px2_twin/web/3d/test_fe_tex.py` 16 of 17 (every test but the browser self-test); `px2_twin/web/3d/test_perf.py`
  5 of 6 (every test but the harness).
- The two browser tests errored in the shared `twin_server` fixture, before any page: `p2_sized did not warm` (600 s).
  Cause: this branch edits `px2_twin/twin/fe_fields.py`, and `build._code_fingerprint` hashes every .py under
  `px2_twin/twin`, so every build and toy pack is cold on the branch (p2_pick's cold build took about 30 min, finished
  02:14). p2_sized was then built directly (`python -m px2_twin.twin.build p2_sized`: 49 PASS / 3 WARN / 0 FAIL, as
  LIMB-TWIN) and its toy packs baked in the next fixture run.

- **Third run, warm caches (03:06-03:52): the browser self-test reached the page on p2_pick and FAILED**, 1 902 s.
  False flags: `moving.lite_ok` (moving_lite_ratio 0: the lite moving read of MidPlateV2 gave nothing),
  `moving.pass`, `moving_ok`, `baked_peak_vertex.on_drawn_vertex`, `pass`, and `dmesh.legacy_fallback_flat_shading`,
  `gpu3.defaults_off.fade/edge/legend_true`, which may be informational (check them against a main run on p2_sized
  before treating them as failures). frame_ratio 1.015 passed. Full output: `scratch/fepick/fe_tex3.log`. test_perf's
  harness was not rerun on warm caches (stopped for time).

## Tests (session 2, 12-19)

- Session 2 ran in worktree w3; session 1's warm caches were in w2 (`scratch/twin_cache`, p2_pick 59e29f45…,
  p2_sized 9becf1a4… and its toy packs, `answers/`, `toy_shot/`), copied into w3's scratch (code under
  `px2_twin/twin` unchanged, so the same keys). A first run before the copy errored in the fixture (`p2_sized did not
  warm`, 600 s), before any page.
- `test_fe_tex.py::test_fe_tex_browser_selftest` on p2_pick after the mvSetKey fix: **passed**, 1 280 s.
  `moving_lite_ratio` 0.2505 (limit 0.30; was 0 because the lookup missed). Flags still false, none part of `pass`
  or asserted by the test: `baked_peak_vertex.on_drawn_vertex` (peak on a C3D10 mid-side node, checked on the full
  level, FE-EXPORT decision 11), `dmesh.legacy_fallback_flat_shading`, `gpu3.defaults_off.fade/edge/legend_true`.
  Log: `scratch/fepick/fe_tex5.log`.
- `test_perf.py::test_perf_harness_desktop_and_phone` on p2_pick: **passed**, 1 834 s (`scratch/fepick/perf5.log`).
- Rest of the targeted list, one pytest at a time: `tests/test_line_endings.py` 4 passed; `tests/test_cycle_contract.py`
  34 passed, 1 skipped (l.864 TWIN-5 sim-version skip, as on main); `tests/test_fe_pick.py` 2 passed;
  `tests/test_cad_sync.py` 23 passed; `test_perf.py` (harness deselected, passed alone above) 5 passed;
  `test_fe_tex.py` (self-test deselected, passed alone above): 16 passed.

## Tests (session 3, 12-19, on the merged tree: main 683f3a16 merged in as 0f47cb3b)

- p2_sized cold build for key 65625bab: 49 PASS / 3 WARN / 0 FAIL (as LIMB-TWIN), 26 min (07:29-07:55), copied into
  `wt2/merge/scratch/twin_cache` with its ring table and the toy packs the fixture bakes (cocking, lever, latch,
  trigger, trigger_loads), SHA-256 of the build JSON equal in both places (1e5e2ca6…).
- `test_fe_tex.py::test_fe_tex_browser_selftest` on p2_pick: **passed** (08:00-08:35, the toy packs baked during it;
  `scratch/fepick/fe_tex6.log`).
- `test_perf.py::test_perf_harness_desktop_and_phone` on p2_pick: **passed**, 6 min on warm caches
  (`scratch/fepick/perf6.log`).
- `tests/test_line_endings.py` 4 passed; `tests/test_fe_pick.py` 2 passed; `tests/test_cad_sync.py` 23 passed;
  `tests/test_cycle_contract.py` 34 passed, 1 skipped (l.864 TWIN-5 sim-version skip, as on main), 515 s;
  `test_perf.py` (harness deselected, passed alone above) 5 passed; `test_fe_tex.py` (self-test deselected,
  passed alone above) 16 passed, 870 s.

## Tests (session 4, 12-19, on the merged tree: main 2a9b9a16 merged in as b795dc3a)

- A first try ran the three browser files at once on a worktree cache without p2_sized `65625bab…`: all errored in
  the `twin_server` fixture (warm timeout), before any page. Not a finding. p2_sized's entry was then copied from
  `wt2/merge/scratch/twin_cache` (same content-addressed bytes) and the files rerun one at a time:
- `ws_v/a/test_va_black.py` 4 passed (3.5 min); `test_fe_tex.py` 17 passed (25.7 min); `test_perf.py` 6 passed
  (6.2 min). Logs: `scratch/fepick/s4_*.log`.
- `tests/test_line_endings.py tests/test_cad_sync.py tests/test_cycle_contract.py`: 61 passed, 1 skipped (the TWIN-5
  sim-version skip, as on main). `tests/test_twin_api.py -k fe` 5 passed (server change).

## Next steps

None for this task: both browser tests pass on p2_pick on the merged tree with no test, threshold or build change. If
main merges another .py change under `px2_twin/{core,twin,sims,effort}` before this branch, the merged key moves and
the merge run needs a cold p2_sized again: rebuild with `python -m px2_twin.twin.build p2_sized` on the merged tree.
