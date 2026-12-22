# DRYFIRE-RING: a dry fire now runs past brace until it settles, in the timeline and in Play

## Result (session 1, 2026-12-22, after rework 3)
Status: ready.
Decided: continue BAL-03's own equations past brace on DRYFIRE-EA-LOAD's solved bow poses, slack string included, to the bolts' settle test; launch, dry-fire row and bolt shots untouched.
- p2_sized at the twin's string stiffness (EA 222.5 kN): the dry run ends **settled at 189 ms** instead of stopping at 6.84 ms; about 76 s on screen at 1/400 instead of 2.7 s (simulated on assumed inputs). Half the step ends within 0.01 ms, nock within 0.31 mm all the way; energy residual 0.8 mJ (limit 15.4 mJ).
- First-stop peaks 1418 / 2906 / 3802 / 3175 N (string / cable / axle / clamp) = DRYFIRE-EA-LOAD's row. Bolt packs 154, 190, 250 gr: every number identical to the code before.
- **Reported, not modelled:** on its rebound the string's path crosses the BoltGuide's front cradle, **1.34 mm deep** (string centreline 0.4 mm inside the wall). With the lever at the stow stop it goes into no other part (nut 0.89 mm clear, carriage 1.2, limbs 3.5 or more).
- The run's only loss is the assumed string damping (zeta 0.05), so the real bow settles sooner.
- Limit of the claim: on a much stiffer string (frozen build, EA 300: 3180 N at the first stop) the motion agrees within 3 mm over 100 ms, but the settle time moves with the step (247 / 269 / 279 ms). On p2_sized the end moves 0.0-0.2 ms at EA 75-300 and 6 ms at 1200.
- **Rework 1:** with the lever at 9 deg, where Play still allowed a shot, the rebounding string went 0.89 mm into the carriage. A dry fire now needs the lever within 0.1 deg of the stow stop (7.1 deg, gap 1.09 mm); otherwise Play says to push it home. Bolts keep 9 deg.
- **Rework 2:** Play asks for the dry pack (2.2 MB, was 0.21) when it opens, not first at the latch.
- **Rework 3:** the cradle depth was told as 0.89 mm: `string_clearance.py` never ran its inside test, so depths stopped at the string's radius. Tool fixed, every part measured again.
Auditor first: `string_clearance.py`, then `ringdown.py`, `past_brace._unwound`.

