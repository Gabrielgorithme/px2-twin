# Audit FOLDER-CLEANUP #1 — PASS-WITH-NOTES
Run 2, 2026-12-30T14:25:01+01:00, branch `run2/FOLDER-CLEANUP`.

The clean-up holds up: every logged file is where the log says, the CAD is unchanged and opens clean, and the twin starts. The rows that need the run stopped are still to do. The spec sends them to the coordinator as a list of steps.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Carry out docs/folders/RUN_STOPPED_STEPS.md at the next stop of the run: about 108 GB in rows A30, A34, A38-A42, A45, A46, A49, X1 and two git copies of A47 are not moved yet, so 'every planned move done' is only true after that. My read-only mover.py check of A30, A34, A38, A39, A41, A42, A45, A46, A49 and X1 found no links and no online-only files; A45, A49 and X1 differ from the plan, as the steps expect. A40 was not checked."},
    {"severity": "follow_up", "text": "run2/specs/RISER-FRONT-HOLE.md (status todo) names inputs that this task moved: C:/PX2work/scratch/mill_all/frame/ and C:/PX2work/scratch/ahead/TOGETHER/AHEAD.md. Before that task starts, change them to D:/PX2_archive/2026-12_cleanup/PX2work/scratch/... (both PLAN.md and AHEAD.md are there), or its worker will miss the milling evidence. The handoff does not mention this."},
    {"severity": "follow_up", "text": "Copy the 103 different old CAD backups (7.32 GB) from D:/PX2_archive/2026-12_cleanup/PX2/_backups to the new PC and compare SHA-256 with run2_state/new_pc/OLD_CAD_BACKUPS.csv. Until then they exist on one disk only. The archive must not be emptied before that."},
    {"severity": "info", "text": "46 Python files under docs/ and data/ contain a hard-coded C:/PX2work/scratch or C:/PX2work/run path, and many of those targets are now on D:. The plan leaves records as they are, but re-running such a script needs the path changed to the same sub-path under D:/PX2_archive/2026-12_cleanup/PX2work, or mover.py back <row>. No such stale path was found in px2_twin, tests, tools or the run code, apart from clamp_edge.py, which was updated."},
    {"severity": "info", "text": "Twin start: I started it from this branch on a spare port. The page answered 200 in 6 s, and builds, FE fields and Play pack answered 200. run_info, latch_geometry and mechanism_geometry answered 202 on the one request I made; I did not wait for their 200. Not looked at in a browser."},
    {"severity": "info", "text": "The 'Improper link' failure of git worktree move from C: to D: was not reproduced here; it rests on the builder's dummy test."}
  ],
  "summary": "Checked independently: all 54 591 logged files are at their new place with the right size (one logged manifest edit aside) and gone from the old one, 1 525 re-hashed with 0 differences; 20 of 21 moved rows match the plan exactly and A47 is partial as stated; the 95 doubles each have a twin and 103 + 14 distinct backups remain; all 264 files of the newest CAD backup match the disk by CRC. PX2 opens in Preload and Load with 0 errors, 0 missing files and no archive paths, the twin starts, both READMEs exist, no tests changed: PASS-WITH-NOTES, with the run-stopped rows left to the coordinator as the spec allows."
}
```
