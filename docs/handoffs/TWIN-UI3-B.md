# TWIN-UI3-B: twin workstation, variation B "instrument grid" (Gabriel 12-05)

**Status: built (12-05).** `/web/3d/ws_v/b/index.html` (default build `p2_pick`) is a test-bench console: a strict grid
of equal tiles, the 3D view two by two, every other tile = one label, one big number at the cursor, one graphic. 2D
and 3D are on screen together at all times. No shared file was edited.

- Page: `px2_twin/web/3d/ws_v/b/index.html`, `b.css` (layout), `b.js` (tile headers, pages, focus, menus).
- Screenshots: `docs/twin_ui/v_b/desktop.png` (1920 × 1080, cursor in the draw), `desktop_focus.png` (trigger section
  enlarged, cursor in the trigger pull), `phone.png` (375 × 812, mobile emulation).
- Capture and layout self-check: `ws_v/b/stills_b.py` (one headless Edge, closed with its process tree in a
  `finally`; `--modes` also shoots the four presentation modes and the record tour into a folder of your choice).
- Static test: `ws_v/b/test_ws_v_b.py` (every id of ws.html is on the page; every window sits in a tile; served).

## How it is built

The page keeps **every element id of `ws.html`**, so the shared `viewer.js` and `ws/workstation.js` find their windows
and draw into them unchanged. Only the arrangement is new. `b.js` reads `window.PX2WS.P`, the payload the workstation
already holds, and shows one value per tile with `sampleValue` (series.js). That is the same payload sample the
windows draw. Static tiles show a payload field as it is. Nothing is computed in the browser, and the API and the sims
are untouched.

## Layout (desktop 1920 × 1080)

```
 PX2 digital twin  [build ▾]      15.07 J shot energy · 41.2 m/s bolt · 48/54 checks · 8 sims · 0 measured   Sources ▾ Present ▾ Parts Inspector
 ┌──────────── 3D assembly ────────────┐┌ Trigger ───────┐┌ Carriage ───────┐
 │ draw  simulated   Hero Side Top …   ││ 533.9 N        ││ 1.9 MPa         │
 │                                     ││ Section|Forces ││ Slots|Pins|vs dr│
 │                                     │├ Cam ───────────┤├ Linkage ────────┤
 │                                     ││ 196.5 N axle   ││ 35.8 N hand     │
 └─────────────────────────────────────┘└────────────────┘└─────────────────┘
 ┌ Now ───────────┐┌ Cocking curves ┐┌ Shot curves ───┐┌ Energy ────────────┐
 │ 61.8 mm draw   ││ 59.2 N         ││ 59.8 N / m/s   ││ 13.76 J | Validation│
 └────────────────┘└────────────────┘└────────────────┘└────────────────────┘
 three traces across the cycle · ◀ Play ▶ 1× loop  Shot ▴ · timeline with the phase bands
```

## Function map: where each function of ws.html lives now

| Function (ws.html) | Where in variation B |
|---|---|
| 3D view (orbit, pick, parts coloured by load / allowable, labels, force arrows, hover/pin tip) | Tile "Assembly", 2 × 2, top left. Headline = the phase at the cursor and "simulated / not simulated" |
| Camera presets Hero, Side, Top, Trigger (cut-away + "show all" chip), Cam | Inline in the Assembly tile header (on a phone: in its View ▾ menu) |
| Look (Realistic / Engineering), View (Iso / Top / Side), Fit, follow bolt | Assembly tile → **View ▾** |
| Load / allowable contour legend, held / no-model / no-value swatches, most loaded part | Over the 3D view, top left (as before, lighter, 13 px) |
| Trigger section (XZ at y = 0, layer stack) | Tile "Trigger", page **Section**. Headline = nut on sear (N) |
| Latch contact forces through the trigger pull | Tile "Trigger", page **Forces**. Headline = finger force (N) |
| Carriage in its slots (sliders coloured by flank pressure, GO / NO-GO line) | Tile "Carriage", page **Slots**. Headline = front flank pressure (MPa) |
| Pin section (W300 sliders) | Tile "Carriage", page **Pins**. Headline = rear flank pressure (MPa) |
| Iglidur W300 flank pressure vs draw (target and limit lines) | Tile "Carriage", page **vs draw** |
| Cam and limb tip (plan) | Tile "Cam". Headline = axle load (N) |
| Cocking linkage (side) | Tile "Linkage". Headline = hand force on the lever (N) |
| Read-outs row (12 values at the cursor, held / none marked) | Tile "Now": 4 × 3 grid. Headline = draw (mm), or time since release (ms) after the shot |
| Draw force, hand force, limb strain vs draw | Tile "Cocking curves", pages **Force**, **Hand**, **Strain** (headline follows the page) |
| Shot: string and cable tension, bolt speed vs time | Tile "Shot", pages **Tension**, **Speed** |
| Where the shot energy goes, the two shot models, the slider cross-check | Tile "Energy", page **Energy**. Headline = bolt energy at exit (J) |
| Validation status (per subsystem) | Tile "Energy", page **Validation**. Headline = simulations audited / total |
| Header tiles (shot energy, bolt speed, checks, sims, measured) | Top bar, five large figures |
| Build selector | Top bar, next to the name |
| Sources badges (CAD, geometry, sims, no-value) and the build line | Top bar → **Sources ▾** (also a link to the classic ws.html and to /panels) |
| Parts tree / Inspector (selection, load colour, overlays, force arrow scale and families, notes, checks panel) | Top bar buttons **Parts** / **Inspector** (drawers over the grid, as before) |
| Master timeline, phase bands, five-lane strip | Footer: three traces (draw force, latch contacts, bolt speed) and the timeline. The strip is also a scrub surface |
| Play, step, speed, loop | Footer, left |
| Load / Shoot / Load and shoot, slow motion, bolt mass and reference bolts, dry fire, string EA, phase chips, raw sample | Footer → **Shot ▴** (a panel above the timeline) |
| Presentation modes (16:9, shot, trigger, 4:5) and the record tour | Top bar → **Present ▾** (`?present…`, `?record…` on this page). The tiles open up and the windows take ws.html's presentation areas. The read-outs go back over the 3D view |
| String diameters (Ø in the section footers) | Unchanged, in the section windows |
| Held / no-value colour states | Unchanged in the windows. Tile headlines also show them: grey "—" + "no value now", or a lighter number + "held" |
| Enlarge a window (new) | ⤢ on every tile (or double-click its header): the tile spans three columns, with the 3D view and the read-outs beside it. Esc or ✕ to go back. `?focus=trig` (etc.) opens focused |

