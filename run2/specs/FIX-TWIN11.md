# Spec for FIX-TWIN11: main is red on px2_twin/web/3d/test_twin11.py (coordinator 12-12)

The background full suite found `px2_twin/web/3d/test_twin11.py` failing on main 46897143c8 (04:11, 12-12), also when
run alone (`run2_state/MAIN_RED.md`). It is a slow or browser file that the quick merge runs leave out, so the merge
that broke it is not known.

Commits since the last green full suite: `git log --oneline fb4833c6e5..46897143c8`. Likely candidates touch the 3D
viewer or the self-tests: TWIN-GAB4, TWIN-DRYFIRE, BOLT-NOCK, BOLT-VANES.

## Do
1. Run the file alone on main and name the failing test(s), with the message.
2. Find the cause by number: bisect over the commits above if needed. Prefer `git worktree` checkouts under your
   scratch, and run only this file.
3. Fix it in the code or data that broke it, not in the test.
   - The test's thresholds, waits and assertions stay as they are.
   - If the test pins a value that a Gabriel-approved change has legitimately moved, stop with `needs_human` and the
     numbers. Only Gabriel authorises a test edit.
4. Run test_twin11.py and the tests of the package you changed. They must pass on a reasonably quiet PC; state the
   load if it was busy.

## Rules
- No test edited without Gabriel's word.
- Twin look locked (DESIGN_LOCK §1).
- Labels honest.

## Acceptance
- test_twin11.py green on the branch, with the cause named (commit and line) and fixed in code/data.
- `docs/handoffs/FIX-TWIN11.md` with the plain verdict first and `## Decisions`.
