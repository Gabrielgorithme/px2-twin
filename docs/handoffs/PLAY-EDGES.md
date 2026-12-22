# PLAY-EDGES: a late answer, a failed download or a playback started before Play no longer leaves the page half working

## Result (session 1, 2026-12-22)
Status: ready. The six open review findings (1, 2, 4, 5, 6, 7) were reproduced on the real page (4 in part) and fixed. Finding 3 was
already fixed by TOY-FE-SHOT (the tensor files are asked again up to 6 times); nothing done for it.
- One test per finding, seven in all (finding 2 has two), in `test_toy_shell.py` (`test_edges_*`), one browser and one
  server: 7 failed on the old page, 7 pass now (125 s, graphics card).
- After each fault the same check runs on what is drawn: lever, trigger, string and bolt move, and Reset puts back.
- Nothing visible changes while everything loads. New on screen only after about half a minute of failed retries: one line
  at the top of the 3D view, closed by a click, and "did not load, reload the page" in the 2D windows.
- `test_toy_fe.py` (step 4, added by the coordinator on 12-22): a riser or rear holder that stays grey through the shot now
  fails the test. Shown with the holders' files blocked: the old assertion passes, the new one fails.
- Not seen failing on the old page: light drawing outliving Play (the test stopped at its earlier hidden-tab check) and the
  timeline's bolt coming back with a late answer. Both are asserted and pass now; the 25 min test budget ended before the
  two lines could be undone one at a time. To check: in `toy/mode.js` drop the `setLiteRender(false)` line of `leave()`.
- `test_toy_fe.py::test_toy_fe` 1 passed (309 s), `test_every_break_shoots_or_says_why` 1 passed (79 s).
- No existing assertion changed. `main` was not merged in (CLAUDE.md: workers never merge); `git merge-tree` gives a clean
  merge with main at 1043b2f5 (the riser ring-down fix).
- Auditor first: `applyPayload` and `loadFeCatalogue` in `viewer.js`; `want` / `sendDue` / `dropWaiting` in
  `toy/shot_play.js`.

## Findings
| Finding | Reproduced | What was seen before | Now |
|---|---|---|---|
| 1 bolt answer lands after Play opened | yes | 3D lever and trigger moved 0 while Play's numbers moved | the answer becomes the timeline Play leaves to; Play keeps its parts |
| 2 one failed request at load | yes | after 45 s: no FE colours, no cam wrap, no 2D geometry, no message | asked again up to 6 times, then a plain message |
| 3 riser / holder colours after a short file | not tried | fixed by TOY-FE-SHOT | unchanged |
| 4 light drawing stays after Play | hidden-tab half yes; the main half read in the code only | a hidden tab kept the 2 s count; `leave()` had no call to turn light drawing off | ends with Play; count cleared |
| 5 several bolt weights | yes | 4 weights passed over = 4 server requests | 1 request, the last weight |
| 6 playback started while preparing | yes | cursor ran on under Play (u 0.424 to 0.477 in 1 s) | paused at entry, runs on after leaving |
| 7 R with the mouse on the lever | yes | view locked until the button was released | the hand lets go at the reset |

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Edge tests, old page / fixed | 0 of 7 / 7 of 7 pass | all | met | measured | `test_toy_shell.py` |
| Retries before the message | 6 more, 31.5 s of pauses | as the FE field files | - | by design | `retry.js` |
| Wait after the last weight change | 0.5 s | - | - | assumed (review's proposal) | `toy/shot_play.js` SETTLE_S |
| Drawn after each fault: string at the nock, lever to 110 deg / 90 frames after the break | 121 to 122 / 7.85 mm | moves | met | measured on the drawn mesh | `test_toy_shell.py` HANDS_JS |
| Grey parts seen by `test_toy_fe`, holder files blocked / not | 2 / 0 | 2 / 0 | met | measured | session script, not committed |

## Decisions
- 2026-12-22 Decided: a late answer is applied at once to the stored timeline; alternative: hold it until Play is left; why:
  the 2D windows already handle it at once (TOY-2D).
- 2026-12-22 Decided: one bolt request out at a time and only the latest waiting; alternative: cancel the old request; why:
  the server finishes a run it has started, so a cancelled one still blocks the next.
- 2026-12-22 Decided: a weight on the server's own grid, and the one a pulled trigger needs, do not wait behind another;
  why: the first is mostly ready, the second has the string waiting.
- 2026-12-22 Decided: R lets go of the lever (press again to take it), as Escape does; alternative: keep holding it at
  rest; why: Reset means rest, and the review proposed it.
- 2026-12-22 Decided: a refusal by the server (4xx) is not asked again; why: the answer would be the same.
- 2026-12-22 Decided: the timeline's own bolt is hidden whenever Play has none on the rail; found by reading while
  fixing finding 1 (a late answer draws it again when the cursor stands on a loaded sample).

## Next steps
None.