## What left the main screen, and why

- **The tool strip** (Look, View, Fit, follow bolt, Sources, Preset, 2D panels link): one row of 20 small controls.
  Only the camera presets stay visible, because they are used constantly. The rest went into two menus.
- **Window title bars and their source lines** (`draw_force`, `carriage_statics`, …): the tile label replaces the
  title. The source shows as a tooltip on the label.
- **The read-outs bar over the 3D view**: it moved to its own "Now" tile, so the 3D view is clear of overlays apart
  from the legend.
- **The shot row and the phase chips**: behind "Shot ▴". The phase bands on the timeline still show and jump to
  phases.
- **The build sentence under the title**: in Sources ▾ and in the brand tooltip.
- **The "n warn · n fail" and "bench tests pending" sub-lines of the header**: the Validation page carries them.
- Five of the fifteen windows are behind a tab at any moment (one click). Nothing else is hidden.

## Design rules set here

- **Grid:** 4 columns × 3 rows of equal tiles, 8 px gaps and margins. The 3D view takes 2 × 2. Every tile uses the
  same header: 64 px tall, 14 px left padding.
- **Type scale:** 13 px for every label, unit, tab, control and table (the minimum). 18 px for the read-out values,
  22 px for the top-bar figures, 30 px for the tile headline (36 px when enlarged). Numbers are Consolas tabular,
  words are Segoe UI. Units are always 13 px muted, after the number.
- **Colour:** page #eceef1, tiles white, hairlines #d3d8de, ink #1b2026, muted #5d6672. The one accent (#0067b8)
  marks only the active tab, button or menu. Series, limit, status and load-band colours are the shared modules'.
  No shadows, gradients or glow.
- **Headline states:** a number = simulated value at the cursor. A grey "—" + "no value now" = no value in this
  sample. A lighter number + "held" = the TWIN-UI2 held value.
- **Phone (< 768 px):** one column. Top bar → 3D (62 vh) → tiles of 330 px with their tabs. The timeline stays
  pinned at the bottom with Play and Shot. The traces and the enlarge buttons are hidden there. The camera presets move
  into the 3D tile's View ▾ menu.

## Decisions

1. **Reuse the shared modules by keeping every id, rather than copying them.** The alternative was copying
   `workstation.js` and its imports into this folder to add hooks. Keeping the ids leaves one copy of the drawing code,
   so a fix to a window reaches all three variations and ws.html. `test_ws_v_b.py` fails if ws.html gains an id this
   page lacks.
2. **Tabs inside tiles (15 windows in 8 tiles) rather than 15 small tiles.** With 15 tiles on a 1080 px screen,
   each graphic would be about 180 px tall, too small for the trigger and carriage sections. Paging keeps the
   tiles equal and large. Every window is still one click away, and the related views share a tile (trigger section
   / latch forces, carriage / pins / pressure, the three cocking curves, the two shot curves, energy / validation).
3. **The canvas text inside the windows stays at the shared modules' 11 px.** The 13 px minimum applies to every
   HTML label on the page. Raising the axis and tag text would mean editing or copying `plot.js` / `sec2d.js`, which
   this task must not touch. Recorded under ideas.
4. **Presentation and record modes reuse ws.css's per-window rules.** The tiles become `display: contents`, so the
   windows fall into the same grid areas as on ws.html. Only the grid templates are restated in `b.css`. This
   avoids keeping a second copy of the tour.
5. **Headline per tile is a payload value at the cursor, or a static payload field** (bolt energy at exit;
   audited sims count). No ratio or derived number is computed in the page.

## Tests (12-05, from PowerShell)

`python -m pytest tests/test_line_endings.py tests/test_api.py tests/test_twin_consistency.py px2_twin/web/3d`: see the
result block of this task. Rerun 12-05 after the orchestrator timed out: 77 passed in 20 min 29 s (measured, this PC). This page's own
three tests take 0.13 s together. The time is the shared headless-browser self-tests already on main (test_shot 141 s,
test_twin11 at 390 px 133 s, test_effort strbal 129 s, viewer3d 113 s, build warm-ups 101 to 122 s). This task adds no
browser test, and it may not edit those shared tests. `stills_b.py` self-check: 3/3 shots pass (no missing id, no tile wider than the screen,
no console error, every tile has a headline). The `--modes` run gave 5/5 for present, present=shot, present=trigger,
present=45 and the record tour at t = 25 s. 0 capture browsers left alive afterwards.
