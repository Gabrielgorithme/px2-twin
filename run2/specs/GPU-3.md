# Spec for GPU-3: FE picture polish (support artefacts faded, smooth band edges, legend-true option)

Added 2026-12-06 by the coordinator. Part of the TWIN-GPU plan (`run2/specs/TWIN-GPU.md`, read sections 1 (F4),
2.3, 4 (GPU-3) and 6). ~~Needs GPU-2 merged.~~ Coordinator 12-08: it no longer waits for GPU-2, which is parked
because no field uses superposition. The shader hooks it needs (`uFeHeldDim`, flag 2) are already on main. It runs
after GPU-MOVE, which also edits `fe_stress.js`. Gabriel 12-08 put "cool looking FEA that looks good animated"
first, and this is part of that. `docs/handoffs/GPU-2.md` does not exist; skip it.

**Added 12-08 (coordinator review): a steady status badge during playback.** Gabriel's rule for accuracy notes is
"fine as long as they don't clog the view and are elegantly placed". Measured on main (p2_pick, 250 gr, 372 samples):
the cam's latched field shows `ratio_drift` over 5-85 % of the draw, and the badge in the part panel and legend
(`fe_stress.js` around lines 839-874) flips between ok and warn as the load ratio crosses its band.
- While the timeline plays, show one steady, muted mark per shown field: approximate if any sample of the shown case
  is approximate.
- Keep the per-sample status text in the badge's tooltip, and in the badge itself when the timeline is paused.
- The page still computes nothing: it reads the statuses the server sent.
- Check: during a 60-step sweep the badge's text and class change at most once (counter), and a paused sample shows
  its own status.

### Why
Three things still make the FE picture harder to read than it should be:
- Where the FE model is held (a clamped screw hole, a fixed face) the stress is an artefact of the support, often
  the highest value on the part (`part_max` in the field, against `governing_peak`). It draws the eye for nothing.
- Band edges are jagged: the band is chosen per pixel with no smoothing.
- In the realistic look the colour on screen is not the legend's colour (lighting and tone mapping change it).

### Work
1. Held faces.
   - Exporter (`tools/fe/twin.py`): additive field metadata `"bc_regions": [{"kind": "held", "where": "<name>",
     "at_B": [x, y, z], "radius_mm": r, "vertices": [...]}]`, from the solve's own held node sets (the case
     definition names them; do not guess them from stress values), resolved on the twin vertices and on the display
     vertices like `not_converged`.
   - Viewer: those vertices get flag 2 (a not-converged vertex keeps flag 1). The shader text already handles flag
     2 through `uFeHeldDim` (reference file): set it to 0.7 when the new toggle "Fade support artefacts" is on
     (default on, remembered like the other look settings), 0 when off.
   - Legend line when at least one shown field has held regions: "faded: held faces (model artefact)". The part
     panel lists the regions by name. The legend's peak stays `governing_peak`.
2. Smooth band edges: in `feColour`, when bands are on, blend the two neighbouring band colours across one pixel at
   a band edge using `fwidth(x * uFeBands)`. A uniform `uFeEdgeAA` (1 on, 0 off) switches it; the check flag turns
   it off so the exact pixel tests keep passing. Optional thin darker line on the band edges behind a second
   uniform, default off.
3. "Legend-true colours" option, default off: the FE materials are drawn with `toneMapped = false` and with flat
   light (ambient only: the diffuse and specular terms multiplied by a uniform that the option sets to 0), so a
   pixel equals its legend swatch. A toggle in the More menu next to the FE colour mode, remembered. This is a look
   choice for Gabriel: build it, leave it off.
4. Optional, only if cheap: check the loaded mesh against the field's `vertices_sha256` once per field (hash of
   the position buffer through `crypto.subtle`), and show "stale" on a mismatch.

### Do not
- Hide any value: a held region is faded, never removed, and its number stays in the part panel.
- Touch `viewer.js`, `looks.js`, `effort.js`, `workstation.js`, `overlays.js` beyond adding the two toggles where
  the FE colour toggle already lives (`ws_v/a/va_look.js`).
- Change any default look.

### Checks (numbers only)
- A generated field with a held region: ramp probe with flag 2 gives the expected faded colour at three `u`
  values with the fade on, and the plain colour with it off; a vertex with both lists keeps magenta.
- Exporter: the held vertices of the demo study are those of its held node set (count and bounding box in the
  handoff); a v1.1 field without `bc_regions` loads as before.
- Edge smoothing off: every earlier pixel test still passes unchanged. On: pixels more than one pixel from an edge
  are unchanged (ramp probe), pixels on an edge lie between the two band colours.
- Legend-true on, engineering and realistic look: the screen pixel at the projected governing-peak vertex equals
  its legend swatch within 2/255. Off: the picture is the same as before this task (pixel hash of one view).
- No upload per sample, no new shader program per sample (GL counters).
- `test_fe_tex.py`, `ws_v/a/test_va_look.py`, `ws_v/a/test_va_edge.py` pass.

### Output
`docs/handoffs/GPU-3.md`: how to switch each of the three; the checks' numbers; `## Decisions`.
`docs/fe/CALCULIX.md`: `bc_regions`.
