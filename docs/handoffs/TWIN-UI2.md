# TWIN-UI2: workstation fixes (Gabriel 12-04)

**Status: done (12-04).** All four fixes are built, their before/after screenshots are taken and the targeted tests
pass from PowerShell.

## What's done

1. **The trigger section shows the carriage** (`ws/section.js` `drawCarriage`). It is drawn dashed behind the
   y = 0 cut, placed with the sample's carriage pose, and includes the rear pin with its CAD oblong slider in the
   as-built rear slot, the closer rod and the hook seat. The rear slider is coloured by the rear-pin pressure, and the
   footer gives the carriage x and that pressure. The window now also takes in the carriage at the rear stop.
   - Before/after: `docs/twin_ui/ui2/{before,after}_1_trigger_s104.png`, `_s120.png`
2. **Colours vanished between phases.**
   - **Cause:** payload samples 112–126 (latch close → pull-away, the 1.8 mm rear-stop over-travel) fall outside
     draw_force's string-x table (ends at −183.643) and outside carriage_statics' rear-pin table (ends at −180.843,
     from sample 108). The payload then has no load, so every effort `u` is null and the whole crossbow went grey; the
     carriage section even said "string is not on the hooks".
   - **Fix:** `effort.js` `holdRangeGaps()`. Only on samples whose `missing` says "outside <sim> range", each part
     holds its last value and is marked "held" (3D tag `u … held`, contour legend line, carriage section
     `p … held`, `held_from`). Nothing is interpolated or extrapolated.
   - Before/after: `{before,after}_2_workstation_s116.png`
3. **Oblong iglidur sliders in the carriage section** (`ws/mech.js`, outlines in
   `twin/slider_outlines_px2_2026-12-04.json`).
   - The outlines are cut from the CAD mesh by `checks/slider_outlines.py`. Front: 7.09 × 4.11 mm, centred, Ø3 bore.
     Rear: 9.06 × 6.10 mm, Ø5 bore, 3.52 mm behind the pin and 5.54 mm ahead (CAD-C).
   - The rear slot is drawn at its as-built 6.2 mm width, rear end −187.047. At the rear stop the slider's tail meets
     the slot end within 0.03 mm.
   - Before/after: `{before,after}_3_carriage_s100.png`, `_s120.png`
4. **Strings.**
   - One reader, `px2_twin/twin/string_spec.py` `string_spec()`, served at `GET /api/twin/string_spec`. In the page,
     `animate.js` `stringRun()` reads that route's answer.
   - `data/string_spec.json` is absent, so the reader returns the marked placeholder: **Ø2.0, offset 1.0
     (assumed)**. The 3D tubes, the cam legs, the trigger section and the carriage section all draw at that diameter
     instead of the CAD cord (2.993 mm).
   - Before/after: `{before,after}_4_hooks3d_s100.png`, `_camgroove3d_s100.png`, `_cam_s100.png`
   - Clearance check: `checks/string_clearance.py` (results in `audit_out/string_clearance_{before,after}.json`).
     It poses the CAD parts at each of the 241 samples and measures how deep each string tube goes into them.

## String clearance at Ø2.0: what is left, with the cause

The nut seat and both cam grooves are clean at Ø2.0. At Ø2.993 they were 0.39 mm and 0.10 mm deep.

No drawn centreline lies inside any part. Every depth is ≤ r, so no path is wrong by more than half a diameter.

| contact | depth | cause | owner |
|---|---|---|---|
| String on PlateSliderV3 / _M (carriage hook plates), draw–pull-away | 1.0 = r | The string bears on the hook's rear-facing face (normal −x) and on the plate's inner face (y 8.1). draw_force's hook arc R1.5 is the notch-edge radius, so it is a contact line in plan, not the centreline (that would be R1.5 + r). | STR-MODEL item 1 |
| Cable on CableKnob and its M6x16 screw, every phase | 1.0 = r | The cable plane z 21.29 lies on the knob face (normal −z): a contact line. | STR-MODEL item 1 |
| String on BoltGuide walls | 1.0 = r | Real CAD interference: the walls reach the string plane (BAL-05 cut not done yet, DESIGN_LOCK §6). | CAD |
| Cable on LeftCam, after_shot only | 0.18 | The cable shape is held from the launch while the cam pose keeps moving. | payload (held shape) |

## Decisions

- **No path offset in the viewer.** The payload paths are drawn as they are, at the string's diameter.
  - Why: the sims declare these paths centrelines (cam pitch curves; the hook arc "of the string centreline"). Every
    contact found has depth ≤ r. Offsetting in the page would hide a physics error that STR-MODEL is tasked to fix in
    the sims, and it would break `test_strings_are_tubes_with_marks` (tube points = shape points).
  - Alternatives: push the tubes out of the CAD parts (cosmetic, hides the error); offset by hand-coded seat normals
    (duplicates STR-MODEL's work).
  - The offset is still read through the one function, ready for STR-MODEL.
- **Hold, not interpolate, across a sim's table end.** The rear stop is the most loaded point, so the held value is
  a lower bound. It is marked held, never shown as a new number.
  - Alternative: leave the parts blank. The spec says never show blank.
- **The rear slider and slot are drawn as built (Ø5 / 6.2, CAD-C)**, while carriage_statics' pressure still comes
  from its Ø3 rear-pin model. The footer says so.

## Tests (12-04, from PowerShell)

`C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m pytest tests/test_line_endings.py tests/test_api.py tests/test_twin_consistency.py tests/test_twin_ui.py px2_twin/web/3d -q`:
**78 passed, 0 failed, exit 0.** The viewer self-tests are included. The new tests are in `px2_twin/web/3d/test_twin_ui2.py`.

- The first run found one bug: `string_spec()` crashed on a spec file outside the repo (`relative_to`). The fix is
  in the reader, not in the test. A file outside the repo now keeps its absolute path as `source`.
- Main's test fix `e8a7e62c` is cherry-picked unchanged. The front page is the workstation, and the 2D panels test
  reads `/panels`.
- Browsers: `browser_life.leftovers("px2")` returns `[]`. No videos were made.

To redo the screenshots, start the server with `python -m px2_twin.cli serve --port 8794`. The capture commands are
`ws_stills` with `|crop:<selector>` (added in TWIN-UI2), samples 100, 104, 116 and 120.
