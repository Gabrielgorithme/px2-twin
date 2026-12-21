# TRIG-INSERT: the sear/trigger contact outlines come from the CAD; the roller no longer clips the insert

Gabriel 12-21 ~09:10: "the trigger insert can still clip with the sear roller". Done: the latch sim's trigger and sear
outlines, and its exact roller-on-block contact, are now cut from the CAD export the twin draws (one source). The
timeline and Play no longer put the roller into the insert. His CAD is untouched.

**Status: done.** One point was put to Gabriel (section 4): with the true Ø7 roller the trigger must swing to 19.82°
after a shot and its stop is at 20.56°: 0.233 mm of room at the roller, which the worst case of his own machining band
can use up. His answer (12-21 ~12:15, via the coordinator), verbatim: "Let's do any real change in the next run which
will be more optimized". So no CAD edit now; the stop margin is an **open item for the next run** (see "Open items"),
not accepted or resolved.

## 1. Read-back: where the 0.8 mm came from

Picture: [docs/cards/TRIG-INSERT_source.png](../cards/TRIG-INSERT_source.png) (both at the CAD pose, latched).

- **CAD current?** Every file involved (PX2.SLDASM, Sear, SearRoller, SearRollerAxle, TriggerLeft, TriggerRight,
  TriggerReleaseBlock) was last saved before the 12-21 03:57 STEP/mesh export `px2_2026-12-21`, and no PX2 part or
  assembly was saved after it, so the export is the current CAD (measured, file times; hashes below).
- **SolidWorks read-back (read-only, parts opened and closed without saving):** SearRoller convex R3.5 (Ø7) with R0.3
  edge fillets, volume 154.676 mm³; TriggerReleaseBlock face R6.0, release arc R1.5, two R0.1 breaks, dowel hole R0.55,
  volume 39.475 mm³ (measured).
- **The cause is mostly the roller, not the insert's shape.** The sim still carried TRIG-FIX's **Ø6 roller** at its old
  axle; the CAD has SEAR-BEARING's **Ø7 roller** (DIN 179 4x7 bush) with its axle **0.57 mm** away (sim frame, sear at
  the twin's reference): +0.5 mm of radius plus the axle shift (measured on the export vs the spec).
- **The insert's shape is right, its angle was not.** The CAD block has the same R6 face and R1.5 release arc as the
  sim's; as the twin draws it (trigger reference 0) it sits **0.33 mm higher at the face, 0.27 mm at the release arc**,
  about 1.0° about the trigger pivot. The same offset shows in TRIG-STOCK's numbers (rest −0.805°, over-travel 19.87° in
  the old outline frame) against today's measurement with the CAD pose at 0 (rest contact ~0.1°, over-travel 20.56°).
- Together, with the sear open, the CAD roller sat **0.79 mm** (rest, draw) to **0.82 mm** (after the shot) inside the
  insert on the meshes (measured, `mesh_clearance.py` on the old timeline), as the coordinator found.

## 2. The fix: one source

- `px2_twin/sims/latch_contact/cad_contact.py` cuts from `data/meshes/px2_2026-12-21/px2.glb`: the trigger outline
  (projection along y of TriggerLeft + TriggerRight + TriggerReleaseBlock, block arcs fitted exactly: residual
  1e-5 mm on R6, 3e-6 mm on R1.5) and the sear outline (Sear + the exact Ø7 roller circle, fitted to its vertices), in
  the frames the twin draws them in (trigger reference 0, sear reference = part map 0.2902°). It writes them into
  `data/twin/builds/p2_pick_latch_spec.json` (`profiles_rel_B.trigger`, `.sear`, and a `cad_contact` block with the
  GLB hash, references and read-back). The nut and the sear's nut-side rings are unchanged.
- `sim.py`: the exact sear-trigger contact (circle on chain) takes the roller and the block's R6 / R1.5 / spine from
  `cad_contact` when the spec has it. It stays exact: 519 exact poses, 0 fallbacks.
- Test: `px2_twin/sims/latch_contact/test_cad_contact.py` (4 tests): committed outlines vs a fresh extraction, GLB
  hash, raw block and roller vertices on the outline within **0.05 mm**, exact features kept by p2_sized and p2_pick.
