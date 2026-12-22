# PLAY-FIRST-PULL-SMOOTH: the two loading stutters are cut into steps; the 50 ms frame target is not met yet

## Result (session 1, 2026-12-22)
Status: continue. The frozen line "no page work over 50 ms in one frame on three fresh pages" is **not met**.
- Met: the data copy, the mesh check and the other loading jobs of the first pull (triangle order, texture data and upload,
  first shader build, double repaint per landed field) run in steps of about 4 ms, or one whole texture per frame. No loading
  task over 24.7 ms in the test run; the same test on the old code has one of 110 ms (red).
- Not met: 1 to 14 frames per pull still take over 50 ms of processor time (longest 71 to 118 ms; old code 150 to 206 ms).
  They are Play's ordinary frame (median 24 to 33 ms, longest 44 to 64 ms) plus loading steps and the browser's memory
  clean-up in the same frame. In the second batch the loading work alone passed 50 ms on all three pages (53 to 64 ms).
- Stress data bit-identical to the old path (triangle order, closed-mesh results, normals, textures, peak candidates).
- Picture: a real defect was found and fixed (one limb drawn in the colour of zero, about half the runs). After the fix,
  7 of 7 paused pages match a picture the old code also gives. The path of a field landing while Play *runs* has no pixel
  comparison yet.
- Auditor first: the `shadowMap.needsUpdate` line in `fe_stress.js` paint(), then `S._feLanded` in `viewer.js`.

## Numbers
All measured on 2026-12-22, headless Edge with D3D11, PC shared with other jobs; processor time of the page's main thread
from the browser trace. Batch A: three pages each, before the limb fix. Batch B: final code, three pages; old code two pages
(the third was cut off by the browser lock). The PC was busier in batch B.

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Longest page work in a frame, A, old | 178 / 166 / 206 ms | 50 ms (task target) | missed | measured | `checks/play_contact_probe.py` |
| Longest page work in a frame, A, new | 71.4 / 76.5 / 89.4 ms | 50 ms | missed | measured | same |
| Longest page work in a frame, B, old | 150 / 201 ms | 50 ms | missed | measured | same |
| Longest page work in a frame, B, new | 92.5 / 118 / 105 ms | 50 ms | missed | measured | same |
| Loading work in a frame, longest, A, old | 146 / 136 / 165 ms | - | - | measured | same |
| Loading work in a frame, longest, A, new | 37.1 / 29.9 / 50.5 ms | - | - | measured | same |
| Loading work in a frame, longest, B, old | 109 / 166 ms | - | - | measured | same |
| Loading work in a frame, longest, B, new | 53.4 / 56.1 / 64.1 ms | - | - | measured | same |
| Frames over 50 ms, A, old then new | 6 / 3 / 8, then 3 / 1 / 1 | 0 | missed | measured | same |
| Frames over 50 ms, B, old then new | 13 / 14, then 6 / 14 / 14 | 0 | missed | measured | same |
| Play's own frame, longest, old then new (A and B) | 50.7 to 70.7, then 43.7 to 63.6 ms | - | - | measured | same |
| Longest frame by the clock, B, old then new | 229 / 229, then 793 / 740 / 596 ms | - | - | measured | same |
| Longest single loading task, old then new | 110, then 24.7 ms | 50 ms | 25.3 ms | measured | `test_toy_loads.py` |
| Pixels off the reference picture, 4 lever angles, new (7 pages) | at most 322 (36 of 255) | old code's own spread: 404 px, 36 of 255 | inside | measured | session script, not in git |

By the clock the new pages of batch B had gaps of 0.6 to 0.8 s that the old ones did not. Not examined; batch A had 0.16 to
0.21 s for both.

## Decisions
- 2026-12-22 Decided: long jobs are generators run in slices of about 4 ms by one page queue (`slices.js`); alternatives a second worker per job, results computed beforehand on the server; why: same code gives the synchronous result, so bit identity can be tested.
- 2026-12-22 Decided: the worker keeps receiving the data from the page, in 1 MB pieces; alternative the worker fetches the files itself; why: no second download.
- 2026-12-22 Decided: field files are streamed into the texture's own array and each texture is uploaded whole, one per frame; alternative upload in bands; why: bands made the graphics process stall longer (149 ms task).
- 2026-12-22 Decided: a waited field lands once its shader is built; alternative land at once; why: the first draw blocked up to 300 ms.
- 2026-12-22 Decided: while Play runs, a landed field is painted once, in Play's next frame; alternative the full refresh plus Play's paint; why: it was done twice.
- 2026-12-22 Decided: triangle order is sliced only in Play; why: `test_perf.py` pins the source line of the other path.
- 2026-12-22 Decided: a shadow pass is asked for when a part gets a new field; alternative patch three.js; why: three r170 otherwise can skip sending the field to the card, and the part keeps the colour of zero.

## Next steps
1. Pixel comparison with Play running (not paused) while fields land, old against new: the `S._feLanded` path.
2. Two of seven pages before the limb fix also differed by 1 level of 255 over about 390 000 pixels (whole view). Not seen in the 7 pages after the fix or the 6 old pages, and not explained. Watch for it in step 1.
3. Find the 0.6 to 0.8 s clock gaps of batch B: repeat old and new in alternation on a quiet PC,
   `python px2_twin/web/3d/checks/play_contact_probe.py --out audit_out/x.json --case at_once --repeat 3`.
4. Frames over 50 ms: let the slice queue skip a frame that Play already filled (loading), and cut Play's own frame: 2D windows 10 to 30 ms, cords up to 20 ms, render 11 to 22 ms (measured, sampled in the slow frames). The second part is probably a task of its own.
5. Not run here: `test_line_endings.py`, `test_toy_lever.py`, the rest of `test_toy_loads.py`, `test_toy_fe.py`, `test_toy_perf.py`.
