# TWIN-UI3-A: twin workstation, variation A "One canvas" (Gabriel 12-05)

**Page:** `/web/3d/ws_v/a/index.html` (default build `p2_pick`, as `ws.html`). The files are `px2_twin/web/3d/ws_v/a/`:
`index.html`, `a.css`, `a.js`, `va_shots.py` (screenshots), `test_ws_v_a.py`. No shared file was edited.

**How it works:** the 3D assembly fills the whole screen. The five mechanism sections float on the left and the seven
curves on the right, as quiet semi-transparent panels. A hairline leader ties each section to its part in 3D. One
slim timeline runs along the bottom. The page loads `viewer.js` and `ws/workstation.js` **unchanged**. It keeps
every control id of `ws.html`, so every window is the same code drawing the same payload numbers. Only the layout
is new (`a.css`, and a little wiring in `a.js`). The page computes no number.

Screenshots in `docs/twin_ui/v_a/`:
- `desktop.png`: 1920 × 1080, sample 100 (latched).
- `desktop_focus_trigger.png`: the trigger section focused, sample 205 (last trigger-pull sample). The camera has
  moved to the Trigger cut-away.
- `phone.png`: 375 × 812 at 2×.

## Function map (today's workstation → where it lives here)

| Function | Where |
|---|---|
| 3D view (orbit, pick, colour = load / allowable) | the whole screen. The camera frames the free area between the panels |
| Camera presets Hero / Side / Top / Trigger (cut-away) / Cam, Fit | top bar, always visible |
| Look Realistic / Engineering; ortho views Iso / Top / Side; follow the bolt; preset select | **More** popover |
| Build selector | top bar, next to "PX2" |
| Sources badges (CAD, geometry, sims, no-value count) | **More** → Sources |
| Parts tree, Inspector (selection, load colour legend, overlays, force arrows and scale, notes) | **Parts** / **Inspect** buttons (the same drawers) |
| 2D panels link, classic workstation | **More** → Modes |
| Headline: shot energy, bolt speed, checks passed, sims, measured 0 | top right, 26 px numbers. Click energy or speed → energy split; click checks → validation status |
| Banded load / allowable legend, most loaded part | top-left corner of the 3D area, with no box |
| Read-outs at the cursor (12) | two rows of 20 px numbers over the 3D view, above the timeline. Hover shows the source and basis |
| Trigger section (slider and carriage drawn in) | left panel, the tallest. Click its title → large, and the 3D goes to the Trigger cut-away |
| Carriage, pins, cam, linkage sections | left panels. Click a title → large (cam → the Cam camera) |
| Draw force, hand force, iglidur W300, limb strain, latch contacts, string and cable, bolt speed curves | right panels, small multiples. Click a title → large |
| Energy split and slider cross-check | panel on demand (headline click, or More → Panels) |
| Validation status table | panel on demand (headline "checks" click, or More → Panels) |
| Timeline: play, step, speed, loop, scrub, phase bands, event marks | bottom bar. Sample counts and event names show while the pointer is on the track |
| Shot controls: Load / Shoot / Load and shoot, slow motion, bolt mass, reference bolts, dry fire, string EA | **Shot ▴** tray above the timeline |
| Phase chips, the three cycle-trace lanes (scrub surface), raw sample | **Shot ▴** tray |
| Presentation 16:9 / trigger / shot / 4:5, record tour (`?present=`, `?record`) | the URLs as before, also linked in More → Modes. Chrome is hidden in these modes |
| Held / no-value / no-model colour states, string diameters | unchanged: drawn by the shared windows and the 3D |
| 3D only | More → Panels → Hide panels |
| Phone | header, then 3D (36 vh), one swipe row of read-outs, tabs Sections / Curves / Energy / Checks, sticky timeline. A panel title opens it full screen |

## What left the main screen, and why
- **Tool strip** (look, ortho views, follow bolt, preset, source badges): you set these once, you don't watch them.
  They are in More.
- **Subtitle line** (build description, frame B, "simulated on assumed inputs"): it is now the tooltip on "PX2". The
  run badge carries the same words in More.
