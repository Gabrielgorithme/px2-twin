# SOLVE-HOST: the solve PC in one settings file, and its name in every result

Why: Gabriel's new PC takes over the solves on the evening of 31 December (his words, 12-28: "New pc has arrived ... we'll have it setup on the 31st"). Plan: `C:/PX2work/run2_state/new_pc/PLAN.md`, steps 0.2 and 0.3. Merged by the 30th.

1. **One settings file**, `C:/PX2work/run2_state/solve_host.json` (not in git): host alias, ssh config path, threads, RAM in GB. Read by `tools/fe/case.py` (today `PX2_FE_SSH_HOST`, `PX2_FE_SSH_CONFIG`, `PX2_FE_THREADS_WINDER`) and by `run2/coord/winder_runner.py` (`PX2_WINDER_RAM_GB`) and its keeper. Order: environment variable, then file, then today's values. No file = exactly as today. A file that is there but cannot be read, or lacks a field, stops with a clear message: never a silent return to Winder.
2. The runner writes at start, in its log and heartbeat, which PC it uses and where that setting came from. Find every other place that names Winder as solve PC by itself (`git grep`), also the post-merge test suites on Winder: list which follow the setting and which stay on Winder on purpose.
3. **Which PC solved it:** the computer name goes into each new case's result record and the log line. Old records without it stay valid and are read as before.
4. The cache key and every stored result stay the same: prove it with one stored case found again (a hit) before and after. Say in the handoff how to force a solve past the cache for the equal-numbers test on the new PC (an empty cache folder).
5. Tests: no file, good file, broken file, environment over file, record with and without the name. Don't restart the live runner: say in the handoff that it takes effect at its next start, the coordinator does it.

No host address, user name or key in the repo (it is public).
