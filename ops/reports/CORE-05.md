# CORE-05 Validation registry and aggregation gate
Branch `task/CORE-05`, 2026-12-01, second submission (rework after audit CORE-05.1). Commits: `git log origin/main..task/CORE-05` (both submissions), all px2-winder noreply. `TwinEngine.run` is not edited: no sim result changes. Nothing here is a physics number; timings are measured on Winder under load from other lanes.

## Result
- `data/validation.json`: per engine sim, the passed audits that cover its code (newest merge first, each with `credited_by`), the sha256 of every code file as audited, the engine CAD snapshot the audits ran on (`2026-11-29_baseline` + sha256) and the CAD files the sim reads directly.
- **Code of a sim** = its package + the `px2_twin` modules it imports (static AST closure, function-level imports included) + `core/cad_import.py` and its imports for every sim. Upstream sim packages are covered by `chain_current`; four interface modules (`core/schema.py`, `registry.py`, `engine.py`, `paths.py`) are left out, each with its reason in `CORE_INTERFACE`. Today: draw_force counts `core/sections.py`; every sim counts `cad_import.py` and `frames.py`.
- **Credit**: an audit covers a sim if the board lists the sim in the task's `audits_sims`, or the task's **own** diff (`merge-base..audited commit`) touches the package and the task's lane owns it.
- `evaluate()` gives `status` audited / changed / unaudited, `audit_current`, `chain_current`, `reasons`, `imported_code`, and the gate. Engine: `TwinEngine.validation()`, 0.09 s (was 0.04 s: it now parses imports; cached by file hash). API: `GET /api/validation`, `validation` in `POST /api/run` and `POST /api/cycle` (contract 1.1.0). `px2ops merge-audited` keeps the file current (seed + record inside each merge).

State now (`python -m px2_twin.core.validation status` at 89bd93b, origin/main afca500 merged; no sim change since ad6a753):

| sim | status | chain_current | audits covering its code |
|---|---|---|---|
| draw_force | audited | yes | STR-10 |
| carriage_statics | **unaudited** | no | none (owner STR) |
| stow_kinematics | **unaudited** | no | none (owner VIS; STOW-01 in progress) |
| slider_beam | **unaudited** | no | none (owner TRIG) |
| latch_contact | audited | no (upstream stow_kinematics) | TRIG-11 |
| shot_energy | audited | no (upstream latch_contact, stow_kinematics) | BAL-02 |

**Gate: closed.** Three of the six engine sims have never been covered by a passed audit, and every sim downstream of stow_kinematics inherits that. Request SUP-1796137036 asks the supervisor for audit tasks and explains `audits_sims`.

