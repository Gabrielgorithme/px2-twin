# STR-13 wip (rework of audit STR-13.1), session 3, 2026-12-02 WINDER

Answers to the audit, status:
- F1 (global pass): `px2_twin/sims/string_opt/buildable_global.py`. `coarse` = 15 mm grid over body and between
  regions, 5 cable lengths (Load-pose ref -4/+2/+8/+14/+20), both caps: 760 roots into audit_out/str13/roots.csv
  (cached, resumable). `search` = best 2 coarse roots >= 20 mm apart per carrier and family seed a compass search,
  refined to < 0.1 J. Results: audit_out/str13/global_results.json.
- F2 (tolerance): `buildable.FLOOR_N` = 5 N brace floor in `evaluate` (default; `floor=0.0` for slack-edge figures).
  `buildable_global tolerance` solves each pick at cable -0.5/-0.25/+0.25/+0.5/+1.0 and primary +-0.25 mm
  (tolerance_results.json); Table 1 has a "cable window" column.
- F3: `buildable_report.root_moment(carrier, post, curve)`: distance to the farthest root point (riser front edge
  from the envelope outline, (-235.64, 0.2)-(-235.64, 6.07)), full rx*Fy - ry*Fx over the whole draw. Tested.
- F4 (BAL-08 sentence) and F5 (`cad` label): text in buildable.md / report still to do (tables generator done).
- Old floor-0 results renamed in audit_out/str13 to search_results_floor0.json, points_results_floor0.json.

Run order (each cached; at most 4 workers):
1. `python -m px2_twin.sims.string_opt.buildable_global coarse --workers 4`
2. `python -m px2_twin.sims.string_opt.buildable points --workers 4`
3. `python -m px2_twin.sims.string_opt.buildable search --workers 4 --carriers slot,ear`
4. `python -m px2_twin.sims.string_opt.buildable_global search --workers 4`
5. `python -m px2_twin.sims.string_opt.buildable_report --workers 4`
6. `python -m px2_twin.sims.string_opt.buildable_global tolerance --workers 4`
7. `python -m px2_twin.sims.string_opt.buildable_tables`
8. rewrite docs/strings/buildable.md and ops/reports/STR-13.md from buildable_tables.md; full suite once; submit.
Steps 1-4 chained in C:\PX2work\run\STR.scratch\chain.sh (logs there).
