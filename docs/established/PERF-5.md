# PERF-5: established (audit round 1 passed, 2026-12-10)

- Under full CPU load (100 %, other workers) the ?fecheck=1 self-test takes about 830 s on both main bc6b2526 (834 s) and PERF-5 (827 s), with only fe_live_ok false: measured, docs/handoffs/PERF-5.md