## What was missing after the first stop (spec step 1)
Existed: the equations with a slack string (no tension, energy-consistent), the solved past-brace poses, the settle test. Missing: poses past beta -6 mm in the ring run, a stretch table forward to -190 mm, a nock mass that matches its slope beyond the last draw, a smaller step (1 us; at the bolts' 5 us the energy does not close), the string's length once it is off the cam track (frozen build only), and where a forward string leaves the cam (drawing).

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Dry run end, timeline and Play, before | 6.84 ms, 2.7 s at 1/400, stopped at the table's edge, string 13.8 mm from rest | settle test | failed | simulated | old code `036ae901` |
| Dry run end, after | 189 ms, 76 s at 1/400, settled | settle test | met | simulated | `docs/dryfire/ring/ring.json` |
| Swing left at the end | nock 7.68 mm of 154 mm; limb tip 0.16 mm of 35.7 mm | 5 % | met | simulated | same |
| Energy residual | 0.8 mJ; half step 0.33 mJ | 15.4 mJ | 19x | simulated | same |
| Loads after the first stop | string 1226 N, cable 2560 N | first stop 1418 / 2906 N | below | simulated | same |
| Same cable peak with the string's true direction | 2480 N | - | 3 % lower | simulated | same (`direction_check`) |
| Step in the loads where the two runs join (6.7 ms) | string 38 N; motion 0.025 mm | - | not visible | simulated | same (`seam_vs_bal03`) |
| Carriage under the dry fire's string, lever 7.0 / 8 / 9 deg | 1.21 / 0.15 / -0.89 mm | 1.0 mm | dry limit 7.1 deg: 1.09 mm | simulated, drawn CAD meshes | `test_toy_shot.py` CLEAR_JS |
| String into BoltGuide front cradle | 1.34 mm, x -25.1 to -12.9 (string 1.90 mm) | 0 | crosses | simulated path, mesh px2_2026-12-21 | `checks/string_clearance.py`, `test_twin_ring.py` |
| Nearest other parts, whole dry run | cams it winds on 0.35, nut 0.89, FrontLock 1.0 mm clear | 0 | clear | same | script, same functions |

Timeline against Play on the same dry run, all 1620 shot samples: same end (189.03 ms); string 0.05 mm, cam 0.001 deg, loads 2.6 N or less apart.

The cable's tension can go briefly negative at some stiffnesses (about -45 N at EA 300): the model lets the cable push, a real one would go slack.

Other stiffnesses, p2_sized, all settled: EA 75 / 158.9 / 270.2 / 300 / 1200 kN end at 215 / 200 / 191 / 195 / 215 ms.

## Decisions
- 2026-12-22 Decided: keep BAL-03's launch and dry row as they are and switch poses at the brace crossing; alternative one run on the new poses throughout; why: the spec protects the shot before brace. Cost: the 38 N step above.
- 2026-12-22 Decided: loads after the first stop keep the static bow's string direction, labelled "within about 10 %"; the drawing uses the true tangent point.
- 2026-12-22 Decided: a dry fire's cap is 600 ms (bolts keep 200): at EA 75 and 1200 the settle test comes just after 200 ms.
- 2026-12-22 Decided: a string off the cam track is straight from the nock to the track's start; accepted only where it joins the wrapped length continuously.
- 2026-12-22 Decided: Play's dry pack carries two bow tables (launch, after), so that it matches the timeline on both sides of the join. The short display blend to rest stays, for bolts and dry alike, and is marked.
- 2026-12-22 Decided: the first dry fire of a build computes its table once (about 1 min on an idle PC, several when busy), then keeps it on disk; Play prepares it in the background.
- 2026-12-22 Decided (rework 1): a separate, lower lever limit for a dry fire (`CLEAR_DRY_DEG`); alternative let it shoot through the carriage with a note; why: a small hand movement avoids a false picture.
- 2026-12-22 Decided (rework 2): fetch the dry pack when Play opens; alternative relax the test's "nothing in flight at the break"; why: the test is right to want the page quiet at the break, and a first dry fire waits less. Cost: opening Play on an uncached build starts the bakes then, not at the first latch.
- Tests changed because the behaviour they described is what the task replaces (old -> new):
  - `test_twin_ring.py::test_summary_states_the_end_and_its_reason`: dry string load at the join < 0.5 N over all launch samples -> < 0.5 N until the bow reaches brace, and motion < 0.1 mm at the join (bolt line unchanged).
  - `test_twin_ring.py::test_extrapolated_geometry_marked`: dry samples all marked, DRY-PAST finding open -> none marked, poses solved, finding closed (bolt unchanged).
  - `test_toy_shot.py`: the dry loop's frame cap 3000 -> 9000 (76 s instead of 3 s); its assertions stay, one added (settled, far past the first stop).
  - `test_toy_shot.py::test_every_break_shoots_or_says_why` (proposed, for the coordinator to accept): the string check asked that the string's farthest forward x stay 1.0 mm behind the carriage at 9 deg. It still does for a bolt's string (8.9 mm). A settled dry fire can never meet it (string to x +112 mm, carriage from -24.6 mm, at any lever angle), so for a dry fire it is now the gap in height, same 1.0 mm, at the dry limit. Two states added: dry fire at 8.5 deg refused, at the stop shoots.
  - New: `test_dry_fire_runs_past_brace_until_it_settles` (fails on the old code: `left_tables` at 6.84 ms) and three tests in `test_ringdown.py`.

- 2026-12-22 (rework 3) How it was measured: the parts that stand still, against every place the string sweeps (0.25 mm between positions, both halves; 0.1 mm at the cradle and carriage); the cams and tip parts at every 6th sample. The drawn bolt is left out: a dry fire has none. The carriage at 9 deg stays 0.9 mm: there the centreline is outside.
- 2026-12-22 Decided (rework 3): the tool uses its winding-number test on every part and only reports whether the merged mesh is closed; alternative trust closed meshes only; why: plates, cams and the Tensioner stay open even when merged, and would be capped again.

## Tests, as they stand
After rework 3: new `test_string_clearance_sees_a_centreline_inside_a_part` passes, and fails on the old tool.
After rework 1 both browser tests of `test_toy_shot.py` pass, each run alone: in the page, timeline and Play end the dry fire at the same 189.03 ms, 73 s on screen from the brace crossing, and come to rest without a jump (largest blend step 0.11 mm against 5.7 mm in the run). After rework 2 both passed together three times out of three, the PC idle (a race that failed twice before; three runs show it is rarer, the reason it is gone is the earlier fetch), and `test_toy_shell.py::test_default_unchanged_and_play_mode` passes. The orchestrator passed the rest of the targeted list before the reworks, of which 1 and 2 touched only `mode.js`, `test_toy_shot.py` and this file.
Not run: `test_toy_shot_pack.py` and `test_toy_trigger.py` (outside the targeted list); the dry pack's end and size, and its string against the timeline, were checked by script.

## Next steps
For another task: the BoltGuide's front cradle was shaped on the string never passing x -25.6 mm in a dry fire (`sims/bolt/guide_g.py`, zone B); on the rebound it does, at about 91 m/s, 1.34 mm deep: trimming it by less than that plus a clearance still leaves it hit.
Older depths read from `string_clearance.py` (TWIN-UI2, TWIN-SMOOTH) that sit just under the string's radius may be too small for the same reason.