- Rebuild the outlines after a new export:
  `python -m px2_twin.sims.latch_contact.cad_contact --mesh <set> --write data/twin/builds/p2_pick_latch_spec.json`.

## 3. Before / after (p2_sized, latch_contact, simulated)

| Number | Before | After |
|---|---|---|
| Trigger with the sear open, timeline rest/draw (deg) | 15.507 | 18.590 |
| Trigger after the shot, timeline end (deg) | 15.265 | 18.586 |
| Roller/insert penetration on the meshes, worst timeline frame (mm, measured) | 0.82 (fire), 0.79 (approach) | 0.0002 |
| Latched trigger angle th_latched (deg) | 0.002 | 0.170 |
| Sear break (deg) | 3.552 | 3.899 |
| Peak trigger pull, statics (N) | 12.29 | 12.51 |
| Pull models statics_cad_seat / flat / legacy (N) | 12.069 / 11.95 / 10.234 | 12.28 / 12.148 / 10.352 |
| Latched N_ns (N) | 589.6 | 588.3 |
| Latched N_st (N) | 211.2 | 214.8 |
| Nut-sear line load (N/mm) / Hertz (MPa) | 89.3 / 1486.7 | 89.1 / 1485.1 |
| Trigger neutral angle (deg) | −4.50 | −4.54 |
| Latch travel latch_t / over-travel (mm) | 2.575 / 2.577 | 2.600 / 2.603 |
| Max string lift (mm) | 0.195 | 0.186 |
| Corner R1 latch / R3 latch / R4 (mm) | 1.379 / 0.879 / 0.565 | 1.366 / 0.883 / 0.565 |
| String arm flat / contact (mm) | 8.952 / 9.331 | 8.942 / 9.333 |
| Exact sear-trigger poses | 475 | 519 |
| Build pass / warn / fail counts | unchanged | unchanged |

Unchanged: captured, released (release and re-latch on nominal parts), max interference 0, min push 35.83°,
F_string 368.9 N. Raw dumps: `scratch/build_{before,after}.json` (not committed).

More numbers that moved (simulated; "before" trigger pack = the coordinator's cache, same geometry as main):

| Number | Before | After |
|---|---|---|
| Break at 331 / 517 / 600 N (deg, trigger pack) | 3.726 / 3.128 / 2.985 | 4.091 / 3.431 / 3.274 |
| Trigger angle the roller pushes it to, peak while the sear opens (deg, roll floor) | 17.47 | 19.83 (19.82 on the meshes) |
| Trigger with the sear fully open (deg) | 15.5 | 18.59 (18.41 on the meshes) |
| Pull curve at the build's force (statics), 0 / 1 / 2 / 3 deg (N) | 12.30 at 0 | 12.51 / 8.73 / 5.12 / 2.16 |
| Roller-on-block load N_st latched (N) | 211.2 | 214.8 (+1.7 %) |
| Roller-on-block contact radius, roller with the R6 face (mm) | 2.00 | 2.21 |

What that does to earlier conclusions (not re-run here):
- SEAR-BEARING's Ø7 roller C0 check (N_st 380.3 N at 600 N, s0 ≤ 0.52): N_st about +1.7 %, s0 about −1.7 %, still out
  (its conclusion "no stock ball bearing fits" holds).
- TRIG-NOBLOCK's block contact pressure (906 MPa at 600 N vs 1162 MPa): load +1.7 % but contact radius 2.00 → 2.21 mm,
  about −4 % on the peak pressure (Hertz scaling, assumed): the margin grows.
- **SEAR-BUSH's worst-build creep 3.795° at 517 N μ 0.30 (margin 0.205° to 4°)**: the nominal break at 517 N rose by
  0.30° with the CAD geometry, so the worst build very likely passes 4°. The bench rule still protects the real part
  (test 5 sets the rest on the trigger: break past 4° → bushes back up), but the twin's tolerance conclusion needs a
  re-run (idea in the result block).
- The bench sheet's test 7 says "trigger resting at about 15 deg on the roller": it is about 18.6°.
- Pull force stays far inside 15-45 N's cap side; the peak pull rule numbers move by +0.2 N only.

## 4. Mechanism check (real stakes): open item for the next run

Picture: [docs/cards/TRIG-INSERT_margin.png](../cards/TRIG-INSERT_margin.png).

- As the sear opens after the break, the Ø7 roller pushes the trigger rearward to a **peak of 19.82°** at about 21° of
  sear opening, then 18.41° with the sear fully open (measured on the meshes layer by layer; the 2D sim gives 19.83°).
  The old Ø6 sim needed 17.47° at its peak.
- The trigger's over-travel stop in the CAD is the SafetyStopBolt: first contact at **20.56°** (measured on the meshes,
  same frame; rest contact ~0.1°). **Margin 0.74°** = a **0.233 mm gap** between roller and trigger at the worst sear
  opening with the trigger on its stop (measured on the meshes). With the bench rest pushed to its −1.0° limit (bench
  sheet §3; the CAD holds the −0.80° set point): 0.54°.
