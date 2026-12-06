# Spec for PERF-1: stop redoing unchanged work on every sample (main-thread fixes)

Added 2026-12-06 by the coordinator. Part of the TWIN-GPU plan (`run2/specs/TWIN-GPU.md`, read sections 0, 2.5, 3
and 5). Needs PERF-0's harness and its handoff (`docs/handoffs/PERF-0.md`).

### Why
Every sample change today resets the materials of all 214 parts, rebuilds three hidden panels and the contour legend,
and redraws the 2D workstation twice. None of it depends on what changed. Read PERF-0's ranking first: if it shows a
large cost that is not below, add it to your handoff as a proposed task; do not widen this one.

### Work
1. **Double redraw** (`viewer.js:1138-1141`, `:679-686`): `refreshEffort({ hooks = true } = {})`; `setU()` calls
   `refreshEffort({ hooks: false })` and keeps its own single `runHooks("frame", S)` after it. Every other caller
   of `refreshEffort` keeps the hooks.
2. **Appearance signature** (`viewer.js:597-605`): build a string from the look, the selected part, effort on and its
   mode, FE on with its case and scaling mode, a counter that goes up at each new answer, a counter that goes up
   when FE field data arrives, and the page background override.
   - Signature changed: today's full path (`looks.apply`, `effort.paint`, `fe.paint`).
   - Signature unchanged (only the sample moved): `S.effort.updateSample(i)` and `S.feStress.paint(...)` (it is
     cheap after GPU-1; before GPU-1 merges it is today's code and still correct). No `looks.apply`.
   - `EffortView.updateSample(i)` (new, `effort.js`): for each part compute `nodeState`; write the material's colour,
     hatch flag and `userData` only if the state's colour, kind or tag differs from the stored one. It returns the
     list of changed nodes.
3. **`looks.apply`** (`looks.js:230-251`): cache the appearance key per part (no regular expressions after the first
   call), keep one cached highlighted material per base material and dispose the old one when the selection moves,
   reuse one `Color` for the background instead of a new one per call.
4. **Part tree tags** (`viewer.js:620-640`): build `node -> li` once when the tree is built; update only the nodes
   returned by `updateSample` (all of them on a signature change). When the Parts drawer is closed, do nothing and
   remember "dirty"; when it opens, bring it up to date.
5. **Legend and part panel** (`viewer.js:642-659`, `:682-683`): each rebuilt only when its own signature (sample
   index included) changed **and** its drawer is open; closed means "dirty", brought up to date on opening. Bind the
   listeners once on the container (event delegation) instead of after every `innerHTML`.
6. **Contour legend** (`ws/workstation.js:192-211`, `:266-271`): remove `fe.lastPaintMs` from `cSig`. Split the
   signature: structure (FE on, case, scaling mode, whether scales and data are loaded) rebuilds the HTML; the
   sample only updates the text of the peak value, the load line and the status badge, and only if the string
   changed. Listeners bound once on `#ws-contour`.
7. **Bursts of input**: the timeline slider and scrub handlers store the wanted position and apply the last one once
   per animation frame. `setU()` itself stays synchronous (the self-tests call it and read the state at once).
8. **Cache headers** (`px2_twin/api/server.py:38`): a small `StaticFiles` subclass that adds
   `Cache-Control: no-cache` to every `/web` answer (the browser then asks "changed?" each time and gets a 304
   from the ETag `StaticFiles` already sends).

### Do not
- Touch `fe_stress.js`, `ws_v/a/fe_check.js`, `test_fe_tex.py` (the FE line owns them), or `overlays.js` and the
  renderer set-up (PERF-2, PERF-3).
- Change what any panel shows, or the order "colours first, then hooks".

### Checks (PERF-0 harness, asserted in `test_perf.py`; counters are hard limits)
- Exactly one "frame" hook run per `setU`, in every scenario.
- 60 sample steps with the drawers closed: zero mutation records in `#tree`, `#effort-legend`, `#effort-panel`; at
  most three per step in `#ws-contour`; `looks.apply` count zero.
- Open the Parts drawer after those steps: every tag equals what the old code shows for that sample (compare with a
  full repaint).
- With a part selected, 60 steps create no new material (a counter in `LookManager`).
- `GET /web/3d/viewer.js` has `Cache-Control: no-cache`; a second request with `If-None-Match` answers 304
  (server test).
- Script time per step in scenario B (effort colours) at least 30 % below `perf_baseline.json`, measured in the same
  session as a fresh baseline run of the old commit if the PC's load differs; the number is reported either way.
- `test_twin11.py`, `ws_v/a/test_ws_v_a.py`, `test_effort.py`, `test_fe_tex.py` pass.

### Output
`docs/handoffs/PERF-1.md`: before/after table per stage and per counter; `## Decisions`.
