# Audit CORE-03 #5 — PASS
Branch `task/CORE-03`, commit `180017ad0151837202bdafad605378b120a33889`, base `1f30d841b254`, 2026-12-01 15:37-16:45. Auditor AUD-W on Winder.
Task type: software (pipeline). Every number below is `simulated` on probe inputs that are not measurements.

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. `S` = `C:\PX2work\run\AUD-W.scratch\r5`. Scratch clones:
- `S\merge`: the branch merged with `origin/main` `76e5d75`. Nothing outside `ops/` differs from the base.
- `S\merge2`: the branch merged with `origin/main` `ca8411b` (STR-10 merged at 16:20, during this audit).
- `S\merge3`: `merge2` plus `origin/task/BAL-03` `185c8fa`.
- `S\bal10sim`: `merge` plus BAL-10's three lines, simulated.
- `S\b08`: `bal10sim` plus `origin/task/BAL-08` `eb34211`.

No findings. This round answers SUP 13:39 ("tests fail on main after merge", `test_calibration.py:159`). The cause is real: BAL-02 put `shot_energy` downstream of `latch_contact`, and this task's own tests pinned the DAG of the day. Those tests now state the rule, and they pass on every merge I tried:
- the branch merged with today's main, before and after STR-10;
- that merge with BAL-03's current head on top;
- a copy with BAL-10 simulated.

Rework 5 also found that BAL-02's `shot_energy` engine sim ignores mass items. CORE's answer is to refuse such a run before anything runs. SUP accepted that and opened BAL-10 for the energy balance's side of acceptance 4 (decision SUP 14:52). I checked the refusal at every door, and I checked that BAL-10's three-line change turns it into "takes effect" with no CORE edit. Two observations below need SUP's routing. The main one concerns the unmerged BAL-08, not this branch.

## What it has to do (A.1, my words)
A measured value is entered once, in the third state layer (`CalibrationData`). The values are limb E, slot friction, latch friction, or a weighed cam, tip assembly or other moving mass. Then:
- **Reruns.** Every simulation that depends on it reruns, and every other output stays bit-identical. On main today, E reaches all six sims and slot mu reaches carriage_statics and slider_beam. Latch mu reaches latch_contact and, since BAL-02, `shot_energy` (`requires = ["draw_force", "latch_contact"]`).
- **Labels.** In `summary["calibration"]["check_inputs"]`, that input's provenance flips assumed → measured on exactly the checks that read it. No computed result is labelled `measured` (SUP 06:55 / 07:15).
- **Moving masses** (acceptance 4). A weighed cam or tip assembly reruns the launch models that exist and flips those items to `measured`, or the run raises. It is never applied to one launch model while another keeps the assumed mass. On main the launch models are BAL-01's mass model and virtual mass, and BAL-02's energy balance (an engine sim). The energy balance is BAL's file; what it needs goes to BAL by request.
- **Refusals.** A value with no provenance or source is refused, and so is an item that nothing reads.
- **Identity.** With no calibration, every preset gives a bit-identical result.
- **One entry point**, written down in `docs/core/`.
- **This round.** CORE's tests hold on main after the merge and in either order with pending branches that grow the DAG (BAL-03).

## Assumptions: mine vs the builder's
| Point | Mine, from the code at `1f30d84` and the branch | Builder | Difference |
|---|---|---|---|
| DAG on main | draw_force → carriage_statics, stow_kinematics → slider_beam, latch_contact → shot_energy (BAL-02, requires draw_force + latch_contact). 32 checks on the frozen preset | same | none |
| Who reads the masses on main | `ShotEnergySim.run` calls `load_mass_model(design, cad)` with no overrides and declares no `calibration_namespace` (`sims/shot_energy/sim.py:91-96`). BAL-01's `load_mass_model` + `virtual_mass` are reached only through `calibration.launch_models` | same | none |
| Acceptance 4 on main | The energy balance cannot take the items without a change to BAL's file. CORE's options: refuse the run, or apply the items outside the engine while the engine keeps the assumed cam (the half-applied case the line forbids) | refuse (`refuse_ignoring_sims`); request BAL-1796130933 → SUP made it BAL-10, deps CORE-03 (decision SUP 14:52) | none. The deferral is SUP's decision, not a gap in this branch |
| A sim of another package reading `shot_energy`'s file | invisible to `sim_package` | disclosed (report l.270-272, 326-327; doc "A sim that reads a package's items") | none on this branch; it matters once BAL-08 merges (O1) |
| Meaning of "flip" | `check_inputs`, not `validation_level` | same | none |
| Line endings | `.gitattributes` is `* -text`; lane files LF | 15 of 15 changed files `i/lf`; raw diff stat = `--ignore-cr-at-eol` stat (2069 / 26) | none |

## Findings
None.

