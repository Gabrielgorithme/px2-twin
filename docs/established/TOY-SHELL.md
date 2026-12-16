# TOY-SHELL: established (audit round 1 passed, 2026-12-16)

- Play release with the grab still queued moves the lever to the hand's last point: one-task gesture 51.0 -> 23.6 deg, replay bit-identical (measured, px2_twin/web/3d/test_toy_shell.py)
- After merging main, test_perf fe_on_vs_off on this branch = 1.0257 (limit 1.15) at 94 % CPU (measured, docs/handoffs/TOY-SHELL.md)

## Superseded: do not use any more

- TOY-SHELL merge blocker fe_on_vs_off 1.15-1.22 on this branch -> 1.0257 with PERF-FLAKE's shader fix merged