- **Governing number: the peak floor (19.82°), not the fully-open rest floor (18.41° meshes, 18.43° pack).** The
  18.4° figure leaves ~2.1° to the stop and overstates the margin; the margin is 0.74° nominal and open (Open items, 1).
- Nothing else stops the trigger before 23.5° (checked on every static part of the export).
- **Tolerance stack, the project's own bands** (D12, Gabriel's process band, docs/sear_bearing/od7_tol.py: pivots
  ±0.048 mm, dowel seats ±0.02 mm, outline offsets ±0.02 mm; sensitivities measured on the meshes):

  | Input | Band | Needed angle or stop moves by |
  |---|---|---|
  | Sear pivot hole (worst direction) | ±0.048 | ±0.15° |
  | Trigger pivot hole (worst direction) | ±0.048 | ±0.15° |
  | Release block in its pocket (vertical) | ±0.05 (pocket "engrave + file") | ±0.16° |
  | Roller axle seat in the sear cheeks | ±0.02 | ±0.05° |
  | Roller OD (bought, ground) | +0.02 on Ø | +0.03° |
  | Trigger window at the stop bolt (outline offset, both flanks) | ±0.02 | ±0.31° (bolt 7.2 mm from the pivot) |
  | Bench rest setting, −0.80° set point to its −1.0° limit | 0.2° | −0.20° |

  RSS ±0.42° (inside the 0.74° margin); **worst case 0.86°, 1.06° with the rest at its limit: more than the margin.**
  On the project's wider band (pivots ±0.088) the RSS alone is ±0.56°. So a build at the bad end of the stack lets the
  trigger reach its stop before the roller has cleared it: the sear stops on the trigger after a shot instead of on its
  98A block, and on re-cocking the sear cannot swing back past the trigger (a jam until the trigger is freed). Spec
  item 4: put to Gabriel; his answer: real changes in the next run. No CAD edit; open item.
- Geometry option (Gabriel prefers geometry fixes): take ~0.13 mm off the over-travel flank of the trigger window at the
  stop bolt (TriggerLeft and TriggerRight), +1° of over-travel (stop 21.6°, margin 1.74°, above the 1.06° worst case).
  The rest flank is untouched, so the rest, the bench rule and every latch number stay. To be drawn by a CAD task.
- Release and re-latch on nominal parts: the latch sim with the CAD outlines captures, latches, breaks at 3.90° and
  releases (simulated); the approach starts from the open sear with the trigger on the roller at 18.59°.

## 5. Play and timeline: no interpenetration

- Timeline (all 370 frames, every phase): worst 0.00016 mm (approach), ≤ 0.02 mm required (measured on the meshes,
  `python -m px2_twin.sims.latch_contact.mesh_clearance scratch/build_after.json`).
- Play: the trigger is held at or above the pack's roll floor (latch_contact's own 2D outlines, now the CAD's). Section
  6 gives the floor and its mesh check.

## 6. Toy packs (Play)

- Re-baked on the CAD outlines (`python -m px2_twin.api.toy_bake p2_sized <part>`): trigger (98 s), trigger_loads,
  cocking, latch; caches under `scratch/twin_cache/`, nothing committed. The trigger pack reproduces the build: break
  3.899° and peak pull 12.51 N re-run equal (`manifest.build.reproduced: true`); breaks 368.876 / 331 / 517 / 600 N:
  3.899 / 4.091 / 3.431 / 3.274°.
- Roll floor (Play holds the trigger at or above it): peak 19.85° at 21.25° of sear opening. Measured on the meshes at
  all 194 floor states: worst penetration 0.0005 mm (≤ 0.02 mm).
