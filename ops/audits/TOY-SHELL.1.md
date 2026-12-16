# Audit TOY-SHELL #1 — PASS-WITH-NOTES
Run 2, 2026-12-16T07:23:17+01:00, branch `run2/TOY-SHELL`.

**Verdict: PASS-WITH-NOTES.** Nothing would produce a wrong part, a wrong number or an unsafe mechanism.

**What I checked**
- **Protected paths:** the branch changes nothing under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/`. Those paths only show in the delta because the branch merged `main` (commit `78f48d2b`).
- **Hooks into existing files:** all are additive and gated on Play.
  - `animate.js`: new `useLive`/`endLive` methods.
  - `cycle.js`: `v1Frame` is now exported.
  - `viewer.js`: `applyLive`/`enterPlay`, the Play link, and `?play=1`. The toy files are only imported dynamically when Play is entered.
- **Perf limits:** `test_perf.py` and `perf_check.js` are identical to `main`, so no limit was touched.
- **The release fix in `toy/mode.js`:** I traced it by hand against `core.js`, because Node isn't installed on this PC.
  - `push()` stamps both the queued `grab` and the new `target` with the current step, and keeps them in the order they were pushed.
  - `step(1)` applies the grab, then the target, then `followHand` moves the lever to the target, clamped to its range.
  - The release is taken at the next step, which matches the new test's assertions.
  - The log holds all three events with their steps, so a replay comes out bit-identical.
  - With no move yet, the lever holds its own angle rather than a stale target.
- **Test changes:** they make the checks stricter, not weaker.
  - The new one-task gesture is a real check: it fails on the old code by construction.
  - The grip point must now be reachable (no page element over it), and the test waits for the drawn lever to settle before picking it.
  - A miss now reports what the toy saw.

I did not re-run the targeted tests, so the recorded drag angles and the 1.0257 ratio are as the handoff states them.

**Notes (none block)**
1. The recorded fact says `fe_on_vs_off` = 1.0257 "at 94 % CPU", but the handoff says the PC was at 94-100 % CPU. Wording only.
2. `onRelease` finds a queued grab by scanning `core.queue` for any lever grab, including one stamped for a future step. Today only `onGrab` pushes grabs, and always at the current step, so this works; a stricter check would compare against `state.step`.
3. In the 12-16 runs, the cold `run_build` took about 600-638 s at 100 % CPU, beyond the test fixture's 600 s wait. If the merge suite runs on a cold cache while the PC is that busy, the fixture could time out. The limit was left unchanged.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Recorded fact says fe_on_vs_off 1.0257 'at 94 % CPU'; the handoff says 94-100 % CPU. Wording only.",
    "mode.js onRelease detects a queued grab by scanning core.queue for any lever grab (any step); correct today since grabs are only pushed at the current step, but a step-equality check would be stricter.",
    "Cold run_build took ~600-638 s at 100 % CPU after the merge, beyond the fixture's 600 s warm wait; a cold-cache merge run on a busy PC could time out in the fixture (limit unchanged)."
  ],
  "summary": "Checked the diff (hooks additive and gated, no protected path, test_perf and perf_check identical to main) and traced the new queued-grab release through core.js by hand: grab, target, one substep, release, replay bit-identical. Test changes are stricter, not weaker. PASS-WITH-NOTES."
}
```
