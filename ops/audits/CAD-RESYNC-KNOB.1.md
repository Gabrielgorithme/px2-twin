# Audit CAD-RESYNC-KNOB #1 — PASS-WITH-NOTES
Run 2, 2027-01-01T03:16:00+01:00, branch `run2/CAD-RESYNC-KNOB`.

The branch passes with notes; I found no blocker.

- **CAD:** all 240 files still match the hashes of the read, and the bow rebuilds clean in Load and Preload. I opened it read-only, closed it without saving, and re-checked the hashes afterwards.
- **Cable:** the groove floor radius of 8.30 mm plus the cord radius of 1.4785 mm gives 9.779 mm, which is the radius of the drawn eye.
- **Flagged test edits:** no limit or tolerance was loosened. The Tensioner leaves the "fatigue is worse" loop because yield (0.626) really is worse than fatigue (0.52) there. Exact pins replace it.
- **Stray stress reading:** one bar node reads 471 to 512 MPa in some dry-fire solves. It matches the coarse-mesh node at the end of the front edge break that KNOB-B-CHECK already reported, under u 0.66 once meshed at 0.3 mm.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "One bar node at (-202.09, 12.46, 17.9) reads 478.6 MPa in the dry-fire solve P_big, over the 460 MPa yield, and 471 to 512 MPa in three variant solves. The Effort rows leave it out and this handoff does not say so. It fits KNOB-B-CHECK's 'one node where the front edge break ends', under u 0.66 once meshed at 0.3 mm; P_fine and P_big_fine do not show it. One line in the bar row's note would save the next reader the search."},
    {"severity": "info", "text": "Knob fatigue u 0.71 comes from two meshes 16 % apart (0.58 / 0.68), so it is not converged by the lock's 5 % rule. The handoff says so and keeps the higher value; another 16 % would still be under 0.85."},
    {"severity": "info", "text": "No stress picture of the M6x10 screw (spec step 2), disclosed in the handoff. The acceptance line still holds and the screw has its two Effort rows."},
    {"severity": "info", "text": "The bar's low rear edge with ringing stays at u 0.88 in nine dry fires of ten (0.83 to 1.02 with its spread), over the 0.85 target. Known from KNOB-B-CHECK, left as is by the coordinator and stated in the row's note."},
    {"severity": "info", "text": "Flagged test edits checked: no limit or tolerance loosened. Pins follow the new mount, with floors from the knob_b and 1520 N solves. Taking the Tensioner out of the 'fatigue is worse' loop is right (yield 0.626, fatigue 0.52) and exact pins replace it. The skipif only covers a PC without Edge or Chrome."}
  ],
  "summary": "Verified: all 240 CAD files match the read's hashes, PX2 rebuilds clean read-only in Load and Preload, backup zip intact; mass re-summed 2094.78 -> 2036.25 g; drawn eye radius 9.779 = groove floor 8.30 + cord 1.4785; Effort values recomputed (knob 0.71 / 0.80, bar 0.63 / 0.78, screw 0.53 / 0.57); the last commit's mesh hash matches the file.\nRe-ran the knob-cable browser test, cam, stale, field-shape, pick, bow and honesty tests: all passed. Play's cable depth was read from the stored result, not measured again. No blocker: PASS-WITH-NOTES."
}
```
