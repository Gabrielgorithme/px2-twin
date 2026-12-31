# Audit FE-VIEW-SPEED #1 — PASS-WITH-NOTES
Run 2, 2026-12-31T22:00:31+01:00, branch `run2/FE-VIEW-SPEED`.

The audit is finished: the fix holds up on my checks, and I've committed one small wording fix to the handoff. The verdict is a pass with notes.

- **Speed readings:** the five raw readings on the new code are 0.958 to 1.077, median 1.065, all under the 1.15 limit. Only a comment changed after they were taken. The handoff says why the median is above 1.05. The branch touches no test file, limit or measuring code.
- **Same picture:** the before and after PNG files are byte-identical in all 8 views. The logged triangle count fell from 431 005 to 392 871, so the new code really was running.
- **Hidden faces:** I rewrote the face-skipping rule separately and ran it on 8 real plate and nut meshes with 300 cameras each. No triangle facing the camera was ever left out.
- **Causes:** the `setMesh` line and its later repair are in the git history as described. The size given for FE-MOVE3 rests on one reading each side, so I added that caveat to the handoff.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The superseded line 'FE-MOVE3 adds about 0.075 to the ratio' rests on one reading each side (0.986 and 1.061), while readings of one version spread by up to 0.12. Record it as a contributing cost of rough size, not as a measured 0.075. The handoff now says so (audit fix)."},
    {"severity": "info", "text": "The 128-triangle block order was timed only on SwiftShader, not on a real graphics card. The handoff says this."},
    {"severity": "info", "text": "The hidden-face and same-triangles check (face_skip.js) is a manual probe, not part of a pytest run, so a later edit to sortFaces or faceRange would not be caught by it automatically."}
  ],
  "summary": "Checked the raw logs (new code 0.958-1.077, median 1.065, limit and measuring code untouched), the byte-identical PNGs of 8 views, the git history of the setMesh line, and the face-skip rule with my own Python version on 8 real meshes x 300 cameras (0 front-facing triangles skipped).\nPass; one text-only commit b6c4f71dd (audit fix: the FE-MOVE3 share is labelled a rough figure in the handoff)."
}
```