- Roll floor scan: it scanned down from the stop and took the first overlap. At the node where the sear sits exactly at
  its break pose that is the sear body near the stop, so the floor read 20.51° there (Play would flick the trigger to
  its stop for one frame). It now scans up from the trigger's break angle: 193 of 194 nodes identical, that node 3.891°.
- Coordinator 12-21: `toy_trigger.latched_sim` re-ran latch_contact at the build's rounded force (368.9 N), which can land
  one break-bisection tick off the build (old pack: 3.55225° vs the build's 3.55249°, so trigger_model_checks.py:114
  failed). It now passes the build's unrounded latched force (`latched_force()`: the STR-SEAT nut-seat hook force
  368.876 N, used when it rounds to F_string_N); the trigger and trigger_loads packs both carry it as string_force_N.
  Trigger part version 1.2.0 → 1.2.1.

## Decisions

- **Fixed the sear's roller as well as the trigger outline.** The task named the trigger insert; the read-back showed
  the roller (Ø6 in the sim, Ø7 in the CAD) is most of the 0.8 mm. Alternatives: trigger outline only (would leave
  ~0.5 mm of clip), or regenerate trigger_v3 with a Ø7 roller (would not match his CAD trigger, cut differently).
  Chosen: both contact outlines from the CAD, nothing else.
- **Frames = what the twin draws** (trigger reference 0, sear 0.2902° from the part map), so the sim's outlines and the
  drawn meshes coincide at every angle. Alternative: refit the trigger reference (~1°) and keep the generated outline;
  rejected, it keeps two sources.
- **Outlines in the spec file, generated outlines replaced for trigger and sear** (the spec already differed from its
  generator on the nut, so the sim already used its committed outlines). The nut-side rings and the nut are unchanged.
- **Stop margin put to Gabriel, not decided myself**: nominal 0.74° is a margin, but the worst case of the project's
  own process band (0.86°, 1.06° with the rest at its limit) exceeds it; that is spec item 4, and the fix is a CAD
  change to his trigger. Gabriel 12-21 ~12:15: "Let's do any real change in the next run which will be more
  optimized". Left open for the next run (below), not accepted.
- **One check adapted in `px2_twin/toy/trigger_model_checks.py`** (test_60_and_30_hz_frame_loops_give_the_same_result):
  its "let go inside the held band" point was a fixed 3.25°; the CAD geometry moved the band to 3.258-3.899°, so 3.25
  fell just outside it (both 60 and 30 Hz loops returned to rest, one frame apart, and the row compare failed). The
  point is now the band's middle, read from the pack, with an assert that the 2.6° "below the limit" point stays below
  it. Same check, same intent, same tolerance (Gabriel 12-20, lock section 2: obsolete tests are tweaked).
  test_play_trigger (`px2_twin/web/3d/test_toy_trigger.py`) had the same fixed 3.25° let-go in its "band_3p25" script
  (the trigger went back to rest instead of staying); it now lets go at the same pack band middle, end angle checked
  against it within the same 0.05°. Its roll-floor check (uncocked, the hand pulls the trigger past the roller's floor and it comes
  back) pulled a fixed 5°: the floor with the sear fully open (the rest floor, not the governing number) is now 18.43°
  and the over-travel stop 20.51° (toy), so 5° ran into the stop. It now pulls half the room left to the stop (1.04°, at
  most the former 5°) and also checks it stays short of the stop. This is the open stop-margin item seen in Play, not a
  fix of it: the governing number is the peak floor while the sear opens, 19.82° (meshes; 19.85° pack) vs the stop
  20.56° (20.51° toy), 0.74° nominal (section 4).
