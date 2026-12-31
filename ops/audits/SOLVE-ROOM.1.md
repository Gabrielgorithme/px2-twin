# Audit SOLVE-ROOM #1 — PASS-WITH-NOTES
Run 2, 2026-12-31T20:56:44+01:00, branch `run2/SOLVE-ROOM`.

SOLVE-ROOM passes with notes. The Python-job limit is on the branch and correct. The two-solve runner exists only as a patch, because `run2/` is closed to workers, so the coordinator must land it before that part takes effect.

- **Python limit:** the code gives 11.7 GB on this PC, which has 31.7 GB installed. A 16 GB PC keeps 6 GB, and the start conditions are unchanged.
- **Patch:** it applies cleanly. In a scratch copy with the patch applied, `tests/test_winder_compute.py` gave 33 passes.
- **Live proof:** the runner log supports 5.2 s together against 10.6 s one after the other. I recomputed the differences from the stored fields: at most 8.4e-6 of the field's maximum in displacement and 1.5e-6 in stress.
- **Peak ratios:** the 1.13 to 1.60 range matches the old PC's log.
- **Selftest:** I did not re-run `run2/selftest.py`. The builder's four logs each show 158 of 158, from before the last small edit to the patch.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Land docs/handoffs/_log/SOLVE-ROOM_run2.patch from a coordinator worktree, run tests/test_winder_compute.py (33 pass) and run2/selftest.py, then restart the runner when both lanes are null. Until then only one solve runs at a time and the second acceptance line is not live on main."},
    {"severity": "follow_up", "text": "Make where='local' solves (tools/fe/ccx.py) and the runner's first solve check free commit before starting. Neither does today, and on 12-31 a local 8.7 GB solve beside the run's 4.1 GB one left 0.8 GB of commit. A second queue solve and Python jobs up to 11.7 GB make running out of commit more likely, and then processes fail."},
    {"severity": "info", "text": "The 158 of 158 selftest logs predate the patch's last small edit (a running solve past its estimate counts at what it holds). The handoff says so, and test_room_for_a_second_solve in the patch covers that edit. I did not re-run the selftest."},
    {"severity": "info", "text": "The runner was shown solving two together only on a small linear pair of 2.1 GB each. The 3.1 GB pair ran together only in the direct bench, and no nonlinear pair was tried. The handoff states the 3.1 GB limitation."}
  ],
  "summary": "Checked the diff, the memory limit on this PC (31.7 GB installed gives 11.7 GB), the live runner log (5.2 s against 10.6 s), the stored fields recomputed (differences at most 8.4e-6) and the peak ratios against the old log. The patch applies and its 33 tests pass in a scratch copy.\nPass with notes: the branch is correct and no check was weakened; two solves at a time takes effect only once the coordinator lands the patch and restarts the runner."
}
```
