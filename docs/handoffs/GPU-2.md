# GPU-2: multi-load FE fields shown live and judged on their true peak

## Plain summary (for Gabriel)
- A part pushed by several forces whose ratio changes (a cam: string and cable) now gets its live "how close to
  yield" number from the exact peak of the combined stress, at every timeline sample, instead of "reference peak x
  the largest load ratio" (which is only right when the ratio has not moved). The past-yield warning uses that number.
- The 3D view draws such a part live: the graphics card mixes the stored stress of each load with the server's
  weights every frame. Changing the ratio changes the picture, not just its brightness.
- No real multi-load field exists yet (FE-CAM's successor will make the first one). Everything here was checked on
  generated test fields and on a real cached solve (MidPlateV2) split into two half loads.

## What a multi-load field must contain to work (for FE-CAM's successor)
Export with `tools.fe.twin.map_to_twin(..., scaling={"mode": "superposition", "valid_u_max": 1.0, "basis": [...]})`:
- one basis entry per load: `{"channel": <twin load key, e.g. "Tp_N">, "ref_load_N": <load that basis was solved at>,
  "fe_key": <that basis's solve>, "signed": true only if the load really reverses in the twin and the solve covers it,
  "ref_weight": <weight of that basis in the reference field, default 1>}`;
- the main `result` passed to `map_to_twin` is the reference field: `sum ref_weight_k * basis_k`. The export refuses
  (self-check) when it is not, within 0.5 %;
- the exporter then writes `<case>_basis_<k>.stress.f16` (+ `.dmesh.stress.f16` with a display mesh), 6 float16 per
  vertex in `tensor_order` `["xx","yy","zz","xy","yz","zx"]`, MPa, mirror shear signs applied, and
  `scaling.selfcheck` (`max_rel_err`, `pass`);
- at most 8 basis loads (`FE_KMAX`); held-face vertices to leave out of the peak may be listed as `held_vertices` /
  `dmesh_held_vertices` (index lists), `not_converged` is already honoured.

## What changed
- `px2_twin/twin/fe_fields.py`: `gram`, `peak_u` copied from `docs/fe/twin_gpu/fe_backend_reference.py`;
  `superposition_weights` (signed / unsigned, reversed loads listed), `superposition_entry`,
  `superposition_gram` (basis tensors loaded once, LRU 8, keyed by path/size/mtime + allowable + mask; display-mesh
  tensors when the field has a display mesh, else twin tensors), `_superposition_samples` (one `peak_u` call per field
  for all samples, result cached in the existing 16-entry LRU). `evaluate_field_scale` and `compute_fe_scales` use
  them; the `u_ref * max(weights)` shortcut is gone. Catalogue: `urls.basis`, `superposition_inv_allow`,
  `tensor_order`. Peak entry = the sample with the highest exact live peak.
- `tools/fe/twin.py` (metadata and tensors only): `tensor_order` / `tensor_units` on every field, `_mirror_tensor`
  applied to the twin-vertex tensors too (before: only the display-mesh ones, y only), basis nodes shifted by
  `translate_B` like the main solve, `superposition_selfcheck` run at export.
- `px2_twin/web/3d/fe_stress.js`: `basisTextureFromBits` (raw half-float bits copied, no conversion), `bindBasis`,
  `_basisRec` / `_attachBasis` (fetch basis files once per URL set and level, lite by Range prefix, keep the tensors
  of 256 evenly spaced vertices), `paint()` mode 2 with the server's `weights` and `u_peak_live`; GPU-1's
  superposition guard in `scaleFor()` removed. "Baked (1.0x)" stays mode 1 with `.u.f16`.
- `px2_twin/web/3d/ws_v/a/fe_check.js`: section 10 `superpositionChecks` (below); the 6c guard now expects the
  "basis tensors not loaded" text.
- Tests: `tests/test_fe_superposition.py` (new, 8 tests), `tests/test_fe_live.py::test_multi_load_compact_answer_same_numbers`.
- `docs/fe/CALCULIX.md`: "Multi-load fields" section (signed flag, tensor order, self-check, live peak, compact answer).

## Checks (numbers)
Backend (`tests/test_fe_superposition.py`, generated fields = synthetic test data unless said):
- `peak_u` vs brute-force numpy peak, two bases x 2,000 vertices, 50 random weight pairs in [-0.3, 1.6]:
  max abs error 9.7e-8 (limit 1e-5). End to end through `evaluate_field_scale` (rounded to 4 decimals): within 6e-5.
- Ratio change moves the peak: weights (1, 0.1) peak at vertex 11, (0.1, 1) at vertex 1500.
- Signed basis keeps a negative weight (-0.5) and the peak follows it; a negative load on an unsigned basis:
  `ratio_drift`, "load direction reversed: field not valid for this sample".
- v1.1 field without tensor files: answers `not_scalable`, "multi-load field without basis tensors: shown at its baked load".
- One `peak_u` call (41 rows) for 41 samples; second request of the same setting: zero calls. Compact block expands
  to identical JSON. Real timeline (`test_fe_live`, p2_pick 250 gr): compact `/api/fe_fields/scale` expands to the
  default answer; `weights` and `u_peak_live` are columns.
- Real cached solve 0be9d9e03202f3f8 (MidPlateV2, simulated) exported as two half bases: self-check max error
  0.092 % on 44,650 display-mesh nodes, 0.051 % on 3,018 twin vertices (limit 0.5 %); live peak at the reference
  weights 0.5558 vs highest kept exported u 0.5557.
- Wrong component grouping and a mirror on one basis only: both refused by the self-check.
- Timing (shared PC under load, measured): K = 2, 39,768 vertices, 241 samples: gram 26 ms once, peak_u 156 ms;
  K = 3: 51 ms, 449 ms (the reference's 81 ms was on an idle PC).

Viewer (`?fecheck=1`, headless Edge SwiftShader): section 10 of `fe_check.js` (`res.superposition`), on the mid plate's
drawn display mesh (14,690 vertices), three generated basis sets (synthetic test data) whose reference combination is
the plate's `.u.f16` x 455, loaded through the page's own loader from blob: URLs:
- GPU `u` vs the CPU reference `vM(sum w_k s_k) / 455` at every vertex: reference weights (1, 1, 1) 1.49e-7,
  changed ratio (1.4, 0.5, 1.0) 1.49e-7, a zero weight (1.2, 0, 0.8) 1.64e-7 (limit 2e-3); all drawn in mode 2,
  14,690 / 14,690 points. Reference combination vs `.u.f16`: 2.2e-4 (limit 2e-3).
- A changed ratio changes the picture: probe vertices 0 and 114 swap order (u 0.0108 < 0.0413 at the reference,
  0.1681 > 0.0155 at the changed ratio).
- "Baked (1.0x)": mode 1, vs `.u.f16` 1.19e-7.
- 60 sample steps with new weights each: 0 bufferData, 0 bufferSubData, 0 texImage2D, 0 texSubImage2D,
  0 texStorage2D, 0 compileShader (the basis texture goes to the card when the field is first shown).
- Programs (second run, measured from `renderer.info.programs` cache keys): mode 1 = 4, mode 2 = 2; a multi-load part draws with 2 looks x 2 modes = 4. The page total of
  mode 1 + 2 programs is 6, because FE-DMESH's flat display meshes already give mode 1 four variants (2 looks x
  smooth twin parts / flat display meshes); see decision 10.
- Old guard 6c (multi-load summary without a basis): drawn baked, scale 1, peak diff 1.5e-8, reason "multi-load field:
  basis tensors not loaded, shown at its baked load". Every other GPU-1 / FE-DMESH / FE-LIVE flag stays true.
- The whole page check still reports `pass: false` because of `moving.hot_spot_ok` (frame 107: hot spot 1.18 mm from
  the pin, station 0.95 mm), which is red on main too (FE-MOVE2 handoff, `run2_state/MAIN_RED.md`, FIX-FETEX); GPU-2
  does not touch moving fields.
- Second full run (same code plus the program-count split): `superposition_ok` true with the same numbers; `fe_live_ok`
  false there only through `fallback_ok` (FE-LIVE's simulated old server: 0 fallback calls within its 2 s wait while
  the PC was loaded; true in the first run). GPU-2 changes no part of that path for the real fields (none is multi-load).
- Timing: on the shared PC (merge suite and other agents running) the page took 393 s to boot, so the test's 600 s
  wait ran out before the check finished; my own driver (`scratch/drive_fecheck.py`, 1,100 s wait) got the result.
- Session 2 (12-10, after rebasing on main with FIX-FETEX and FIX-PERF): backend targeted tests pass
  (`test_line_endings`, `test_effort_timeline`, `test_fe_superposition`, `test_fe_live`, exit 0); 14 of 15
  `test_fe_tex.py` tests pass. The browser self-test timed out twice on harness waits, with CPU at 52-70 % and 43-44
  python processes from other sessions: once on the 180 s warm-up `/api/twin/timeline` request (before the browser
  started), once on the 600 s page wait. Measured on this branch in-process: the same warm-up timeline takes 67 s
  cold (of which `compute_fe_scales` 11 s, disk cold) and `compute_fe_scales` alone 0.8-1.6 s warm, with no
  multi-load field on disk, so GPU-2's backend path costs nothing for the real fields; section 10 runs last and is
  a few hundred ms of CPU work on 14,690 vertices.
- Session 2 driver run (`scratch/drive_fecheck.py`, same load): page ready 34 s, but sections 1-8 reach 645 s
  (section 2 FE on + compile 163 s, 3 67 s, 8c-8e 238 s), section 9 177 s, section 10 (GPU-2) starts at 822 s and
  ends ~3 s later. So the 600 s wait runs out before GPU-2's section begins; nothing GPU-2 adds can move that.
  Section 10: `superposition.pass` true, same numbers as above (1.49e-7 / 1.49e-7 / 1.64e-7, vs `.u.f16` 2.22e-4,
  swap 0/114, baked 1.19e-7, 0 uploads, mode-2 programs 2, per part 4). `guards_ok`, `fe_live_ok`, `moving_ok`
  (hot spot under FIX-FETEX's 2.5 mm) true; `pass` false only through `dmesh.sample_step_ratio` 1.215 (limit 1.15),
  a timing ratio of display-mesh vs twin sample steps that both go through the same `paint()` path (1.116-1.145 in
  FIX-FETEX's quieter runs, true in session 1's runs here). The browser test needs a quieter PC to pass its wait.

- Session 3 (12-10 13:22-13:45, branch unchanged, main not moved since session 2): backend targeted tests pass again
  (`test_line_endings`, `test_effort_timeline`, `test_fe_superposition`, `test_fe_live`, exit 0). The browser
  self-test timed out a third time on the 600 s page wait (CPU 91-100 %, 34-36 python processes from other sessions,
  measured). `run2_state/MAIN_RED.md` (08:03 today) lists `test_fe_tex.py` red on main as well, so the wait failure
  is not this branch's: GPU-2 code runs only in section 10 (~3 s) and in no path of the real fields (none is
  multi-load). The test needs a quieter PC; section 10's numbers above come from the 1,100 s driver run.
- Session 4 (12-11 01:11-02:20): main merged in (BROWSER-LOCK, TWIN-FIX3; no conflict, no GPU-2 code changed).
  Backend targeted tests pass (`test_line_endings`, `test_effort_timeline`, `test_fe_superposition`, `test_fe_live`,
  exit 0). `test_fe_tex.py`: 14 non-browser tests pass; the browser self-test failed twice in its server warm-up
  (`p2_sized did not warm`, 600 s), because TWIN-FIX3 made `p2_sized` the default build and its first cold build took
  360 s on this PC (measured, `scratch/warm.py`: p2_sized ready 420 s, p2_pick 445 s) where its own message expects
  ~70 s. Once that build's disk cache existed, `test_fe_tex.py -k browser_selftest` **passed** (1 passed, 10 min 16 s,
  exit 0) with no wait or threshold changed.
