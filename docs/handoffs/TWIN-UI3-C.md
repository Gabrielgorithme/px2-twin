# TWIN-UI3-C: workstation variation C, focus and context (Gabriel 12-05)

**Status: done (12-05).** The page is at `/web/3d/ws_v/c/index.html` (default build `p2_pick`). All its files are in
`px2_twin/web/3d/ws_v/c/` (`index.html`, `c.css`, `c.js`). No shared file was edited and no shared module was
copied: `viewer.js` and `ws/workstation.js` are imported unchanged, and they find every window by its id, as on
`ws.html`. The page only arranges the windows.

## The idea

- **The stage.** One large window, chosen by the timeline phase:

  | phase | window on stage |
  |---|---|
  | rest, catch, draw | 3D assembly |
  | latch, stow, trigger pull, release | trigger section |
  | launch | string and cable tension |
  | after-shot | shot energy split |

- **The rail.** The other 14 windows stay live as miniatures in a fixed order, so nothing reshuffles. When the 3D view
  is not on stage it is the 2 × 2 miniature at the top. A dot before a miniature's title marks the windows that matter
  in the current phase.
- **Focus.** Click a miniature and it swaps onto the stage. The focus is then pinned until you press
  **follows phase** again. `?focus=<key>` opens with that window pinned.
- **2D and 3D together.** They are always on screen together: whatever is on stage, the others are live next to it.
- **The spine.** The timeline is the page's spine at the bottom: the 12 cursor values in large type, the strip lanes,
  the phase bands with the cursor, then one row of controls.

## Function map: where each function of today's workstation lives

