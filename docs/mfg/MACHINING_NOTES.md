# Machining notes: corners whose strength depends on the cutter

One section per part. Each line names a corner that a stress rating counts on, the cutter that must cut it, and the
margin that rides on it. A corner drawn sharp in the CAD gets the cutter's corner radius; when a rating assumed a
radius, that cutter is required, not a choice. Read these before CAM. Geometry read from his CAD, read-only (source
per section).

## PlateSliderV3_M (right carriage plate) and PlateSliderV3 (left), 7075-T6

Source: PLATE-R075-CHECK, 2026-12-21. Both SLDPRT read in SolidWorks, opened read-only, closed unsaved, SHA-256
identical before and after (`docs/mfg/PLATE-R075-CHECK_corners.json`: edge coordinates, volumes, hashes).

**Head side, lane face around the head: use the r 0.75 corner-radius end mill.** This is the floor where the 1.9 mm
lane meets the 4.2 mm tall head (the "string-window corner" / "head pocket floor" of PLATE-FIX and MARGIN-SWEEP).
It is sharp in the CAD (one edge chain, no fillet). The cutter's corner radius becomes the round, so:

| Corner (both plates, same shape) | CAD radius | Length mm | Cutter | Rating that depends on it |
|---|---|---|---|---|
| Lane face to head wall, straight edge at the window (the stress peak sits here, 0.1-0.4 mm from the window wall) | 0 (sharp) | 0.69 | r 0.75 corner-radius end mill | see below |
| Lane face to head wall, second straight edge (14.9 deg kink) | 0 (sharp) | 2.88 | r 0.75 corner-radius end mill | see below |
| Lane face to the head's R3 end, to where it meets the outline | 0 (sharp) | 3.93 | r 0.75 corner-radius end mill | see below |

- Cutter: his r 0.75 corner-radius end mill, cutting length at least 4.2 mm (the head is 4.2 mm tall above the lane
  face; check the tool's flute length before CAM). Floor and walls in the same pass, so the round is continuous along
  the 7.5 mm chain. The lane face is open to the outline, so the tool reaches the whole chain from outside; at the
  R3 end the round simply runs out through the plate outline.
- Do not finish this floor with the r 0.5 or r 0.2 mill, or a flat end mill. Not even a rest-machining pass.
- Margin it carries (right plate governs; cocking to the rear stop, every stroke, so fatigue at 25 000 cycles
  against 338 MPa, ledger #24; simulated, PLATE-FIX FE, converged):

| Cutter at this corner | Peak von Mises as PLATE-FIX rates it, E37 (E40 x 37/40) | Fatigue u (target 0.85, fail 1.0) | Yield u (460 MPa) |
|---|---|---|---|
| r 0.75 (required) | 321.6 MPa | **0.951** | 0.699 |
| r 0.5 | 367.6 MPa | 1.09, **fails** | 0.799 |
| r 0.2 / flat | higher than r 0.5 (not solved) | fails | n/a |

  Even with r 0.75 the corner sits over the 0.85 design target (u 0.951). Getting under 0.85 needs a geometry change
  (Gabriel's call; see the PLATE-R075-CHECK handoff).
  **Corrected 12-21 (Gabriel):** r 0.75 is not his largest radius. It is the smallest corner radius on his flat end
  mills, and with ball end mills a floor fillet has no upper limit. A larger fillet at this corner is open
  (PLATE-CORNER-FILLET, next queue); until then the r 0.75 numbers above stand as the minimum case.
- Left plate (PlateSliderV3): same chain, same lengths, same cutter. Not re-solved; FE-COCK had it at about 0.65 x the
  right plate near this corner (estimate u about 0.62 with r 0.75).

Not covered by this note (no rating depends on their cutter today): the outer-side Ø4.8 x 2.6 mm counterbore floor
(right plate), the small tooth-step face on the head, the window slot's R1.8 end and the outline's internal vertical
rounds. Normal practice applies (internal vertical corners at or above the CAD radius, lock 6 "Machinable internal
corners").
