# Spec for TWIN-1C: the drawn cam D's mass and inertia in the twin build

Added 2026-12-04 04:45 by the coordinator, reviewing TWIN-1B (section 4).

## Why
The twin build `p2_pick` uses the frozen 6061 cam's mass properties from the CAD-01 export: 19.168 g, k 20.06 mm, I 7710 g·mm². The drawn cam D is 7075, weighs 17.34 g with its groove fillets restored (CAD-TOOLS, CAD-FIX), and its inertia was never exported. TWIN-1B measured the effect at up to 3.4 % on the shot. Gabriel's goal is a twin that matches the design as drawn.

## Work
1. **SolidWorks, read-only, short:** after CAD-FIX, open `LeftCam` alone and read its mass, its centre of mass and its moment of inertia about the axle axis (frame B), with the part's material as set (7075-T6; report it if it isn't). Do the same for `MirrorLeftCam` as a cross-check. Follow DESIGN_LOCK §6, including the toolbox recipe and the three crash lessons: no named views, no equation reads; close the part afterwards.
2. Write them to a new CAD export record under `data/cad_exports/` (same format as the CAD-01 export's cam entry). Don't edit the old export.
3. Point `p2_pick` at the new values. Keep a `p2_pick_strbal` definition on the frozen cam's values, so STR-03 and BAL-04 stay reproduced and tested.
4. Re-run `p2_pick`. Report the new bolt speeds (154, 250, 400 gr), the dry-fire nock speed and loads, E_shot, and every check that changes, with before and after values.

## Output
`docs/handoffs/TWIN-1C.md`: the read values with their source, the before/after table, and `## Decisions`.
