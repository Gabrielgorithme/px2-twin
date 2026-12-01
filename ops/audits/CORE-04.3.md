# Audit CORE-04 #3 — PASS
Branch `task/CORE-04`, commit `3238f1f`, base `7e652f2`, 2026-12-01. Auditor AUD-W on Winder.
Task type: software (contract and adapters). No physical part, no CAD change.

All numbers are `simulated` (sim outputs on assumed inputs), reproduced on Winder with the frozen preset unless stated.
`PY = C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`, commands run from the clone root. My scripts and outputs for this round are in `C:\PX2work\run\AUD-W.scratch\core04\r3\` (`c1.py`, `c2.py`, `mutate.py`, `run_mut.sh`; run with `PYTHONPATH` set to the clone); `b2.py` and `b6.py` from round 2 are one folder up.

No finding. The five findings of audit 2 are fixed, the fixes did not break anything I could find, and the report's numbers reproduce. I would build VIS-01 and BAL-03 on this.

## What it has to do (A.1, my words)
Hand VIS and BAL one structure that says, at any point of the cycle, where each moving part is in frame B and which forces and contacts a sim computed there, with a label that is true: computed by a sim at that point, or not. It must return a sim's own numbers at that sim's samples, leave a hole where no sim solved, and show a disagreement between sims instead of hiding it. A viewer that draws only what the contract says must never show a load, a contact state or a "simulated" number that no sim produced, least of all on the parts that hold the string.

## Assumptions: mine vs the builder's
From the sim sources (`latch_contact/sim.py` `_bush_frame`, config builder lines 1503–1553, `move_to`; `slider_beam/sim.py`; `carriage_statics/sim.py`), before reading the report.

| Item | Mine (from sources) | Builder | Result |
|---|---|---|---|
| When latch_contact evaluates nut → sear → trigger | only once `self.latched`, plus trigger_pull frames; other frames hold 0.0 and no contact point | same, decided per frame from the data (`latch_frame_has_force_info`); between two frames only if both are | same |
| Carriage forces | carriage_statics, tilt 0, friction for the draw direction | attached only while the hooks hold the string, with a note when the pose shown is tilted | same |
| Carriage bushings | latch_contact carries them per frame; on the frozen family a closer bushing rigid with the plate (`follow: plate`) and a round rear bushing; on `cad_baseline` (`rear_curve_enabled`) both follow the track direction, not the carriage tilt | per-sample shapes are the sim's own outlines; `bushings_C` is one rigid outline, with the deviation between the two exported | same. The 0.644 mm on `cad_baseline` is the sim's `follow: track` rule on a curved track, as the builder says |
| slider_beam | D1 loaded by N1 (front pin), D2 by N2 and the midarm (`carriage.qx, qz` = 0, 0: the midarm is on the rear pin); 4 slider flanks per dowel as Winkler supports; flank load is ∫\|q\| dy, unsigned | D1 = `front_pin`, D2 = `rear_pin`, 8 `line_contacts` copied field by field | same |
| Frames and signs | as audit 2 | unchanged | same |

## Earlier findings (audit 2)
| # | Was | Now |
|---|---|---|
| 1 | placeholders in latch.pull_away shown as "evaluated, 0 N" and "break-away 0 N, simulated" | Fixed. My own rule on the raw frames against the contract, all 335 latch frames of each of five presets: 0 wrong `evaluated` flags, 0 unevaluated contacts carrying a point, normal or force, 0 break-away or finger values at an unevaluated frame, a `missing` entry on every one, "not computed" on every nut-held one. 8001 uniform u per preset: 0 samples with a break-away of 0, 0 with a break-away beside an unevaluated contact, 0 with the nut holding the string and `nut_sear` "evaluated, inactive". Counts as reported: frozen 45 unevaluated pull_away frames (15 nut-held), `cad_baseline` 61 (21), `frozen_cad_nut_z16` 61 (35), `trigger_v3_candidate` 38 (15), `asbuilt_2026_11_30` 45 (15). First evaluated frame u 0.5362: 937.0 N, 592.3 N, 17.4 N. CLI probe `--u 0.5307`: `nut_sear` and `sear_trigger` `evaluated: false`, no break-away scalar, `nut_string` 517.0 N, `string_on_nut` 515.41 N, the `missing` entry says the sear reaction exists and is not computed |
| 2 | `cad_baseline`: carriage_statics forces on a tilted carriage, no note | Fixed. Note present if and only if a force set is attached and \|tilt\| > 0.001°: 67 native samples (max 2.276°), 0 mismatches on 8001 uniform u; 0 notes on the four other presets. Doc §4.5 says the set is a tilt-0 solve |
| 3 | the bushing that closes the nut not in the contract | Fixed. `geometry_ref.bushings_C` (2 outlines) and shapes `carriage_bushing_0/1` in the latch segments only. Per-frame shapes equal the sim's `bushings_B` on 506 of 506; `bushings_C` placed with the contract's carriage pose against the sim: 0.0010 mm (closer bushing) and 0.0000 mm (rear) on the frozen family, 0.644 and 0.120 mm on `cad_baseline`, equal to the exported `bushings_C_max_dev_mm`. In my render the purple outline touches the nut and turns it shut |
| 4 | slider_beam's contacts dropped | Fixed. 8 `line_contacts` equal to the sim output on all five presets, including the CAD part name; `values` carries C, N1, N2 and the per-dowel results |
| 5 | test count not that of the submitted commit | Fixed. Clone at `3238f1f`: 157 collected, 157 passed; 27 in `tests/test_cycle_contract.py`. Report says 157 and 27 |

## Findings
| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| | none | | |

## Observations (do not change the verdict)
- `LineContact.load_N` is a magnitude. slider_beam integrates \|q\| over each flank, so the side the flank bears on is not in its output: D2's flanks sum to 560.32 N for a net dowel load of 239.80 N, and D1's to 553.64 N against N1 558.86 N (the sim's own integration at the band edges). The contract copies the sim correctly; a line in doc §4.7 saying "unsigned" would save VIS a wrong arrow. The doc sentence "one slider flank bearing on a dowel pin" and `bodies: ("carriage", "plates")` describe the same contact two ways.
- The note on every `carriage_bushing_<i>` shape says `bushings_C` "is the same outline in frame C". On `cad_baseline` it differs by up to 0.644 mm; doc §5 and `bushings_C_max_dev_mm` say so, the shape note does not.
- Bushing index meaning depends on the preset (frozen: 0 closer, 1 rear; `cad_baseline`: 0 upper, 1 lower, both `follow: track`). The report states it as an assumption; latch_contact exports no names. Covered by request `TRIG-1796090772`.
- The rework has no line in `ops/decisions/CORE.md` (the last CORE-04 entry is 01:41, rework 1). The choices are in the report's "Alternatives considered", and the rewritten test is declared there. The test file is new in this task (not on main), so section F's automatic rework does not apply; I checked the rewrite by mutation (below).
- Full suite on Winder took about 25 min with my own scripts running beside it (builder: 351 s alone). Not abnormal for the load; no event recorded.

## Checked and fine
- **Gaming (F).** `git diff 7e652f2 HEAD --numstat`: 9 files, insertions only; nothing under `px2_twin/sims/`, `data/`, `ops/state/`; no test other than the new `tests/test_cycle_contract.py`. Inside that file since audit 2 (`git diff 6670846 HEAD -- tests/test_cycle_contract.py`): one test rewritten from the phase rule to the frame-data rule with fixed counts (45, 15), four tests added, nothing loosened.
- **Identity.** All 14 commits `px2-winder@users.noreply.github.com`, author and committer (`git log 7e652f2..HEAD --format='%ae %ce'`).
- **Full suite**, clone at `3238f1f`, `git status` clean before and after: 157 collected (`PY -m pytest --collect-only -q -o addopts=""`), 157 passed, exit 0 (`PY -m pytest -q`; output `r3/pytest_full.txt`).
- **Tests fail when the feature is broken.** Six mutations of `cycle_adapters.py` in a scratch copy of the commit, one at a time, each caught by exactly one test (`r3/mutate.py`, `r3/run_mut.sh`, `r3/mut_1.txt` to `mut_6.txt`): phase rule put back → `test_contacts_not_evaluated_by_the_sim_say_so`; tilt note removed → `test_carriage_forces_on_a_tilted_carriage_say_so`; bushing outline shifted 0.01 mm → `test_carriage_bushings_are_in_the_contract`; D1/D2 pins swapped → `test_slider_beam_flank_contacts_are_in_the_point_result`; "evaluated if either neighbour frame is" → `test_contacts_not_evaluated_by_the_sim_say_so`; hooks placed on the stowed carriage → `test_string_back_on_the_sims_parked_carriage_is_not_placed_on_the_stowed_one`. The clone was not touched.
- **Exactness, my own mapping** (`b2.py` on this commit's output): 335 of 335 latch frames, 213 draw_force points, 223 carriage_statics points, 361 + 361 stow samples, 0 mismatches. Evaluated contact forces and finger / break-away values equal the sim's on every evaluated frame, five presets (`c1.py`).
- **Convergence of the interpolation (D)** (`b6.py`, sims rerun at half and quarter step): string force 0.0033 N, cam angle 0.0003°, axle 0.0002 mm, limb point 0.010 then 0.011 mm, hand force 0.031 N, C 0.111 N, N1 0.084 N, stow rear pin 0.00004 mm, tilt 0.00015°, clearance 0.015 then 0.023 mm; peak 517.012 N and full draw −183.643 unchanged. Same as audit 2.
- **Any u.** 20 001 uniform samples: no exception, no NaN, no in-segment step above 1 mm or 3° per 5e-5 u; u outside [0, 1] clamps.
- **Provenance (H).** Five presets, native and 8001 uniform samples: 0 values `simulated` with a basis other than sim/derived, 0 `simulated` values in an unsimulated segment. Frozen native count 46 499 `simulated` (44 445 sim, 2 054 derived), 28 144 `assumed` (16 641 held, 9 989 mirrored, 1 514 adapter): as reported. Held trigger-group contacts in stow carry `basis: held`, `assumed`.
- **Carriage sets balance**: worst ΣFx, ΣFz 0.014 N (frozen) and 0.020 N (`cad_baseline`), at latch frames between two carriage_statics samples; moment about the rear pin ≤ 2e-12 N·mm.
- **Report details**: 46 of 128 pull_away samples unevaluated; 5 of the 15 nut-held ones have no `string_on_nut` force (string x below draw_force's −183.643); request `ops/requests/TRIG-1796090772.md` exists.
- **Looked at it.** `r3/trigger_zone_frozen_2026_11_29.png` and `r3/trigger_zone_cad_baseline.png`: 8 states each, nut, sear, trigger, slider and bushings placed with `place_rigid` from `geometry_ref` only (purple), the per-sample bushing shapes dashed on top. The closer bushing meets the nut and closes it; the claw holds the string; contact crosses sit on the sear face once evaluated and are absent before; on `cad_baseline` the dashed and solid closer bushing differ visibly while the carriage is tilted, as documented.

## Not checked, and why
- `POST /api/cycle` on a running server and from JavaScript: only the builder's TestClient test (in the suite) and the CLI. No browser here.
- A real latch run that does not capture, and a real `holder: "slider"` fire frame: no preset produces either; only the builder's synthetic tests exercise those paths.
- A trigger_pull frame the sim evaluated with every force zero would read as unevaluated (the builder's stated assumption). None in the five presets (all 31 or 27 trigger_pull frames carry force info); not constructed.
- latch_contact's own convergence, whether its string seat or `carriage.hx` is right, whether the `cad_baseline` tilt and bushing motion are intended: TRIG's, requests filed.
- The bushing outlines against the CAD parts, and the transform from the contract references to the CAD Load-pose meshes: not in v1; SolidWorks not opened (not a CAD task, and this is Winder).
- What the slider_beam flank bears against physically (slot flank or dowel bore): I read the sim's stations and loads, not the CAD stack; the contract copies the sim's fields without interpreting them.
- Timing claims in doc §2 (25 s, 0.4 ms per sample): not measured; Winder was loaded.
- The 1755-line JSON schema file: not read; the staleness test covers it.
