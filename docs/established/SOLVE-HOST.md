# SOLVE-HOST: established (audit round 1 passed, 2026-12-28)

- where="winder" means the solve PC set in C:/PX2work/run2_state/solve_host.json (order: environment, file, Winder; no file = Winder with 6 threads and 16 GB), read once per process: tools/fe/case.py solve_host()
- The solving PC is not in the cache key; new result.json records name it in 'pc'. Forcing a solve on another PC needs PX2_FE_CACHE set to an empty folder: tools/fe/api.py, docs/fe/CALCULIX.md