- **Panel source tags** (`draw_force`, `carriage_statics`…): they appear when you hover a panel, or when it is
  focused.
- **Energy split and validation table:** they were always on. Now they open from the headline numbers that summarise
  them.
- **Shot bar, phase chips, cycle-trace strip, raw sample:** in the Shot tray. The track's bands already name the
  phases.
- **Band sample counts and event-mark names on the timeline:** they show on hover.

## Design rules set for this variation
- **Type:** HTML text is at least 13 px everywhere, measured by the self-check: 13 px labels and units, 13 px
  semibold panel titles, 15 px when a panel is focused, 20 px read-out values, 26 px headline values. One sans
  (Segoe UI) and one tabular mono (Consolas) for numbers. Units are muted.
- **Spacing:** an 8 px grid. Panels are 8 px apart and 16 px from the screen edge. The rails are 440 / 380 px wide
  (470 / 400 from 1700 px up). A focused panel is about 50 % of the width.
- **Colour:** ink #1d2228, muted #5a636e, hairline rgba(29,34,40,.14), panels rgba(251,252,253,.86), accent #0067b8
  only for state (on, focus, leaders). Colour inside the figures is the shared code's. No shadow, glow, neon or
  gradient of my own. The light viewport ramp is the shared workstation's.
- **Disclosure:** detail comes on hover (sources, track labels), on click (focus, tray, panels on demand) or in More.
  There is no paragraph text on the main screen.

## Decisions
- **Reuse the shared modules unchanged, keep every element id, change only layout.**
  - Alternatives: copy `workstation.js` / `plot.js` into the folder and restyle them.
  - Why: this disturbs least. All functions stay exactly the same code, later fixes to the windows reach this page
    by themselves, and Gabriel can mix the variations because they differ only in layout.
- **Figure text inside the canvases stays at the shared 10–11 px.**
  - The 13 px floor is met for every HTML text. The axis and tag labels are drawn by `ws/plot.js` and `ws/sec2d.js`
    with fixed font constants.
  - Lifting them would mean editing shared files or forking them. Focus mode gives a large figure instead.
  - See the ideas: one font-scale option in the shared plot code would lift every variation.
- **The camera frames the free area between the rails.**
  - How: a page-local patch of the viewer camera's `updateProjectionMatrix` sets a three.js view offset and the free
    area's aspect. `viewer.js` itself is untouched.
  - Why: with the 3D full-screen, the presets would otherwise centre the assembly behind the panels.
  - Picking, labels and presets all use the same projection, so they stay consistent.
  - Alternative: shrink the 3D canvas between the rails. That loses the "one canvas" look.
- **Leaders:** always drawn for the five sections, and for a curve only while it is hovered. Twelve permanent lines
  were clutter.
- **Focusing a section** opens it on its own side and keeps the opposite rail. So 2D section, 3D close-up and curves
  stay together.
- **Phone:** one group of panels at a time under tabs, so the trigger section and the 3D both fit on the first screen.

## Tests (12-05, PowerShell)
- `px2_twin/web/3d/ws_v/a/test_ws_v_a.py` (5 tests, part of the `px2_twin/web/3d` target):
  - Static checks: every ws.html id kept, shared modules loaded, no external URL, LF.
  - Two headless `?vacheck=1` runs, desktop and the phone layout. They check: 5 sections and 7 curves visible next to
    the full-screen 3D, every visible window inked, smallest HTML text ≥ 13 px, no panel overlap, view offset on,
    ≥ 3 leaders, focus ×2 width with the Trigger camera, Escape closes it, the headline opens the validation table,
    the cursor scrub reaches the windows.
- `va_shots.py` ran the same check on all three screenshots: pass.
- Browsers are closed by `browser_life.Headless` and `dump_dom`. `leftovers("px2")` → `[]`. No videos.
- Redo the pictures: start `python -m px2_twin.cli serve --port 8795`, then run
  `python px2_twin/web/3d/ws_v/a/va_shots.py --url http://127.0.0.1:8795`.
