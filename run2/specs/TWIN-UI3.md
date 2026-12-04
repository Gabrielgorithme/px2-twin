# Spec for TWIN-UI3-A, -B, -C: three design variations of the twin workstation

Added 2026-12-05 00:20 by the coordinator, from Gabriel's request. Three tasks run in parallel, one direction each; Gabriel picks one, or mixes them.

## Gabriel's brief (his words, lightly edited)
Make the web app interface sleeker, better and more aesthetic, basically cooler: **minimalist in design, maximalist in visuals** (2D and 3D views at the same time, etc.). Same idea as now, but it should **feel less crowded while being as information-dense**. That means less small text and less interface: still lots of content, but it looks clean.

His earlier style rules still hold (TWIN-UI): a clean, classic engineering-software look (think MATLAB or Abaqus without the Windows XP aesthetic), **no neon, no "AI-slop" glow or gradients**. The cross-section with the sliders coloured by iglidur stress, the curves and the mechanism panels stay.

## What every variation must do
- **Same content and functions as today's workstation** (`px2_twin/web/3d/ws.html`, `ws/workstation.js`; `docs/twin_ui/README.md`, `docs/handoffs/TWIN-UI.md`, `docs/handoffs/TWIN-UI2.md`). List the functions first; each one stays reachable (it may move behind a click or a hover; say where): the 3D view, the trigger section with the slider, the carriage, pins, cam and linkage sections, the curves, the master timeline and phases, the checks and validation, the build selector, the presentation/record modes, the string diameters and the held/no-value colour states.
- **2D and 3D visible together** by default.
- **Less chrome, fewer and larger labels:** progressive disclosure (details on hover, focus or click), numbers big where they matter, units small; no paragraph text on the main screen. Minimum body text 13 px on desktop.
- **Same data, same API:** the payload and the `/api/twin/*` endpoints as they are. No change to sims or the server, except serving your page.
- **Phone:** it must open and be usable on a phone (Gabriel follows from his phone), even if simplified.

## Directions (one per task; interpret them, don't copy literally)
- **A, "One canvas":** the 3D assembly fills the screen. The 2D sections and curves float over it as quiet, semi-transparent panels anchored near the parts they describe. Almost no fixed chrome: one slim timeline at the bottom.
- **B, "Instrument grid":** a calm, strict grid of equal tiles (3D, sections, curves) like a test-bench console. Each tile has one big headline number and its graphic. Very consistent typography and spacing.
- **C, "Focus and context":** one large main view that changes with the timeline phase (draw, latch, shot, after-shot), with small live thumbnails of the other views. Click a thumbnail to swap it into focus. The timeline is the spine of the page.

## Constraints (three tasks in parallel)
- Work only in your own folder: `px2_twin/web/3d/ws_v/<a|b|c>/` (index.html plus your JS/CSS). Import the shared modules (`viewer.js`, `ws/*.js`) read-only. Don't edit `ws.html`, `ws/workstation.js`, `viewer.js` or any shared file. If you need a hook in a shared module, copy the module into your folder and say so in the handoff.
- Served at `/web/3d/ws_v/<a|b|c>/index.html?build=p2_pick` by the existing static mount. Default to `build=p2_pick` like ws.html.
- Viewer self-tests and screenshots run from **PowerShell**, not Git Bash. Close every headless browser in a `finally` (`checks/browser_life.py`). No videos. Keep memory moderate: the PC runs SolidWorks and other agents.

## Output
- Your page, plus three screenshots in `docs/twin_ui/v_<a|b|c>/`: desktop 1920×1080, desktop with a section focused, and phone 375 px.
- `docs/handoffs/TWIN-UI3-<A|B|C>.md`: the function list and where each one lives, what you removed from the main screen and why, the design rules you set yourself (type scale, spacing, colours), and `## Decisions`.