| Function (ws.html) | Where in C |
|---|---|
| 3D view (CAD mesh posed by the payload, coloured by u) | stage when the phase is draw (or when clicked), else the 2 × 2 miniature |
| Camera presets Hero/Side/Top/Trigger (cut-away)/Cam, Iso/Top/Side views, Fit, Realistic/Engineering, follow bolt | the 3D window's own tool bar, top right, shown when the 3D view is on stage (views renamed Plan / Elev.) |
| Cut-away chip "show all" | over the 3D view, top left (viewer) |
| Trigger section | stage in latch/stow/trigger/release, else a miniature |
| Carriage, pin, cam and linkage sections | miniatures; click to focus |
| 7 curves (draw, hand, iglidur, strain, latch, shot tension, bolt speed) | miniatures; shot tension is on stage at launch |
| Energy split, validation table | miniatures; energy on stage after the shot; also opened by clicking the headline numbers |
| Header tiles (shot energy, bolt speed, checks, sims, measured) | top bar, 26 px numbers; a click focuses the matching window |
| Load / allowable legend (10 bands, above 1.0, no model, no value now, max part) | one row under the stage, shown when the window on stage is coloured by u (3D, trigger, carriage, pins, cam) |
| Readouts row (12 values at the cursor, held / none states) | spine, top row, 20 px values |
| Five-lane strip (three lanes in ws mode), scrub on the strip | spine (unchanged lanes, same scrub) |
| Timeline: bands, cursor, slider, ◀ Play ▶, speed, loop, phase chips | spine |
| Load / Shoot / Load and shoot | spine, control row |
| Slow motion, bolt slider, reference bolts, dry fire, string EA, shot status (computing, bolt drawn, assumed) | **Shot settings** sheet (spine) |
| Raw sample, animation status | **Raw sample** sheet (spine) |
| Build selector | top bar, next to the name |
| Parts tree and filter | **Parts** sheet (top bar) |
| Selection, checks panel, load-colour legend, overlays, force arrows and scale, notes | **Inspector** sheet (top bar) |
| Sources badges: CAD, geometry, sims | **More** sheet; the "N sims NOT AUDITED · none validated" badge stays in the top bar |
| 2D panels link, presentation and record modes (`?present`, `=shot`, `=trigger`, `=45`, `?record`, `=45`) | **More** sheet links; the modes work on this page (below) |
| String diameters, held / no-value colour states | unchanged: they are drawn by the shared modules (3D strings, the section's `string Ø`, hatched / held / grey) |
| Shot clock (slow motion, t since release, "not to time scale") | stage header, right. It was hidden on ws.html |

- **Presentation modes.** The top-bar tools and the control row are hidden.
  - `?present=shot`: 3D on stage, with the tension, bolt speed, energy and validation windows in a wide column.
  - `?present=trigger`: trigger section on stage, with the 3D view and the latch forces.
  - `?present=45`: the stage above four miniatures.
- **Record tour.** `record.js` sets `focus-sec` / `focus-matrix` on the body. `c.js` watches those classes and puts
  the trigger section or the validation table on stage.

## What left the main screen, and why

- **Sheets.** The tool strip (four groups, about 30 controls), the parts tree, the inspector and the source badges now
  open from three buttons. They are used now and then, not watched.
- **Shot settings and raw sample.** Shot settings (eight controls plus the long status line) and the raw sample are
  sheets too. They set up a run; they don't follow the cursor.
- **Titles.** Each window's long title and its source name show only on the stage header, or on hover for a
  miniature. A miniature carries a 2–3 word title.
- **The subtitle line.** "picked build: cam D, … nothing measured yet" moved to the hover text of the brand. The
  "measured 0 / bench tests pending" headline and the NOT AUDITED badge still say it on screen.

## Design rules set here

- **Type.**
  - 13 px for labels and body, 15 px for the stage title, 20 px for cursor values, 26 px for headline values.
  - Numbers are in the mono face; units are muted 13 px.
  - No HTML text under 13 px on desktop. Two exceptions:
    - The phone uses 12 px for labels.
    - The tables in the energy and validation windows are zoomed 1.25 on stage, so their 11 px becomes 13.75 px.
- **Spacing.** An 8 px grid; tiles have an 8 px gutter.
- **Lines.** 1 px rules and 2 px corners. No shadows, gradients or glow.
- **Colour** is used only where it means something: load / allowable bands, series, limits, status, and one dot per
  phase. The phase colours are muted for the light theme (`c.css`), replacing the viewer's dark-theme colours on this
  page only.
- **Miniatures.** A miniature is the real window laid out at twice the tile size and scaled to 0.5 (0.4 for the HTML
  tables, 0.8 in the presentation columns). It is the same drawing as the full window, live at the cursor, with no
  separate thumbnail code.
- **Phone (≤ 767 px).**
  - Order: the stage (58 vh), 8 cursor values, a sideways-scrolling row of miniatures, then the timeline and its
    controls pinned at the bottom.
  - The 3D tool bar scrolls sideways. The sheets open from the bottom.
  - The phase bands keep only their colour; their names are on the chips.

## Checks (12-05)

- **Screenshots** (`docs/twin_ui/v_c/`), from PowerShell, one headless browser per size, each closed by
  `browser_life.Headless`; no leftover capture browser after the runs.
  - `c_desktop.png`: 1920 × 1080, sample 91, draw, 3D on stage.
  - `c_desktop_section.png`: sample 205, trigger pull. The trigger section came onto the stage by itself.
  - `c_phone.png`: 375 × 812 at 2×, sample 205.
- **Health.** No console errors. On the phone the document is 375 px wide (no sideways scroll).
- **The viewer's `selftest=shot` on this page:** the same result as on `ws.html`, field for field. Both fail
  `slider_ok` and `dry_ok` because the workstation posts its dense timeline too (2 posts where `index.html` expects
  1), not because of the layout. The moved controls answer: bolt 300 gr gives 38.02 m/s, dry fire shows its chip, and
  the checks panel opens.
- **Viewer self-tests from PowerShell (rerun 12-05):** the targeted run passed, 74 of 74, in 22 min on a PC loaded by
  the parallel UI3 tasks. It includes the headless viewer, shot, effort and polish self-tests, at desktop size and at
  390 px. The slowest were `test_api_routes` at 220 s and `test_viewer_selftest_in_headless_browser` at 218 s. Both
  predate this task and neither loads `ws_v/c/`. That is why the earlier attempt went past the orchestrator's limit.
- **Present modes.** `present=shot`, `present=trigger`, `present=45` (1080 × 1350) and `record` at t = 40 s were
  rendered and looked at (scratch, not kept).

## Decisions

- **Same modules, rearranged by id, rather than copying `workstation.js` and the drawing modules.**
  - Alternatives: copy them to get hooks for font sizes and thumbnails.
  - Why: no fork to keep in step. Every number on the page stays the one `ws.html` shows.
  - Cost: the canvas annotations (axis ticks, section labels) and the timeline's event tags keep the shared 11 px.
    They are figure annotations, not interface text. Raising them needs a font option in `ws/plot.js` and
    `ws/sec2d.js` (an idea for later).
- **Tiles are moved in the DOM between the stage and the rail, rather than placed with CSS grid areas only.**
  - Why: the phone needs the stage and the rail as separate scroll regions.
  - It is safe: moving a canvas keeps its WebGL context, and the plots and sections redraw through their own
    ResizeObserver.
  - Window ids are `c-*`, not `w-*`, so `ws.css`'s presentation rules for `#w-view` and the others don't touch this
    page.
- **Which window goes on stage in each phase.**
  - Draw → 3D. Latch and trigger → trigger section. Launch → string/cable tension. After-shot → energy split.
  - Alternative: 3D for the launch too. I chose the tension plot so that each of the four phases Gabriel named shows
    a different main view, while the 3D view keeps playing the shot in its 2 × 2 miniature.
  - It is one line in `c.js` (`FOCUS`) if he prefers the 3D view.
- **Miniatures by scaling, not by a second simplified drawing.** True live thumbnails, no new drawing code, and the
  same pixels as the focused window.
- **The load legend sits in its own row under the stage, not over the view.** Floating over the view, it covered the
  section's footer.
- **On the phone, the shot status goes to the Shot settings sheet, and the band names and event tags are hidden.**
  At 375 px they overlapped; the phase chips carry the names.
