# Audit BOLT-GUIDE-REAL #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T05:16:03+01:00, branch `run2/BOLT-GUIDE-REAL`.

The work holds up. I recomputed the two results that matter and both match, so this passes with notes.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Queue the CAD edit on BoltGuide.SLDPRT (D4@Sketch1 1.78 -> 1.98 mm) before the guide is milled. Without it, the design-case roll-out margin after 0.05 mm machining is 0.08 mm, or 0.04 mm with the string at z 24.93 at the latch. After the edit, re-export, set MESH_SET, and re-read the wall top and both 20 deg slopes."},
    {"severity": "follow_up", "text": "In that same CAD task, re-check the dry-fire string passing over the raised cradle, in both directions. The climb goes from 1.34 to 1.54 mm. The handoff gives only the simulated height, not the string force, the snag risk or the clearance to parts above the crest."},
    {"severity": "info", "text": "docs/cad/BOLT-G_design.md still says 'Do not raise zone B' and gives the stow swing as 0.48 mm above it (lowest z 25.83). That compares the lowest spacer point with the wall top at a different x. On today's meshes the closest distance is 0.76 mm, and 0.69 mm with the raised wall, still above that document's 0.45 mm minimum."},
    {"severity": "info", "text": "The 0.69 / 0.76 mm stow clearance has no script or data file on the branch. The audit reproduced it independently from the 12-22 SliderSpacer mesh and the p2_sized stow_kinematics samples."},
    {"severity": "info", "text": "The 0.24 mm recorded for the raised wall is the worst of the design cases plus the one-input sensitivity cases (string at z 24.93 at the latch). The plain design case has slightly more, so the fact is on the safe side."},
    {"severity": "info", "text": "The statement that the string never reaches the cradle in a shot (stops at x -32.65) comes from BOLTGUIDE-WALLS at limb E 35, not from this task's E 37 case. About 7 mm remains to the foot of the slope."}
  ],
  "summary": "Verified: the BoltGuide hash on OneDrive matches the mesh source (4c4dbd6b), the floor and wall are cut from the CAD export and tested, every results.json row agrees with the handoff table (margin 0.126 mm at x -20.14), and the 1.41 vs 1.37 question is settled correctly.\nMy own rigid sweep of the carriage spacer over the stow path gives 0.764 mm today and 0.692 mm with the raised wall, matching the handoff; no test or limit was weakened. PASS with notes."
}
```