## Answers to audit CORE-05.1
| # | Finding | Fix | Evidence |
|---|---|---|---|
| 1 | `_touched` diffed main-before-merge against the audited commit, so it credited CORE-19 (7 latch_contact files) and BAL-02 (4 draw_force files) for packages they never changed | `own_changes()` diffs `merge-base(base, commit)..commit`. Crediting also needs the owning lane or `audits_sims` (`credits()`). Registry reseeded | `test_seed_credits_only_the_branch_own_changes_newest_first`: a synthetic git repo where L-2 is cut before L-1/L-3 change the package; the two-dot diff shows the package, the own diff is empty, L-2 is not credited. `test_real_tasks_credited_only_for_packages_they_changed`: CORE-19 own sim changes = [], BAL-02 own changes avoid draw_force, and neither is in the registry for those sims. Mutation M1 (back to the plain diff) fails both. |
| 2 | Core code that computes a sim's numbers (`core/sections.py`, `core/frames.py`) was not hashed; "caught by golden tests" was false | Import closure added to the code fingerprint (above). The doc sentence and the decision line are corrected: golden tests use tolerances; what the flag still does not see is listed in `docs/core/validation.md` | Auditor's probe on a copy of the real tree (`limb_second_moment` × 1.005): draw_force goes `changed`, reason `code: px2_twin/core/sections.py (imported) changed since audit STR-10` (`test_real_tree_core_edit_drops_draw_force`). Synthetic tree: sections edit drops sim_a, downstream sim_b loses chain; frames edit drops both; a new function-level import shows as "added" (`test_imported_core_module_change_shows_not_current`, `test_new_import_is_seen`). Mutations M2 (no imported code), M6 (module-level imports only) and M7 (no CAD loader) each fail a test. |
| 3 | The "no PASS report" test used CORE-05, which fails once CORE-05 passes | Uses `NOT-A-TASK`, an id that cannot exist | Full suite run in a scratch clone of the simulated merge (origin/main + this branch, hook run, merge amended) **with a fake `ops/audits/CORE-05.9.md` PASS present**: see "Full suite" below. |
| 4 | `audits` order differed between seed (oldest first) and record (newest first) | Newest merge first everywhere. The snapshot hash is taken at the newest audit, `audits[0]` | `test_seed_credits_only_the_branch_own_changes_newest_first` checks the seed order and that `record()` of the newest audit gives the same list and the same files as `seed`. `test_real_registry_audits_newest_merge_first` checks the real file with `git merge-base --is-ancestor`. Mutations M3 (seed oldest first) and M5 (record appends) fail. |
| O1 | Whole-package crediting; a cross-lane edit could mark a never-audited sim as audited | Owning lane required (or `audits_sims`). Changes no credit today: every merged task that touched a sim package belongs to its owner (STR-01/06/09/10/11, TRIG-01/11/16/18, BAL-01/02/07) | `test_credits_rule`; `test_core_change_by_another_lane_uncovers_until_a_named_reaudit` (a lane-C edit of `sections.py` uncovers sim_x; an `audits_sims` task re-covers it). Mutation M4 fails both. |
| O2 | Flag ignores preset and overrides | Not changed; stated in the doc and in the SUP request for VIS-08 | `docs/core/validation.md` "What the flag does not see" |
| O4 | `seed --ref HEAD` on a task branch missed task merges brought in by `merge origin/main` | Task merges are looked up on the first-parent line first, then in the rest of the graph (`_merges_by_parent`), so the branch also sees the task merges its `merge origin/main` brought in | `seed --check` on this branch matches; the hook simulation on simulated main gives identical `sims` |
| O5 | `CAD_INPUTS` is a hand list | `test_cad_inputs_cover_the_cad_files_sims_name`: an AST scan of each sim's non-test code for CAD folder strings (docstrings excluded) and folder constants; a hit without a `CAD_INPUTS` entry fails | Today: hits only in latch_contact and shot_energy, both listed. draw_force's new `root.py` (STR-10) names `2026-12-01_asbuilt_2.json` only in docstrings and reads no file |

Mutations (each applied alone to `validation.py`, then restored with `git checkout`; script `C:\PX2work\run\CORE.scratch\mutate.sh`): M1 plain diff, M2 no imported code, M3 seed oldest first, M4 credit any lane, M5 record appends, M6 module-level imports only, M7 no CAD loader. **Each fails at least one test.**

## Acceptance
| Line | Result | Evidence |
|---|---|---|
| a sim whose code or CAD snapshot changed since its audit shows as not validated | PASS | `python -m pytest -q tests/test_validation.py` (30 tests). Code: package edit, added file, removed file, edited test, edited data table, CRLF rewrite, imported core module edited, new import, the cad loader's import edited, the auditor's `sections.py` probe on the real tree, all → `changed`, downstream `chain_current` false, gate closed. CAD: another snapshot id, snapshot edited in memory, snapshot file changed on disk, new CAD export read by a sim → `changed`. Flags say "audited", never "validated" (NORTH_STAR §2). |
| the viewer can read the flag | PASS (API side) | `test_api_exposes_the_flags_to_the_viewer`: `/api/validation`, `/api/run`, `/api/cycle`. `imported_code` is new in the report. The badge itself is VIS-08. |
| tests pass | PASS on the affected files; full suite not rerun green on the final commit | Full suite on 92dee17 with the merge simulated: 469 passed, 1 failed (a bug in my own test, fixed in ae8fd80). Final commit, merge simulated: the six affected test files, 120 passed. Details under "Full suite" |

## Assumptions
- `assumed`: every audit so far ran on the engine snapshot `2026-11-29_baseline` (the only file in `data/cad_snapshots/` that loads as a `CadSnapshot`). Recorded with that basis.
- The audited commit is `ops/state/<task>.json` `commit`; the audit report is the last `ops/audits/<task>.<n>.md` whose first line says PASS; the lane of a task is its board `lane`; package ownership is `BOARD.json` `lanes.<lane>.owns` as it is at seed time.
- A covering audit vouches for the whole package and its imported modules as they were at its audited commit, including files its branch did not change (the auditor reruns the sim on them).

