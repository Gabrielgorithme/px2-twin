# Spec for BROWSER-LOCK: one headless browser at a time, machine-wide

Added 2026-12-10 by the coordinator. Gabriel answered the proposal with "Use your best judgment, make things efficient"
(DESIGN_LOCK §5, 12-10 ~21:20).

## Why
On 12-10, VIEW-MESH (9 attempts), GPU-2 and GPU-3 were all sent back for the same reason: the FE self-test's 600 s page
wait (`render_checks.CDP.wait`) ran out while 3–5 headless Edge instances rendered with SwiftShader on the CPU at once.
These came from three workers, the merge check and the background full suite. Each test's clock starts immediately,
so it pays for everyone else's CPU. Free commit also fell to 0.8 GB at 20:17.

## What to build
1. **A helper `px2_twin/web/3d/checks/browser_lock.py`:** a cross-process, machine-wide lock.
   - Use `msvcrt.locking` on Windows, with an `fcntl` fallback.
   - Lock file: `os.environ["PX2_BROWSER_LOCK"]` if set, else `<tempfile.gettempdir()>/px2_browser.lock`. That is
     shared by every worktree, the merge worktree and the full-suite worktree, all run as the same user.
   - Use it as a context manager.
   - It prints one line to stdout with the wait: `browser lock: waited N s`. Audits and the coordinator can see waits
     that way.
   - The OS releases the lock if the holder dies, so a crashed test never blocks the others.
   - Re-entrant within one process: a test that opens a second browser while holding the lock must not deadlock.
   - `PX2_BROWSER_LOCK=off` disables it, for a one-off solo run.
2. **Take the lock at every place that starts a headless browser**, before the browser starts, and hold it until the
   browser is closed:
   - `render_checks.py` (the `subprocess.Popen` at about l.247);
   - `browser_life.py:58`;
   - `headless_dump.py:88`;
   - `perf_real.py:154`;
   - any other launch site you find (grep `--headless`).
   The local uvicorn server may start before the lock (it is light). Starting it inside the lock is also fine; say
   which you chose.
3. **No wait, timeout, threshold, budget or check changes anywhere.** Every test clock still starts after the browser
   starts, which is now after the lock. That is the point: each test gets the CPU it was calibrated on.
4. **A unit test `px2_twin/web/3d/checks/test_browser_lock.py`** with no browser:
   - two subprocesses take the lock;
   - the second waits until the first releases;
   - a killed holder frees the lock;
   - the same process can re-enter;
   - `off` disables it.

## Measure (in the handoff)
- One browser test (e.g. `px2_twin/web/3d/ws_v/a/test_va_black.py`) passes with the lock, with its wait line shown.
- If the PC lets you, give the FE self-test's duration under the lock, alone, against the about 600+ s it took at
  100 % CPU. Don't run the whole suite.
- List every launch site you wrapped.
- Note for the coordinator: run2's `targeted_timeout_s` is 900 and `suite_timeout_s` 2400 (`run2/run2.py:78`, set in
  `QUEUE.json`). Lock waits now count against them. Estimate the longest plausible wait (the longest single browser
  test × the number of concurrent runs) and recommend values. The coordinator changes them; `run2/` is read-only for
  you.

## Acceptance
- The lock helper and its unit test pass.
- Every launch site is wrapped, and the wait is logged.
- No test threshold, wait or check changes (diff shows it).
- A browser test passes under the lock.
- `docs/handoffs/BROWSER-LOCK.md` with `## Decisions`, the launch-site list and the recommended run2 timeouts.
