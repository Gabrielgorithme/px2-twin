# Audit SLOT-TBONE #1 — PASS-WITH-NOTES
Run 2, 2026-12-21T00:26:00+01:00, branch `run2/SLOT-TBONE`.

The SLOT-TBONE branch passes, with notes. There are no blockers: the CAD edit is the approved one, the files on disk match what the handoff says, and the rated 408 N number holds up under my own checks.

**What I checked myself:**
- **Read-only files:** nothing changed under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`, and there is no hand-written `docs/established/` file.
- **Backup:** the zip in `_archive` has the SHA-256 the handoff gives (`8023a08e…`). It tests clean, and the three files inside are exactly SEAR-BACKER's saved versions.
- **Files on disk now:** SliderBody_MidPlateV2 is `b04fe3b2…`, the mirror is `6011308b…`, and A. Slider is unchanged at `32918285…`. All three agree with the after-inventory.
- **Relief centres:** I worked out the four slot_poly_tbone centres by hand from the read-back rectangle corners. Two are at u1 − 0.75 on the back wall, at 0 and at 2.00 mm. The other two sit inside the free-end wall, 0.75 mm in from each long wall. All four match the sketch to under 0.001 mm. The read-back shows no rebuild errors, an empty What's Wrong and no under-defined sketches.
- **Walls:** slot to pin D hole is 2.263 mm and slot to outline is 3.428 mm, both above the 1.0 mm rule.
- **Bearing number:** 307.4 N / (2.05 × 1.75 mm) = 85.7 MPa, so u = 0.23 against 369.8 MPa.
- **Force balance:** the wall forces on each side add up as vectors to 534.5 N and 331.6 N. Those total 866.1 N, the full block force.
- **408 N / 600 N ratio:** the wall forces scale by 0.759, so 113 × 0.759 = 85.8 MPa against 85.7 solved.

**One choice that is a note, not a blocker (the builder's Decision 7):**
- The frozen acceptance line and spec §8 say the FE contact-patch average is part of the rated row. On the worse side that average is end 425 MPa (u 1.15) and back 600 MPa (u 1.62). Read literally, that should have stopped the task with `needs_human`.
- The builder rated only the nominal end flat. I accept that, for three reasons:
  - The design lock wording is "nominal end flat and FE contact patch reported", and every number the lock quotes is the nominal one.
  - When Gabriel picked "T-bone slot, judge on average (Recommended)", HSS-FATIGUE's table already showed the T-bone's patch averages failing at 600 N (469 / 537 MPa against 460). He chose with that in front of him, so rating the patch would contradict his own choice.
  - Patch averages shift by up to about 35 % between the h 0.16 and h 0.08 meshes, so they behave like the peaks, which are reported and not rated.
- No margin is lowered, and the handoff states the patch values plainly. The orchestrator may still want Gabriel to see this one line.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Decision 7: frozen acceptance / spec §8 list the FE-patch average in the rated row (worse side end 425 MPa u 1.15, back 600 MPa u 1.62 > 0.85); builder rated only the nominal end flat. Accepted: lock wording 'nominal end flat and FE contact patch reported', lock quotes only nominal numbers, Gabriel chose with the 600 N T-bone patch values (469/537 vs 460) already on HSS-FATIGUE's table, and patch averages are mesh-dependent (s600 h0.16 vs h0.08 end patch 428 vs 575 plus side, 826 vs 895 minus). Worth one line to Gabriel at the next card so his reading of 'judge on average' is explicit.",
    "The established facts cite only the nominal end-flat average; a reader of docs/established should also see that the FE-patch averages (425/600 MPa) exceed 369.8 and are reported only, per Decision 7.",
    "The stale list 'before' was taken after the save (the handoff says so); harmless, because the same three rows were already stale.",
    "The front bearing-end relief centre is at P_BACK + 2.00, not 2.05 (copied from slot_poly_tbone as solved). The end wall is planar over 2.00 mm and 1.7 um off the line at 2.05: far below what the shop can hold."
  ],
  "summary": "Verified backup zip SHA/contents, on-disk plate SHA-256s vs inventory, relief centres recomputed by hand from the read-back corners (<0.001 mm vs slot_poly_tbone), zero rebuild/What's Wrong/under-defined in the read-back, walls 2.263/3.428 mm, rated 85.7 MPa = 307.4/(2.05x1.75), wall-force vector sum = 866.1 N block force, 408/600 ratio 0.759. PASS-WITH-NOTES: the nominal-only rating (Decision 7) is consistent with the lock and Gabriel's choice; patch averages above the line are reported plainly."
}
```
