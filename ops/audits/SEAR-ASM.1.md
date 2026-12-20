# Audit SEAR-ASM #1 — PASS-WITH-NOTES
Run 2, 2026-12-20T02:09:58+01:00, branch `run2/SEAR-ASM`.

I'm passing this with notes. Everything the task asked for checks out against the real files and a fresh open of the assembly in SolidWorks. But my own check found a problem that this branch doesn't cause: with the slot positions now measured, the backer bar's 600 N bending check from SEAR-CAD looks like a fail, not a pass.

**What I confirmed**
- **Backup:** the zip's hash matches the handoff. The A. Slider inside it is the pre-edit file (d58ca143…). The run backup zip also holds the original BackerBar7075 (683f02ca…) and StopBlock98A.
- **Hand-off folder:** only `A. Slider.SLDASM` and `BackerBar7075.SLDPRT` changed in his CAD folder since 12-20. Their hashes match the change log. The spec's step 4 allows the bar length edit.
- **SolidWorks** (opened read-only, rebuilt, closed without saving):
  - The rebuild is clean: What's Wrong is empty, there are 154 mates and none has an error.
  - The new mates are there: Distance56 and Concentric89 for the spring, Lock1 for the bar, Lock2 for the block. Distance55 and Distance57 are gone.
  - SearStopSleeve-1 and StopDowel3x24-1 are suppressed, not deleted.
  - The bar is 14.8 mm long, sits 0.05 mm from the walls in both MidPlateV2 slots and 0.1 mm from each MidPlate2.
  - Latched, the sear clears the bar by 0.0299 mm and the block by 0.900 mm. The block sits at y −5.5..+2.6.
- **Recorded facts and decisions:** the facts match the snapshot and the change log. The two fits that break the rules (the spring coil 0.8 mm too long for its gap, and the sear passing 0.03 mm over the bar against the 0.2 mm rule) are reported truthfully, with a picture. That is the right outcome for an assembly-only task.
- **Repo:** nothing changed under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/`.

**The bar bending problem (not caused by this branch)**
SEAR-CAD's check, `backer_bending` in `docs/sear_cad/flatface_s17.py`, assumes the bar spans 9.35 mm between its supports. The slots this task measured are 2 mm plate walls at y ±5.5..±7.5, so the real span is 11–13 mm. I reran the same formula with SEAR-CAD's stiff-end force at 600 N (back-solved from its 387 MPa):

| support span | stress | against the 460 MPa limit |
|---|---|---|
| 9.35 mm (SEAR-CAD's assumption) | 387 MPa | passes |
| 11 mm (inner slot edges) | 487 MPa | fails |
| 13 mm (slot centres) | 635 MPa | fails |

The block's new off-centre position helps a little but doesn't change the result. This is SEAR-CAD's number, which has already passed its own audit, so I'm not blocking this branch for it. It needs to go to SEAR-MARGIN (or Gabriel) before the bar is machined.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Important for SEAR-MARGIN (from SEAR-CAD, not this branch): SEAR-CAD's backer bending check (flatface_s17.py backer_bending, L=9.35 = 8.35 block + half of a 1 mm slot) is contradicted by the slot geometry this task measured (2 mm MidPlateV2 walls at y +-5.5..+-7.5, so the span is 11-13 mm). With the same formula and SEAR-CAD's stiff-end 600 N force (back-solved from 387 MPa), the stress is 487 MPa at an 11 mm span and 635 MPa at 13 mm, against the 460 MPa limit. The block's offset position (y -5.5..+2.6) changes this only a little. The 2.5 mm bar's pass should be re-checked before the bar is machined. The handoff should have flagged it, since its own measurement disproves the 9.35 mm span.",
    "Independent SolidWorks read-back (read-only, rebuilt, closed unsaved): What's Wrong empty; 154 mates, none with an error code; Concentric89/Distance56/Lock1/Lock2 present, Distance55/57 gone; SearStopSleeve-1 and StopDowel3x24-1 suppressed; bar D1 14.8 mm at y +-7.4, 0.05 mm to both MidPlateV2 and 0.1 mm to both MidPlate2; sear-bar 0.0299 mm and sear-block 0.900 mm latched. All match the handoff.",
    "Backup zip sha256 afcb5d73... matches; it holds A. Slider d58ca143... The run backup holds the original BackerBar7075 (683f02ca...). Modified files in his CAD folder since 12-20 are only A. Slider and BackerBar7075, apart from SolidWorks ~$ lock files.",
    "SearSpring-1 to pin D dowel: ClosestDistance is 0.0 (touching, at y 5.375) although the coil bore is R2.1 on a 3 mm dowel. Probably a leg or coil-end contact. Zero interference volume, so it does not matter, but the handoff's 'coil on its pin' row could say it touches.",
    "Block-offset decision (stop ratio estimated 1.31 -> ~1.27 against 1.25) is labelled an estimate and sent to SEAR-MARGIN. Acceptable, but the margin is thin (about 1.6 %) and SEAR-MARGIN should re-solve it rather than carry the estimate.",
    "The coil 5.6 vs 4.8 mm and the sear cheek 0.021/0.030 mm against the 0.2 mm rule are open fits, correctly reported with a card rather than improvised away. They must be fixed before manufacture."
  ],
  "summary": "Re-checked the backup and inventory hashes, and opened A. Slider in SolidWorks read-only: clean rebuild, 154 mates with no errors, re-mate and suppressions as specified, bar 14.8 mm, and the 0.030/0.900 mm clearances all match the handoff. The work is correct (PASS-WITH-NOTES). Main note: the measured slot span (11-13 mm, not SEAR-CAD's 9.35 mm) makes the backer bar's 600 N stiff-end bending about 487-635 MPa against the 460 MPa limit, for SEAR-MARGIN to resolve."
}
```
