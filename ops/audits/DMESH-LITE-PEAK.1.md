# Audit DMESH-LITE-PEAK #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T11:20:00+01:00, branch `run2/DMESH-LITE-PEAK`.

The light-level work meets the acceptance line, so I am passing it with two info notes.

- **Gap numbers:** I recomputed every light-level gap from the exported arrays with my own script, covering all 10 display-mesh fields. MidPlateV2 reads 103.75 of 134.77 MPa (-23.0 %) and NutV2 reads 457.25 of 462.83 MPa (-1.21 %). OutPlateV2 is within 0.03 % at its reference load, with a worst case of 6.89 % at station 397 over 462 positions.
- **Marker:** On the current set, all five display-mesh fields are served with the marker and the right figures. The page code shows it only while the light level is drawn.
- **Unchanged items:** The branch adds only metadata to the field files. No mesh, value or colour file changed, and no protected path was touched.
- **Tests:** No existing threshold was loosened. The browser check now also accepts the new served note, which the handoff discloses, and it gains a stricter light-versus-full assertion. I did not re-run the browser test myself.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "moving_reads_low_pct_max is taken one load at a time, as the fact and docstring say. With several pins loaded together the gap can differ slightly: in 40 random combinations per field, the older px2_2026-12-14 MidPlateV2 read up to 12.95 % low against its 11.87 % single-load figure (its reference-load figure, 12.9 %, is also in the note). On px2_2026-12-21 no sampled combination exceeded the stated maximum."},
    {"severity": "info", "text": "OutPlateV2's 6.89 % worst case is at one low-stress station (rear pin on the upper wall, station 397, 0.213 MPa per N). The next worst stations read 4.95 % and 3.93 % low, so the marker's 'up to 6.9 %' is correct but conservative for most positions."}
  ],
  "summary": "Recomputed the light-level gap of all 10 display-mesh fields from the exported arrays, including every pin station of the current OutPlateV2 and MidPlateV2: 23.0 %, 0.03 % / 6.89 % and 1.21 % confirmed. The five current-set fields are served with the marker.\nRead the exporter, viewer and test diffs: metadata only, marker shown on the light level only, no threshold lowered, no protected file touched. Acceptance met: PASS with two info notes."
}
```
