# Audit RISER-CORNER-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-30T11:29:18+01:00, branch `run2/RISER-CORNER-CAD`.

I found no blockers. The R6 corner is in his saved files at its source, and my own recombination of the FE fields gives the builder's numbers.

- **CAD, opened read-only:**
  - The three file hashes match the record.
  - `BodyCorner_R` is 6.0, `D1` is still 3.0, and `Sketch4` is fully defined.
  - The volumes match and none of the three parts has a rebuild error.
  - PX2 rebuilds in Load and Preload with 0 errors, and 220 and 218 parts resolved.
- **Strength:** both corners read u 0.67 in nine dry fires of ten and 0.80 with ringing. The highest run gives 0.74 and 0.73.
- **Clearance:** the left handle cheek is at 1.28 mm.
- **Backup:** the archive is intact and holds the riser files as they were before the edit.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "DRYFIRE-RING: when the riser's ringing is settled, judge both R6 window corners (by the body, and the neighbour's R3.0) again. They read u 0.80 ringing at nine in ten, 0.82 with less damping, on an assumed 150 g and 19 kN/mm with the body held still. POST-SWING's check varied those inputs and found 0.99 to 1.20 for the old corner; scaled by 0.80/1.09, the stiffest case is about 0.88, over the 0.85 target but under yield. A freer body probably lowers it. If it stays over 0.85, enlarge the neighbour corner next: it is the one in tension."},
    {"severity": "info", "text": "The 10 mm pin's hole reads 0.92 ringing with the smooth push, over 0.85 on paper. That load reads high there: POST-SWING's contact solve on the old shape gives 0.69, and the same smooth push drops from 0.95 to 0.92 with R6, so the edit does not worsen it. The contact case was not solved again, and the handoff says so."},
    {"severity": "info", "text": "The spot at (-306.9, 17.1, 23.7), 0.89 ringing, is left out as an effect of the rigid hold's edge, 'not proven' in the handoff. It was there before the edit and went down from 0.95-0.98."},
    {"severity": "info", "text": "The solve ran on the rehearsed RiserLeft, not on a new export of the saved file. The saved volume read here (34554.557 mm3) equals the record and the builder reports a 0 mm3 boolean difference; I did not repeat the boolean."},
    {"severity": "info", "text": "My clearance call reads 0.0 between the whole RiserLeft and HandleStock / HandleLeft, because it takes in their contact elsewhere on the part. The 0.127 mm nose gap near the corner comes from the builder's face-by-face reading, the same before and after; I did not re-measure it. The handle was not folded in my check."}
  ],
  "summary": "Opened his saved CAD read-only: hashes match, BodyCorner_R 6.0 at its source in Sketch4 (fully defined), both halves follow, 0 errors in Load and Preload, left cheek gap 1.28 mm, backup zip intact with the old riser files.\nRecombined the cached FE fields independently: both corners u 0.67 at nine in ten, 0.74 and 0.73 highest, 0.80 ringing, as claimed; no protected file touched. Pass with notes."
}
```
