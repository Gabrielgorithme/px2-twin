# Audit CAD-RESYNC-TRIM #1 — PASS-WITH-NOTES
Run 2, 2027-01-01T12:26:35+01:00, branch `run2/CAD-RESYNC-TRIM`.

I checked the trimmed plate and rounded stop block against the saved CAD and found no blockers, so this passes with notes. I made no SolidWorks calls: the task edited no CAD, so I relied on the committed read, whose what's-wrong list is empty.

- **CAD match:** all 240 CAD files on disk match the hashes in the committed read. Comparing the two whole-bow records, only `SliderBody_MidPlate2` and `StopBlock98A` changed shape.
- **Mass:** the records sum to 2036.25 g before and 2031.19 g after. The 5.06 g drop matches two plates at 2.53 g each.
- **Mesh set:** only the two plates and the block differ from the previous set.
- **Plate stress:** 131.0 MPa at 517 N scales to 152 MPa at 600 N. PLATE-TRIM-CAD's separate solve gave 150 MPa.
- **Stop block:** my own integration of the squash law gives a ratio of 1.024 between the rounded and sharp block, so 0.357 and 0.471 hold.
- **Stale check and tests:** `cad_stale` exits 0. I re-ran the field-shape, pick and latch-margin tests and all 19 passed. The test edits follow the shape change, and one exemption was removed, which tightens that check.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "StopBlock98A, 408 N shot: the squash row is now 0.357 of an assumed 0.40 cap, u 0.89 (0.87 with sharp edges), over the 0.85 design target at the softest 98A (42.3 MPa). Source the strain cap and measure the printed 98A's stiffness (bench item 7). If it still stands over 0.85, gain margin with geometry, for example more rubber depth or landing width, or no round on the landing face's outer edge."},
    {"severity": "info", "text": "The handoff's shape table describes the block change as rounds on the landing face's two long edges. PLATE-TRIM-CAD read one fillet feature on 9 edges, and the 0.26 mm3 volume loss fits that (two 8.1 mm edges alone would remove about 0.14 mm3). The squash estimate is unaffected, since only the two landing edges enter it."},
    {"severity": "info", "text": "The 'governing' mark moving to latch_2027-01-01_trim in derived.json is right: cad_contact.MESH_SET reads that export, and no Python file outside docs/cad still names latch_2026-12-29."},
    {"severity": "info", "text": "No SolidWorks call was made in this audit. The task edited no CAD; zero rebuild errors rests on the committed read's empty whats_wrong list."}
  ],
  "summary": "Checked by hand: 240 CAD hashes on disk against the read, both whole-bow records (only the plate and block changed, 2036.25 -> 2031.19 g), mesh sets part by part, plate stress scaled against PLATE-TRIM-CAD, block law re-integrated (ratio 1.024).\ncad_stale exits 0, 19 re-run tests pass, no check weakened, no protected file touched: PASS-WITH-NOTES."
}
```
