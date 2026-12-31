# SOLVE-GUARD: established (audit round 1 passed, 2026-12-31)

- The smallest CalculiX solves peak at 1.16 to 1.25 GB of committed memory on the 32 GB PC with 8 threads, against 0.1 to 0.3 GB guessed by size (measured, 4 solves; docs/handoffs/SOLVE-GUARD.md)
- The memory check before a local solve costs 5.2 ms median, 37 ms worst of 20, when there is room (measured; docs/handoffs/SOLVE-GUARD.md)
