# Audit FIX-PERF #1 — PASS
Run 2, 2026-12-10T10:40:39+01:00, branch `run2/FIX-PERF`.

**Verdict: PASS.** The fix is correct, no test or limit was loosened, and the handoff's numbers match the files they cite.

**What changed:** only two files, `px2_twin/web/3d/viewer.js` and `docs/handoffs/FIX-PERF.md`. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`, and no test, wait or check file.

**The fix itself:** when FE data arrives while FE colours are off, the viewer now just notes it instead of repainting. Turning FE colours back on bumps the repaint counter (`_feReadyGen`) once and repaints with everything that arrived. With FE colours on, behaviour is the same as before. I checked the builder's claim that nothing on screen uses FE data while FE colours are off:
- **Viewer:** part colouring, legend, part panel and the "≈" marks in the part tree all check `S.feStressOn` first (`viewer.js:711,718,727,819,880`).
- **Workstation contour:** the redraw signature in `ws/workstation.js` doesn't change with the fix, and the contour only draws FE when FE is on.
- **FE menu availability:** `hasFields()` reads the catalog, which loads at startup, not the late arrivals.

So the twin looks the same either way.

**One edge case, not a regression:** if you turn FE colours on before any FE field has loaded, they stay off. Main behaves the same way, because its old repaint path never re-checked that switch either.

**Sanity check:** with the old code, each FE arrival during the two-frame input burst adds one extra frame hook. The 4x throttle run gave 3 and 2 hooks on main against 1 and 1 on the branch, and the loaded-PC run gave 6 and 6. Both fit that mechanism, with 1 required. The fix sits exactly on that path.

**Evidence:** `scratch/fixperf_targeted.log` ends `"pass": true`, then `EXIT 0`, with `slider_hooks` and `strip_hooks` at 1 in both views (desktop and phone), as the handoff says. The throttle and probe scripts are in `scratch/`. The handoff's Decisions are least-disruptive, and none touches a margin or limit.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [
    "Pre-existing, not a regression: turning the FE overlay on before hasFields() leaves feStressOn false and nothing re-checks it later; same on main.",
    "The idea of taking display-only fe_fields.py/fe_moving.py out of the build fingerprint (to avoid cold p2_pick builds after FE display edits) is worth a separate task, as the handoff says."
  ],
  "summary": "Read the viewer.js diff and every reader of FE state (appearance, legend, panel, tree marks, workstation contour, overlay availability): with FE colours off nothing uses late FE arrivals, so deferring the repaint keeps the look unchanged and removes the extra frame hooks in the PERF-1 burst; targeted log shows hooks 1/1, pass true, exit 0, and no budget, wait or check changed. Verdict PASS."
}
```
