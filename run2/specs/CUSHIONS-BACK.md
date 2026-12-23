# CUSHIONS-BACK: the carriage's plastic sliders follow their slots again

## Why
Gabriel, 12-22: "do the twin and also what's needed for the twin to be accurate and displaying a functional crossbow". Gabriel reported crooked sliders on 12-09 and TWIN-COCK fixed them; the last CAD resyncs did not run the step that keeps them as their own parts, so they are drawn up to 55 deg off the slot again.

## Inputs to use, not re-derive
- `docs/reviews/TWIN_FUNCTION_2026-12-22.md` gap 1; `tools/twin_cushions.py`; `docs/handoffs/PLAY-CUSHIONS.md`.

## Lock lines
DESIGN_LOCK rule 1 (a display rule is marked as one, on click), rule 2 (look locked). These correct parts drawn wrong or frozen, as he asked on 12-22, so they are on by default; colours, materials and camera do not change.

## Files
- Change: `data/twin/` map of the served mesh set, the resync steps (`tools/cad_sync*` or its doc), one test; `docs/handoffs/CUSHIONS-BACK.md`
- Must not change: slider angles computed by the server, other parts

## Numeric rules
None.

## Steps
1. Is it so on today's served map? Output: slider parts present or not, angle to the slot per slider.
2. Run the tool on that map; angle to the slot under 1 deg through the whole draw, timeline and Play. Output: table before / after.
3. Make it part of every CAD resync, and a test that fails when a served map has no slider parts or a drawn slider leaves its slot. Output: the test, red on the old map.

## Done when
The sliders sit in their slots in both modes and the next resync cannot lose them.

## Size and budget
- Size: 0.75 agent-hours.
- Test budget: 15 min.
- Memory class: light
- Audit tier hint: full

## Depends on
- CAD-RESYNC-NEXT: the mesh set and part map now served

## Out of scope; stop and park if
The tool does not fit the new mesh set.
