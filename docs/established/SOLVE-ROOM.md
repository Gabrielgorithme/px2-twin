# SOLVE-ROOM: established (audit round 1 passed, 2026-12-31)

- Two CalculiX solves of about 83 600 nodes together take 5.2 s against 10.6 s one after the other on the 32 GB PC, 8 threads each, same results (measured, patched runner; docs/handoffs/SOLVE-ROOM.md)
- A Python job may take 11.7 GB on a 32 GB PC and 6 GB on a 16 GB PC: installed RAM less a 20 GB reserve, never under 6 (rule; tools/fe/memgate.py)
- The same solve peaks 1.13 to 1.60 times higher on this PC with 8 threads than in the old PC's log, 8 solves (measured; docs/handoffs/SOLVE-ROOM.md)

## Superseded: do not use any more

- 6 GB limit for Python jobs on every PC (LOCAL_MAX_GB): now only the floor
