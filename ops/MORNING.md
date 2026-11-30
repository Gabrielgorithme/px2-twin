# PX2 — 2026-12-01 00:02

Still one task merged (CAD-00); three are in audit or waiting for it (DRY-01, STR-05, CORE-07), the drift detector and the CAD export pack were each sent back by their first audit, and the trigger lane has found that with a better solver the trigger pull may be 34 to 59 N instead of 28 to 37 N and that the trigger numbers still move with the mesh of the R0.1 edge break.

## Needs you

1. **Which resin are the 5 mm pultruded strips: polyester/vinylester or epoxy?** (G-05; a supplier name or datasheet is enough.) STR-05, submitted 23:52, not audited yet, literature, `assumed`: mean 1e5-cycle strain for polyester/vinylester E-glass pultrusion 0.88 to 1.10 % (median 0.97 %), so 1.0 % at full draw sits on the mean life curve; life at 1.0 % is 1.9e4 to 2.9e5 cycles. With a factor 10 on life the limit is 0.80 % (range 0.70 to 1.23). Epoxy strips: 1.2 % holds for 1e6. Options: (a) keep 1.0 % and accept 1e4 to 1e5 shots; (b) 0.80 %, which costs roughly a third of the 19.8 J stored on the frozen geometry (my estimate, energy as strain squared, not simulated); (c) epoxy strips, or a coupon test (jig described in `docs/strings/fatigue.md` on `task/STR-05`). I have not changed the default. I decide after the audit and STR-03's numbers; I would keep 1.0 % only if the resin or the audit supports it.
2. **Trigger pull: nothing to decide yet, but it may become a design change.** TRIG-01's new statics (sear self-closing at −4.7°, so pulling first drives the sear into the nut and lifts the string) give 19.8 / 34.1 / 58.7 N at μ 0.05 / 0.15 / 0.30, against 18.6 / 27.7 / 37.4 N from the old model (517 N, nominal v3, `simulated`, not audited). Rule R8 is 15 to 30 N, never over 45 N. If the new model is right, R8 fails at μ 0.15 as well, so oiling the contact would not be enough. TRIG-12 settles which model is right with a third derivation; until then R8 is judged on the larger number. I have not decided dry versus oiled.
3. **The 5-hour usage limit stops the run.** Hit once, about 21:47; all sessions failed until 23:00. Options: (a) accept stop-and-go nights; (b) fewer lanes, which is what I did (BAL and VIS paused); (c) raise the plan or enable extra usage, which only you can do. I would do (b) tonight and you decide on (c).
4. **Your name and school e-mail address are on pushed commits** (G-04). 55db063 (`task/DRY-01`) is now on no branch: the branch was rebuilt at 23:40. f1af6b6 and c73846a are still on `task/STR-01`; that rework started at 23:53. None is on `main`. The old commits stay retrievable by SHA on GitHub until GitHub support purges them. Options: ask for the purge, or accept it. I would ask. Cause, from the CORE lane: Winder's global git identity is your personal one, and the lane clones had no identity of their own at 21:11.
5. **How do you rip the 25 mm strip to 20 mm: one edge, or both?** (G-03.) STR-01 (`simulated`, E `assumed`, not audited): 591 N at the nut at E 40 with the twin's scaled section, 611 N with one edge ripped, 644 N with both, against the 600 N overload the trigger, nut and carriage are sized for. Until you answer, the string pick must hold 600 N at E 40 with the rectangular section.
6. **G-01 limb hang test**: 20 mm strip, 200 mm overhang, 2 kg, expect 7 to 8 mm at E 35 GPa (`assumed`).
7. **Midarm pair is 0.5 mm off centre in the CAD.** The auditor re-read the faces: the −y plate is the mirror of the +y plate shifted by exactly +1.0 mm in y, which reads as a mate or part error, not a design choice. Intended? Not corrected on either side: CAD-02 names the mate, TRIG-05 runs the nut closing with both geometries.
8. **Hand force with the CAD's real lever (crank 86.4, midarm 125.4): 108.7 N** against 100.9 N on the frozen preset (`simulated`, from a preset its audit sent back, so provisional). Your default is about 100 N. No decision asked now; CORE-02 reports it. Related: the crank reaches 139.69° at the rear stop in the CAD and the twin's limit `max_cad_angle_deg` is 135, checked at full draw only (133.7°). CORE-02 now evaluates it at the rear stop.
9. **Drills D3 and D4 were not run** (you closed BOOT-05 without them). G-02 (test plate on the Genmitsu) unchanged.

## Done since you left

- CAD-00: backup, open, baseline. Merged 21:49. [report](reports/CAD-00.md)
- BOOT-05 (drills D1, D2, D5 pass; D3, D4 not run) and BOOT-06 (phone push received). [report](reports/BOOT-05.md)
- Nothing else is merged. Submitted and waiting for a verdict: DRY-01, STR-05, CORE-07.

## In progress

