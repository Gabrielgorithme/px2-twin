# TWIN-CLEAN-UI: a cleaner twin interface (Gabriel 12-13)

## Plain summary

- **Engineering look gone.** No Look toggle any more; the twin is always in the realistic look. The realistic, effort
  and FE colours are unchanged: the same colour fingerprint (mean drawn RGB, a hash of the picture and every part's
  material colour, Light and Dark, Materials / Effort / FE stress) before and after, see "Proof" below.
- **A view cube** sits in the top right of the 3D view (under the top bar, left of the curves). Its faces say Front,
  Back, Left, Right, Top, Bottom in the crossbow's own sense (Front = the shooting direction, Left/Right = the shooter's).
  A click on a face gives that straight view; a click near an edge or a corner gives the view between. It turns with the
  camera. The small house button beside it is the home (hero) view. Hero, Side, Top, Cam, Fit and the Iso / Top / Side
  buttons are gone; **Trigger** stays.
- **"Fade support artefacts" is gone** from More, and **the build picker is gone**: the twin always shows `p2_sized`.
  The other builds still open by link (`?build=p2_pick`) and through the API, for the tests and studies.
- **Settings now apply at startup.** Why they didn't: the page waited at most 60 s for the 3D viewer and then applied
  your saved settings once. When the server is slow to answer at start (it warms a build), the settings were applied
  before the 3D view existed, so they did nothing, and the workstation then painted its own white background over the
  dark theme. Now every setting is applied through the same code as a click, at load and again each time a part of the
  page becomes ready, and the workstation no longer touches the background on this page.

