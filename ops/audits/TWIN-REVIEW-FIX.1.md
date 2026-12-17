# Audit TWIN-REVIEW-FIX #1 — PASS-WITH-NOTES
Run 2, 2026-12-17T19:23:10+01:00, branch `run2/TWIN-REVIEW-FIX`.

Round 2 passes with notes. The only blocker on record was the dry-fire cam figure's load basis, and it was already cleared in the earlier pass.

**What changed in this round.** Most of the delta since `0e8e777b` comes from merging `main`. The branch's own changes after that merge (`74266b10..HEAD`) are two:
- **`ws.html`:** the Preset picker (`preset-3d`) is removed from the classic workstation page too, which is decision 12 in the handoff. Both places in `viewer.js` that read the picker (lines 1712 and 1845) sit inside a `try` and skip it when the page has none, so the page still loads without it. Presets stay reachable through `?preset=` and `/api/presets`, as the acceptance line requires.
- **Handoff:** the decision-12 text and the session-4 test record. No number, part or mechanism changed.

**No checks weakened.** `ws_v/a/test_ws_v_a.py` is unchanged on the branch. The builder fixed the merge failure by changing the page, not the test. No file under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` differs in `git diff main...HEAD`.

**One borderline test.** In session 4 the handoff records `test_perf_harness_desktop_and_phone` failing on the FE-on/FE-off ratio three times: 1.160, 1.152 and 1.178 against a limit of 1.15. The limit was not changed, and the PC was at 100 % CPU each time. The orchestrator then passed the full targeted list on HEAD, but the margin is thin. The handoff names the likely cause if it fails again on a quiet PC: the edited cam's field mesh files are about 2.5 times larger than the old cam's.

I did not re-run the targeted tests, because nothing since round 1 changes a number or a test.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "test_perf_harness_desktop_and_phone ratio_fe_on_vs_off was 1.152-1.178 against a 1.15 limit under full CPU load in session 4. It passed in the orchestrator's run on HEAD, but the margin is thin. If it fails on a quiet PC, look at the edited cam's larger field mesh (about 2.5x), as the handoff says.",
    "Carried from the previous round: the handoff's 'post root 559.8 MPa' is the peak_in_peak value. The post_root_R05 value is 559.61 MPa. The 0.03 % gap changes no verdict."
  ],
  "summary": "Checked the delta since 0e8e777b: apart from the merge of main, it only removes the preset-3d picker from ws.html (viewer.js skips a missing picker inside a try, and presets are still reachable by link and API) and adds handoff text. No test or protected path changed. The earlier blocker stays cleared; PASS-WITH-NOTES."
}
```
