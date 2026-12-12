# Audit TWIN-DRYFIRE #1 — PASS-WITH-NOTES
Run 2, 2026-12-12T01:35:30+01:00, branch `run2/TWIN-DRYFIRE`.

I'm passing this with notes. The code and the before/after table did not change after the previous review, which already passed them. The only new commit adds four lines to the handoff saying the merge failure came from the test harness timing out on a cold build, not from this change.

- **New handoff note:** checked against main. Commit `a7f23a75` is on main, changes only `run2/run2.py`, and its message gives the same cause as the handoff: a cold p2_sized build takes about 1100 s, but the browser test waits only 600 s. The branch touches nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`, and the handoff file has LF line endings.
- **Diff:** reread the full branch against main. In a dry fire, the JS now shows the latched field while cocking and switches fields only in the launch and after-shot phases. The Python only changes per-sample entries of mode-none dry-fire fields. The test change adds one synthetic field and two asserts; nothing was loosened.
- **Hand checks on the table:**
  - The cam's shot field passes yield at 1245 / 0.9907 ≈ 1257 N, and the tensioner's at 1829.8 / 0.8668 ≈ 2111 N. Both match the handoff.
  - The riser values are consistent with straight-line scaling on the clamp load (reference about 3790 N). At 203 N, 1781 N, 2508 N and 3384 N this gives 0.036, 0.317, 0.447 and 0.603, matching every riser row.

Notes, none of them blocking:
- **Tensioner:** its dry-fire field is only valid at 2300 N, but it is shown from 2111 N up to the 3100 N peak. Before this branch it was shown at that value for the whole cycle, so this is not a regression.
- **Cam:** from about 1257 N to 3100 N it stays flat at u 1.138 instead of following each frame. This was a recorded decision, and it errs on the safe side.
- **How the table was made:** a Python copy of the page's logic (`scratch/dry_table.py`) produced it, not the page running in a browser. The browser self-test steps a normal shot only, so it never runs the new dry-fire code.
- **Normal shot:** the riser shot field still shows a fixed value during a normal shot. The handoff lists this as out of scope.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Tensioner dry-fire field (elastic-plastic, valid at 2300 N) is shown from 2111 N up to the 3100 N peak; may understate stress near the peak. Not a regression (it was shown at 1.0 all cycle before); consider a past-validity badge.",
    "Cam stays flat at u 1.138 from about 1257 to 3100 N instead of following each frame; recorded decision, errs high (safe side).",
    "Before/after table comes from a Python copy of pickSummary (scratch/dry_table.py), not the JS in a browser; the browser self-test steps a normal shot only, so it never runs the new dry-fire branch.",
    "Normal-shot riser shot field (mode none) still shows a held value; listed as out of scope.",
    "Latest delta is handoff text only; commit a7f23a75 is on main and matches the stated cause (cold p2_sized ~1100 s > 600 s warm wait)."
  ],
  "summary": "Reread the full diff (JS phase gating, Python _dry_fire_follow, one test with two added asserts and nothing loosened), checked the yield crossovers (1257 N, 2111 N) and the riser's straight-line clamp scaling against every table row by hand, and confirmed the new handoff note against a7f23a75 on main. No protected files touched. PASS-WITH-NOTES."
}
```
