# TWIN-UI4-A: variation A is the workstation, and the section content (Gabriel 12-05)

Spec: `run2/specs/TWIN-UI4.md`, section TWIN-UI4-A. Pictures: `docs/twin_ui/ui4_a/before_*.png` and `after_*.png`,
made by `px2_twin/web/3d/checks/ui4a_shots.py` (one headless browser, closed in a `finally` by
`browser_life.Headless`; no video). Each picture is the panel focused by a click on its title, at the sample named.

## What changed
1. **"/" opens variation A.** `px2_twin/api/server.py` redirects "/" to `/web/3d/ws_v/a/index.html?build=p2_pick`.
   The classic workstation stays at `/web/3d/ws.html` (unchanged, also in A's More → Modes) and the 2D panels at
   `/panels`. `tests/test_api.py` checks the redirect target, that it loads, and that `ws.html` and `/panels` still load.
   Picture: `after_desktop.png` (opened from "/").
2. **Trigger section: the closer bushing.** The trimmed iglidur bushing on the split closer rod is drawn around the rod,
   placed with the sample's carriage pose. The outline is latch_contact's own (the payload's
   `parts.carriage.geometry_ref.bushings_C`, the one on `closer_rod_C`; it follows the carriage within 0.001 mm,
   `bushings_C_max_dev_mm`). It has no stress model, so it is hatched, with an iglidur-brown outline and the label
   "closer bushing, iglidur / x2, either side of the nut" (CAD-GAB2 item 3). Before / after: `*_item2_trigger_closing.png`,
   sample 108 (closing the nut, carriage x −180.9 mm).
3. **Cam view never blank.** Samples 112–126 (index 111–125 of 241: the last part of the close and the start of
   pull-away, the rear-stop over-travel) have no cam pose, limb or string shape in the payload (simulated: draw_force's
   answer stops there). The cam view now draws the nearest sample that has one (s. 112 or s. 128, cam 174.8° / 174.7°,
   full draw), with that sample's shapes, values and effort. It is marked held: an amber badge "held: cams at s. N, the
   nearest with a cam pose (none here)" and "held (s. N)" in the footer. Before / after: `*_item3_cam_latch_overtravel.png`,
   sample 115.
4. **The real cam outline.** New `px2_twin/web/3d/checks/cam_outline.py` cuts the CAD LeftCam mesh in plan and writes
   `px2_twin/web/3d/twin/cam_outline_px2_2026-12-04.json` in the cam frame of the mechanism geometry (axle and phi from
   the partmap's rigid fit, residual 0.0004 mm). Two layers: cable (z 19.1–23.3) and string (z 23.3–27.4). Each has the
   rim (filled), the groove bottom (dashed), the holes (bearing bore r 5.0, post hole r 3.5, four lightening holes) and
   the cable layer's R8 boss. The build's tracks (cam D) are drawn on top as thin lines. Check, from CAD: the primary
   track lies on the CAD string-layer rim within 0.024 mm (max, 210 points). The cable track lies on the cable-layer rim
   within 0.013 mm median, 1.93 mm p90 and 4.55 mm max: the run's cable track is a full R11 circle, and the CAD hub is
   not round where the cable is anchored. Before / after: `*_item4_cam_outline.png`, sample 60.
5. **The top view replaces the pins view.** The pins panel (`#w-pins`) of variation A is now "Top view". It shows the
   old 2D panels' top view (`web/panels/top_xy.js`) on the payload: both upper limbs (effort fill), both cams (CAD
   outline + tracks, the right one mirrored and placed with its own pose), the string and the cable of each side at the
   string spec's diameter, the carriage pins across the rail, and the centreline. The window is fixed over the whole
   cycle. Tp, Ts, axle load, limb tip angle and limb u are in the footer. It holds the cams in the over-travel like
   item 3. Before / after: `*_item5_top_view.png`, sample 100.
   **Where the pins view's numbers are:** behind a click. A "Pin loads" button in the panel's top-left corner swaps to
   the unchanged pins section (per-slider pressure now, slider_beam's full-draw peak in grey, slot normals), and
   "Top view" swaps back (`after_item5_pin_loads.png`). The top view's footer also shows the worst slider pressure per pin
   now ("pins front 14.6 · rear 14.6 MPa (Pin loads ▸)").

Files: `ws/mech.js` (`camSampleAt`, `drawCamPlan`, `TopSection`, `PlanAndPins`, CamSection), `ws/section.js` (bushing),
`ws/workstation.js` (loads the cam outline, passes the sample index and the payload, mounts `PlanAndPins` where the page
asks with `data-plan="top"`), `api/server.py`, `tests/test_api.py`, the new check and json, and
`ws_v/a/index.html` (one line: the `#w-pins` title, anchor and `data-plan="top"`; no id changed). `ws/sec2d.js` and
`ws/panels.js` were not needed. Files owned by TWIN-UI4-B/C: only that one line of `ws_v/a/index.html` (a.css and
a.js untouched). The string-drawing function (STR-SEAT's) is not edited. The top view draws the payload's string paths
with its own few lines.

## Decisions
- **Closer bushing outline from latch_contact (payload), not a new CAD cut.**
  - Alternatives: cut the bushing from the CAD mesh like the sliders; or draw a circle.
  - Why: latch_contact closes the nut with exactly this outline, so the section shows the shape the sim uses. It is
    already in the payload, in frame C, and rigid with the carriage to 0.001 mm.
- **Held cam = the nearest sample by index that has a cam pose, drawn whole (pose, shapes, values, effort).**
  - Alternatives: hold only the pose and leave the strings out; or interpolate.
  - Why: the nearest sample is a simulated state at full draw (cam 174.7–174.8° on both sides of the gap). Mixing in
    this sample's values would draw a state that was never solved. Interpolating would invent a pose. The badge says
    which sample it is.
- **Cam outline cut from the CAD mesh, at build time, into a json (like `slider_outlines`).**
  - Alternative: draw the outline from string_opt's cam-D segments.
  - Why: the build has only the groove pitch lines, with no body, posts or holes. The CAD LeftCam carries the cam-D
    primary track to 0.024 mm, so it is this build's cam. The page falls back to the tracks alone if the json is missing.
- **Pin loads behind a click, not as labels on the top view.**
  - Why: the sliders are 3 to 5 mm wide, and at the top view's scale (about 0.75 px/mm in the rail, 2.7 px/mm focused)
    labels per slider would sit on top of each other.
  - The whole pins section stays one click away in the same panel, unchanged. The worst value per pin is in the footer.
- **`PlanAndPins` only where the page asks (`data-plan="top"`).**
  - Why: `ws.html`, the classic page, keeps its pins view as it was, and the same `workstation.js` serves both pages.

## Tests (12-05, PowerShell)
- Targeted: `python -m pytest tests/test_line_endings.py tests/test_api.py tests/test_twin_consistency.py px2_twin/web/3d`.
  This includes the A page's two headless `?vacheck=1` self-checks (5 sections, 7 curves, every window inked, text
  ≥ 13 px, no overlap). Result in the session's result block.
- Pictures: `python px2_twin/web/3d/checks/ui4a_shots.py --url http://127.0.0.1:8795 --tag after` (server up first).
  The "before" set was taken on the unchanged code, from `ws_v/a` directly.