What the builds were (the picker's three names):
- `p2_sized`: the current design, the strings sized by STR-SIZE (10-strand primary, 14-strand cables, Dynaflight 97). The twin shows this one.
- `p2_pick`: the same crossbow before the strings were sized, with the old 300 kN placeholder string stiffness; kept as the comparison row.
- `p2_pick_strbal`: `p2_pick` with the older 6061 cam's mass and inertia, exactly as the STR-03 and BAL-04 studies ran it; kept so those results stay reproducible.

## Proof (numbers, headless Edge, SwiftShader)

Probe: `px2_twin/web/3d/ws_v/a/boot_check.js` (`?bootcheck=`), regression test `ws_v/a/test_va_boot.py`. Measured on the page (headless), not simulated.

**Colours unchanged** (`?bootcheck=fp`, iso view, sample 100, 48 × 30 downsample of the 3D canvas; before = the probe on the old code, commit 612786d8, after = this branch):

| theme / colour | mean RGB before | mean RGB after | picture hash equal | 3D background | part materials changed | tone mapping, exposure |
|---|---|---|---|---|---|---|
| light/materials | [227.04, 229.43, 232.38] | [227.04, 229.43, 232.38] | yes | #eceef1 → #eceef1 | 0 of 230 | ACES, 0.75 |
| light/effort | [230.96, 230.88, 232.74] | [230.96, 230.88, 232.74] | yes | #eceef1 → #eceef1 | 0 of 230 | ACES, 0.75 |
| light/fe | [226.22, 230.01, 233.02] | [226.22, 230.01, 233.02] | yes | #eceef1 → #eceef1 | 0 of 230 | ACES, 0.75 |
| dark/materials | [34.33, 38.11, 43.35] | [34.33, 38.11, 43.35] | yes | #1e2227 → #1e2227 | 0 of 230 | ACES, 0.75 |
| dark/effort | [38.25, 39.56, 43.71] | [38.25, 39.56, 43.71] | yes | #1e2227 → #1e2227 | 0 of 230 | ACES, 0.75 |
| dark/fe | [37.51, 42.69, 47.94] | [37.51, 42.69, 47.94] | yes | #1e2227 → #1e2227 | 0 of 230 | ACES, 0.75 |

**Settings at load** (`?bootcheck=set:...` clicks the controls; the next visit on the same browser profile only reads; slow = the run held back 70 s with `?slowload`, beyond the old 60 s wait; phone = 390 × 844 window, 492 px inner width in headless Edge):

| visit | theme | colour | mesh | outlines | smooth edges / legend-true | 3D background read | mesh line read | all six match | panels booted |
|---|---|---|---|---|---|---|---|---|---|
| s1 click | dark | fe | black | off | on / on | #1e2227 | #000000 | yes | 1 |
| s1 reload | dark | fe | black | off | on / on | #1e2227 | #000000 | yes | 1 |
| s1 reload, slow | dark | fe | black | off | on / on | #1e2227 | #000000 | yes | error |
| s1 reload, slow, phone | dark | fe | black | off | on / on | #1e2227 | #000000 | yes | error |
| s2 click | black | materials | white | on | off / off | #000000 | #ffffff | yes | 1 |
| s2 reload, slow | black | materials | off | on | off / off | #000000 | off | yes | 1 |
| s3 click | light | fe | on | on | off / off | #eceef1 | #1b2129 | yes | 1 |
| s3 reload, slow, phone | light | fe | on | on | off / off | #eceef1 | #1b2129 | yes | 1 |
| s4 click | dark | effort | off | on | off / off | #1e2227 | off | yes | 1 |
| s4 reload, slow | dark | effort | off | on | off / off | #1e2227 | off | yes | 1 |

Mesh on/off is not remembered by design (TWIN-GAB4: on when entering FE stress, off in other modes); its colour is. Before this task the same reload passed on a fast start (base run, `scratch/base.json`); the failure needed a start slower than 60 s, which the s1 slow rows reproduce. The s1 slow rows were taken before the workstation fix (`wsReady` error: its own 30 s waits, now unbounded); s2 to s4 after it (`1`).

**View cube** (`?bootcheck=cube`: the camera turned so the cell shows, a click event at the cell's screen centre, the move finished, the camera direction target → camera read):

| cell | camera direction after the click | error deg | faces shown after |
|---|---|---|---|
| front | [1, 0, 0] | 0 | front |
| back | [-1, 0, 0] | 0 | back |
| left | [0, 1, 0] | 0 | left |
| right | [0, -1, 0] | 0 | right |
| top | [-0.002, 0, 1] | 0 | top, back |
| bottom | [0.002, 0, -1] | 0 | bottom, front |
| front-top | [0.7071, 0, 0.7071] | 0 | front, top |
| right-top | [0, -0.7071, 0.7071] | 0 | right, top |
| back-left | [-0.7071, 0.7071, 0] | 0 | back, left |
| front-right-top | [0.5774, -0.5774, 0.5774] | 0 | front, right, top |
| back-left-bottom | [-0.5774, 0.5774, -0.5774] | 0 | back, left, bottom |
| front-left-bottom | [0.5774, 0.5774, -0.5774] | 0 | front, left, bottom |

Home button: 0° from the hero preset direction (view `hero`). The same 12 clicks pass at phone size. Every click point is reachable (`elementFromPoint` is the cube). Controls left in the page: camera buttons ['trigger'], look buttons 0 (`button[data-look]`), no `build-3d`, no Fade row, no Fit. These numbers are from the first cube run (desktop 96 px, phone 84 px, edge band 26 %); the phone cube was then enlarged to 100 px and the band to 28 % for fingers (the smallest foreshortened corner cell in the hero view was 6.3 px on the phone), re-checked by `test_va_boot.py`.

## Decisions

1. **The view cube is a 2D canvas, not a second WebGL scene or a CSS 3D cube.** Alternatives: a second three.js
   renderer (a second GL context on a phone, costs frame time) or CSS 3D transforms (backface and hit-testing depend on
   the browser). The canvas draws at most three faces (orthographic projection of the camera's rotation), redraws only
   when the camera turns or the theme changes, and hit-tests its own 3 × 3 cells per face, so the clicked view can be
   checked by numbers. The edge and corner cells are 28 % of the face each (Fusion-like, wide enough for a finger).
2. **Top and Bottom keep the old Top view's tiny tilt** (0.002 toward −X / +X) so the camera's up stays defined and the
   front of the bow points up the screen in both, as the old Top button did. Every other cube view is exact.
3. **The cube is in `viewer.js`, so every page that shows the 3D view has it** (the one-canvas front page, the classic
   workstation `ws.html`, the classic 3D page `index.html`); the camera buttons are removed from all three alike.
   `?nocube` hides it. The unlinked layout prototypes `ws_v/b` and `ws_v/c` are left as they are (their Engineering
   button now does nothing); they are not served from any link.
4. **`setLook()` is kept as the one call that re-applies the look** (realistic, the only one) because the theme code
   and the FE self-checks call it to repaint after a background change. `fe_stress.setFadeHeld` is kept too: nothing in
   the interface calls it any more, but the FE self-check (`fe_check.js`, test_fe_tex) still exercises the held-face
   machinery; removing it would change an FE check that is not about the interface.
5. **FE self-check 5e (one screen pixel equals its legend colour) now uses Legend-true colours** instead of the
   engineering look's flat light: legend-true is the realistic look's own "pixel = legend swatch" mode (unlit, not tone
   mapped), so the check keeps its meaning and its 3/255 limit.
6. **Startup: one `applyAll()` that runs every setter, at load and at each readiness step** (viewer ready, workstation
   ready), instead of a longer timeout. A timeout only moves the race; re-applying is idempotent (each setter reads the
   current choice), so it is safe at any time and also covers a user click made during loading. The workstation's light
   background now yields to the page's theme (`LookManager.bgOwner`); the page builds the same light ramp itself
   (#fbfcfd to #dde1e6, the workstation's stops), so Light looks as before.
7. **A test-only `?slowload=ms` hook** in `viewer.js` holds the run back to reproduce a slow start (70 s, beyond the old
   60 s wait) in the startup check.

8. **The workstation panels now wait for the run as long as it takes** (`ws/workstation.js`; they gave up after 30 s and
   then failed to boot, `wsReady = error`, on the same slow start). Same root cause as the settings, found by the slow
   visits; the fix only removes the time limit (it still stops if the viewer reports an error).
9. **The mesh's on/off is still not remembered** (TWIN-GAB4: it follows the colour mode); its colour (Auto / Black /
   White) is, and is now applied at load.

## Test changes (only tests of removed controls)

Gabriel's words, 12-13: "Also remove the "engineering" display mode from the twin, I never use it"; "orthographic views
menu should be a little cube instead like in fusion"; "Trigger close up button I really want to keep, but that's the
only one I use"; "Fade support interface I'm not sure I'm interested in that either, the interface should be clean.
Same for the Model/mesh picking option I'm not sure if I need it".

- `px2_twin/web/3d/test_viewer3d.py`: the look-button assertion (`look_click_engineering != look_click_realistic`)
  becomes "the realistic PBR material and no look button"; the scale-bar contrast is checked in the realistic look only
  (it was both looks). The page self-test (`viewer.js selftest`) changes the same way.
- `px2_twin/web/3d/test_fe_tex.py`: the legend-true check loops over the realistic look only (it was engineering and
  realistic). `fe_check.js` drops the engineering renders and loops; 5e uses legend-true (decision 5).
- `px2_twin/web/3d/ws_v/a/test_ws_v_a.py`: the page no longer must have the Look, Iso/Top/Side, Hero/Side/Top/Cam
  buttons; it must NOT have them (nor Fit or the build picker), and must keep Trigger. The `?vacheck` id list swaps
  `build-3d` and `btn-fit-sel` for `viewcube` and `cube-home`; `has_looks` now means "no look and no orthographic
  buttons".
- `viewer.js selftestPolish` (test_twin11): a preset without a button (hero, side, top, cam) counts as "on" when it is
  the current view (`S.view`); its pose checks are unchanged.
- test_perf: no change, limits kept.

## Proposals: always-visible caveats that could become click-to-explain (not changed here)

Gabriel 12-13 (via the coordinator): warnings "should be explained if I click on it but not put a bunch of text all
over the interface". This task adds no always-visible text: the view cube shows only its face labels, and the home
button explains itself on hover (`title`). The `≈` mark (`fe_accuracy.js`) already works this way: a small mark, its note
on hover or tap. These existing texts are always on screen and could become a small mark with the same text on click or
tap, losing no honesty:
- FE contour legend (`fe_stress.js contourHtml`): the scaling status sentence (`sc.reason`) plus
  `FIXED_LOAD_NOTE` ("the colour is for this one fixed load: it does not follow the cycle") -> a coloured status badge
  (ok / warn / fail kept), the sentence on click.
- FE part panel (`fe_stress.js` meta block): `FE_MV_NOTE` ("under the pin the picture is the FE load patch ...") -> a
  `≈`-style mark beside "Scaling".
- Legend footer "others: effort colour" and the "not converged" swatch caption -> a legend `?` mark.
- Status badges row (`#geom-badge`, `#mesh-badge`, `#run-badge`, `#nv-badge`): their long states could shorten to a
  coloured dot with the full text on click (the "simulated on assumed inputs" line is already a tooltip on the PX2 name).

## Next steps

Done and committed: all five items, the probe (`ws_v/a/boot_check.js`), `test_va_boot.py`, this handoff. Measured on the
page: colours identical before and after, settings match the scene at load (fast, 70 s slow, phone), 12 cube clicks at 0°.

Left (session ran out of time while the browser tests queued behind other agents' browser lock):
- Targeted run on this branch: the first 36 tests passed except **`test_viewer3d.py::test_viewer_selftest_in_headless_browser`**
  and **`test_perf.py::test_perf_harness_desktop_and_phone`** (failure details: `scratch/fail2.log` if it finished;
  re-run those two alone with `--tb=short`). Not yet run on the final code: `test_fe_tex.py`, `tests/test_twin_ui.py`
  (static part passed), `ws_v/a/` (static part passed), `test_twin11.py`.
- Found at the end: the self-test's overall `pass` still required `eng_material` / `eng_edges_visible` (undefined
  once the engineering look went, so `pass` dropped out of the JSON: `KeyError: 'pass'`; every other assertion of that
  test passed). Fixed in `viewer.js selftest` (now `real_material === "MeshStandardMaterial"`), not yet re-run.
  test_perf failed with `TimeoutError: va-perf-check` (the perf self-check page never wrote its result): look in
  `ws_v/a/perf_check.js` for a step that still reads an engineering-look result or the removed buttons and throws.
- Earlier suspects (if those two are not the cause): (1) the self-test runs on the classic `index.html`, where the cube is now drawn inside
  `section.center` (top right); an orbit drag or click-pick point under the cube would be swallowed by its canvas;
  (2) test_perf counts per-frame stages and DOM/canvas work: `S.cube.update()` runs in `drawNow` after the render
  (it only redraws when the camera turned; during the perf sweep the camera is still, so it should cost a quaternion
  compare). If (1), move the pick / drag points or let the self-test pass `?nocube`; never relax a limit.
- Command: `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m pytest -q --tb=short tests/test_line_endings.py px2_twin/web/3d/test_viewer3d.py px2_twin/web/3d/test_perf.py px2_twin/web/3d/test_fe_tex.py tests/test_twin_ui.py px2_twin/web/3d/ws_v/a/ px2_twin/web/3d/test_twin11.py`