- **One test line adapted** (`px2_twin/web/3d/test_toy_trigger.py`, the force identity in test_play_trigger's setup):
  it asserted the pack's force equals the rounded F_string_N; it now asserts it is the build's unrounded latched force
  and rounds to F_string_N. Same check at the force's own precision; under Gabriel 12-20 ~14:55 (lock section 2, "don't
  get hung up on a decimal approximation, if tests become obsolete tweak them"), asked by the coordinator 12-21. No
  threshold changed.
- **Two alias test files, not a test move** (continuation 2, 12-21 ~14:00): the run's frozen targeted list names
  `px2_twin/web/3d/test_play_trigger.py` and `test_play_shot.py`, which never existed (the tests are the functions
  `test_toy_trigger.py::test_play_trigger` and `test_toy_shot.py::test_play_shot`), so the orchestrator stopped at
  "file not found". Added two one-line files that re-export those functions, unchanged. In `px2_twin/web/3d/conftest.py`:
  `collect_ignore` keeps them out of folder and suite runs (pytest never ignores a file named on the command line), a
  collection hook drops a second copy of the same test function when both files are named (no browser test runs
  twice), and the toy-pack warm-up fixture also fires for `test_play_*` files. Alternatives: move the two functions into
  new files (breaks other tasks' lists and docs that name `test_toy_shot.py` for the shot test), or a plain re-export
  (runs each browser test twice in the suite). No assertion, threshold or wait changed.
- Part map not regenerated: the viewer already draws both parts by the sim angle at the references used here.

## Open items for the next run (must be settled before the trigger parts are cut)

1. **Trigger stop margin** (picture: docs/cards/TRIG-INSERT_margin.png): needed 19.82°, stop 20.56°, margin 0.74° nominal
   = 0.233 mm at the roller; process-band worst case 0.86°, 1.06° with the bench rest at its limit. Option (a): trim
   ~0.13 mm off the over-travel flank of the trigger window at the stop bolt (+1°, stop 21.6°). Not accepted, not
   resolved: Gabriel 12-21: "Let's do any real change in the next run which will be more optimized".
2. **SEAR-BUSH worst-build creep re-run**: 3.795° + ~0.30° from the CAD geometry, very likely past 4°; the creep Monte
   Carlo must be re-run on the CAD outlines (section 3).

The question as it was put to Gabriel:

After a shot, and again when cocking, the bigger Ø7 roller pushes the trigger back to 19.8°; the stop bolt lets it go
to 20.6°. That is 0.23 mm to spare at the roller on perfect parts, and normal machining errors can use all of it.
(a) Trim about 0.13 mm off the over-travel side of the trigger window at the stop bolt: +1° of travel, rest unchanged
(a CAD task). (b) Keep the parts and add a bench check (uncocked: open the sear by hand to its stop and back; the
trigger must follow without touching its stop; if it does, file that flank). Recommendation: (a).

## CAD inventory (before = after: nothing saved)

SHA-256 (first 16) and save time, OneDrive\PX2, before the read-back: PX2.SLDASM ff6152211c967c9f (12-17 23:02),
Sear adea466f7b8d51fc (12-21 02:36), SearRoller bc5fef98f9a4cf66 (12-16 09:34), SearRollerAxle ecbe66c474eab965,
TriggerLeft 5c3d7d5da92efa46, TriggerRight db2387165e2078f6, TriggerReleaseBlock c80353586f05261b (12-11 09:41).
After the work (12-21, same command): all seven hashes and save times identical, and no PX2 part or assembly saved
after the 03:57 export. The SolidWorks inventories of SearRoller and TriggerReleaseBlock were read only (documents
opened read-only through `opened()` and closed unsaved).

## Next steps (continuation 1, 12-21 13:35)

Done. `px2_twin/web/3d/test_toy_shot.py::test_play_shot` passed alone (13:09-13:23, 1 passed); no fixed trigger angle
or band point needed adapting. With the previous session's results (latch_contact test_sim and test_cad_contact,
tests/test_line_endings.py, toy_dynamics/test_trigger_model.py 5 passed, test_play_trigger passed alone) every targeted
test has passed on this branch; no code changed after 13:05. A re-run of the non-browser list started at 13:23 was
stopped unfinished at the coordinator's request (no result, not a failure).

Left open for the next run (not this task, see "Open items" above): 1. trigger stop margin (0.74 deg nominal vs
0.86-1.06 deg process-band worst case, card docs/cards/TRIG-INSERT_margin.png); 2. SEAR-BUSH worst-build creep re-run on
the CAD outlines.

## Next steps (continuation 2, 12-21 14:11)

Done. The full targeted list, exactly as the run names it, ran once in one pytest (13:49-14:11): 11 passed, the alias
`test_play_trigger.py` deduplicated against `test_toy_trigger.py::test_play_trigger` (one run of it). Nothing else left
for this task; the two open items above stay for the next run.
