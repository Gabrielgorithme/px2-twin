# Audit CAD-GAB2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-05T08:24:33+01:00, branch `run2/CAD-GAB2`.

**Verdict: PASS-WITH-NOTES.** This session's work is correct, and nothing in it would produce a wrong part or an unsafe mechanism. One thing to know first: the CAD still has the aluminium carriage plates stopping on MidPlate2 0.47 mm before the iglidur stop. That is recorded, and the coordinator has already moved the fix to CAD-GAB2C.

**What I checked**
- **Diff:** four files, and none of them is under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`. The latest-attempt delta is empty: HEAD is still f34ec8d3.
- **Backups:** all four CAD-GAB2 backup zips exist. No SolidWorks file under OneDrive\PX2 is newer than the 01:03 backup, so the files on disk are what this branch describes.
- **SolidWorks, with PX2 opened read-only:**
  - Load and Preload both rebuild with zero mate errors in PX2's 35 top-level mates. The only What's Wrong entry in either is the old `MirrorA. Cam-3` warning (item 10, now in CAD-GAB2B).
  - In A. Slider, `RearPin_TravelLimit` has no error and is not suppressed. Its limits work out to 0.900…165.340 mm, and 217.707 − 165.340 = xs 52.367, which is B −183.52 (the twin's rear stop).
  - The nose dowel has two mates, `Concentric77` (rotation locked) and `Coincident158`, both without errors. A. Slider has only one configuration, so the dowel is also active in Preload.
  - PX2 was closed without saving.
- **Hand checks:** all of these match the handoff.
  - Screw stack: 10.1 + 0.75 + 3.01 = 13.86, so an M4x14 tip ends 0.14 mm past the nut. The current M4x12 leaves 1.15 mm in the nut.
  - Spacer masses: 628.235 mm³ × 1.24 g/cm³ = 0.779 g in PLA, and × 2.70 g/cm³ = 1.696 g in 6061.
  - Spacer pressure: 2 × 2 kN over 123 mm² ≈ 32.5 MPa.

**The builder's decisions**
- Keeping the rear stop as the iglidur cushion matches CAD-C and DESIGN_LOCK §4.
- Measuring the travel limit from the path's front end works. A distance from the rear end can't stop the pin past the stop.
- Recording the plate clash rather than cutting it is reasonable, because the relief would sit next to the frozen nut's pivot.

None of these lowers a margin or needed Gabriel.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "In today's CAD the carriage plates (PlateSliderV3 / _M) touch MidPlate2 0.472 mm before the iglidur stop, so aluminium stops the carriage until CAD-GAB2C adds the relief. 'Rear stop = 4.3x0 noses at B -183.52' is the design intent, not today's CAD; the docs say so and record the overlap.",
    "With the nut turned 30 deg or more top-backwards at the rear stop, the 4.3x0 flange touches it. CAD-GAB2C should confirm that pose cannot happen in use.",
    "PLA LimbClampSpacer: about 33 MPa at the assumed 2 kN per screw, but a full-torque M4 8.8 (about 4 kN) would put it near PLA's yield (60-70 MPa). Put 'tighten snug' on the build sheet and re-check the clamp after first use.",
    "The API reports the new nose dowel (3x10 Dowel-1) as under-constrained. Its mates (Concentric77 with rotation locked, and Coincident158) are error-free and do fix its position, so this is cosmetic only.",
    "The M4x14 engagement is worked out by hand from modelled and ISO thicknesses, and the screw is not placed yet. CAD-GAB2B should measure it once the screw is in."
  ],
  "summary": "Checked the diff (no protected files), the backups, PX2 reopened read-only (zero mate errors in Load and Preload; only the old MirrorA. Cam-3 warning), RearPin_TravelLimit 0.900..165.340 = B -183.52, the nose dowel's mates, and the screw stack, spacer masses and pressure by hand. The work matches the coordinator's split into CAD-GAB2B and CAD-GAB2C; PASS-WITH-NOTES."
}
```