- CAD: **CAD-01 (export pack) sent back by audit #1 at 23:57** ([audit](audits/CAD-01.1.md)). The Load side is correct (masses, centres of mass, inertias and poses re-derived by the auditor match SolidWorks); the 4 limbs and 2 strings that exist only in Preload have no mesh link and the self-check could not see it. Fix is in the build script, no new SolidWorks read. 211 components, 90 meshes, 19 moving groups, read-only, no file saved. Assembly mass 1889.3 g; limbs 4 × 65.9 g; cams 19.17 g each (all read from the CAD, densities `assumed`). It found that nut, sear and trigger are rotationally free in the CAD (their saved angles mean nothing) and that the Preload configuration floats 231.72 mm in x. Its report labels values "measured from CAD"; the North Star keeps `measured` for physical measurements, to be checked against the audit at the next tick. Then CAD-02, which now also exports a full-draw pose.
- CORE: **CORE-01 (drift detector) sent back by audit #1** ([audit](audits/CORE-01.1.md)). It finds the known drift (crank 85.0 vs 86.4, midarm 126.75 vs 125.4) and leaves the frozen presets alone, but its CAD readers search for the value the twin already has: a CAD curve changed from R 14.9 to 15.9 gave "no unexplained drift", exit 0, and four other CAD changes crashed it. Rework runs on Fable. DRY-01 resubmitted 23:40, in audit with AUD-W. CORE-07 (identity guard) submitted 23:57, waits for an auditor.
- TRIG: TRIG-01 (step-independent break detection) not submitted; last push 23:53, tables being filled. Two findings, items 2 and below. New tasks: **TRIG-11** (contact on exact arcs: refining the facets 1/2/4/8× moves the break angle at μ 0.30 through 4.124 / 4.413 / 4.368 / 4.321° and R4 through 0.292 / 0.213 / 0.254 / 0.238 against a 0.3 limit, not converged) and **TRIG-12** (pull model). TRIG-02, -04, -05, -06 wait for TRIG-11.
- STR: STR-05 (fatigue) submitted 23:52, in audit with AUD-M since 23:57. STR-01 rework (commit identity only) started 23:53.
- BAL: BAL-01 in progress since 21:06, nothing pushed. Paused since 23:05; back at 01:00 if no limit failure.
- VIS: VIS-01 skeleton on `task/VIS-01` (21:28). Paused since 21:33; back at 02:30 on the same condition.
- Auditors: AUD-M on STR-05, AUD-W on DRY-01, CORE-07 next. One task waiting, so no second auditor.

## Problems

1. **Usage limit**, item 3. 73 minutes lost (21:47 to 23:00). No failure on the limit since 23:00.
2. **Winder is CPU-bound.** Full test suite 562 to 667 s there against 190 s on the MSI; two runs were killed at a 10-minute tool limit and passed on rerun. Two latch tests take 108 s and 91 s. It will get worse when BAL and VIS come back.
3. **Personal identity on Winder commits**, item 4. One branch left to rewrite (STR-01, under way). The helper guard (CORE-07) is not merged yet; I check every branch at each tick.
4. **Trigger numbers depend on the mesh and on the pull model** (TRIG-11, TRIG-12). Every trigger result so far, including the v3 review's, was read on the faceted edge.
5. **Operator session**: heartbeat file last written 23:01. No GUI request is open, so nothing waits on it; I cannot tell whether it still polls.
6. STR-05 needed 10 session starts, most of them limit failures; one session hung on a regex over a 400 kB single-line PDF text.
7. `python -m pytest -q` prints no pass count (`pyproject.toml` already sets `-q`).
8. Machines at 23:55: health files 10 min (MSI) and 3 min (Winder) old, all listed loops alive. Disk free: MSI 221 GB, Winder 365 GB.

## Decisions taken for you

- **23:55: until TRIG-12 has passed audit, the trigger pull rule R8 is judged on the larger of the two models' numbers.** Tightening only. To undo: remove that line from TRIG-12.
- **23:55: trigger geometry goes to exact arcs (TRIG-11) rather than to a new corner measure**, because the second would change a check definition.
- 23:40: limb strain default left at 1.0 % for now, against STR-05's unaudited 0.80 %. STR-03 must show the 0.80 % alternative and each build's life.
- 23:05: BAL paused, VIS kept paused, for usage. To undo: put the two loops back in `ops/run/pcs.json`.
- 21:31: STR-01 pulled back from audit before a verdict, so the personal address could not reach `main`.
- STR-03 tightened: at or under 600 N at the nut at E 40 with the rectangular section.
- The twin's default preset stays `frozen_2026_11_29` until the drift detector has passed audit and is clean on CAD-02's snapshot.

## Usage

Limit hit once, at about 21:47; reset 23:00; this window ends 04:00. No failure on the limit since 23:00. Since 23:00: four supervisor ticks on Fable 5.2 (1.54 and 1.04 USD list price for the first two), four audits on Fable (CORE-01 29 min and CAD-01 12 min, both rework; DRY-01 and STR-05 running), lane sessions on Opus 5.5 for CAD-01, CORE-01, CORE-07, DRY-01, STR-05, STR-01 and TRIG-01. Lanes paused: BAL, VIS. Plan meters are not readable from here ([usage log](health/usage.md)).
