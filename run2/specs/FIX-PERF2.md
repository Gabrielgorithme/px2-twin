# Spec for FIX-PERF2: main is red on px2_twin/web/3d/test_perf.py (coordinator 12-12)

Added 2026-12-12 16:35 by the coordinator. The background full suite found `px2_twin/web/3d/test_perf.py` failing on
main db12f02330, also when run alone (`run2_state/MAIN_RED.md`). It passed on main 5a58052d67.

## Facts
- Merged in between: PERF-FE3 (back-face culling; its handoff says test_perf passed 5 of 5), CAD-SYNC2 (mesh set
  px2_2026-12-12, looks, hidden CAD bolt; default set unchanged) and LIMB-ROOT-TWIN (limb root and tip patches, limb
  edges in the mesh view; its handoff says test_perf was not run).
- `git log --oneline 5a58052d67..db12f02330`.

## Do
1. Run the file alone on main and write down the exact failing assertion, the value and the budget. Run it at least
   twice, and state the PC load (FE-1212 runs stress solves at the same time).
2. Find the cause by number: which merge moved that value, and which code.
3. Fix it in code or data, keeping what the view shows (look lock, DESIGN_LOCK section 1). The limb root and tip
   colours stay.
4. If the failure is only a timing ratio under load, prove it: the same value on 5a58052d67 under the same load, and
   the spread over 5 runs. Then stop with `needs_human` and the numbers.

## Rules
- **No test, budget, threshold or gate changed** (not authorised).
- Keep PERF-FE3's result: `dmesh.sample_ratio_ok` still well under 1.15.
- Memory: FE-1212 has priority. Keep one browser and one server at a time.

## Acceptance
- `test_perf.py` passes alone on the branch, twice; `test_fe_tex.py` and the tests of the code you changed pass.
- `docs/handoffs/FIX-PERF2.md`: cause, before/after numbers, `## Decisions`.
