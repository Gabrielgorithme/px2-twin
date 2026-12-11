# GPU-3: FE picture polish (held faces faded, smooth band edges, legend-true option)

## How to switch each one
All three are options, **off by default**, so with every option off the twin looks as it does at tag
`twin-look-2026-12-09` (Gabriel 12-09, look lock). Options added: Fade support artefacts, Smooth band edges,
Legend-true colours (More menu, below Colour). New information stays in the existing panels' style (one muted legend
line, one "Held faces" box in the part panel, both only while the fade is on or a held region is shown).
- **Fade support artefacts** (default **off**, remembered in `px2.va.feheld`): More menu,
  row "Fade support artefacts" On / Off (`ws_v/a/va_look.js setFeHeld`). On: the FE model's held faces (exporter
  `bc_regions`) are mixed 70 % toward grey (`uFeHeldDim` 0.7); off: full colour (0). Never hidden: the values stay, the
  part panel lists each region by name (`Held faces ...`, with part max vs governing), and the legend gets one muted
  line "faded: held faces (model artefact)" when a shown field has held regions and the fade is on. The legend's peak is
  still `governing_peak` (`uBaked = governing_peak.twin_u`).
- **Smooth band edges** (default **off**, remembered in `px2.va.feedge`): More menu, row "Smooth band edges"
  (`va_look.js setFeEdge` -> `FEStressView.setEdgeAA`), uniform `uFeEdgeAA` (1/0); always 0 on a `*check=1` page, even
  with the option on; only with the 12 bands on. Optional darker band-edge line: `uFeEdgeLine` (0 = off, the default; e.g. 0.35 darkens edges by 35 %), active only
  while the option is on: the edge code is compiled under `#define FE_EDGE`, set on the FE materials by the option
  (legend-true likewise under `FE_TRUE`), so with the options off the colour code is main's.
- **Legend-true colours** (default **off**, remembered in `px2.va.fetrue`): More menu, row "Legend-true colours".
  On: the FE colour is drawn unlit (`uFeTrue`, chunk `FE_TRUE_CHUNK` before `opaque_fragment`) and the FE materials get
  `toneMapped = false`, so a pixel is its legend swatch in both looks. A look choice for Gabriel: built, left off.
- Existing fields: `python -m tools.fe export-bc` added `bc_regions` to the exported JSONs from the cached solves
  (59 written, 9 unchanged = no held face on that part's body, 0 refused; 1 min 38 s). New exports get them from
  `map_to_twin`. Format in `docs/fe/CALCULIX.md`.

## Merge with main (12-09 20:13)
- Main re-exported ten of the fields (new MID-BR solve `0be9d9e03202f3f8`, new display mesh) and turned the
  not-converged mark from magenta to dark grey `#3a3a3a`. Resolved: main's field JSONs taken as they are, then
  `python -m tools.fe export-bc` re-run (28 written, 42 unchanged, 0 refused, 4 min 11 s); `export_bc` now applies an
  entry's `translate_B` (main's FE-EXPORT addition) as `map_to_twin` does. The held-face code is unchanged; flag 1
  wins over flag 2 and draws `NOT_CONVERGED_COLOUR`, whatever its value.
- Demo study after the merge (simulated model, measured from the exported JSON): held node set FIX0, dofs xyz, 496
  nodes; display mesh 496 held vertices; twin (3 018 vertices) 104 held vertices; part max 252.9 MPa on the held face
  vs governing 115.26 MPa. The numbers below are the pre-merge solve's.