## Earlier findings: rechecked
| Audit | Finding | Status today |
|---|---|---|
| 1 #1 | cycle note "assumed input" for a measured slot mu | Held: `test_cycle_timeline_labels_slot_friction_with_the_label_in_force` passes in the 474; code unchanged since audit 4 |
| 1 #2 | mass items accepted outside `calibrate` | Held and tightened: now also refused when an engine sim of the package would ignore them |
| 1 #3 | same item twice, different provenance | Held (`test_same_item_twice...` in the 474) |
| 2 #1, #2 | E test pinned another lane's `validation_level`; no merge order | Held. The E test asserts only `check_inputs` and values (31 of 32 checks read E today, all but `lever_rear_stop_angle`). Merge orders below |
| 3 #1 | CRLF | Held: 15 of 15 files LF |
| SUP 13:39 | `test_calibration.py:159` fails on main | **Fixed.** Suite and task tests pass on every merge below |

## Checked and fine
- **Full suite on the branch merged with `origin/main` `76e5d75`:** `PY -m pytest -p no:cacheprovider -rfEs` gives **474 passed, 4 warnings, exit 0** in 38 min 11 s (15:40 → 16:18). This is the builder's count. Output `S\full_suite.txt`.
- **`origin/main` moved during the audit** (STR-10, `ca8411b`, `draw_force/sim.py` +203 lines). Merge clean (`S\merge2`). `PY -m pytest -p no:cacheprovider -o addopts="" -q tests/test_calibration.py px2_twin/sims/draw_force/test_root.py` gives **49 passed** (`S\merge2_testcal.txt`). The full suite was not rerun on it; see "Not checked".
- **Other merge order, BAL-03 first.** `S\merge3` is `merge2` plus `origin/task/BAL-03` `185c8fa`. That is BAL-03's head at 16:14, newer than the `2c23975` the builder tried; its `shot_dynamics` declares `calibration_namespace = "shot_energy"`. The merge is clean, and `tests/test_calibration.py` gives **42 passed** (`S\merge3_bal03_testcal.txt`).
- **Acceptance 1, E 35 → 33 `measured`, frozen preset.** `PY S\probe5.py S\merge frozen_2026_11_29`, output `S\probe5_frozen.txt`:
  - all 6 sims rerun and all 6 outputs move;
  - peak hook 517.012 → 487.469 N, hand force 100.93 → 95.16 N, trigger pull 17.63 → 16.67 N;
  - `shot_energy` E_shot 19.501 → 18.387 J; bolt-floor check 12.68 → 11.95 J (floor 11 J);
  - E flips assumed → measured on 31 of 32 checks (all but `lever_rear_stop_angle`);
  - 11 check values move, all among the 31; no `validation_level` moves; none is `measured`.

  The same probe covers two limiting cases. A what-if (E 33 `assumed`) moves the same values and flips 0 labels. E measured at the preset value 35 reruns draw_force and shot_energy (their design slice holds `E_provenance`), moves no output and flips 31 labels.
- **Acceptance 2, same probe.**
  - Slot mu 0.12: reruns exactly carriage_statics and slider_beam. Hand force 100.93 → 93.39 N. 9 checks flip (8 sim rows + `hand_force_target`), and 6 values move, all among them.
  - Latch mu 0.10: reruns latch_contact and shot_energy. `shot_energy`'s output is bit-identical: the latched x, -183.135 mm, does not move with friction. Trigger pull 17.63 → 10.03 N. 13 checks flip (12 latch + `shot_energy_bolt_floor`), and 1 value moves.

  These match the report and `docs/core/calibration.md`.
- **The test edits of this round are not gaming.** All three edited tests are this task's own (`tests/test_calibration.py` is not on `1f30d84`). Decisions are logged: CORE.md 14:15:47 and 14:56:25. The dropped assertion ("every reached sim's output changes") is false on main: shot_energy reruns to the same output, as shown above. What replaces it is still strict:
  - the rerun set equals the downstream set, computed independently of `calibration.descendants`;
  - the named readers must move;
  - everything outside the reach must be bit-identical;
  - the fixed negatives stay (slot never reaches draw_force, stow or latch; latch never reaches draw_force, carriage, stow or slider_beam).

  No test on main, threshold, check definition or tolerance band changes. `git diff --name-status 1f30d84 HEAD -- tests px2_twin/sims data/presets` lists only `A tests/test_calibration.py`.
