# Audit GH-TESTS-GREEN #1 — PASS-WITH-NOTES
Run 2, 2026-12-24T04:50:37+01:00, branch `run2/GH-TESTS-GREEN`.

GH-TESTS-GREEN passes with notes: I found no blockers, and nothing was weakened to get the passes. One item stays open: `test_va_boot` has not yet run on GitHub with its fix.

- **GitHub runs:** the coordinator's two result files for commit f2ebdb67 show 7 of 8 files passing in both runs. `test_va_boot` fails the same way in both, and the handoff names it with its reason, which the acceptance line allows.
- **`test_va_boot` fix:** I ran it here with software drawing and it gave 4 passed in 243 s.
- **Checks and limits:** no assertion, tolerance or time limit was changed in the diff. The small-parts test still reads every pose, because the page places the parts before it queues the drawing.
- **Ranges data:** I compared `output_ranges.json` on main and on this branch. Exactly 30 values change, all at or below 2.05e-15, and all become 0. The new formula goes through the same curve points.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Run px2_twin/web/3d/ws_v/a/test_va_boot.py on GitHub from this branch's tip, ideally twice (command in the handoff's Next steps), before taking it off the list this PC repeats. Its fix came after both GitHub runs of f2ebdb67 and is only proven on this PC; that Edge ran out of time on GitHub is inferred, not read from a log."},
    {"severity": "info", "text": "The 7 files green in both GitHub runs were measured at f2ebdb67. headless_dump.py changed afterwards (warm_page also asks for the mechanism geometry, and a profile stays with one browser), so the tip itself has no GitHub run. The change adds a read before the browser starts and changes no check."},
    {"severity": "info", "text": "docs/cards/GH-TESTS-GREEN_runs.png is out of date: it says 0 of 2 GitHub runs done, but both were done. I found no .md or .json file in the repo that refers to it."},
    {"severity": "info", "text": "dump_dom now waits up to 30 s (was 3 s) for a browser that already printed its page to close. This is clean-up time after the output is captured, not a pass limit."}
  ],
  "summary": "Read the whole diff: no assertion, tolerance or time limit loosened; the coordinator's two GitHub result files confirm 7 of 8 files green twice, with test_va_boot named with its reason; output_ranges.json differs only in 30 remainders of at most 2.05e-15 that become 0.\nRe-ran test_va_boot with software drawing on this PC: 4 passed in 243 s. PASS-WITH-NOTES; its GitHub run is still to do."
}
```
