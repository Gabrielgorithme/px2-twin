# STR-02 work in progress (session 1, 2026-12-01)
- Code: `px2_twin/sims/string_opt/sweep.py` (solve_case, detail_case, scalings), `sweep_stages.py` (grids), `map_report.py` (feasibility, frontier, plots), `test_sweep.py` (6 tests, pass).
- Coarse grid running: `python -m px2_twin.sims.string_opt.sweep --stage coarse --workers 10` -> `audit_out/str02/coarse.csv` (resumable; rerun the same command to finish it). ~1 case/s on Winder with 10 workers.
- Next: check whether the best point is on the edge of the grid (early data: best at anchor x -240, y -15 = edge) and extend; detail + draw-step halving on the picks; write docs/strings/map.md; report; submit.
