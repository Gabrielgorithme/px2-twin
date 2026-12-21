# PLATE-CORNER-FILLET: the floor fillet that brings the right carriage plate's weak corner to u 0.85 or under is known, with the room it has

## Why
PLATE-R075-CHECK (12-21): the lane-face-to-head-wall corner of PlateSliderV3_M is at fatigue u 0.951 with an r 0.75 floor radius, over the 0.85 target. Gabriel 12-21: "0.75 is my smallest corner radius on a flat end mill, i have ball end mills and don't have an upper radius limit". So a larger fillet is open.

## Inputs to use, not re-derive
- Geometry, edges, hashes: `docs/mfg/PLATE-R075-CHECK_corners.json`, `docs/handoffs/PLATE-R075-CHECK.md` (three edges, 0.69 / 2.88 / 3.93 mm; head 4.2 mm; lane 1.9 mm).
- FE recipe and load (cocking to the rear stop): `docs/fe/platefix/corners.py`, `fillet_geom.py`, `corners.json`: E37 peaks 367.6 MPa at r 0.5, 321.6 MPa at r 0.75 (simulated, converged).
- Known obstacle: `docs/handoffs/PLATE-FIX.md` decision 6: the floor between the head's R3 end and the outline narrows to 0.37 mm, so a fillet can run out into the outline.
- Left plate: about 0.65 x the right (estimate, never solved).

## Lock lines
DESIGN_LOCK "CAD and hardware"; `run2/lock/6_solidworks.md` ("Floor fillets have no upper radius limit"); `run2/lock/4_carriage.md` (search "PlateSliderV3").

## Files
- Read: above; the current plate files' SHA-256 (no SolidWorks needed if they still match the JSON)
- Change: `docs/fe/plate_corner_fillet/` (new), `docs/cards/PLATE-CORNER-FILLET.png`, `docs/mfg/MACHINING_NOTES.md` (this corner), `docs/handoffs/PLATE-CORNER-FILLET.md`
- Must not change: any CAD file; PLATE-FIX's results

## Numeric rules
- Ledger #24, real limit: 7075-T6 yield 460 MPa (one-off loads), fatigue 338 MPa (25 000 cycles). Target here: 0.85 x 338 = 287 MPa
- Ledger #23, design target: u <= 0.85 (u < 1 is the fail line)
- Ledger #33b: floor-to-wall radius has no upper limit
- Ledger #19, guideline: 0.2 mm between different moving outlines

## Steps
1. Measure the room for a floor fillet along the three edges: what sits on or slides over the lane face and head wall, over the full carriage travel. Output: largest radius that touches nothing, per edge.
2. Solve r 1.0, 1.5 and 2.0 (or up to the room) at the PLATE-FIX load, E37; two densities on the chosen one. Output: peak against radius.
3. Name the smallest radius at u <= 0.85 that fits, and how it ends at the R3 arc and at the outline without a wedge or a step. Output: a dimensioned sketch for the CAD worker.
4. Solve or bound the left plate at the same radius. Output: u, labelled.
5. Picture: the corner today and with the fillet, plain words, no codes.

## Done when
A radius with u <= 0.85 and its measured room, or the proof that none fits with the best u reached; both plates rated; the picture exists.

## Size and budget
- Size: 1.5 agent-hours.
- Test budget: 5 min.
- Memory class: heavy
- needs_sw: none
- Audit tier hint: full

## Depends on
- none

## Out of scope; stop and park if
The study ends with a question, not an edit: park (`needs_human`) with "Are you okay for adding a <r> mm fillet at <corner> on both carriage plates, for purpose of longer fatigue life?" and the picture. If no radius fits, park with the best alternative (thicker lane), costs stated.
