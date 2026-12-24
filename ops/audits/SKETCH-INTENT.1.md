# Audit SKETCH-INTENT #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T23:07:41+01:00, branch `run2/SKETCH-INTENT`.

I checked the branch against its acceptance lines. I re-ran the fold and the second agent's bracket checks on Winder, and compared the tables with the builder's raw output. The main results hold, so this passes with notes. I made no change to the branch. My fold run left one extra copy on Winder, `Fold_LeftCam_230415.SLDPRT`, in the `SKETCH-INTENT` job folder.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Prompts and audit do not require the method yet: run2/ is closed to builders, so the change is only in docs/cad/SKETCH-INTENT/prompts.patch (git apply --check passes on this branch). The coordinator should apply it right after merge, before CAD-SKETCH-SWEEP or CAM-FLOW-CAD starts; otherwise the last acceptance line stays open."},
    {"severity": "follow_up", "text": "EDITABLE.md and the prompts patch rely on helpers (sketch_from_intent, sketch_quality, patch_audit, edit_test) that exist only on the local, unpushed branch sketch-intent of GG-SolidWorks-MCP (e4d65dd). Merge it, update Winder's copy and sync both SKILL.md files before applying the prompts patch, or workers will be told to call functions their server may not have."},
    {"severity": "follow_up", "text": "The auditor text in prompts.patch makes any edited sketch that is not 'editable yes, agent standard yes' a REWORK. The task's own fold example edits Sketch_FloorCorner, which already has 16 odd values without a reason and 22 default names, and adds six points placed by bare X/Y coordinates. A correct fold in CAD-SKETCH-SWEEP would then fail audit. Before applying the patch, decide whether a fold must also clean up the whole host sketch, or judge only the lines and dimensions the task added."},
    {"severity": "follow_up", "text": "For CAD-SKETCH-SWEEP: a 'yes' row in patch_audit does not mean the patch folds without a shape change. By the handoff, Boss_HubNotch_z42 (a 'yes' row) folded into Sketch_NeckWall moved the shape 2.73 mm, cause not determined; patch_audit names Sketch1 as its home sketch, not Sketch_NeckWall. Try Sketch1 first, run shape_compare after every fold, and do not batch the 21 'yes' rows."},
    {"severity": "info", "text": "The fold numbers (0.00004 mm, +0.0012 mm3) are not written in fold_leftcam.py, the file the fact names; the script prints them when run. My re-run printed exactly these values, so the fact is right."},
    {"severity": "info", "text": "The 34 of 57 count is the tool's judgement: 13 rows are 'look', and some of those may be real separate operations (cuts in another direction). The fact gives the 21/13 split, so it is not overstated if quoted whole."},
    {"severity": "info", "text": "The targeted test list has only tests/test_line_endings.py. I ran the new tests/test_round_outline.py: 3 passed. The MCP repository's own test_sketch_intent.py was not run, because its venv has no pytest."},
    {"severity": "info", "text": "The audit re-run saved one extra copy on Winder, C:/PX2work/sw_jobs/SKETCH-INTENT/Fold_LeftCam_230415.SLDPRT. It can be archived."}
  ],
  "summary": "Re-ran the fold on Winder on a LeftCam copy whose SHA-256 matches his current CAD: 57 to 55 features, gap 0.00004 mm, +0.0012 mm3, 229 faces kept, 0 errors. Also re-ran the second agent's bracket (editable yes, edit test passes) and round_outline on two cam loops (0.047 and 0.050 mm), and matched tables.md to the raw tool output (21 yes, 13 look).\nHis LeftCam is unchanged and no test or limit was weakened. PASS-WITH-NOTES: the coordinator still has to apply the prompts patch and merge the MCP branch."
}
```