## Alternatives considered (finding 2: which code counts)
| Option | Effect | Taken |
|---|---|---|
| a. Hand list of computing core modules per sim, like `CAD_INPUTS` | Meets the line today; goes stale when a sim imports a new module | no |
| b. Static import closure, minus four interface modules with reasons | Automatic: a new import shows as "added". Covers `sections.py`, `frames.py`, `cad_import.py`. Leaves result-changing edits to the interface modules unflagged (stated) | **yes** |
| c. Closure including `schema.py`, `engine.py`, `registry.py`, `paths.py` | Every CORE merge that touches schema (CORE-02, CORE-08 merged; CORE-03 in audit changes engine, schema, registry) flips all six sims to `changed` and needs six re-audits, with no result change | no |
| d. Results fingerprint at audit (sha of each sim's output on the frozen preset) | Would also catch interface edits. But it needs an engine run per merge (frozen preset, all sims: 25.7 s measured on Winder), `seed` cannot rebuild it from git (it would have to check out and run every audited commit), and float identity across the two PCs is unverified | no; candidate follow-up |

## What I did not do or check
- No results fingerprint (option d). A result-changing edit to `core/schema.py`, `engine.py`, `registry.py` or `paths.py` is not flagged. The doc says so, and so does the SUP request.
- After an upstream sim is re-audited, its downstream sims keep `chain_current` although their numbers moved with it (chain model, unchanged from submission 1 and accepted by audit 1).
- The flag ignores the preset and overrides (O2).
- Imports by computed string (`importlib`) are not seen; there are none in the sims today.
- The merge hook was exercised twice in scratch clones (origin/main + this branch, fake CORE-05 PASS, merge amended as the hook does): `seed` + `record --at-merge` 19.8 s and 17.6 s (measured), `sims` identical to the branch's file, CORE-05 credited to no sim (CORE owns no sim package), tree clean after the amend. Not run in a real supervisor merge.
- carriage_statics, slider_beam, stow_kinematics: still never audited. I filed a request, not audit tasks (board planning is the supervisor's).
- The viewer badge (VIS-08).

## For the next lane
- Viewer (VIS-08): read `validation.sims[<name>].chain_current` (and `reasons`, `upstream_not_current`, `audits`, which is newest first, and `imported_code`) from `/api/run` or `/api/cycle`; `gate.open` for the showcase. Say "audited", never "validated"; the badge means code and CAD, not the preset.
- Supervisor: to credit a re-audit that does not change the sim package (e.g. after a CORE change to `sections.py`), add `"audits_sims": ["<sim>"]` to the board task. A task of another lane that edits a sim file does not count as an audit of it. Check by hand: `python -m px2_twin.core.validation seed --check`.
- CORE: a module added to `CORE_INTERFACE` needs its reason. A sim that starts reading a CAD file needs a `CAD_INPUTS` entry; `test_cad_inputs_cover_the_cad_files_sims_name` fails until it has one.
- Doc: `docs/core/validation.md`.

## Full suite
- **Full suite**, one pytest process, in scratch clone `C:\PX2work\run\CORE.scratch\m05` = origin/main ad6a753 merged with this branch at 92dee17, hook run and amended, **fake `ops/audits/CORE-05.9.md` PASS present** (audit item 3): **469 passed, 1 failed**, 37 min on Winder (measured; 20 python processes from other lanes). The failure was in my own rewritten test, `test_record_attributes_files_to_the_audited_commit`: it ran `git show <STR-11 commit>:<path>` for every current draw_force file, and `root.py` (added by STR-10, merged at 15:39) does not exist at STR-11's commit. Fixed in ae8fd80 by reading through `_Tree.sha` (absent = different bytes); the assertion is unchanged. My earlier local run of the file predated the STR-10 merge.
- **After the fix**, scratch clone `m05b` = origin/main merged with the final branch 89bd93b, hook rerun and amended, fake CORE-05 PASS present: `tests/test_validation.py tests/test_api.py tests/test_cycle_contract.py tests/test_core_line_endings.py tests/test_px2ops_identity.py px2_twin/sims/latch_contact/test_asbuilt_geometry.py` → **120 passed** in 240 s. Commits after 92dee17 touch only `validation.py` (merge lookup, CAD record in `record`), `tests/test_validation.py`, docs and this report; `TwinEngine.run` and every sim are untouched, so the other 350 tests were not rerun on the final commit.
- `python -m px2_twin.core.validation seed --check` on the branch: "registry matches the seed".
