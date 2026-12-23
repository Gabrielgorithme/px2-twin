# SMALL-MOVERS: the bolt-hold arm, the trigger plunger and the springs rest on what they touch, in the timeline and in Play

## Result (session 2, 2026-12-23)
Status: ready; the merge failure was main's own red test (below).
Decided: one rule for both modes, "the part touches what it rests on and never enters it", as tables worked out on the CAD
mesh (`px2_twin/web/3d/checks/small_movers.py` writes `twin/movers_rule_<mesh>.json`) and read from the parts as drawn.
- **Worst overlap of these parts with any neighbour: 0.005 mm** (limit 0.1), over 743 timeline and 606 Play poses of p2_sized
  (12-22 mesh), and 653 timeline poses of p2_pick (12-14 mesh). Before: up to 4.04 mm (carriage in the arm).
- **Arm** (with its set screw and spring): lifted up to 6.66 deg by the carriage, 0.54 deg by a loaded bolt; drops off the bolt's
  tail in the shot. BOLT-G's lift is 5.25 mm at the foot; here 5.1 mm on the current mesh.
- **Plunger** stays on the stop bolt; the trigger spring goes 24.66 -> 22.22 mm over the trigger's travel.
- **Sear spring**: forward leg follows the sear's lobe (about 11 deg over the cycle), rear leg lies under pin C.
- Each is marked "display rule", with its rule in the part panel on click. Colours, materials, camera, server answers: unchanged.
- **Merge failure of 04:35 is main's own**: `test_fe_tex.py::test_fe_fields_endpoint_auto_discovers_and_serves` (338 against 460) fails on
  main 8ab1fe90 alone and passes here; it expects 460 MPa on Tensioner fields that TENSIONER-FIELD judges at 338. Being fixed on `coord/fe-tex`.
  The unnamed failure of 04:38 is read as the same test: main alone, `.F...`, and it is second in that file (inferred).
- **`test_toy_perf.py` (nightly) changed**: the coordinator's 7ac2bd21, cherry-picked, lets the two twisted springs' vertices change in
  Play, drawn by that spring and its outline alone. Not run here.
- **Browser tests:** `test_small_movers.py` re-run as thinned to every third pose: 3 passed. test_animate, test_motion and
  test_outline_merge: passed, by the coordinator's report.
Auditor first: `applyMovers` in `animate.js`; `Drawn` and `depth` in `small_movers.py`; `test_small_movers.py`.

## Numbers
Deepest point of one part inside the other, mm, from the matrices and spring vertices the page draws, on CAD mesh sections (y layers at
most 0.7 mm apart). Label: display rule on simulated / derived poses. Source: `docs/twin/small_movers/overlaps.json`. Limit 0.1 mm.

| Pair (p2_sized) | Before, timeline / Play | After, timeline / Play |
|---|---|---|
| Arm in the carriage's top spacer | 4.04 / 4.04 | 0.003 / 0.005 |
| Arm in the carriage's M2.5 screw | 3.34 / 3.37 | 0 / 0 |
| Arm in the loaded bolt | 0.403 / 0.403 | 0 / 0 |
| Plunger in the stop bolt | 1.94 / 1.95 | 0 / 0 |
| Sear spring in the sear | 2.04 / 1.94 | 0.002 / 0 |
| Sear spring in pin C | 0.559 / 0.559 | 0 / 0 |

The review's 5.07 mm was measured another way (not re-measured here); this table takes the depth to the nearest edge.

## Decisions
- 2026-12-23 Decided: contact tables per mesh set in their own file, as the swivel handle's rule; alternative: put them in the part map,
  which would mix poses with rules.
- 2026-12-23 Decided: the rule reads the drawn matrices (carriage, trigger, sear, bolt), so the timeline and Play cannot differ.
- 2026-12-23 Decided: the springs twist by moving their vertices (as limbs and strings do); alternative: turning the whole spring would
  carry its fixed leg through pin C.
- 2026-12-23 Decided: the rear leg of the sear spring is drawn 6 deg off its CAD angle, because the CAD draws it 0.56 mm inside pin C. CAD untouched.
- 2026-12-23 Decided: 0.005 mm is left between touching parts, so their surfaces do not flicker (a drawing choice).
- 2026-12-23 Decided: p2_pick's old, shorter sear-spring leg slips off the lobe near 24 deg of sear turn and is held there (12-14 mesh only).
- 2026-12-23 Decided: the bolt is placed before the parts in a timeline frame (it was after), because the arm rests on it.
- Screws in their threads and coils on their own pins count as assembled, not as neighbours (`ASSEMBLED` in `small_movers.py`).

## Next steps
Merge after `coord/fe-tex`; the nightly run confirms `test_toy_perf.py`. A new mesh set needs `python px2_twin/web/3d/checks/small_movers.py --mesh <id>` (in HOWTO and
CAD-RESYNC); `test_small_movers.py` fails for a served set without it.
