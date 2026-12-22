# Audit TRIG-STOP-TRIM #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T03:35:54+01:00, branch `run2/TRIG-STOP-TRIM`.

The trim is correct and saved in Gabriel's CAD on both trigger halves. I found no blockers.

**CAD state**
- I opened both saved parts read-only in SolidWorks. There were 0 rebuild errors, no underdefined sketches, and `D4@SlotSketch` reads 1.24 mm with D1 to D3 unchanged.
- The volumes are 3396.958 and 3284.298 mm³, as recorded.
- The hashes on disk match the change log. The backup zip holds both "before" hashes, and the OneDrive STEP files match the measured `_saved.step` files.
- I did not reopen the PX2 assembly. Intact mates rest on the builder's recorded check (0 errors, both halves fully constrained) and on the unchanged `PX2.SLDASM` and `A. Slider` hashes in the snapshot.

**Geometry**
- My own cuts at 7 depths per half give a stop of 20.677 -> 21.749 deg.
- Rest is unchanged at -0.005 deg, and the full-depth wall goes from 1.500 to 1.464 mm.

**Sanity checks**
- The window grew by 0.586 mm². Divided by its 4.4 mm width, that is 0.133 mm of trim, or 1.07 deg at a 7.13 mm radius, which matches the measured change.
- The removed volume also agrees: 0.586 × 3.1 + 0.251 × 2.15 = 2.36 mm³ against 2.356 mm³ in the CAD.

**Limits**
- The margin is 21.75 - 19.82 = 1.93 deg, above the required 1.06 deg.
- The 1.5 mm wall line is listed in `0_rules_and_sources.md` as "guidelines (screens; FE u decides)", so 1.464 mm is not a breach.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The 1.464 mm wall is the full-depth part only (y above 2.15 mm). In the spring-channel depth the window opens into the channel and the thinnest section there is 0.733 mm, the same before and after the trim. The plane-stress FE includes that layer, so the conclusion stands."},
    {"severity": "info", "text": "The recorded FE u of 0.10 is the peak at the window edge (46.7 MPa). The thin wall itself is at 33.9 MPa, u 0.07. The recorded value is the conservative one."},
    {"severity": "info", "text": "The hand bound would read u 0.96 if one half carried the whole bolt force. The handoff says so. The FE value doubles to only 0.20 in that case, and both halves measure the same stop angle, so this is not a real margin problem."},
    {"severity": "info", "text": "The old stop reads 20.68 deg here against TRIG-INSERT's 20.56 deg, so about 0.12 deg of the recorded change from 20.56 to 21.75 is not the trim. The trim itself adds 1.07 deg. Even with 0.12 deg taken off, the margin is about 1.81 deg, well above 1.06."},
    {"severity": "info", "text": "The twin and the toy still hold the old window and the 20.51 deg stop until CAD-RESYNC-NEXT, which is already queued and covers it."}
  ],
  "summary": "Opened both saved halves read-only in SolidWorks (0 errors, D4 1.24 mm, volumes match), checked hashes, backup zip and STEP files, and re-cut the meshes at 7 depths: stop 21.749 deg, rest -0.005 deg unchanged, margin 1.93 deg > 1.06, wall 1.464 mm.\nTrim area, angle and removed volume agree by hand (0.133 mm, 1.07 deg, 2.36 mm3); assembly mates taken from the builder's recorded read-only check. PASS-WITH-NOTES, info notes only."
}
```
