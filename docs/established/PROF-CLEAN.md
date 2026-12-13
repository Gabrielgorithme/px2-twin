# PROF-CLEAN: established (audit round 1 passed, 2026-12-13)

- The display meshes' shared baked/moving FE program (FE_MODE 13) costs 0.9-3.2 % of a desktop frame against plain FE_MODE 1, picture identical (measured, docs/handoffs/PROF-CLEAN.md)
- test_perf's FE program count is 4 whether GPU-MOVE's moving lines land before or after the count (measured, docs/handoffs/PROF-CLEAN.md)

## Superseded: do not use any more

- Late-mode fe_on_vs_off 1.13-1.17 'with the fix' as a cost of the fix -> page-to-page swing of 0.80-1.19 on the shared PC; the program itself costs 1-3 % (docs/handoffs/PROF-CLEAN.md)
