# CORE-05 Validation registry and aggregation gate
Branch `task/CORE-05`, 2026-12-01, first submission. Commits: `git log origin/main..task/CORE-05` (all px2-winder noreply). No sim result changes: `TwinEngine.run` is not edited. Nothing here is a physics number; timings are measured on Winder under load from other lanes.

## Result
- `data/validation.json`: per engine sim, the passed audits that cover each file of its package (task, PASS report, audited commit, merge commit), sha256 of every file as audited, the engine CAD snapshot the audits ran on (`2026-11-29_baseline` + sha256) and the CAD files the sim reads directly (latch_contact: `2026-12-01_asbuilt.json`, `trigger_v3_*.json`; shot_energy: newest `data/cad_exports/*/{mass_properties,groups,transforms}.json`).
- `px2_twin/core/validation.py`: `evaluate()` gives each sim `status` = `audited` / `changed` / `unaudited`, `audit_current`, `chain_current` (own and all upstream), `reasons` (every differing file or CAD item), and the aggregation gate `gate.open` / `gate.blocking`. CLI: `python -m px2_twin.core.validation seed | record | status`.
- Engine: `TwinEngine.validation(cad, targets)` (reads files, runs no sim). API: `GET /api/validation?cad_snapshot=`, and a `validation` key in `POST /api/run` (the viewer's current call, `px2_twin/web/app.js:543`) and `POST /api/cycle`. Cycle contract 1.0.0 → **1.1.0** (minor, additive: `CycleTimeline.validation`), schema JSON regenerated, doc section 9.
- `ops/run/px2ops.py merge-audited`: inside each merge, runs `validation seed` then `record --at-merge` for the task and amends the merge commit, so main's registry follows every merge. Best effort: a failure leaves the file as it was (sims read `changed`, the safe side), writes an `info` event, never blocks a merge. Simulated in a scratch clone (fake task FAKE-01 changing shot_energy, fake PASS report): registry amended into the merge commit, shot_energy attributed to FAKE-01, tree clean, 24.5 s. A task without a PASS report: refused, event written, file restored, tree clean.
- Words: flags say "audited", never "validated" (NORTH_STAR §2: validated = physical test). The file keeps the board's name.

State now (`python -m px2_twin.core.validation status`, origin/main 9c54b10 merged):

| sim | status | chain_current | audits covering its files |
|---|---|---|---|
| draw_force | audited | yes | STR-11 (1 file), BAL-02 (4) |
| carriage_statics | **unaudited** | no | none since the bootstrap import |
| stow_kinematics | **unaudited** | no | none (STOW-01 in progress) |
| slider_beam | **unaudited** | no | none |
| latch_contact | audited | no (upstream stow_kinematics) | CORE-19 (7 files), TRIG-16 (2), TRIG-18 (2); `whole_package_one_audit` false |
| shot_energy | audited | no (upstream latch_contact, stow_kinematics) | BAL-02 (11) |

**Gate: closed.** Half the engine's sims (carriage_statics, slider_beam, stow_kinematics) have never passed an audit, and every sim downstream of stow_kinematics inherits that. This is the main finding of the task for the supervisor.

## Acceptance
| Line | Result | Evidence |
|---|---|---|
| a sim whose code or CAD snapshot changed since its audit shows as not validated | PASS | `tests/test_validation.py`: code edit, added file, removed file, edited test, edited data table, CRLF rewrite → `status changed`, `audit_current false`, the downstream sim `chain_current false`, gate closed; run on another snapshot id, snapshot edited in memory, snapshot file changed on disk, new CAD export read by a sim → `changed`. Mutations: dropping the "file changed" reason fails 3 tests; dropping the upstream rule from `chain_current` fails 3 tests. `python -m pytest -q tests/test_validation.py` |
| the viewer can read the flag | PASS (API side) | `test_api_exposes_the_flags_to_the_viewer`: `/api/validation`, `/api/run` (`validation.sims.draw_force`, `gate.open`), `/api/cycle` (`validation.sims.latch_contact.chain_current`). Drawing the badge is VIS's (`px2_twin/web/`): request `VIS-1796128420` |
| tests pass | see "Full suite" below | `python -m pytest -q` |

Registry integrity: `test_real_registry_hashes_are_the_audited_bytes` checks every recorded hash against `git show <audited commit>:<path>` and that each audited commit is an ancestor of HEAD; `seed --check` says the committed file equals a fresh seed.

## Assumptions
- `assumed`: every audit so far ran on the engine snapshot `2026-11-29_baseline` (it is the only file in `data/cad_snapshots/` that loads as a `CadSnapshot`; audits TRIG-16.3, TRIG-18.1, STR-11.1, BAL-02.4 rerun presets on it). Recorded with that basis.
- The audited commit is `ops/state/<task>.json` `commit` (the branch tip handed to the auditor); the audit report is the last `ops/audits/<task>.<n>.md` whose first line says PASS.
- The CAD files a sim reads directly were found by grep of each package on 2026-12-01 (`CAD_INPUTS`). A sim that starts reading another CAD file is not seen until it is added there.

## Alternatives considered (decisions logged, CORE)
| Choice | Taken | Rejected, and why |
|---|---|---|
| What is "the sim's code" | every file of `px2_twin/sims/<sim>/`, tests and data included, by bytes | Including `px2_twin/core/` imports: every CORE merge (schema fields) would mark all sims stale and force re-audits with no result change; core changes are held bit-identical by golden tests and their own audits. Excluding tests: a test weakened after audit would go unseen |
| Files from several audits merged together | `audited` with `whole_package_one_audit: false` and the list of audits | Requiring one audit for the whole package: latch_contact would read unaudited although each of its files passed an audit (TRIG-16 and TRIG-18 changed different files; merged by the supervisor with the suite green) |
| Keeping the file current | hook in `merge-audited` (seed + record) | Manual `record` by CORE after each merge: the file goes stale between tasks and every sim merged in between reads `changed` |

## What I did not do or check
- No re-run of the sims at their audited commits to compare outputs (a results fingerprint). The flag compares code and CAD, not results; a core change that alters results is left to the golden tests.
- The viewer badge itself (VIS lane, request filed). `CycleModel.timeline()` called from Python leaves `validation` null; only the API fills it.
- The hook was exercised in a scratch clone with a fake task, not in a real supervisor merge. It runs with the helper's interpreter in the merge clone; it adds about 25 s per merged task.
- `seed` attributes a file to the newest merged audit whose branch changed that sim package and had the same bytes; it does not prove the auditor read that file. Files unchanged since the bootstrap import are therefore "covered" by the first audit that touched their package (e.g. latch_contact's 7 CORE-19 files).
- carriage_statics, slider_beam, stow_kinematics: not audited by anyone; I did not file audit tasks (board planning is the supervisor's).

## For the next lane
- Viewer: read `validation.sims[<name>].chain_current` (and `reasons`, `upstream_not_current`) from `/api/run` or `/api/cycle`; `gate.open` for the showcase. Say "audited", not "validated". Doc: `docs/core/validation.md`.
- A new sim that reads a CAD file directly: ask CORE to add its pattern to `CAD_INPUTS` in `px2_twin/core/validation.py`.
- Supervisor: after this merges, `merge-audited` keeps `data/validation.json` current. To check by hand: `python -m px2_twin.core.validation seed --check`; to rebuild: `seed`.
- Cycle contract is 1.1.0; v1 readers that ignore unknown keys are unaffected.

## Full suite
- `python -m pytest -q` on Winder at 06acc71 (origin/main 9c54b10 merged, registry reseeded), 426 tests collected. A first run was stopped at the 20-minute tool limit (Winder loaded by other lanes; event logged). The second, complete run: **425 passed, 1 failed**: `latch_contact/test_asbuilt_geometry.py::test_no_existing_module_imports_the_reader`. TRIG's isolation test forbids the text "asbuilt_geometry" in any other module, and a comment in my `validation.py` named it. Fixed by rewording the comment; the test is not touched.
- After the fix, rerun: that test + `tests/test_px2ops_identity.py` + `tests/test_core_line_endings.py` 40 passed; `tests/test_validation.py` + `test_cycle_contract.py::test_json_schema_file_is_current` 18 passed. The full suite was not run a third time (over 20 min on this PC today); the only change since the complete run is that one comment.
- `engine.validation()` takes 43 ms on the frozen run (measured).
