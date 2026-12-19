# TWIN-FE-CACHE: the FE scale cache never serves fields from the wrong folder (coordinator 12-19)

## Why (evidence)
- `tests/test_fe_live.py::test_multi_load_compact_answer_same_numbers` (line 353,
  `assert F.expand_scales(comp)["fields"] == full["fields"]`) failed in the background full suite on main 683f3a16
  (log `run2_state/logs/suite_failed_20261219_084554_15052.txt`), but passes when the file runs alone (7 passed).
- In the failure, the compact `/api/fe_fields/scale` answer held the 91 real fields (`25mm_Limb/...`), while the
  full answer held the test's own synthetic field (`SynCam/sup`) from the `tmp_path` folder the test monkeypatches
  into `fe_fields.FE_FIELDS_DIR`.
- Likely cause, in `px2_twin/api/server.py`: `fe_fields_scale` keeps answers in `_FE_SCALE_CACHE` keyed by
  (request, timeline body hash, `_fe_files_signature()`). `test_shot_answer_with_fe_and_effort` (earlier in the same
  file) asks the identical compact request on the real folder. `_fe_files_signature()` is memoised in `_FE_SIG` for
  10 s and does not notice that `FE_FIELDS_DIR` changed, so within 10 s the old key matches and the stale answer from
  the real folder is served. Timing-dependent; latent since TWIN-FIX4 (d2cc6567, the scale cache) and GPU-2 (e1876d4e).
- It is a real server bug, not a test bug: any switch of the fields folder (or a field set swapped within 10 s) can
  serve fields from the wrong folder.

## Job
1. Reproduce: run `tests/test_fe_live.py` in the full-suite order, right after `test_shot` (the same order as the
   failing suite run), and show the failure before the fix.
2. Make `_FE_SCALE_CACHE` and the memoised field-file signature key on the fields folder (resolved `FE_FIELDS_DIR`,
   and `MESHES_DIR` if it is read), or invalidate both when it changes, so a folder switch never serves stale fields.
   The 10 s memo may stay for speed if it is folder-keyed. Check `_FE_LIST_CACHE` and any other cache using the same
   signature for the same flaw and fix them the same way.
3. No test edits, no threshold changes. Answers and speed otherwise unchanged; twin look unchanged.

## Acceptance
- `tests/test_fe_live.py` passes in the full-suite order, run right after `test_shot` (reproduce that order), and alone.
- No test or threshold edits.
- `docs/handoffs/TWIN-FE-CACHE.md`: one plain line (what was wrong, what now keys the cache).
