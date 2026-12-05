# TWIN-HATCH: the no-value stripes in the 3D view, much more subtle (Gabriel 12-05 14:10)

## What changed
- `px2_twin/web/3d/effort.js`: the shader's hatch mix 0.6 → 0.2 (`NO_SIM_HATCH_MIX`). Stripe width unchanged (1.6 px in
  the shader, 1.5 px in CSS).
- The legend swatch (`NO_SIM_CSS`, used by viewer.js and workstation.js) takes its stripe colour from the same blend:
  `NO_SIM_HATCH_RGB` #d9cfe6 → #776384, which is #d9cfe6 at 20 % over #440154 in linear RGB.
- `px2_twin/web/3d/viewer.css`: the tree tags `.ef-tag.nm` / `.ef-tag.nv` take the same #776384 stripe, so the tags
  match the parts.
- Screenshots: `docs/twin_ui/hatch/before.png` and `after.png` (light theme, sample 100, whole view).

## Numbers
- Stripe colour on a hatched part, sRGB (simulated: the mix done in linear RGB, as the shader does):
  - before (0.6): about #b1a5bd, a light lilac, on the #440154 purple: contrast about 6.5 : 1.
  - after (0.2): #776384, a muted mauve: contrast about 2.8 : 1 against the purple (WCAG-style ratio of the sRGB
    values, computed; the picture is what counts).
- Shader stripe width 1.6 px (screen space), period 7 px. Not changed.

## Decisions
- **Decided: mix 0.2, not 0.15.** Gabriel's range was 0.15–0.2 and the task said the stripes must still be visible
  up close. At 0.15 the stripe is #6d567a, close to the bare purple. The after picture shows the stripes on the purple
  parts in the main view, still readable. I did not take a close-up crop; the full-view picture is the one checked.
- **Kept the stripe width** (1.6 px). A thinner stripe at this mix would be lost on a phone at 2× and the task said
  keep the width or slightly thinner.
- **Legend colour computed from the blend, not a new hand colour.** One number (`NO_SIM_HATCH_MIX`) drives the
  shader; the legend colour is the same blend, written as a hex in `NO_SIM_HATCH_RGB` with its origin in the comment.
  If the mix changes again, change both.
- **Also changed the tree tags in `viewer.css`.** They use the same stripe and sit next to the 3D parts; leaving them
  at the strong colour would give two cues for one meaning. This is the same cue, not new work.
- **Not changed:** the 2D sections' hatch (light grey, not purple), the limb colour in the cam view (UI4-A's file),
  and the self-test text. `va_look.js` checks `hatched === true`, not the strength, so it still passes unchanged.

## Tests
- `tests/test_line_endings.py px2_twin/web/3d`: see the run2_result.
- `px2_twin/web/3d/ws_v/a/test_va_look.py` and `px2_twin/web/3d/test_effort.py`: see the run2_result.
- Screenshots: `px2_twin/web/3d/ws_v/a/ui4b_shots.py --only light` against the app server, before (old code) and after
  (new code). Each page's own `?vacheck` passed (min text 13 px, no overlaps).
