# Audit TWIN-10 #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T12:35:28+01:00, branch `run2/TWIN-10`.

I'm passing TWIN-10 with notes. The headline numbers match the API, hold up by hand, and I found no blocker.

**What I checked**
- **Diff scope:** 17 files. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` was touched. The only change to the twin itself is a new per-sample list of every row's value (`effort.sample_rows`). It uses the same row calculation as the utilisation, so no existing field changes. `effort.js` doesn't compute any stress or utilisation; it only turns the payload's u into a colour and formats it. It matches CAD parts to rows the same way the Python side does (a regular-expression search).
- **154 gr stop peak, my own API run on `p2_pick_strbal`, checked by hand:**
  - Cam as drawn (R0.2 root): 0.6031104 × 678.97 N = 409.5 MPa, / 503 = **0.814**. This is the row that colours the cam.
  - AS-SIZE's R0.25 row: 0.5573419 × 678.97 = 378.4 MPa, / 503 = **0.752**. The cam's panel shows it as 0.75.
- **Dry fire at EA 1200:** the cam's peak is 1163.3 MPa at a cam load of 1928.9 N, so **u = 2.313** (shown in the over-limit red). The highest cam value on the 241 timeline samples is **0.2948**, which confirms the recorded fact that the timeline itself never shows the cam over 0.30.
- **Peaks:** no part's peak is lower than any of its sample values.

**Decisions**
- **Cam colour (0.81 instead of 0.75):** colouring the cam by the governing as-drawn R0.2 row is the conservative reading. 0.75 is still in the cam's panel, and the "superseded" fact describes this correctly.
- **`effort.sample_rows` (~+1.2 MB per answer):** works, and leaves every existing field unchanged.
- **Viewer-placed hand and finger arrows:** they are display-only and labelled "assumed".

None of the three lowers a margin.

**Notes (not blocking)**
1. **Dry fire "now" mode never goes red.** The peak is placed in the launch phase at 6.26 ms (cam load 1929 N), but the samples there show the cam at most 0.29. The acceptance line is met only through "peak of this shot" mode, which the handoff discloses. Whether the dry-fire timeline should carry the brace-crossing peak is a follow-up for the TWIN-8/9 owners.
2. **`SliderBody_MidPlate2` is in no row or grey group.** It shows "no model". TWIN-12's slotted-plate rows should cover it.
3. **The hand arrow's grip radius is 0.64 mm short of the newer mesh.** It only affects where the arrow is drawn, not any number.
4. **The 0.51 MB gzipped size is labelled "measured", but I didn't re-measure it.** The figure doesn't affect any result.
5. **The self-test checks colours against the viewer's own part-to-row mapping, so a mapping error would go unnoticed.** The regular-expression search matches Python's, so this is not a defect now.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Dry fire EA 1200: the cam peak (Tp 1929 N, u 2.31) is placed in the launch phase at 6.26 ms, yet the timeline samples there carry at most u 0.295 for the cam, so 'now' mode never shows red. The acceptance line is met only through 'peak of this shot' (disclosed in the handoff). Whether the dry-fire timeline should carry the brace-crossing peak is a TWIN-8/9 follow-up.",
    "SliderBody_MidPlate2 is in no effort row and no grey group (shows 'no model, not in any effort row or grey group'); TWIN-12's slotted-plate rows should cover it.",
    "Hand arrow grip radius 216.77 mm vs 217.41 mm on the newer mesh: display placement only, no number affected.",
    "The 0.51 MB gzipped answer size is labelled 'measured' but was not re-measured by the auditor; it feeds no result.",
    "The self-test's expected colour reuses the viewer's own part-to-row mapping (S.effort.byNode), so a mapping error would not be caught; the JS regex search matches Python's re.search, so this is no defect now."
  ],
  "summary": "Re-ran the twin API on p2_pick_strbal: 154 gr cam R0.2 u 0.814 (409.5 MPa) and R0.25 u 0.752 (378.4 MPa at Tp 679.0 N), both hand-checked as k*Tp/503; dry fire EA 1200 cam u 2.313 (1163 MPa), timeline max 0.295; no peak below a sample. Reviewed effort.js (no stress arithmetic), sample_rows, the decisions and the protected paths. Verdict PASS-WITH-NOTES."
}
```