- **Acceptance 3, no calibration is bit-identical.** I took the sha256 of the full TwinResult (timings removed) on all 7 presets in `data/presets/`, three ways: `git archive 1f30d84` plain (`S\base`), the merge plain, and the merge with `CalibrationData()`. All 21 agree per preset. That gives 7 hashes:

  | Preset | sha256 (first 16) |
  |---|---|
  | asbuilt_2026_11_30 | `1a4245ac7234f199` |
  | asbuilt_2026_12_01 | `b6fcd43dfaaffcda` |
  | asbuilt_2026_12_01_gabriel_limits | `4465789ee3fcbb59` |
  | cad_baseline | `a97a4f9861715014` |
  | frozen_2026_11_29 | `a965f5c01178713a` |
  | frozen_cad_nut_z16 | `185aa9aded32006a` |
  | trigger_v3_candidate | `b32d9fe9cb832285` |

  The frozen hash equals the builder's `docs_base2`. Command: `PY C:\PX2work\run\AUD-W.scratch\core03r3_ident.py <root> plain|empty <out>`; outputs `S\id5_{base,plain,empty}.txt`.
- **Acceptance 4, refusal at every door, frozen preset, `shot_energy.cam_mass` 22 g (probe).**
  - `TwinEngine.run`, full DAG: `ValueError ... ['shot_energy'] ... (refused, not ignored)`, with 0 cache entries afterwards (nothing ran). The same holds for a what-if (`assumed`) cam, for E 33 + cam together, and for `targets=["shot_energy"]`.
  - A typo (`cam_masss`) is refused first, by the loader ("unknown item"), full DAG or `targets=["draw_force"]`.
  - CLI with `docs/core/calibration_examples/example_E_cam.json`: `calibrate`, `run --calibration` and `cycle --calibration` all exit 2 with the one-line message (`S\cli_*.txt`, `S\cli_exits.txt`).
  - API (`PY S\api5.py S\merge`): `POST /api/run` and `/api/cycle` return 400; without provenance, 422.
- **Acceptance 4, takes effect where it can today.**
  - Cam 22 `measured` with `targets=["latch_contact"]`: the bow virtual mass at full draw goes 160.572 → 161.729 g, and `replaces` = 19.167941 `assumed`. The same holds through `POST /api/run` with `targets` (200, 161.729 g).
  - Cam 22 + tip assembly 66 `measured`, with the doc's `targets=["slider_beam", "latch_contact"]` (= every sim but shot_energy, checked): 166.910 g, `tip_rest_mass` 44.0 `measured`, `cam_I_axle` 8849.2 stays `assumed`.
  - A derived item: `cam_I_axle` 9000 `measured` gives 161.743 g, `measured`.
  - No check lists a mass item when no engine sim consumed it.
- **BAL-10's side works with no CORE change.** In `S\bal10sim` I made exactly the three lines SUP's BAL-10 asks for: `calibration_namespace = "shot_energy"`, `run(..., calibration=None)`, `load_mass_model(..., overrides=calibration or None)`. `PY -m pytest -p no:cacheprovider tests/test_calibration.py -rA` gives **42 passed**, including the "takes effect" branch of `test_weighed_cam_reaches_the_engine_energy_balance_or_the_run_raises`, unedited (`S\bal10_testcal.txt`). With the cam at 22 g, the energy balance moves:
  - m0 0.48539 → 0.48557 g;
  - 154 gr row 57.485 → 57.417 m/s, KE 16.488 → 16.449 J (`S\b08probe.txt`).
- **Documented examples reproduce.** `PY -m px2_twin.cli calibrate --file docs/core/calibration_examples/example_E_slot.json` exits 0. Its output is identical, line for line, to the block in `docs/core/calibration.md` (`diff` empty, 40 lines; `S\cli_E_slot.txt`, `S\doc_E_slot_block.txt`). For example, hand force 100.9 → 88.0 N (`hand_force_target` WARN → PASS), and dowel bending 152.9 → 132.2 MPa.
- **Tests fail when the round-5 code is broken.** I ran three mutations of my own in scratch clones, with the whole `tests/test_calibration.py` (`PY S\mutate5.py <clone> M<x>`; results `S\mut5.txt`). The builder's M1-M6 cover other cuts.
  - MA, the refusal looks at every registered sim instead of the run's sims (it would close the `targets` door): caught by `test_weighed_cam_...` and `test_engine_run_applies_mass_items_...`.
  - MB, the refusal moved after the DAG (sims run on the assumed masses first): caught by `test_a_sim_that_would_ignore_...` and `test_weighed_cam_...`.
  - MD, a package item reaches only the sims that declare the namespace, not their descendants: **survives**, 42 of 42. See O3.
- **Commit identity and public repo.** `git log origin/main..HEAD --format='%ae %ce'` shows 27 of 27 `px2-winder@users.noreply.github.com`. A grep of the diff for personal name, e-mail and user paths finds only the existing preset name `asbuilt_2026_12_01_gabriel_limits`.

