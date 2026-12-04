# Audit TWIN-UI2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T22:54:09+01:00, branch `run2/TWIN-UI2`.

I'm passing this branch with notes. I found no C1 defects: no wrong part, geometry or number, and nothing that changes a pass/fail or a design choice.

**What I checked**
- **Protected files:** nothing changed under `run2/`, `CLAUDE.md`, `.gitattributes` or `ops/`. The only test edit is `test_viewer3d.py`, and it is identical to main's own fix (it now reads `/panels`). No test was weakened.
- **Table-end gap (my own check):** I rebuilt the p2_pick timeline (241 samples) and read each sample's "missing" reasons.
  - The draw_force string-x table ends at −183.643 mm. Samples 112–126 fall outside it, reaching −185.440 mm at sample 120, which is 1.797 mm of over-travel. That matches the stated 1.8 mm.
  - The carriage_statics rear-pin table ends at −180.843 mm, from sample 108.
  - The recorded fact is correct and correctly labelled simulated.
- **Slider outlines** (`slider_outlines_px2_2026-12-04.json`):
  - Front: 7.089 × 4.105 mm, bore Ø2.988.
  - Rear: 9.056 × 6.100 mm, bore Ø4.981, 3.518 mm behind and 5.537 mm ahead of the pin.
  - The outline extents match these numbers.
  - At the rear stop the pin is at −183.520, so the slider tail sits at −187.038, against the slot end at −187.047: a gap of about 0.01 mm. The handoff says within 0.03 mm.
  - This matches the as-built 6.2 mm slot and Ø5 pin in the design lock.
- **String spec:** `string_spec()` is the only reader, behind `GET /api/twin/string_spec`. While `data/string_spec.json` is absent it returns the Ø2.0 / offset 1.0 placeholder, and the 3D view, mechanism plan and trigger section all label it as a placeholder.
- **String clearance:** in `audit_out/string_clearance_after.txt` no contact is deeper than 1.000 mm (one string radius). No drawn centreline lies inside a part (the check's centre_inside flag is false on every row shown). Each remaining contact is listed with its cause and owner, as the acceptance asks.
- **Hold logic:** `holdRangeGaps` only holds values on samples marked "outside … range", never interpolates, and marks every held value.

**Notes (not blocking)**
- The carriage section's banner says "GO now: worst flank 10.97 MPa … held (s. 108)" at the rear stop. The footer's own run maximum there is 12.8 MPa, so the held value is about 15 % low. It is marked held and the GO verdict is unchanged (12.8 against a 30 MPa target), but the banner could show the 12.8 MPa maximum or say that the held value is a lower bound.
- The front slider is called "centred", but it sits 3.571 mm behind and 3.518 mm ahead of the pin: a 0.05 mm difference, far below what the shop can make.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Carriage-section banner shows 'GO now: worst flank 10.97 MPa ... held (s. 108)' at the rear stop, while carriage_statics' rear-stop run maximum (footer) is 12.8 MPa: the held value is ~15% low. It is marked held and GO is unchanged (12.8 < 30 target), but the banner could show the run maximum or say the held value is a lower bound.",
    "Front slider called 'centred': 3.571 behind vs 3.518 ahead (0.05 mm), below shop tolerance; wording only.",
    "Rear slider/slot drawn as built (Ø5 / 6.2) while the pressure comes from carriage_statics' Ø3 model; the footer says so, and it stays stale until TRIG-22 lands."
  ],
  "summary": "Rebuilt the p2_pick 241-sample timeline: the draw_force (−183.643) and carriage_statics (−180.843) table ends, samples 112–126 and the 1.797 mm over-travel all match the recorded facts. Slider outline JSON (7.09x4.11 Ø3; 9.06x6.10 Ø5, 3.52/5.54) fits the 6.2 slot end at the rear stop within 0.01 mm; one string-spec reader with a marked placeholder; clearance depths ≤ r with causes listed; no protected files touched, no test weakened. PASS-WITH-NOTES."
}
```