- Second merge (12-10 12:50, main 676554cc: FIX-FETEX, FIX-PERF, FE-MOVE2, FE-WTAIL). FIX-FETEX fixed the two base
  checks that failed on main and on this branch (`moving.hot_spot_ok`, tolerance 0.95 -> 2.5 mm under DESIGN_LOCK
  section 5; `fe_live` path). Three field JSONs conflicted: main's taken, then `export-bc` re-run: 6 written
  (both MID-BR plates, RiserLeft/RiserRight dry fire, RiserRight latched and shot after main's own RiserRight solve),
  66 unchanged, 0 refused, 3 min 40 s. Diff checked: only `bc_regions` / `dmesh_bc_regions` keys differ from main.

## Checks (numbers)
Exporter, demo study MID-BR pick (fe_key `a1c13faeb28921f8`, `SliderBody_MidPlateV2#1`), from its deck
`midbr_asdrawn_m130p14.inp` (87 148 nodes = `fields.npz`):
- Held node set FIX0, dofs xyz, 416 nodes, all on the plate body; bounding box B x -229.888..-184.498, y 3.5..7.5,
  z 4.5..17.499 mm (simulated model, measured from the deck).
- Display mesh: 416 held vertices = the 416 nodes, same bounding box (exact).
- Twin (2 684 vertices): 90 held vertices, bounding box x -229.528..-184.498, y 3.5..7.5, z 4.544..17.456 mm (inside
  the node set's box), tolerance 0.161 mm (twice the median twin-to-FE distance).
- Mirror plate: the same counts. A field without `bc_regions` builds with no flag 2 (`legacy_no_flag2`).

Browser, self-check section 10 (`gpu3Checks`, run alone with `?fecheck=1&fegpu3only=1`, headless Edge SwiftShader,
12-09 19:00, all measured, pass true, no console error):
- Ramp probe flag 2 at u 0.2 / 0.5 / 0.8: fade on = expected faded colour, worst diff 0/255; fade off = plain colour,
  worst 1/255; flags 1 + 2 = the not-converged mark, diff 0. Mid plate: 144 flag-2 vertices (the lite display mesh's share of the 416),
  all listed in `dmesh_bc_regions`; the governing-peak vertex is not held; `uFeHeldDim` 0.7.
- A field without `bc_regions` builds with no flag 2. Legend line and part panel present; line gone with the fade off.
  Legend peak u 0.2374 = `governing_peak.twin_u` (part max 221.37 MPa on the held face vs governing 108.03 MPa).
- Edge smoothing (12 bands, 83.33 px per band): 8 pixels change, 0 further than 1 px from an edge, 0 outside the two
  band colours; smoothing off: 0 pixels off the legend; on the check page `uFeEdgeAA` = 0.
- Legend-true on, pixel at the projected governing-peak vertex vs swatch (0, 185, 255): engineering 0/255, realistic
  0/255 (off: 93 and 53/255, the lit look). Off -> on -> off: identical pixel hash of the view in both looks
  (engineering 83074033 = 83074033).
- 60 sample steps with legend-true and fade on: 0 compileShader, 0 texture uploads, bufferData 198 (<= the FE-off
  baseline of the same run); 2 programs compiled once on the switch.
- The full `test_fe_tex.py` browser test timed out twice on 12-09 (PC at 95 % CPU: first `p2_pick did not warm` in
  600 s, then the whole check past 600 s); the GPU-3 section alone took 521 s. Quick tests: 20 passed (1 700 s;
  `test_export_all` 1 292 s, of which about 100 s is the held-face pass, ~1.5 s per field).

## Decisions
- **Fade and edge smoothing off by default (12-09, supersedes "fade default on" of the acceptance line and "edge
  smoothing on by default" below).** Gabriel 12-09 ~21:45, relayed by the Run 3 coordinator: "Any visual change should
  be an option so we don't lose this"; the reference is tag `twin-look-2026-12-09`. His words are newer than the frozen
  acceptance, so they win (CLAUDE.md: newer decision wins). Both stay one click away and remembered; the check turns the
  fade on for section 10 and verifies the three defaults are off (`defaults_off_ok`). Alternative (keep the fade on)
  would change the FE picture at the tag.
- **bc_regions from the CalculiX deck, not from the case.** The result cache keeps the deck it ran (`<name>.inp`) with
  `*NSET, NSET=FIX<i>`; `case.json` exists only for background solves. Reading the deck is the solve's own node set,
  with no re-meshing. Alternative (rebuild the mesh and re-run `fix_nodes_or_fail` on the case's selectors) needs the
  case, which most cache folders do not keep.
- **Which fixes are "held":** a clamp (2-3 dofs, the solver's own `clamp_skip` rule in `api._peak`) or a cylindrical
  pin. A one-dof plane is a symmetry plane or a slide, not a support artefact, so it is not faded.
- **Separate `dmesh_bc_regions` key**, like `dmesh_not_converged`, rather than a second vertex list inside each entry:
  the viewer code path for display meshes already reads the `dmesh_` keys.
- **Existing fields patched in place (`export-bc`)** instead of `export-all --force`: only the JSON gains keys; no
  `.f16`, display mesh or moving file is rewritten. `_is_up_to_date` is unchanged, so `export-all` does not re-run.
- **Region names:** the fix's `label` when the case gave one, else `held face FIX<i>` (no study in the cache labels
  its fixes yet).
- **Edge smoothing, check flag** (superseded on the default, see first decision; it only touches pixels whose centre is within half a pixel of a band edge), off on
  any page whose query has a `...check` key (`fecheck`, `lookcheck`, `edgecheck`, ...), so every exact-pixel test reads
  hard edges. The spec's "check flag" taken as all of them, the safest reading.
- **Legend-true = unlit output plus toneMapped false** rather than "ambient only": ambient light times colour equals
  the swatch only when the ambient is exactly 1, which no look has. Replacing `outgoingLight` by the FE colour (plus the
  selection glow) is exact in both looks. `toneMapped` is part of three's program key, so switching compiles each FE
  material once on the switch; no compile and no upload per sample (counted over 60 steps).
- **Option shader code behind compile-time defines (continuation 6).** The edge-smoothing code (`fwidth`, a second
  LUT fetch) and the legend-true line are compiled only under `#define FE_EDGE` / `FE_TRUE`, which
  `setEdgeAA` / `setLegendTrue` (and new FE materials) set or clear (`setFeDefine`, keeps three's `STANDARD`;
  `customProgramCacheKey` carries `-e`/`-t`). With the options off the FE fragment code is main's text, so the
  default picture and its per-frame cost equal main's. Cost: one compile per FE material on a switch, never per
  sample (legend-true already compiled on the switch through `toneMapped`). Alternative kept before: uniform-gated
  code in every program; rejected because, on SwiftShader (the self-check's CPU renderer), the extra code runs on
  the CPU each frame and the only branch-specific failures left were the two load-sensitive timings.
- **Status badge (spec's 12-08 addition) not done:** it is not in the frozen acceptance lines; left for a later task.

## Next steps
Continuation 1 (12-09 21:33-23:00):
- **Section 10 is not what makes the check slow.** Timers per sub-section (`gpu3.t_s`, diagnostic): section 10 takes
  12.5 s alone, 15.7 s with the new defaults, 21.7 s inside the full check (PC at 84-100 % CPU from other agents). The
  earlier "521 s" was page boot (viewer ready at 351-447 s on the loaded PC) plus FE loading, not section 10. Nothing
  to cut there.
- Full check, old defaults, loaded PC (12-09 22:03, `phase_s`): ready 72 s, section 2 144 s (before_2 -> before_3),
  section 8d 306 s (before_8d -> before_8e), section 9 (GPU-MOVE moving checks) 308 s, section 10 22 s, end 1035 s.
  So the 600 s wait is exceeded by the base check under load, sections 8d and 9 from earlier tasks; GPU-3 adds ~2 %.
  The test's 600 s wait is not GPU-3's to raise; on an idle PC the earlier record was ~250-320 s for the base check.
- **Look lock (Gabriel 12-09):** fade and the new "Smooth band edges" toggle default off; section 10 checks the
  defaults (`defaults_off_ok`) and turns the fade on itself.
- Full check with the new defaults (12-09 22:28-22:51, loaded PC, wait 1500 s in a temp script): end 1314 s, ready
  463 s; **section 10 passes** (5.7 s, `defaults_off_ok`, held, edge, legend-true, sweep all true), no console error.
  Two base checks from earlier tasks fail: `moving.hot_spot_ok` (sample 107: hot spot 1.066 mm from the pin travel vs
  `station_mm` 0.95; samples 92: 0.798 ok) and `fe_live.fallback_ok` (`fallback_scale_calls` 0, expected 1, diff 0).
  Neither reads the GPU-3 uniforms (fade/edge/legend-true only change colour, not `u` or the scale path). Next: check
  whether both fail on `main` too (likely from main's re-solved MID-BR fields merged in 07de05b9); if they pass on
  main, bisect the GPU-3 merge commit. Do not edit those checks.
- `test_va_look.py::test_dark_cue_materials_and_remembered` failed once (page result missing within its 90 s virtual
  budget) while two browser runs were loading the PC; re-run alone 22:52: 4 passed. Quick tests otherwise: 19 passed
  (`test_export_all` skipped this session, 1 292 s, unchanged code path, passed 12-09 earlier).
- To re-run: `python -m pytest px2_twin/web/3d/test_fe_tex.py -k browser_selftest` alone on an idle PC; section 10
  alone: page `?build=p2_pick&nodense=1&shadows=0&fecheck=1&fegpu3only=1` (passes, 12-09 22:28).

Continuation 2 (12-09 23:53 - 12-10 00:25):
- **Both base-check failures are on `main` too, so they do not come from GPU-3.** Full browser check on a detached copy of
  `main` 3fef2c6b (scratch worktree, test wait raised locally to 1700 s, nothing committed there), 12-10 00:13: end
  591 s, `moving.hot_spot_ok` false with the same numbers (sample 107: hot spot 1.066 mm from pin travel vs `station_mm`
  0.95; sample 92: 0.798), `fe_live.fallback_ok` false (`fallback_scale_calls` 0, diff 0). Same as this branch.
- The branch's field JSONs equal main's except for the keys GPU-3 adds (`bc_regions`, `dmesh_bc_regions`; checked over
  all 61 changed files), and GPU-3's `fe_stress.js` diff touches no scale/fetch path, so neither check can be moved by
  this branch. Probable source: main's MidPlateV2 re-solve with moving stations v3 (6450b136, FE-EXPORT) for the hot
  spot. The fallback finds 0 scale calls inside its 2 s wait. Both belong to the moving/FE-live owners. Checks not edited (rule 6).
- GPU-3's own section 10 passes (12-09 22:28 and 22:51). Quick targeted tests 12-10 00:20: 23 passed
  (`-k "not browser_selftest and not export_all"`).

Continuation 3 (12-10 12:48-):
- Merged main 676554cc (see "Merge with main"). FIX-FETEX resolved `hot_spot_ok` (2.5 mm tolerance) and the
  `fallback_ok` miss; with main merged both pass on this branch (browser run 12-10 13:16, measured).
- `test_demo_field_bc_regions_are_its_held_node_set` follows FE-MOVE2's finer MID-BR re-solve (fe_key
  `b7aa265e1bdf282f`): FIX0 xyz now **948** FE nodes (was 496), display mesh 948 held vertices, twin (3 018 vertices)
  127 held vertices; governing `twin_u` 0.2665 (simulated model, measured from the exported JSON). The test's own
  numbers, GPU-3's test; no check of another task edited.
- Browser run 12-10 13:16 (PC loaded): every check true except `dmesh.sample_ratio_ok` (FE-DMESH timing check: median
  sample step FE on / FE off = 783.1 / 648 ms = 1.208 vs <= 1.15; FIX-FETEX on main measured 1.111-1.145 and calls it
  load-sensitive). GPU-3's section 10 passed (`gpu3_ok`, defaults off, legend-true 0/255 in both looks, sweep 0
  compiles / 0 texture uploads). With the GPU-3 options off the only per-fragment work this branch added was
  `fwidth(xb)`; it is now computed only when the uniform switch `uFeEdgeAA`/`uFeEdgeLine` is on (uniform control
  flow, so legal before the `u > 1` return). No per-sample JavaScript was added (setFadeHeld/EdgeAA/LegendTrue run on
  toggle only). The threshold is not edited (rule 6).
- Browser runs after the fwidth change (`python -m pytest px2_twin/web/3d/test_fe_tex.py -k browser_selftest`):
  13:17 timed out at the test's 600 s `va-fe-check` wait (PC 100 % CPU); 13:32 completed: `gpu3_ok` true, no console
  error, failing only `dmesh.sample_ratio_ok` 1.154 (745 / 645.5 ms; limit 1.15; was 1.208 before the fwidth change)
  and `fe_live.fallback_ok` (`fallback_scale_calls` 0), the load-sensitive pair FIX-FETEX names; 13:44 and 13:56
  timed out at the 600 s wait (13:44 shared the PC with my quick tests; 13:56 at ~13 % CPU start load).
- Quick targeted tests 12-10 13:16: 23 passed (`-k "not browser_selftest"`, export_all deselected);
  `test_export_all_idempotent_and_never_solves` passed in the 12:53 run.

## Next steps (after continuation 3)
- Done: main merged, bc_regions re-exported, own test updated, fwidth gated. Section 10 (GPU-3) passes every time the
  check completes.
- Left: a clean `test_fe_tex_browser_selftest` pass. Re-run it alone on a quiet PC. If `sample_ratio_ok` still fails
  around 1.15, A/B the same run on a detached copy of main 676554cc (scratch worktree) in the same quiet window: if
  main also sits at about 1.15 the check is load-bound (FE-DMESH / FIX-FETEX owners); if main is clearly lower, A/B
  this branch with `FE_FRAG_MAIN` reverted to main's `feColour` to measure the shader's share. Do not edit the threshold.

Continuation 4 (12-10 16:00-16:40):
- **Clean browser pass.** `python -m pytest px2_twin/web/3d/test_fe_tex.py -k browser_selftest` run alone, 12-10
  16:01-16:11 (CPU ~31 % at start): **passed**, every assertion true, including `dmesh.sample_ratio_ok` (<= 1.15) and
  `fe_live.fallback_ok` (measured). That run was without `-s`, so the ratio value itself was not printed. So the A/B
  against main was not needed: the earlier 1.154-1.208 readings were PC load, as FIX-FETEX said.
- A second run with `-s` (16:22-16:34) timed out at the test's 600 s `va-fe-check` wait, with the CPU at 94 % from other
  sessions. That is the known load timeout, not an assertion failure. Threshold and wait were not edited.
- Quick targeted tests 12-10 16:36: 23 passed, 2 deselected (`-k "not browser_selftest and not export_all"`).
- Main moved since 676554cc only in `run2/` (LIMB-CLEAN queue/spec), so no merge was needed.
- Nothing left for GPU-3.

Continuation 5 (12-10 17:23-, after the orchestrator's merge with main failed `test_fe_tex_browser_selftest`):
- Merged main 228ff659 (PERF-5: perf counters, peak/badge node swap in `workstation.js`, `?perf=1` entry) into the
  branch, no conflict (d42f6540). PERF-5 touches no file GPU-3 changed; `fe_check.js` reads the peak with
  `querySelector(".fe-peak-u")`, so PERF-5's node swap does not affect it.
- `python -m pytest px2_twin/web/3d/test_fe_tex.py -k browser_selftest -s` on the merged branch, 17:24-17:35: timed
  out at the 600 s page wait (load), no result.
- Same page driven by a scratch script with a 1 700 s wait (test file untouched; `scratch/fe_diag.py`), merged branch,
  17:39-18:05, CPU 65-88 % from other sessions, page result at 1 554 s (an idle run takes ~250 s): **`gpu3_ok` true, no
  console error**; false only `fe_live.fallback_ok` (`fallback_scale_calls` 0) and `dmesh.sample_ratio_ok`
  (1 445.7 / 1 202 ms = 1.203 > 1.15), measured. That is the load-sensitive pair FIX-FETEX and PERF-5 name (PERF-5's
  A/B: main and its branch both had `fe_live_ok` false at 100 % CPU). The other `false` values in the JSON are
  informational (`gpu3.defaults_off.*` false = options off as required; `baked_peak_vertex.on_drawn_vertex`,
  `dmesh.legacy_fallback_flat_shading` are not in `pass`).
- A/B with the same script on main 228ff659 (`C:/PX2work/main` checkout, nothing written there but ignored scratch),
  18:06-18:22: page result at ~685 s, **passed** (`fallback_scale_calls` 1, `sample_step_ratio` 1.143, measured).
- Merged branch again, 18:23-18:40 (CPU 88 %; a pytest quick run of mine shared the first minutes): page result at
  ~990 s, same pair false (`fallback_scale_calls` 0, ratio 1.185), `gpu3_ok` true, no console error (measured).
- Quick targeted tests 12-10 18:30: 19 passed (`tests/test_line_endings.py px2_twin/web/3d/test_fe_tex.py
  -k "not browser_selftest and not export_all"`).

## Next steps (after continuation 5)
- Branch 2 of 2 runs failed {fallback_ok, sample_ratio_ok}, main 1 of 1 passed, but the branch runs were slower
  (1 554 s and ~990 s vs ~685 s page time), so load is not separated from the branch yet. Before 228ff659 the branch
  passed alone (16:01). Do not edit the thresholds or the 2 s fallback wait.
- Next: run `scratch/fe_diag.py` (re-create from this note: the test's page and setup, wait 1 700 s, prints `FALSE`
  keys; args `<repo> <out.json>`) on the branch and on `C:/PX2work/main` back to back in one quiet window, twice each.
  If main passes and the branch fails at equal page times, the fallback miss is the branch's: check what GPU-3's
  `fe_stress.js` does on `V.shot.setBolt` with `fe.scales = null` (fe_check.js 1307-1346: the `/api/fe_fields/scale`
  call must happen within 100 x 20 ms) and whether `setLegendTrue`/held-line HTML runs on a shot change; with the
  three options off nothing GPU-3 added should run there.

Continuation 6 (12-10 18:41-, the A/B with main asked above):
- **Server side ruled out (measured).** `discover_fe_fields` (read on every `/api/fe_fields/scale` call) interleaved 3x
  per tree: branch 79-98 ms, main 79-102 ms median. bc_regions grow the field JSONs from 1.13 to 1.44 MB in all, but
  JSON decoding is ~17 ms of a ~125 ms call (file stats dominate), and the 3.4 MB scale answer is byte-identical in
  size on both trees (bc_regions are not in it). Endpoint under load: branch 0.84-0.95 s (one 3.4 s outlier),
  main 0.72-0.85 s. Negligible, checked.
- **Off-path shader made identical to main's** (decision above, commit c99c0206): edge-smoothing and legend-true code
  only under `FE_EDGE` / `FE_TRUE`. Section 10 alone after the change (`scratch/g3run.py`, 18:50-18:54, measured):
  pass, no console error; edge 8 px changed, 0 further than 1 px, check-page uniform 0; legend-true pixel = swatch
  (0, 185, 255) at 0/255 in both looks, off-on-off hash identical (8491eda1 / 8d8220a9); 60-step sweep no compile,
  no upload; defaults off.
- **Full self-check A/B in one loaded window** (`scratch/fe_diag.py`, CPU 70-100 % from other sessions, measured):
  branch c99c0206 18:55-19:08, page ~774 s: false only `fe_live.fallback_ok` (`fallback_scale_calls` 0);
  `dmesh.sample_step_ratio` 1.135 (passes 1.15); `gpu3_ok` true, no console error.
  Main 93938b5d (`C:/PX2work/main`) 19:08-19:25, page ~978 s: **false `fallback_ok` (0 calls) and `sample_ratio_ok`
  (1.39)**, the same pair. So the pair fails on main too under this load; it is not GPU-3's. The other false keys in
  both JSONs are informational (not in `pass`), as noted for continuation 5.
- Quick targeted tests 12-10 18:52: 23 passed (`tests/test_line_endings.py px2_twin/web/3d/test_fe_tex.py
  px2_twin/web/3d/ws_v/a/test_va_look.py -k "not browser_selftest and not export_all"`).
- Thresholds, the 600 s test wait and the 2 s fallback wait unchanged.
- **Where the fallback's 2 s goes** (temporary timing probe in the check's fetch wrapper, not committed; branch run
  19:25-19:36, page ~667 s, measured, ms after `fe.scales = null`): timeline request 11, answer 513; scale request
  sent 1 565 (the page's payload handling); `setBolt` resolved 1 728; the check's 100 x 20 ms wait ended at 4 751
  (stretched by load) with no answer; **scale answer 11 387**; count 1 by 14 064. So the page makes the one fallback
  call as it should; it misses the window because the server took 9.8 s to answer it under load (0.85 s in-process,
  equal on both trees). Same run: `sample_step_ratio` 1.105 (passes), `gpu3_ok` true, no console error.

## Next steps (after continuation 6)
- Nothing GPU-3 adds affects the two load-sensitive checks: main fails the same pair under the same load, and the
  fallback call is made, answered late by the server. The merge suite should be run on a quiet PC (or the check's
  fallback wait made to follow the answer rather than a fixed 2 s; that is the owner's call, FIX-FETEX / FE-LIVE,
  not GPU-3's, and was not edited here).

Continuation 7 (12-10 20:10-21:20, after the orchestrator's targeted run timed out at the 600 s `va-fe-check` wait):
- Merged main b878702c (LIMB-CLEAN: schema limb defaults, drift/sections docs; TWIN-FIX3 queued), no conflict, no
  file GPU-3 changed.
- `python -m pytest px2_twin/web/3d/test_fe_tex.py -k browser_selftest` run alone three times, CPU 54-97 % from other
  sessions (measured): 20:12 and 20:25 `p2_pick did not warm` (the conftest server's 600 s warm limit, cold cache after
  the merge); 20:52 setup 54 s (warm cached), then the page check passed the test's 600 s wait (call 640.6 s), the same
  timeout the orchestrator saw. No assertion was reached in any of the three.
- The merge did not break the warm: `SERVICE.warm('p2_pick')` in-process on the merged branch took 281 s at 96 % CPU
  (measured), within the limit.
- Same conclusion as continuations 5-6: under this load the base check takes 667-1 554 s of page time on this branch
  and 685-978 s on main (continuation 6 A/B), so main's own check also passes the 600 s wait under load. GPU-3's section 10
  adds 6-22 s. The 600 s wait and thresholds were not edited (rule 6).
- Quick targeted tests 12-10 21:19: 23 passed, 2 deselected (`tests/test_line_endings.py px2_twin/web/3d/test_fe_tex.py
  px2_twin/web/3d/ws_v/a/test_va_look.py -k "not browser_selftest and not export_all"`).

## Next steps (after continuation 7)
- Nothing left in GPU-3's code. The browser self-test needs a quiet PC (it passed alone at 16:01 with CPU ~31 %).
  Run the merge suite's browser tests when no other agent is loading the PC, or have the check's owners (FE-LIVE /
  FIX-FETEX) make the 600 s page wait follow progress; not GPU-3's to change.

Continuation 8 (12-11 01:11-, after the orchestrator's targeted run failed `assert res["pass"]` with `gpu3_ok` true):
- Merged main 3279ca8f (BROWSER-LOCK: one headless browser at a time, run2 timeouts 2700/4800 s; TWIN-FIX3: front page
  default build p2_sized), no conflict, no file GPU-3 changed. The self-check page sets `build=p2_pick` explicitly, so
  the new default does not reach it.
- `test_fe_tex_browser_selftest` alone, 01:11-01:22, CPU 34 % at start, 97 % during (measured): browser lock waited
  0 s; the page check completed. **Only `dmesh.sample_ratio_ok` false: step on/off 732.4 / 632.3 ms = 1.158 > 1.15.**
  `fe_live.fallback_ok` true (1 call), `gpu3_ok` true, no console error. The other `false` keys are informational
  (defaults off, `on_drawn_vertex`, `legacy_fallback_flat_shading`), not in `pass`.
- Why this is not GPU-3's: the step loop (`fe_check.js` 1472-1511: `setSample`, `syncOutlines`, render at 320x200,
  1 px read) on the default options runs main's FE fragment text (edge/legend-true code compiled out, decision above);
  the extra uniforms `uFeEdgeAA/uFeEdgeLine/uFeTrue` are not used in that program, so three never uploads them. The ratio on
  this branch has read 1.105, 1.135, 1.158 and on main 1.143 and 1.39 under comparable load (continuations 5-6), so
  the 1.15 limit sits inside the load noise of both trees. Threshold not edited (rule 6).
- Second run, same command, 01:24-01:40, CPU 97 % at start, browser lock waited 308 s for another agent's browser
  (measured): **passed**, `pass` true, `sample_step_ratio` 645.1 -> 735.2 ms = 1.140, `fallback_ok` true, `gpu3_ok`
  true, no console error.

## Next steps (after continuation 8)
- None for GPU-3. The browser self-test passes on this branch (01:40); its `sample_step_ratio` limit (1.15) is within
  the load noise of main and branch alike (1.105-1.158 here, 1.143-1.39 on main), which is FIX-FETEX / FE-DMESH's to
  steady, not GPU-3's.
- Rest of the targeted tests 12-11 02:10-02:20 (measured): 24 passed, 1 deselected (`tests/test_line_endings.py
  px2_twin/web/3d/test_fe_tex.py px2_twin/web/3d/ws_v/a/test_va_look.py -k "not browser_selftest"`).
