# PROF-CLEAN: the twin's browser tests remove their own Edge profile, and the speed test no longer races the moving lines

**Why (12-12):** every browser test makes a fresh headless-Edge profile of about 170 MB in `scratch/` and nothing removes
it. In four days that was 582 profiles and 98 GB, and the disk went from 164 to 31 GB free. Gabriel, 12-12, asked whether
the tests should remove their own folder when they finish: "I agree on both, and I think an ssd is better not run almost
full". The old ones are cleared by the coordinator (`run2/coord/clean_profiles.py`).

## Do
1. `px2_twin/web/3d/checks/browser_life.py`, `Headless.close()`: once no process of the profile is left, remove `self.prof`,
   before the browser lock is released. It also has to happen when the test fails or the launch itself fails.
2. Guard the removal: only the exact folder this object made with `mkdtemp`, a direct child of `SCRATCH`, a real folder
   (no link or junction), and never built from a string with backslashes. Files still locked by Windows: retry for a
   few seconds, then leave the folder and print one line. Never fail a test because of the cleanup.
3. Find the other browser starts that leave a profile in `scratch/` (`perf_real.py`, `render_checks.py`,
   `tools/cad_sync.py` and the callers of `Headless` that do not reach `close()`) and treat them the same way.
   Profiles under pytest's `tmp_path` are pytest's to clean: leave them.
4. About a third of each profile is Edge components downloaded again on every start (`component_crx_cache`,
   `ProvenanceData`, `Edge Entity Extraction`). Try `--disable-component-update` (and what else is needed) and measure
   profile size and test time before and after. Keep it only if the rendered results are the same.
5. An environment variable (`PX2_KEEP_PROFILE=1`) keeps the profile, for debugging.

## Part 2: moved
The race between the moving lines and the speed test's program count went into TWIN-GAB5 (coordinator 12-13 06:40), because its merge failed on it twice. If TWIN-GAB5 lands without fixing it, do it here as written in git history (243e03bb).

## Limits
- No assertion, limit, budget or wait changes. A new small test for the cleanup is fine: it removes its own folder, leaves
  a neighbour alone, and refuses a path outside `scratch/`.
- Delete nothing else. Existing profiles are the coordinator's.
- Browser tests are timed: run them when no other test or solve is running.

## Hand over
`docs/handoffs/PROF-CLEAN.md`, short: what was changed, profile count before and after a run of `test_perf.py`, size and
time with and without the component download, `## Decisions`.
