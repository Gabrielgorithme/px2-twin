# Audit OTHER-EDGES-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T23:12:40+01:00, branch `run2/OTHER-EDGES-CAD`.

I found no blocker. The five edited parts on disk are the ones the handoff describes, and they match the solved shapes within the 0.02 mm limit.

- **Files:** The backup zip tests good with 261 files. Only the five named parts differ from it, and their hashes match the snapshot before and after.
- **Parts in SolidWorks:** I opened the real files read-only and discarded the session. All five rebuild with no errors, and the three edited outline sketches are fully defined.
- **Sizes read back:**

| Part | Radii | Centres (mm) |
|---|---|---|
| Plates | two R3.0 | (-20.452, 0.289) and (-20.412, -0.072) |
| Spacer | R2.5 | (-9.814, 244.148) |
| Trigger halves | R3.0 | (3.426, 20.0) |

- **Trigger corner:** The study's centre was (3.419, 20.014). The shift follows from setting the web edge level at 17.0, and agrees with the 0.014 mm deviation reported.
- **Bevels:** Hand check: two 0.5 x 0.5 triangles over edges of 9.8 and 4.85 mm remove 0.125 x 14.6 = 1.83 mm³. The solved shape removes 1.85.
- **Whole bow:** The real PX2 assembly rebuilds with no errors in Preload, and every reference stays inside his folder.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The 0.014 mm on the trigger halves leaves out two zones (above y 31.5, and the release block pin hole) where the solved STEPs predate BOW-EDITS-CAD and SMALL-EDITS-CAD. The change log says so and the recorded fact does not. Neither zone holds an edge of this task."},
    {"severity": "info", "text": "The clash and moved-parts check in both configurations was run on the rehearsal copy, as the handoff says. My own check of the real PX2 covered rebuild errors in Preload only: 0 after rebuild, with the older A. Slider-1 warning at opening."}
  ],
  "summary": "Checked in the real files, read-only: backup good, only the 5 named parts changed and hashes match, 0 errors after rebuild in the parts and in PX2 (Preload), edited outline sketches fully defined, R3.0/R2.5/R3.0 at the solved centres within the 0.02 mm limit, bevel volume confirmed by hand (1.83 against 1.85 mm3).\nThe comparison script, old-against-new picture, sketch tables, edit tests and patch audit are present and consistent; no test or protected file touched. Pass with two info notes."
}
```
