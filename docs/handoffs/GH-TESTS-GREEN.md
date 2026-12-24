# GH-TESTS-GREEN: 7 of 8 browser test files pass in two GitHub runs; the cause of the eighth is found and fixed here

## Result (session 3, 2026-12-24)
Status: ready; `test_va_boot` still needs its GitHub run (coordinator, Next steps). No limit widened, no check dropped.
Both GitHub runs of f2ebdb67: 7 of 8 files pass, `test_va_boot` fails the same way twice ("light" where dark was chosen).
**Not a page bug:** every setting was at its default, so visit 2 opened a browser profile in which nothing was saved.
This branch had pre-solved the wrong build, so visit 1 was too slow for Edge; the test helper then repeated it in Chrome
on a second profile, and visit 2 ran in Edge again. Forcing Edge to stop on visit 1 here gives GitHub's values exactly
(light, effort, mesh off, outlines on, 492 px wide: Edge's width, Chrome's is 500); with the fix visit 2 reads dark.
That Edge ran out of time on GitHub is inferred from this, not read from a GitHub log.

| File | Reason | Fix |
|---|---|---|
| `test_ws2d` | the page starts its self-check after 60 s even if the run has not loaded; the check crashed on an empty page (`reading 'samples'` of null) and the test waited 180 s for nothing | `a.js`: a self-check waits for the loaded page; the answer is solved first |
| `test_small_movers` | one script over the 600 s reply limit: all 1377 poses rendered on the processor | poses are placed, not rendered; one picture read back |
| `test_toy_decock` | same limit: the software renderer stayed busy over 600 s in the first scripted steps | drawing queued (`queueDraw`, as in `test_toy_shot`), one picture read back before the start and after each step |
| `test_va_boot` | above | `PAGE_BUILDS` names `p2_sized`, the build the page opens; `warm_page` also asks for the mechanism geometry; `dump_dom` keeps a profile with one browser |
| `test_twin_honest` (1 failure) | likely the cold shot solve inside the page's own wait; not reproduced | the server solves the page's answer before the browser starts (`PAGE_BUILDS`, `conftest.py`) |
| `test_va_look` (2 failures) | likely the same 60 s start, and once the browser killed 3 s after printing, before it saved the settings; not reproduced | the two fixes above; a browser that printed its page gets 30 s to close |
| `test_twin_ranges` | 30 numbers that should be 0 were solver remainders (1e-19 to 2e-15) that differ between processors | `study.py` uses plain arithmetic; they are 0 exactly |
| `test_motion` | the self-test itself, fixed on main by 2e3d37f3; the last 4 GitHub runs passed | the answer is solved first too |
| `test_string_wrap` | **stays named**: its only test is in `tests/nightly_tests.txt`, so nothing is selected ("none"), not a failure | the coordinator has it |

Auditor, first: `dump_dom` and `warm_page` in `headless_dump.py`; `a.js` `pageLoaded` (only with a self-check in the URL), and the regenerated `data/twin/output_ranges.json`.

## Numbers
All measured on this PC, software drawing, 4 threads, PC shared with other work; one run each unless said.

| Quantity | Before | After | Limit |
|---|---|---|---|
| `ws2d`, page opened to check done | crashed at about 60 s; 362 s with the wait alone (cold answer) | 120 s | 180 s |
| `small_movers`, longest script | not timed here; over 600 s on GitHub | 41 s | 600 s |
| `toy_decock`, longest script | over 600 s | 25 s | 600 s |
| `va_boot` visit 1 / visit 2 in Edge, browser time | over 400 s / not reached | 71 s / 43 s | 400 s each |
| mechanism geometry, first request | 115 s beside the browser | 12 s, before the browser starts | - |
| page's cold answer, p2_pick | 246 s inside the page's wait | before the browser starts | - |
| `ws2d` hook time saved, top view / with contention | - | 40.4 % / 56.8 % in an earlier run | at least 40 % (page's gate uses the pins view) |

- pytest, session 3, all threads: `test_va_boot` 4 passed (one new: a profile stays with one browser), `test_line_endings` 4.
  The other files that use `warm_page` were not re-run after its extra request; it only adds a read before the browser.
- `small_movers` on the graphics card, every pose rendered against none: 771 timeline and 606 Play poses, output identical.
- `output_ranges.json`, old against new: 30 values, all below 2.1e-15 in size, become 0.0; no other value moves.
- The `toy_decock` stall is cured, not explained: it came 3 times of 3 without the first read-back (queued drawing in
  all three; also with `--disable-accelerated-2d-canvas`) and 0 of 3 with it. The graphics process was the busy one.
- pytest, session 2, software drawing (`PX2_WEBGL=swiftshader`), all threads, warm build cache, one run each:
  `test_twin_ranges` 15 passed, `test_ws2d` 2, `test_toy_decock` 1, `test_twin_honest` 10, `test_motion` 6.
- pytest, session 1: `test_va_look` 4 passed (software drawing, 4 threads); `test_va_boot` 3 passed (this PC's
  defaults only; its software-drawing run was cut off by my own time limit).
- **`test_small_movers` has no pytest result after the changes:** session 2's run was cut off by my own 590 s limit on
  the whole command, after the two files before it. The page's part gave identical numbers in session 1; the
  orchestrator's targeted run covers the test.
- One pass each on a faster PC shows the fixes work with software drawing; it can't show how often GitHub still fails.
- GitHub history (`gh_suite.jsonl`): the files that fail now and then do so in the slow batches.

## Decisions
- 2026-12-24 Decided: the self-check wait goes in `a.js`, only for URLs with a self-check; alternative a longer test limit (forbidden).
- 2026-12-24 Decided: exact arithmetic in the ranges study instead of a tolerance in its test; the data file is regenerated by the study's own `--post`.
- 2026-12-24 Decided: no push from either session (CLAUDE.md: never push, never publish), although step 3 needs one; handed to the coordinator as a card, since another builder session can't do it either.

- 2026-12-24 Decided: the page is left as it is, since it applied what was saved in every reproduction; the test setup is fixed.
- 2026-12-24 Decided: the Edge-to-Chrome fallback stays (Edge .72 needed it), but a profile that moved to Chrome stays there.

## Next steps
Coordinator, from this branch (it pushes a request branch to the public repo), once or twice:
`python run2/coord/gh_tests.py try gh-tests/green <branch tip> px2_twin/web/3d/ws_v/a/test_va_boot.py`
If it is still red, look first at whether visit 1 finished: the row's `s` was 810 to 955 s in the two failing runs.
