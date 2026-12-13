# Audit PROF-CLEAN #1 — PASS-WITH-NOTES
Run 2, 2026-12-13T10:45:52+01:00, branch `run2/PROF-CLEAN`.

I audited `run2/PROF-CLEAN` against `main` and it passes with notes; nothing blocks.

**Part 1: profile cleanup**
- **Guard:** the new `remove_profile` in `browser_life.py` only deletes the exact folder the caller made with `mkdtemp`, and only when that folder sits directly in `scratch/`. It refuses links and junctions, including on `scratch/` itself, and checks where the path really leads. Paths are handled as Python path objects and the delete goes through `shutil.rmtree`, never a command string. It never raises, and `PX2_KEEP_PROFILE=1` keeps the folder.
- **Order:** `Headless.close()` kills any leftover browser process first, then removes the profile, then releases the browser lock, all in a `finally`. A launch that fails, or a lock wait that is interrupted, also removes its profile.
- **Other scripts:** `perf_real.py`, `render_checks.py` and `tools/cad_sync.py` now use the same helper on their own folders in `scratch/`. `ws_record.py` now starts the browser right before its `try`, so `close()` always runs.
- **Small test:** I ran the new `test_profile_clean.py` once. All 6 passed and no `px2pctest_*` folder was left in `scratch/`.
- **Nothing weakened:** no limits file and no existing test changed. Two cleanup retry loops became helper calls: the `render_checks.py` one keeps its 10 s, and the `perf_real.py` one goes from 4 s to 5 s. No test wait or assertion is affected.
- **Read-only files:** nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.

**Part 2: shader program count (my own check)**
- The new FE_MODE 13 vertex code is mode 1's and mode 3's text, unchanged, in two branches chosen by `uFeMv`. The moving branch declares its variables inside its own block, which is valid, and it uses `uFeInvAllow`, which mode 13 also declares. The fragment shader never reads FE_MODE, so the colouring is the same as before.
- Both of a display mesh's materials now share the program key `px2-fe-1m`. With the smooth and display-mesh programs in both looks, that is 4 programs, matching the handoff's table for the early and late runs.
- Other code that reads program keys still works: `fe_check.js` matches `px2-fe-(\d)` and `px2-fe-1`, both of which still match `px2-fe-1m`.

**Notes for the record (not blockers)**
1. The established fact "costs 0.9–3.2 % of a frame" mixes two codes. The committed code was measured once, at 1.009. The 1.016 and 1.032 readings are the loop version that was tried and reverted. The handoff also calls this "under the 3 % noise" while the range reaches 3.2 %. It changes no pass/fail.
2. "Same picture" was checked by pixel hash only on the baked branch (mode 13 against mode 1). The moving branch rests on the code being textually identical to mode 3; that argument is sound, but no pixel comparison was made.
3. `fe_on_vs_off` read 1.169, 1.170 and 1.190 in some late runs, all above the 1.15 limit. The handoff blames page-to-page swing on the shared PC (0.80–1.19 across page loads), not the fix, but `test_perf` could fail at merge on load alone.
4. In `perf_real.py`, `prof_alive` is now read before the server is killed rather than after. This is harmless.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Established fact 'FE_MODE 13 costs 0.9-3.2 % of a frame' mixes two codes: the committed `if` code measured once at 1.009; 1.016/1.032 are the reverted loop version. The handoff also calls this 'under the 3 % noise' though the range reaches 3.2 %. Wording only; no pass/fail changes.",
    "'Same picture' was checked by pixel hash only on the baked branch (mode 13 vs mode 1); the moving branch rests on its text being identical to mode 3 (sound argument, no pixel comparison).",
    "fe_on_vs_off read 1.169/1.170/1.190 above the 1.15 limit in some late runs with the fix; the handoff puts this down to page-to-page swing (0.80-1.19). test_perf may fail at merge on PC load alone, as the handoff warns.",
    "perf_real.py: prof_alive is now read before the server is killed instead of after; harmless."
  ],
  "summary": "Read the full diff: the guarded remove_profile (exact mkdtemp folder, direct child of scratch/, no link or junction, rmtree on path objects, never raises), every caller, and FE_MODE 13 against the mode 1/3 shader text and the code that reads program keys. Counted 4 FE programs by hand, ran the new test_profile_clean.py (6 passed, nothing left in scratch/), confirmed no limit, assertion or read-only file changed. Verdict PASS-WITH-NOTES."
}
```
