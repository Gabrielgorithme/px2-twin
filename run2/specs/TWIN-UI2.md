# Spec for TWIN-UI2: workstation fixes from Gabriel's first look (12-04 evening)

Added 2026-12-04 19:15 by the coordinator. Follows TWIN-UI (`docs/twin_ui/README.md`, `docs/handoffs/TWIN-UI.md`); same style rules (clean engineering-software look, no neon).

## Fixes Gabriel asked for
1. **Trigger section shows the slider too,** so the cocking action is visible: the carriage/slider moving the nut into the latch, on the same master timeline.
2. **Colours vanish between phases:** the load colours (iglidur stress and the others) drop out between phases of the timeline. Find why (likely a phase boundary where the payload field is missing or null) and keep them continuous; if the data really has a gap, interpolate or hold the last value and mark it, never show blank.
3. **The iglidur sliders in the carriage section have their oblong (oval) form,** from the CAD section, not a rectangle or circle.
4. **Strings drawn through the sliders:** the strings are 1-D lines drawn with a thickness, centred on the contact line, so half the string (or more) goes into the sliders and grooves. Draw each string with its real diameter on its centreline: the offset and diameters come from `data/string_spec.json` (STR-SIZE). If that file isn't there yet, read the values through one function with a clearly marked placeholder (Ø2.0) so STR-MODEL's numbers drop in. Check "and more" too: if some segments go deeper than half a diameter, the path itself is wrong there; find and fix it or list it.

## Checks
Viewer self-tests run from PowerShell (not Git Bash) and pass; screenshots of each fix (before/after) in the handoff; any headless browser closed in a `finally` (`checks/browser_life.py`). No videos.

## Output
`docs/handoffs/TWIN-UI2.md` with the screenshots and `## Decisions`.
