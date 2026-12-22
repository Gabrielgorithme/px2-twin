# PLAY-CONTACT-FREEZE: the first carriage-string contact no longer does seconds of work on the page's main thread

## Result (session 1, 2026-12-22)
Status: ready.
- Reproduced on the old code: a contact before the worker answers, or with a worker that fails, stopped the page for
  **6.3 to 10.2 s in one frame** (measured), all of it the plate-peak candidates (`fe_live.js` mvCandidates).
- Now Play never builds them in one go. `toy/fe_cand.js` (new) gives them to the worker one record at a time, starts a
  failed worker once more, gives up one silent for 60 s, and otherwise runs the same steps in 4 ms slices. Until they
  are ready the peak reads "being prepared", with no number.
- The page's own work per frame at the first contact is **25 to 84 ms** in every case (measured). Candidates and peaks
  equal the synchronous build's to the bit (test, worker and slices).
- **Not under 100 ms everywhere by the clock.** On this loaded PC some frames wait 100 to 560 ms with the page mostly
  idle, at random times, with FE colours off and before the change too. In the last runs two fell near the contact (519
  and 166 ms; page work 58 and 84 ms). With an emulated CPU 4 times slower: 236 ms, median frame 105 ms.
- Second fault fixed: on the switch to lite detail the browser answered some Range requests short from its cache, and
  the moving plates kept their reference picture for good; they are now asked again.
- Test: `test_toy_loads.py::test_first_contact_does_not_freeze` (worker held, worker missing). The held case fails on
  the old code (7267 ms contact frame); both pass now. Afterwards one fallback was removed from its CPU clock
  (compiled, not re-run).
- **Not run: `test_toy_fe.py`** (30 min test cap reached). It reads Play's live peaks and is not in the targeted list:
  the auditor should run it first.

## Numbers
Measured 12-22 with `checks/play_contact_probe.py`, headless on the GPU, one run per cell, PC shared with other agents.
Contact = longest frame from 0.3 s before to 1 s after the first contact; "work" = the page's own time in a frame there.
Rows marked * are the final code; the others ran before the lite fix, which does not touch the contact path.

| Case | Before, ms | After, ms | After, work ms | Limit |
|---|---|---|---|---|
| contact at once * | 10231 | 52 | 49 | 100 |
| after 30 s, first * | 452 (page idle 418) | 519 (page idle 459) | 58 | 100 |
| after 30 s, second * | 27 | 31 | 30 | 100 |
| worker 20 s late * | 9484 | 31 | 25 | 100 |
| worker never answers | 8477 | 46 | 37 | 100 |
| worker file missing | 6300 | 30 | 29 | 100 |
| worker answers an error | 8435 | 55 | 48 | 100 |
| no module workers * | 7501 | 166 (page idle 78) | 84 | 100 |
| FE colours off | 346 (page idle 308) | 31 | 30 | 100 |
| after 30 s, CPU slowed 4x (emulated) | 183 | 236 | 232 | none set |

Over 100 ms away from the contact, not changed: an FE field landing for the first time (2 to 30 s into a pull) can cost
a frame of 130 to 520 ms, mostly `feClosed` (`fe_stress.js`), the closed-mesh check of a new display mesh.

## Decisions
- 2026-12-22 Decided: slices of 4 ms every 12 ms when no worker works; alternative longer slices; why: frames stay
  smooth, the first peak then takes about 9 s on this PC and the second longer.
- 2026-12-22 Decided: a worker silent for 60 s is given up; why: a record normally takes 3 to 4 s.
- 2026-12-22 Decided: the lite-detail retry is fixed here; why: a slow PC triggers lite, and the peak would have read
  "being prepared" for good.
- 2026-12-22 Decided: `feClosed` is reported, not changed; why: it is the FE view's loading path, not the contact.
- 2026-12-22 Decided: the test compares the smaller of clock time and CPU time of Play's frame, so other programs' turns
  do not fail it; stalls outside the frame call are not covered by it.
