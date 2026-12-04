# Audit CAD-D4 #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T03:20:32+01:00, branch `run2/CAD-D4`.

**Verdict: PASS-WITH-NOTES.** Nothing on the branch would produce a wrong part, a wrong number or an unsafe mechanism.

- **Branch scope:** against main, the branch changes only `docs/cad/CAD-D4.md`, `docs/handoffs/CAD-D4.md`, two new snapshots and `classification.json`. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` was touched.
- **Since the earlier audit:** the only new commit merges main. It keeps both snapshot entries in `classification.json` (CAD-D4's and CAD-NUTDWG's), and the file is valid JSON. What main brought in leaves the CAD-D4 geometry alone: the CAD-NUTDWG work left the nut part, STEP and DXF unchanged.
- **Inputs:** the snapshot puts the nut, sear and trigger pivots at the TRIG-FIX table points. The trigger is 3.3 µm off the table, inside the 0.01 mm tolerance; the handoff records why.
- **Files on disk:** the backup zips exist for both rounds. A. Slider, PX2 and IgliCoating were last saved before commit `149afa85`, so the earlier live SolidWorks audit still describes the current files.
- **Live check:** I opened A. Slider read-only. It has 112 mates, none suppressed or in error. The two other entries the tree lists are a mate-folder marker and its end tag (suppressed, but not mates). Parallel20, Angle3, Angle4 and Coincident105 are present. I closed the file without saving.

The notes below carry over from the earlier audit; none of them blocks.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The only change since the audited commit 149afa85 is the merge of main. classification.json keeps both the CAD-D4 snapshot entries and the CAD-NUTDWG entry and parses as valid JSON. No file under run2/, ops/, CLAUDE.md or .gitattributes is changed against main.",
    "Parallel20, Angle3 and Angle4 reference the A. Slider Front Plane, not a structural part (Decision 1). That plane is rigid to the plates and the angles read back exactly. Re-pointing them to OutPlateV2-1's plane in CAD-D5 would match the structural-to-structural rule more closely.",
    "Add one line to CAD-D4.md on the sign convention (frame-B rotation = minus the twin angle), so CAD-D5 does not flip the interference poses.",
    "Moving the MidPlateV2 step to -188.0 shortens the nut's ±3.5 side guide by 1.5 mm. This is acceptable because the pin locates the nut.",
    "The growth of the existing overlap between the liner and MidPlate2 is not listed. It does not involve the trigger parts.",
    "A. Slider's mate tree has a suppressed 'TriggerInitial' mate-folder marker and its end tag. Neither is a mate. Worth tidying in CAD-D5."
  ],
  "summary": "Checked the diff against main (5 CAD-D4 files, no protected paths), the merge resolution, the pivot coordinates against trigfix_lines_arcs, the backup zips and file times. Opened A. Slider read-only in SolidWorks: 112 mates, none suppressed or in error, pose mates present. PASS-WITH-NOTES."
}
```
