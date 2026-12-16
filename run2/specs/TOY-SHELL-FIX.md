# TOY-SHELL-FIX: main is red on test_toy_shell.py since TOY-PERF; put Play's two perf hooks back under PX2V.toy

Main went red at 13:31 (run2_state/MAIN_RED.md). Diagnosis (coordinator's subagent, 12-16, measured):
- `px2_twin/web/3d/test_toy_shell.py::test_default_unchanged_and_play_mode` fails every time, alone too, at the
  assertion "Play only adds PX2V.toy and applyLive" (~line 151): extra keys `renderNow`, `animFullUpdate`.
- Culprit: c9589943 (TOY-PERF "Play's fast path"), `viewer.js` enterPlay() ~1563-1568 puts `renderNow: drawNow` and
  `animFullUpdate` on `window.PX2V`. TOY-PERF's handoff recorded test_toy_shell.py as "Not run".
- Under 100 % CPU the earlier wait (`PX2V.toy.on`, 120 s, line ~143) can also time out; run alone Play turns on in
  about 9 s. That wait is NOT to be changed here (a threshold: Gabriel's).

Fix (TOY-SHELL's contract stays: Play only adds `toy` and `applyLive`):
1. Expose the two hooks under `PX2V.toy` (`toy.renderNow`, `toy.animFullUpdate`), assigned in enterPlay, and nothing
   new on `PX2V`.
2. Update TOY-PERF's own callers (test_toy_perf.py `V.renderNow()` / `V.animFullUpdate()`, ~lines 79, 107, 119, 177,
   179, 239, and any JS caller) to `V.toy.…`. Same calls, same numbers; no threshold or assertion changes.
3. test_toy_shell.py is not edited.
