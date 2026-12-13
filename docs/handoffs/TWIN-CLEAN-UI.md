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

Filled from `scratch/new_probe.json` / `scratch/base.json` (probe: `px2_twin/web/3d/ws_v/a/boot_check.js`, runner `?bootcheck=`).

PROOF_TABLES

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
