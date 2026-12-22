# Machining notes: corners whose strength depends on the cutter

One section per part. Each line names a corner that a stress rating counts on, the cutter that must cut it, and the
margin that rides on it. A corner drawn sharp in the CAD gets the cutter's corner radius; when a rating assumed a
radius, that radius is the minimum: never cut the corner smaller. Larger is fine where there is room (ball end mills, no
upper limit; Gabriel 12-21). `FLOOR_FILLETS.md` ranks the corners a larger round would help. Read these before CAM. Geometry read from his CAD, read-only (source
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
- **Studied 12-21 (PLATE-CORNER-FILLET, waiting for Gabriel; not in the CAD yet).** Right plate, same load and limit,
  simulated and converged: r 1.0 gives u 0.871, **r 1.2 gives 0.845 (286 MPa)**, r 1.25 0.844, r 1.3 0.849; r 1.5 and
  2.0 are worse again (0.93, 0.94). Folded, r 1.2 needs the inner plastic liner's pocket edge cut back about 0.7 mm; it
  clears the body middle plate by 0.21 mm. A round over r 0.79 touches the uncut liner (r 0.75 clears it by 0.03 mm).
  Drawing: `docs/fe/plate_corner_fillet/fillet_sketch.png`.
- Left plate (PlateSliderV3): same chain, same cutter. Solved 12-21: **u 0.687** with r 0.75 (232 MPa, simulated,
  converged), so r 0.75 is enough there. It replaces the 0.62 estimate.

**Right plate only, floor corner of the Ø4.8 x 2.6 mm screw counterbore (outer side): this corner is rated since 12-21.**
It is sharp in the CAD and 0.40 mm from the string window. With a 0.2 mm corner on the cutter and r 0.75 at the lane it
is the plate's highest stress: **333 MPa, u 0.984** (fatigue, E37, simulated, converged); sharper is worse. With the r 1.25
lane fillet: 0.2 mm gives u 0.960, 0.35 mm 0.802, 0.5 mm 0.719. A 0.35 mm round leaves a Ø4.1 flat, so the M2.5 screw's
Ø4.5 head needs its under-edge broken 0.2 mm. Waiting for Gabriel with the fillet above. Never cut this floor with a sharp
end mill.

Not covered by this note (no rating depends on their cutter today): the small tooth-step face on the head, the window
slot's R1.8 end and the outline's internal vertical rounds. Normal practice applies (internal vertical corners at or above
the CAD radius, lock 6 "Machinable internal corners").

## Sear, 7075-T6: the 28 steps between centre and cheeks

Drawn R0.75 in the CAD (SEAR-EDGE, 12-21). Cut them with the r 0.75 corner-radius end mill or a ball end mill of R0.75 or less,
stepped over the round. Never sharp: the sharp steps had no finite stress. Highest step u 0.498 (600 N latched, simulated, converged).
