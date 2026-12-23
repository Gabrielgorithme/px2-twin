# GH-TESTS-GREEN: the browser tests that only fail on GitHub pass there too

## Why
Gabriel 12-22: "let's offload to GitHub as much as it will optimize us". 12-23: each batch passes except the same few files, which this PC must run again: `px2_twin/web/3d/test_ws2d.py`, `test_small_movers.py`, `test_string_wrap.py` (no result), `test_toy_decock.py`, `test_twin_honest.py`, `ws_v/a/test_va_look.py`, `ws_v/a/test_va_boot.py`, `tests/test_twin_ranges.py`. They pass here. `test_motion` is judged here too.

## Inputs to use, not re-derive
- `run2/coord/gh_tests.py`, `.github/workflows/gh_tests.yml`, the run log's "slow tests on GitHub" lines, the GitHub runs' own logs (read with `gh`).

## Lock lines
None beyond the standing rules. Both repos are public: no host names, keys or personal data in a workflow or log.

## Files
- Change: those test files, their helpers, `run2/coord/gh_tests.py`, the workflow. Not the twin's code unless the test found a real fault there (then name it).

## Steps
1. Per file, the real reason from GitHub's log: slow software drawing, a fixed wait, a missing font or file, memory, line endings, a time limit.
2. Fix the reason: wait for the state instead of a time, a smaller window or fewer frames for the same check, the missing file, a split of a file that is too long. **No limit widened, no check dropped to get a pass**; a test that needs a real graphics card is named and stays here.
3. Prove it: two GitHub runs of these files green, and green here.

## Done when
The list this PC has to repeat is empty or each file left is named with its reason.

## Size and budget
- Size: 3 agent-hours. Test budget: 20 min here. Memory class: light. needs_sw: none.

## Out of scope; stop and park if
Anything that costs money on GitHub or needs a new account or key.