- Session 5 (12-11 03:04-): the merge gate failed again on `p2_sized did not warm` (conftest's 600 s warm-up, before
  any browser or GPU-2 code runs). Measured cold `run_build("p2_sized")` in an empty `PX2_TWIN_CACHE_DIR` on a quiet
  PC (CPU 14 %): 530.6 s under cProfile, of which `string_handover.table` 369 s (`handover_window` 253 s, `sweep`
  116 s), all in `draw_force` `fsolve` (402 s), `shot_dynamics` 68 s, `latch_contact` 42 s. No GPU-2 file is on that
  path (`fe_fields` is not called by `run_build`). So every merge of a task that runs the `web/3d` browser tests
  cold-builds `p2_sized` (the default since TWIN-FIX3, hand-over table since STR-HAND) against a 600 s limit, and
  fails whenever the PC is loaded. Not changed here (a harness wait and the build's speed belong to main; rule 6).
  Main (PERF-2) merged in, no conflict. `git diff main -- px2_twin/twin/build.py px2_twin/twin/service.py
  px2_twin/sims px2_twin/core` is empty: the build is main's code. Merge-like rerun (fresh `PX2_TWIN_CACHE_DIR`,
  targeted files + `test_fe_live`, 03:15-03:40): every test before the browser self-test passed (18), then its
  fixture failed `p2_sized did not warm` after 601.95 s (measured); `p2_sized` had only its `.claim` in the cache.
  So `test_fe_tex.py` cannot pass from a cold cache on this PC on main either, until the hand-over table is cached
  or computed faster, or the fixture waits longer for a cold default build (coordinator's call, as on 12-09). With a
  warm cache the self-test passed (session 4).
- Session 6 (12-11 04:04-): main (GPU-3: held-face fade, band-edge smoothing, legend-true colours) merged in. Two
  conflicts, both sides kept: `fe_stress.js` sets GPU-3's uniforms (`uFeHeldDim`, `uFeEdgeAA`, `uFeTrue`) on every
  material and keeps GPU-2's mode-2 branch (`uFeScale` 1.0 for a multi-load field, basis bound, weights set);
  `fe_check.js` keeps both check functions, GPU-2's `superpositionChecks` as section 10 and GPU-3's `gpu3Checks` as
  section 11, both required by `res.pass`. GPU-3's options are off by default, so the program counts GPU-2 checks
  (`px2-fe-[12]` cache keys) are unchanged; with an option on the key gains `-e`/`-t` and still matches.
  Targeted files: 31 passed; the browser self-test's fixture failed `p2_sized did not warm` once more (cold build of
  main's code, 600 s wait; the build finished at 04:53, just after). Rerun on that warm cache:
  `test_fe_tex.py -k browser_selftest` **passed** (1 passed, 874 s, exit 0), `superposition_ok` and `gpu3_ok` both true.

## Decisions
1. **Field without basis tensors (v1.1) answers `not_scalable`, shown baked, instead of the old u_ref x max weight.**
   Alternatives: keep the shortcut for those files (the spec's "answers as before"); refuse the field. Why: the
   acceptance removes the shortcut, no such field exists on disk (`git grep superposition data/fe_fields` is empty),
   and the answer keeps every old key (`scale`, `weights`, `u_peak_live`, `status`, `reason`), so old readers still load it.
2. **Reversed load on an unsigned basis: `u_peak_live: null`, past-yield not judged.** Alternatives: report the peak
   with magnitudes. Why: the field is not valid for that sample; a number would look trustworthy. Past-yield wins over
   ratio_drift only when a peak exists (same order as linear fields otherwise).
3. **`no_load` sends the reference weights** (each `ref_weight`, default 1) instead of `[1, 0, ...]`, so a mode-2 draw at
   that sample shows the reference field (equal to `.u.f16`), consistent with `u_peak_live = u_ref`.
4. **Reference combination = `sum ref_weight_k * basis_k`, `ref_weight` default 1** (new optional key). The spec names
   "the reference combination" without defining it; this is the natural meaning when each basis is solved at its
   `ref_load_N` and the reference solve carries all loads.
5. **Self-check tolerance relative to `max(vm, 1 % of the field's largest vm)`; twin vertices checked against vM of the
   main solve's tensors interpolated the same way.** Alternatives: plain relative error against `.vm.f16` at every
   vertex. Why: float16 tensors carry ~5e-4 relative error per component, which a near-zero vm cannot resolve; and on
   twin vertices `.vm.f16` is interpolated nodal vM, not vM of interpolated tensors, so a plain comparison fails
   correct exports. On display-mesh nodes the check is against `.dmesh.vm.f16` itself (node values, exact).
6. **Mirror signs fixed on the twin-vertex tensors (and z mirrors), basis nodes shifted by `translate_B`.** Before, only
   the display-mesh tensors were flipped, for y only, and translated parts interpolated basis stress off the part.
   A mirror on all bases keeps vM, so the self-check cannot see it; the sign matters once a signed basis reverses.
7. **Outline contrast of a mode-2 part from the baked histogram stretched to the server's `u_peak_live`** instead of
   the spec's `lumFromProbes` (vM of the 256 probe tensors in page code). Why: the page must compute no stress
   (GPU-1's static check forbids it); the outline is cosmetic. The 256 probe tensors are still kept (tests).
8. **While a multi-load field's basis loads, the part shows the baked field at 1.0x with "basis tensors not loaded,
   shown at its baked load"** rather than the server's live status next to a baked picture.
9. **`scale` of a multi-load answer is the largest |weight|** (documented "not a peak factor"); the page never uses it
   for a multi-load field (mode 2 uses `weights`, mode 1 draws it at 1.0x).
10. **"At most 4 FE shader programs" read per part: mode 2 adds at most 2 (one per look), so a multi-load part uses
    2 looks x 2 modes = 4.** The page total of mode 1 + 2 programs is 6, because FE-DMESH draws display meshes flat
    and twin parts smooth (two mode-1 variants per look). The spec's "<= 4 in total" predates that split; merging the
    variants would change FE-DMESH's shading, outside this task. GPU-MOVE's moving check already counts 5 the same way.
