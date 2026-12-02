# TRIG-14 wip (rework after audit TRIG-14.3)

Session 2026-12-02 from 04:21, Winder.

Done:
- Full regeneration started on the merged simulator (HEAD 28bad5f6): `nut_pivot_study.py audit_out/trig14r3/runs.jsonl 4 <set>`
  for main, tband, pushfine, step, lattice, play, chord, in that order (resumable; logs `audit_out/trig14r3/study_<set>.log`,
  `done.txt` when all finished). Old runs kept in `audit_out/trig14/runs.jsonl` for the before/after table.
- `nut_pivot_cases.row_of` now also records `pull_models_N`, `pull_governing`, `force_envelope`, `seat_is_cad` (sets after main).
- `sear_tail_section.py`: TRIG-09 alternatives (shallower hole, no hole, tail outline offset) on the governing row.
- `nut_pivot_compact.py` (new): the doc's compact tables + before/after TRIG-12 table, generated.
- Guard test `test_committed_tables_match_the_simulator_on_this_branch` (fails until the tables are regenerated).
- docs/trigger_v3/*.py of this task converted to LF.

Next: when runs are complete: `nut_pivot_tables.py runs.jsonl docs/trigger_v3/nut_pivot_tables.json > docs/trigger_v3/nut_pivot_tables.md`,
`nut_pivot_push_steps.py runs.jsonl docs/trigger_v3/nut_pivot_push_steps.md`, `sear_tail_section.py runs.jsonl docs/trigger_v3/nut_pivot_sear_tail.json`,
`nut_pivot_compact.py runs.jsonl audit_out/trig14/runs.jsonl`, figures; then rewrite nut_pivot.md (first lines, §3, §3.1, §4, §5 Hertz, §6, §8)
and the report. First results: break/R3/R4/hold/push identical to pre-merge; pull and forces up (v3a16 517 N mu 0.15: 27.14 -> 35.48 N).
