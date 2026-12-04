# TWIN-11: twin polish (camera presets, follow the bolt, first load, errors in plain words, frame time, how-to)

Branch `run2/TWIN-11`. Spec: `docs/handoffs/TWIN-PLAN.md` section 7 "TWIN-11" (rules 3.2). **Scope narrowed by the
coordinator during the task (12-04):** TWIN-UI (`run2/specs/TWIN-UI.md`, Gabriel's redesign brief) now owns the
page layout, the HUD layout, the phone layout and the lighting/look. TWIN-11 finishes the building blocks TWIN-UI
reuses (camera presets and follow-the-bolt as callable functions, first-load progress, the frame-time hook, the
how-to and screenshots). What was already built of the layout, phone and lighting items is kept as it is and was
not extended; those acceptance items are marked **moved to TWIN-UI by the coordinator (12-04)** below, even where
they pass today.

No physics is added: `polish.js` reads no payload number (`test_polish_computes_no_physics`); every value on screen
is still one payload sample (rule 3.2-2).

## What was built

- **`px2_twin/web/3d/polish.js`** (new):
  - `CameraRig`: presets `CAM_PRESETS` Hero, Side, Top, Trigger, Cam. Each move eases in and out (cubic, 750 ms). The
    fit takes the screen's aspect into account. Close-ups frame their parts as they are drawn now. A drag cancels a
    move. `flyToBox` (Fit sel.). Follow the bolt: the orbit target rides on the bolt's middle at every sample,
    eased onto it the first time, and holds where the payload has no bolt.
  - The Trigger close-up is a **cut-away**. The latch sits inside the slider plates and the midarm, so no direction
    shows it. `cutawayNodes` hides the visible parts lying wholly on the −Y side (max y ≤ 0.5 mm) that overlap the
    latch box (23 parts on the 2026-11-15 mesh). A chip says so and offers "show all". The next preset restores
    exactly those parts.
  - `LoadCard`: first-load card listing each step (CAD parts with a MB bar, the build warming with the server's
    progress text, the timeline). It closes when ready and turns into an error card.
  - `plainError`: server not answering, mesh set missing, unknown build, still warming after 5 min, refused request,
    sim error, no WebGL. Each comes with what to do; the raw error is under "details". Shot API errors use it too.
  - `stageLights`: key light with a PCF soft shadow on a ground plane, plus fill, rim and hemisphere lights. No
    shadow on a software rasteriser or with `?shadows=0`.
  - `wirePanels`: collapsible panels on a desktop, drawers under 768 px; the HUD folds.
  - `measureFrameTime`: per frame, the sample update, the render and a one-pixel read-back that waits for the GPU.
- **`viewer.js` hooks**:
  - Renderer: no MSAA under 768 px, pixel ratio capped at 2.
  - The page opens on Hero when no `?view` is given.
  - Building blocks for TWIN-UI: `PX2V.setCameraPreset(name, ms)`, `PX2V.followBolt(on)`, `PX2V.frameTime(n, moving)`.
  - `selftest=polish`.
- **`index.html` / `viewer.css`**: drawer buttons, camera presets, follow bolt, the load card, the cut-away chip.
  Phase colours on the timeline (event marks from TWIN-9 unchanged), phone media query, touch targets.
- **Arrows and tubes** have more facets (20 / 28, tubes 16); MSAA as before on a desktop.
- **Two fixes in the app** (found because the self-test's hover check started to miss):
  - `overlays.update` now refreshes the world matrices of the objects it rebuilds.
  - `setView` and the rig refresh the camera's matrices at once.
  - On main the hover check passed only because the camera never moved before it. A pick or projection between
    two frames was using stale matrices.
- **Main app**: the 3D button opens the twin on `p2_pick` on the app's default run (preset `frozen_2026_11_29`, no
  override). With another preset or an override it shows that run as before (render step 13).
  - `view_switch.js` only; `index.html`, `app.js`, `styles.css` and the panels are unchanged (`test_main_app_2d_panels_unchanged`).
  - A build change inside the embedded viewer keeps `embed=1`.
- **`render_checks.py`**:
  - `--size 390x844` (mobile emulation, touch, 3x screen). `click_el` opens a closed drawer first and converts page
    to screen coordinates (`visualViewport`).
  - Step 17 (TWIN-11), `--shots17`.
  - The stale steps fixed (Decisions 2).
- **`test_twin11.py`** (new): static checks, plus `selftest=polish` at desktop and 390 x 844, plus the existing
  `selftest=1`, `shot` and `effort` self-tests at 390 x 844 with their own pass criteria.
- **`docs/twin/HOWTO.md`**: start, rebuilding the mesh set and the part map after a CAD change, adding an effort row,
  adding a build. `README.md` has a TWIN-11 section.

## Results

| acceptance | result |
|---|---|
| Camera presets, smooth moves | 5 presets. Each move is measured part way along the ease and ends on its pose (< 1e-3 mm). The in-page ease at t = 0.25 / 0.5 / 0.75 is 0.0625 / 0.5 / 0.9375 of the way (cubic in-out) |
| Follow the bolt | orbit target on the bolt's middle at every launch sample, ≤ 8e-15 mm |
| Lighting and ground | soft shadow on the GPU run (none on SwiftShader); **moved to TWIN-UI** for any further look work |
| Timeline phase colours and event marks | 9 phases, 9 distinct colours; 6 event marks (catch, latched, sear break, string taut, exit, stop peak) |
| Errors and warm-up in plain words | 6 / 6 error kinds mapped. A real failed load (`?build=no_such_build`) shows "No such build". Warm-up: the server's progress text in the card |
| Phone layout under 768 px | drawers, touch orbit (1131 mm camera move from a one-finger drag), a tap selects LeftCam#1, pixel ratio 2 on a 3x screen, no MSAA. Built and passing; **moved to TWIN-UI** |
| All viewer tests and render checks at desktop and 390 x 844 | render checks **17 / 17 PASS at 1600 x 1000 and 17 / 17 PASS at 390 x 844** (d3d11; `docs/show/twin/checks/`). pytest at both sizes: see the result block |
| 3D button opens p2_pick, 2D unchanged | step 9: iframe `...index.html?embed=1&build=p2_pick` ready, both 2D canvases painted; step 13: override still reaches the 3D view |
| HOWTO | `docs/twin/HOWTO.md`, 4 sections (tested for the headings and commands) |
| Screenshots < 1 MB | 16 in `docs/show/twin/`, 43–497 kB |

## Frame time

Measured in the page by `PX2V.frameTime(120, moving)` in render step 17, `--backend d3d11` (headless Edge, ANGLE
D3D11 on the MSI's NVIDIA RTX 3060 Laptop GPU), p2_pick at 250 gr, Hero view. Each frame is the sample update (moving
only), the render, and a one-pixel read-back that waits for the GPU. There are 120 frames after 10 warm-up frames,
with CPU load 49–65 % from other work on the PC. **Measured**, one run each.

| page | drawing buffer | MSAA / shadow | still camera, frame median (p95) | moving, one sample per frame: frame median (p95) | of which sample update |
|---|---|---|---|---|---|
| desktop 1600 x 1000 | 1050 x 630, ratio 1 | on / on | 6.0 ms (8.3) | 35.6 ms (47.1) | 12.9 ms |
| phone 390 x 844, 3x screen | 780 x 810, ratio 2 (capped) | off / on | 5.4 ms (6.5) | 25.3 ms (30.8) | 8.9 ms |

- 249 k triangles, 232 draw calls.
- The GPU is not the limit (still camera: about 6 ms). The moving case is CPU work per sample: the parts re-placed
  (animate 2.6 ms), the overlays rebuilt (1.9 ms) and the read-out DOM, measured in a tight loop at 7.6 ms per
  `setSample`. On top of that come the buffer uploads and the layout.
- Real playback at 1x moves about 0.6 sample per frame and blends in between, so it sits between the two rows.
- The phone row is the PC's GPU at phone size, not a phone.

## Browser and server shutdown (added by the coordinator, 12-04)

On Windows the `msedge.exe` that `Popen` starts hands over to a browser process that outlives it. `terminate()`
therefore left the browser, its GPU process and its renderers running (6.5 GB of headless Edge on 12-04).
`subprocess.run(..., timeout=)` could also hang: the children keep the output pipe open.

- `checks/browser_life.py` is copied byte for byte from TWIN-UI (commit 7f7ff9af, same name, so the merge stays
  clean). It finds every process by its own `--user-data-dir`, so it never touches the user's Edge or another
  script's browser.
- `checks/headless_dump.py` (new) has `dump_dom(args, profile, timeout)` for the `--dump-dom` self-tests and
  `kill_profile(profile)`. In a `finally`, it waits up to 3 s and then kills what is left of that profile.
  - Used by `test_viewer3d.py`, `test_animate.py`, `test_shot.py`, `test_effort.py` and `test_twin11.py`.
  - The tests' assertions are unchanged.
- `render_checks.py` exit (`finally`): sends `Browser.close` over CDP, waits up to 5 s, then kills what is left of
  the run's profile. The counts are in the result JSON (`browser_procs_killed`, `browser_procs_left`).
- The test servers leaked the same way: the venv's `python.exe` is a launcher that starts a base-python child, and
  `srv.terminate()` stops only the launcher (two orphaned uvicorn, 0.9 GB, 12-04).
  - `headless_dump.kill_tree(proc)` kills the process and all its children, recursively.
  - It is called in the `finally` of the shared test server (`px2_twin/web/3d/conftest.py`, below) and of
    `render_checks.py` (`server_procs_killed` in the JSON).
  - It does nothing if the process already exited, since Windows may have reused its pid.

- **Verified (12-04, measured):**
  - Targeted pytest run: no headless Edge and no uvicorn left from this worktree.
  - Full render checks (`--backend d3d11`, 1600 x 1000) on a warm server: 18 / 18 PASS. `Browser.close` was enough
    (0 processes had to be killed, 0 left). The profile was removed and the server's tree (2 processes) was killed.
  - A render-check run that failed at its first page load still killed its 6 browser and 2 server processes.
- **Load note.** `test_viewer_selftest_in_headless_browser` failed at its 240 s browser limit while other worktrees'
  suites held the CPU at 85–95 %. On a fresh server, `/api/run` (cad_baseline, one override) alone took 396 s,
  against about 10 s when the PC is idle. This branch does not change the server.
  - The same test, unchanged but with the browser given 900 s, passes every assertion in 343 s.
  - The 240 s limit was not changed (rule 6).

## Targeted run time (rework after "targeted tests timeout", 12-04)

The orchestrator runs the targeted tests (`tests/test_line_endings.py tests/test_api.py px2_twin/web/3d`) with a
900 s limit. Each browser test started its own app server, so one run warmed p2_pick six times and solved the
override run twice. On a loaded PC that went past 900 s.

- **One app server for the folder:** `px2_twin/web/3d/conftest.py`, the session fixture `twin_server`. It starts
  one uvicorn, waits for p2_pick to warm and kills the server's whole tree at the end. `test_viewer3d`,
  `test_animate`, `test_shot`, `test_effort` (both builds; `wait_build` warms p2_pick_strbal on the same server) and
  `test_twin11` use it.
- **The override run is solved before the browser starts:** `headless_dump.warm_run` posts the page's own first
  request (`/api/run`, cad_baseline + limb width 22). It is used in `test_viewer3d`'s self-test and in its 390 px
  twin. The engine caches the run, so the 240 s browser limit now covers the page and not a cold solve.
  `test_animate` already did this for its payload.
- Pages, virtual-time budgets, browser limits and assertions are unchanged (rule 6).

| run (measured, 12-04, other worktrees busy, CPU about 50 %) | wall time | slowest test |
|---|---|---|
| before: one server per test | 784 s, 52 passed | `test_viewer_selftest_in_headless_browser` 243 s (limit 240 s) |
| one shared server | 475 s, 52 passed | `test_animate` setup 102 s (cad_baseline cycle, cold) |
| one shared server + `warm_run` | 471 s, 52 passed | `test_animate` setup 95 s; `test_viewer_selftest_in_headless_browser` 41 s (limit 240 s) |

## Decisions

1. **The 3D button opens `p2_pick` on the app's default run; another preset or an override still shows that run.**
   Alternatives: always p2_pick, which breaks render step 13 (the existing "override reaches the 3D view" check) and
   the 2D-to-3D link; or a chooser in the iframe (more UI, which is TWIN-UI's now). This one changes only
   `view_switch.js`.
2. **The stale render steps were brought back to green without changing what they check.** On main, `render_checks.py`
   already failed: step 3 and then a crash at step 5.
   - Steps 5–8, 11 and 12a compare the draft reader's frames with `/api/run`'s raw samples. As the README said, they
     now load their pages with `contract=draft`; v1 is checked against its payload by step 10's self-test.
   - Step 3 skips pixels under a force arrow, as the in-page self-test does: a click there pins the arrow (TWIN-2).
   - Step 5 counts the force arrows drawn instead of force labels: TWIN-2 shows a force label on hover or pin only.
   - Alternative: rewrite them on v1 (a new check, not a fix). Thresholds unchanged.
3. **Trigger close-up as a cut-away.** No camera direction sees the latch between the plates and the midarm. Hiding
   the parts wholly on the camera's side (computed from the drawn boxes, so it survives a new export) is what render
   step 5 did by hand with `hide=`. It is labelled on screen and fully restored.
4. **Shadows off on a software rasteriser.** On SwiftShader a second pass costs about a second per frame on the
   CPU. The shadow is decoration, and the tests run there.
5. **Scope narrowed by the coordinator (12-04).** Layout, HUD, phone and lighting were kept as built, not extended.
6. **Browser and server clean-up reuses TWIN-UI's `browser_life.py` unchanged.** The `--dump-dom` helper is a separate module, so
   the two branches never edit the same file. Alternative: add the helper to `browser_life.py`, which would conflict
   at merge.

7. **One shared app server for the viewer's browser tests, rather than a longer limit or fewer tests.** The 900 s
   targeted limit is the orchestrator's (read-only), and the tests' own limits stay as they are (rule 6). The 390 px
   runs are acceptance. The servers were six copies of the same warm-up. Alternatives: run the pages in parallel
   (SwiftShader pages compete for the CPU, and timing-sensitive self-tests could turn flaky), or drop the 390 px
   repeats (they are acceptance).

## Still missing / for TWIN-UI

- The main app has no viewport tag: on a phone it shows as a zoomed-out desktop page (2D panels unchanged on
  purpose). The 3D page alone (`/web/3d/index.html?build=p2_pick`) has the phone layout.
- Moving frame time is CPU-bound (read-out DOM and overlay rebuild per sample); see ideas.
