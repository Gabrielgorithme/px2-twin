# Audit GPU-3 #1 — PASS-WITH-NOTES
Run 2, 2026-12-11T03:19:17+01:00, branch `run2/GPU-3`.

I checked the branch and I'm passing it with notes. The latest delta changes only the handoff file (`docs/handoffs/GPU-3.md`) and merges main. No protected path changed: nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` differs in `git diff main...HEAD`, and the 1.15 step-ratio limits in `test_fe_tex.py` and `fe_check.js` match main. I didn't re-run the targeted tests.

The ratio this audit's notes previously asked to keep is now logged. `scratch/bst2.log` shows steps of 735.2 ms (on) and 645.1 ms (off), a ratio of 1.140, with every `pass` true, `gpu3_ok` true and no console errors. `scratch/bst.log` shows the earlier failed run at 1.158, failing only on the step ratio. Both match what the handoff says.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The browser self-check's sample_step_ratio limit of 1.15 sits inside load noise: this branch has read 1.105 to 1.158, and main 1.143 and 1.39 under comparable load. That is a test-stability issue for FIX-FETEX / FE-DMESH, not a GPU-3 defect. bst2.log has the JSON result but no pytest summary line; next time keep the pytest pass line too.",
    "The earlier notes are still open: the wording of the MID-BR clamp peak, the export_bc mirror_y0 vs display y=0 mirror, and a standalone guard test that the governing-peak vertex is never flag 2 (fe_check.js mid_held_ok only partly covers it). None of them blocks."
  ],
  "summary": "Delta since df870bf2 is handoff-only plus a no-conflict main merge. The claimed run (735.2/645.1 ms = 1.140, pass true) is in scratch/bst2.log and the failed 1.158 run is in bst.log. The 1.15 thresholds are unchanged vs main and no protected paths changed. Verdict PASS-WITH-NOTES."
}
```
