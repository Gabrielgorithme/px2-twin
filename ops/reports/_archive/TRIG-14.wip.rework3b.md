# TRIG-14 wip: rework 3, last step (TRIG-20 merged while the rework ran)

Session 2026-12-02 04:21–07:15, Winder. Not submitted. Read this first; everything below is committed or on Winder.

## Done (committed, branch task/TRIG-14)
- Audit TRIG-14.3 answered in full on the simulator of 28bad5f6 (TRIG-12 in): all 478 runs regenerated
  (`audit_out/trig14r3/runs.jsonl`, 0 errors), every table, `nut_pivot_compact.md` (new generator), push steps (identical),
  figures (identical), sear tail with TRIG-09 options, doc §0, §3, §3.1, §3.2, §4, §5, §6, §8, §10, report
  `ops/reports/TRIG-14.md` final for that simulator. Tests on e696168: latch_contact package + drift + line endings
  223 passed. Requests filed: SUP-1796183840 (cad_seat arm on z 17 designs), SUP-1796188280 (v3b16 break step spread).
- Then `origin/main` was merged (96425dd2): it brings **TRIG-20** (true-feature corner measure for R1/R3/R4 on specs with
  features = the v3 routes). Probe of 19 runs on the merged head (`audit_out/trig14r4/trig20_probe.jsonl`, script
  `C:\PX2work\run\TRIG.scratch\r3\trig20_probe.py`): break, pull, N_ns, N_st, hold identical; v3 R1/R3/R4 move by up to
  +0.0012 mm (R3 nominal 0.8793 → 0.8800, R4 mc777_102 600 N μ .15: v3a16 0.29996 → 0.3009, v3b16 0.3011 → 0.3021,
  v3c17 0.2974 → 0.2985); asbuilt16 identical. Only two step-1 v3 runs sit within 0.0015 mm of a limit, so the only
  expected status change is **v3a16 mc777_102 600 N μ 0.15 R4 FAIL → PASS (route (a) R4 20 → 19)**; routes (b)/(c) and the
  worse-of-pivots counts should not change. The guard test passes on 96425dd2.

## Confirmed at 06:43 (main set on the merged head done, 162 rows in audit_out/trig14r4/runs.jsonl)
Against trig14r3: break, hold, pull, N_ns, N_st, push identical on every row; as-built and legacy identical on every
quantity; v3 R1 ≤ 0.0005, R3 ≤ 0.0011, R4 ≤ 0.0013 mm. R4 fail counts: (a) 19 (was 20), (b) 19, (c) 20; worse of the
pivots still R4 20, R7 16, R8 32, push 12 + 2. R4 failing range: (a) 0.202–0.298, (b) 0.204–0.299, (c) 0.200–0.298.

## Running (started ~06:35, Winder, 4 workers)
`python docs/trigger_v3/nut_pivot_study.py audit_out/trig14r4/runs.jsonl 4 <set>` for main, tband, pushfine, step,
lattice, play, chord (logs `audit_out/trig14r4/study_<set>.log`; `done.txt` at the end). ~1 h 50 min in total. It is
resumable: if the session end stopped it, run the same loop again; it skips what is in the file.

## Next (in order)
1. Finish the runs (all seven sets, 478 rows, 0 errors).
2. Regenerate from `audit_out/trig14r4/runs.jsonl`:
   `nut_pivot_tables.py <runs> docs/trigger_v3/nut_pivot_tables.json > docs/trigger_v3/nut_pivot_tables.md`,
   `nut_pivot_push_steps.py <runs> docs/trigger_v3/nut_pivot_push_steps.md`,
   `nut_pivot_compact.py <runs> audit_out/trig14/runs.jsonl > docs/trigger_v3/nut_pivot_compact.md` (before = pre-TRIG-12),
   `sear_tail_section.py <runs> docs/trigger_v3/nut_pivot_sear_tail.json` (expected identical: as-built has no features),
   `nut_pivot_figures.py <runs> docs/trigger_v3 0.15 517`.
3. Restate every R1/R3/R4 number of the doc and report from those tables: doc first lines (R4 20 of 48, min 0.289),
   §0 (add a TRIG-20 line), §4 status-change table (R4 mc777_102 0.301 / 0.297), worse-of counts, §5 item-2 table
   (corner distances, patch edge, R3 min 0.846), §6 fails row ((a) R4 20 → 19 if confirmed), §8 table (R3/R4 columns
   against TRIG-01's 0.001 mm), report Result route table, acceptance lines 3, 5, 7.
4. Check `git log HEAD..origin/main -- px2_twin/sims/latch_contact px2_twin/core` again before submitting; if latch_contact
   moved again, rerun before submit (the guard test catches pull/forces/break/R4 on one row only).
5. Tests: `python -m pytest -q px2_twin/sims/latch_contact tests/test_drift.py tests/test_line_endings.py`; update the
   commit count; submit.

## Notes
- Permission denied this session: `taskkill /F /T /PID <study bash and python PIDs>` (to stop my own study and add
  fields); the run went on unchanged. Rows of the trig14r3 `main` set lack `pull_models_N` / `force_envelope`; trig14r4
  rows have them.
- Printed markdown must be LF: `nut_pivot_tables.py` and `nut_pivot_compact.py` now reconfigure stdout; redirect from
  bash as above.