## Not checked, and why
- **Full suite on the merge with `ca8411b`** (STR-10, merged at 16:20 during this audit). Not rerun: 38 min on a loaded Winder for a change in another lane's sim. I ran the task tests and STR-10's new draw_force tests on that merge instead (49 passed). No-calibration identity was not re-hashed on that merge either: CORE-03's engine path is the same code I hashed on `76e5d75`.
- **BAL-03 merge order: full suite not run**, only `tests/test_calibration.py` (42 passed). BAL-03 is in rework and its head will move again.
- **Other presets with a calibration applied.** Only `frozen_2026_11_29` was probed this round. Audit 3 probed `asbuilt_2026_12_01`, and the builder ran the mass items on it.
- **Concurrent calibrated requests on the API's shared engine.** Not tried, as in rounds 1-4.
- **Viewer.** It shows nothing of calibration yet (VIS), so there is nothing to screenshot.
- **Convergence (D) and part sanity (E).** Not applicable: no solver and no part.

## Out of scope, does not change the verdict
- **O1. BAL-08's `bolt` sim will defeat "takes effect or raises" once BAL-08 merges and BAL-10 lands.** Routing: SUP, to BAL-08's audit or BAL-10.
  - What it does: `origin/task/BAL-08` (`eb34211`, under audit) adds an engine sim `bolt` in package `bolt`. It has `requires = [..., "shot_energy"]`, calls `load_mass_model(design, cad)` with no overrides (`sims/bolt/sim.py:183`), and declares no namespace.
  - Why core misses it: `refuse_ignoring_sims` finds sims only by package, so it does not see `bolt`. `item_reach` puts `bolt` downstream of `shot_energy`, so `check_inputs` lists the item on bolt's checks.
  - Reproduced in `S\b08` (BAL-10 simulated + BAL-08 merged), frozen preset, full DAG, cam 22 g `measured`, `PY S\b08probe.py S\b08`:
    - `shot_energy` reruns and moves (154 gr 57.485 → 57.417 m/s);
    - `bolt` reruns to a **bit-identical** output (its own 154 gr row stays 57.568 m/s on the assumed cam);
    - yet all 7 bolt checks list `shot_energy.cam_mass: measured`.

    That is the half-applied measurement this round set out to forbid. A weighed bolt (`shot_energy.bolt_mass_candidates_gr`) would hit bolt's rows the same way.
  - Recommendation:
    - (a) BAL-08 (or BAL-10) has `bolt` declare `calibration_namespace = "shot_energy"` and pass the overrides, as `docs/core/calibration.md` already tells other packages.
    - (b) Optionally, CORE hardens `ignoring_sims` to also flag a sim whose module imports from `px2_twin.sims.<pkg>` (bolt imports `load_mass_model` from `shot_energy.masses`). The rule would then fail loud instead of relying on each lane.
- **O2. Until BAL-10 lands, no CLI command takes a weighed cam.** `calibrate`, `run` and `cycle` always run the full DAG, so they refuse it. The only route is Python `TwinEngine.run(..., targets=[...])`, which the doc states. SUP's BAL-10 note already says this; priority 1 is right.
- **O3. Test gap, no effect on main today (mutation MD).**
  - The doc says a package item consumed by an engine sim is listed on the checks "of that sim and of everything downstream". No test has a downstream sim that does not declare the namespace: `_PkgProbeTaking` inherits the namespace, so the union test passes with or without descendants.
  - It has no effect on main today, because nothing is downstream of `shot_energy`.
  - O1 shows that "downstream" is only right if the downstream sim takes its masses from upstream. When CORE next touches this file, one probe sim that requires `calib_probe` and declares nothing would pin it.
- **O4. Stale sentence in the report.** `ops/reports/CORE-03.md` l.329-330 ("`docs/core/check_presets_bit_identical.py` still lists five presets; the rework-5 identity check used a scratch script over all seven") contradicts the branch. Commit `148b90e` made the script iterate over every preset (`for name in sorted(p.stem for p in PRESETS_DIR.glob("*.json"))`), and acceptance 3 of the same report says the committed script was used. Strike it when the report is next touched.
- **O5. CORE-05 conflicts with this branch** in `px2_twin/api/server.py` (`run_twin`, `run_cycle`: CORE-03 adds `calibration=`, CORE-05 adds `validation`). `git merge-tree --write-tree HEAD origin/task/CORE-05` on `S\merge2` gives `CONFLICT (content)`, 2 hunks. The second branch to merge keeps both.
- **O6. Already routed, not re-raised.**
  - The text of `shot_energy_bolt_floor` still says "E assumed" while `check_inputs` says `E:measured` (seen in my probe). That is BAL-10 acceptance 2.
  - Per-check input declarations (audit-1 O2, STR) are still open.
  - `data/test_data/` still has no owner (SUP-1796100129).
- **O7. Winder load.** 14-19 python processes, CPU 17-86 %, 5.4-6.7 GB free. The full suite took 38 min (the builder's runs: 22 and 33 min). A 7-preset identity pass took about 4 min, and the task test file 2.5-4.5 min. Nothing hung.
