# Audit SEAR-BACKER #1 — PASS-WITH-NOTES
Run 2, 2026-12-20T11:02:36+01:00, branch `run2/SEAR-BACKER`.

**Verdict: PASS-WITH-NOTES.** Nothing I checked would produce a wrong part, a wrong number or an unsafe mechanism.

**What I checked**
- **Files on disk:** I hashed all seven saved CAD files. Each matches the after-hash in the snapshot. The three backup zips match their recorded SHA-256 and hold the right files (5, then 2, then 1). The unused `BackerBar7075.SLDPRT` is byte-identical to its backup. The only CAD files newer than the first backup are the seven named in the handoff.
- **SolidWorks:** I opened A. Slider read-only, forced a rebuild, and closed it without saving.
  - What's Wrong is empty for the assembly and for the plate, its mirror, the block and both spacers. No mate has an error.
  - The bar is `Components/BackerFlatHSS2x4.SLDPRT`: 2 x 4 x 14.8 mm, 118.4 mm³, A2 tool steel, 0.931 g. Its Description says it is the bought HSS flat replacing BackerBar7075.
  - Sketch19 is fully defined: four r 0.75 reliefs, straight sides 2.55 and 0.55 mm (that is 4.05 and 2.05 minus the reliefs).
  - Part volumes match the snapshot: plate and mirror 12683.646 mm³ each, block 126.885, spacers 60.134 and 5.137.
- **Spacer edit:** it goes beyond the original spec, but it is in main's lock (`7_order_and_later.md` line 21 and DESIGN_LOCK line 145: "Centre it, 0.175 each side", a one-off acceptance against the 0.2 mm rule). The numbers applied are the locked ones: 4.975, 0.425 and 10.225.
- **My own sanity check on the FE:** the 408 N stress over the 600 N stress is 702.3 / 923.6 = 0.760. The force ratio is 866.1 / 1140.9 = 0.759, so the 408 N result is consistent with a near-linear model (923.6 × 0.759 = 701 MPa). The 600 N case converged: 923.2, 924.5, 923.6 MPa as the mesh went from 0.12 to 0.06 mm.
- **Recorded facts:** each one matches its file. 0.906 mm at -10 deg, -33.4 deg first contact and 0.175 / 0.175 mm are in the snapshot. 923.6 MPa / u 0.71 and 702.3 MPa / u 0.945 are in `fe_rows.json`. The slot-edge peaks are 1185.7 / 1378.1 MPa.
- **Diff:** nothing under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/` changed. The `hw_geom` envelope swap is registered with `superseded_by`. I did not re-run the targeted tests.

**Notes (none block)**
1. My walk of the mate folder found 154 mates; the handoff says 156. It may have missed nested mate folders. Either way there are no mate errors.
2. The frozen acceptance line says the coil-vs-spacer fit should be "reported as still open". The handoff reports it closed. That is right: Gabriel's locked 10:40 and 11:00 answers brought it into this task.
3. Between -5 and -30 deg the swing table uses 5° steps, so the true sear-to-bar minimum may be about 0.905 rather than 0.906 mm. That is far above the 0.2 mm rule.
4. The 408 N u of 0.945 stays above the 0.85 target against a borrowed fatigue line. The handoff says this plainly, and HSS-FATIGUE is the task that sources the real value.
5. The sear sits 0.07 mm from both MidPlateV2 walls, which is below the 0.2 mm moving-part rule. This edit did not change it, but no handoff I read flags it.
6. Three rows sit under 0.3 mm: 0.294, 0.266 and 0.044. All are reported plainly and are not new. The 0.294 bar-to-leg row is 0.006 mm under the rule and was 0.295 before. Decision 9 accepts them on the coordinator's relay of Gabriel's 11:05 instruction not to ask about small pre-existing items like this.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Mate count: my walk of the MateGroup found 154 mates vs the handoff's 156 (probably nested mate folders not walked); zero mate errors either way.",
    "Frozen acceptance asked for SEAR-ASM's coil-vs-spacer fit 'reported as still open'; the handoff reports it closed, which is correct under the locked 12-20 10:40/11:00 amendments (main run2/lock/7_order_and_later.md line 21).",
    "Swing table uses 5 deg steps between -5 and -30 deg; the sear-to-bar minimum (0.906 at -10) could be ~0.905 between samples, far above the 0.2 rule.",
    "408 N backer u 0.945 against the borrowed 743 MPa line stays above the 0.85 target; correctly reported and handed to HSS-FATIGUE.",
    "Sear to both MidPlateV2 walls is 0.07 mm over the whole swing (moving-part rule 0.2). This edit did not change it, but no handoff I read flags it.",
    "Rows under 0.3 (0.294 / 0.266 / 0.044) are all pre-existing and reported plainly; Decision 9 accepts them on the coordinator's relay of Gabriel's 11:05 instruction."
  ],
  "summary": "Hashed all 7 saved CAD files and the 3 backup zips against the snapshot (all match, inventory diff clean); opened A. Slider read-only in SW: rebuild clean, What's Wrong empty, 0 mate errors, Sketch19 fully defined with r0.75 reliefs, bar 2x4x14.8 / 0.931 g A2, volumes match; FE 408/600 stress ratio 0.760 = force ratio 0.759, 600 N converged; recorded facts match their files; spacer edit is in main's lock. PASS-WITH-NOTES."
}
```
