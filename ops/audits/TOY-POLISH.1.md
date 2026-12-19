# Audit TOY-POLISH #1 — PASS-WITH-NOTES
Run 2, 2026-12-19T05:24:26+01:00, branch `run2/TOY-POLISH`.

**Verdict: PASS-WITH-NOTES.** Nothing I found would produce a wrong part, a wrong number or an unsafe mechanism, and I left the branch unchanged.

**The merge-rework change (`d3212850..HEAD`)**
- `PX2V.toy.shot()` (`px2_twin/web/3d/toy/mode.js:1376`) is a hook the tests call. Before it takes its snapshot, it now does the waiting writes for `toy-chip-shot` and `toy-chip-stime`, using the same functions the 10 Hz read-out tick would run.
- I checked how that queue fills (`mode.js:785` and `:852`). Each frame queues the text for its current factor, so after the early write the chips always match the factor in the same snapshot.
- The change only affects screen text. It does not touch the simulation state, the page's own frames or the tick itself. `test_toy_perf` (the TOY-PERF rule that frames write nothing to the page) never calls `shot()`, so that rule is still enforced.
- The other callers, `test_toy_2d` and `test_toy_loads`, only read `run`, `loaded` and `phase` from the snapshot, and the early write doesn't change those.
- No test was edited for this. Decision 11 in the handoff gives the reason and the options not taken.

**The full branch against `main`**
- No protected path was touched: nothing under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/`.
- No existing test was changed. The only test file added is `test_toy_polish.py`, and it checks every acceptance line.
- In `viewer.js` the only change is that leaving Play now restarts the timeline if it was playing before.
- The link only writes parameters from a fixed list (`LINK_KEYS`). The haptic tick is off by default, needs `navigator.vibrate`, and is skipped during a replay.
- The branch merges cleanly into `main` (`git merge-tree`).
- I did not re-run the targeted tests or the merge reproduction from the handoff. The orchestrator already ran the targeted list on this HEAD and it passed.

**Notes, none of them blocking**
- The handoff's earlier test record says `test_toy_polish.py` had 4 passing tests, but the file has 5 (2 static, 2 sizes of the self-test, 1 haptic). The merge-rework record correctly says 5.
- The early write in `shot()` keeps the chips in step with the factor for tests only. A real page can still show the chip up to one 100 ms tick behind, which is how TOY-PERF designed it.
- The four notes from the earlier audit (pasted in the prompt as the previous round) still apply. None is blocking.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Handoff's earlier targeted-run record says test_toy_polish.py '4 passed'; the file has 5 tests (2 static, 2 sizes of the self-test, 1 haptic). The merge-rework record correctly says 5.",
    "The early chip write in shot() only lines up the test snapshot; on a real page a chip can still lag the factor by up to one 100 ms read-out tick, as TOY-PERF designed. Worth one line in the README if anyone reads chips against the factor.",
    "Earlier review notes (pasted as the previous round) still apply: the 44 px fact rests on 16 sampled points; the replay test stops short of the break; only lever events are perturbed; the EDGE_ON comment sits on the PAD_DIRS line in input.js."
  ],
  "summary": "Read the merge-rework delta: the test hook shot() does the waiting chip writes before its snapshot (checked against the queue at mode.js:785/852; screen text only, frames and the tick unchanged, not called by test_toy_perf). Checked the full diff: no protected paths, no existing test changed, link key list, haptic gating, clean merge with main. PASS-WITH-NOTES."
}
```
