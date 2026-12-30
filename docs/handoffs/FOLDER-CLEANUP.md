# FOLDER-CLEANUP: the PX2 folder is tidy, the program folder as far as a live run allows

## Result (session 1, 2026-12-30)
Status: ready.
- 21 rows of `docs/folders/actions.json` moved (A47 without 8 entries, below), 54 591 files, nothing deleted. 41.0 GB went to `D:/PX2_archive/2026-12_cleanup/`; C: free 80.2 to 120.8 GB (measured).
- PX2 folder: 48 entries to 22, 15.3 to 1.87 GB (measured). It becomes 21 when the two notes agents use go to `Run notes` (row A30).
- PX2 opens in Preload and Load: 0 errors, 0 missing files, nothing read from an archive, cams at the same place to 0.001 mm as just before the first move. The one warning (`A. Slider-1` on opening, Preload) is the known one and was there before.
- All 264 files of the 30 December CAD backup have the CRC of the CAD on disk after the moves; the backup passes its own test.
- The twin starts and serves its data: page, builds, geometry, FE fields and Play pack all answer 200, started from this branch on a spare port. The first start had to build again (run info 421 s, Play pack over 8 min); the next took 25 s. Not looked at in a browser.
- Full re-read of the moved files: 54 591 files, 41.3 GB, 0 differ, none left at the old place.
- **Not done, on purpose:** the rows that need the run or SolidWorks stopped (about 108 GB). Exact steps: `docs/folders/RUN_STOPPED_STEPS.md`. So "every planned move done" is true only after those steps.
- The auditor should check first: the log `moves.jsonl` against the disks (`mover.py verify`), and the table of rows below.

## Numbers
| Row | What | Files | GB off C: | State |
|---|---|---|---|---|
| A09 | 7 old STEP exports | 7 | 0.12 | done |
| A11, A12, A13 | 95 double and 103 different old CAD backups, 44 `.fp` files | 242 | 12.93 | done |
| A14, A21, A23 to A28 | moves inside PX2 | 357 | 0 | done |
| A22 | LinkedIn pictures he dropped, older versions | 112 | 0.37 | done |
| A44 | picture sources and trial frames | 19 842 | 18.78 | done |
| A47 | `scratch`, 86 of 88 planned entries | 27 068 | 6.61 | 2 git copies wait; 6 newer entries stay |
| A48 | `sw_jobs`, 23 planned folders | 5 701 | 1.73 | done; 2 newer folders stay |
| A51, A57, A58, A59, A61 | installers, notes, run 1 leftovers, 3 backups | 1 262 | 0.49 | done |
| A30 | the two notes agents use | 2 | 0 | waits: asker is running, `run2/` files name them |
| A34, A38, A39, A40, A45, A46 | work files, profiles, builds inside the run | | 79.4 | waits: run stopped |
| A41, A42, 2 of A47, X1 | copies of the program | | 27.7 | waits: run stopped |
| A49 | `cad_scratch` | | 1.7 | waits: SolidWorks closed |
| the "keep" rows | | | | kept |

All values measured on the disks. The full log (old path, new path, size, SHA-256) is `D:/PX2_archive/2026-12_cleanup/moves.jsonl`, copy `C:/PX2work/_archive/2026-12_cleanup_moves.jsonl`; it stays out of the public repository.

Every moved row had exactly the planned number of files and bytes before it went. `mover.py` compares hashes after each copy, refuses links, never overwrites, and `back <row>` puts a row back.

## Decisions
- 2026-12-30 Decided: `scratch` and `sw_jobs` moved with the run alive though the plan says "run stopped"; the spec's step 1 gives them to this task, no other task was open, and only entries unchanged since the plan went.
- 2026-12-30 Decided: `clamp_edge.py` reads its old solved states from the D: archive, or this copy's `scratch` where that is absent (new PC), instead of leaving an otherwise empty `C:/PX2work/run`.
- 2026-12-30 Decided: `git worktree move` is not used; it fails from C: to D: ("Improper link", tried on a dummy repository). Copy, then `git worktree repair` works.
- 2026-12-30 Decided: commits at risk got branches: `archive/perffe3-lrt-2026-12-12` (d8c6c9f2e) and `archive/tpf-merge` (9c6bf17a5). The uncommitted lines of `scr_perffe3_lrt` are a patch in `C:/PX2work/_archive`, copy on D:.
- 2026-12-30 Decided: in `PX2/CLAUDE.md` only two paths changed (lines 5 and 25); the version before is `PX2/_archive/CLAUDE.md.20261230_before_folder_cleanup`.
- 2026-12-30 Decided: two empty folders left by the moves (`C:/PX2work/run`, `run2_state/linkedin`) removed with `os.rmdir`, which only takes empty ones.

## References changed
`PX2/CLAUDE.md`, `PX2/LinkedIn/STYLE.md`, `PX2/_archive/run 1/MANIFEST.md`, `run2_state/new_pc/PLAN.md` and `TODO.md` (the 103 backups with SHA-256: `run2_state/new_pc/OLD_CAD_BACKUPS.csv`), `docs/hw_simplify/make_hw_simplify.py`, `docs/cad/sketch_method/METHOD.md`, `px2_twin/sims/string_opt/clamp_edge.py`, `docs/strings/clamp_edge.md`.
Run once after the moves: twin server, `asker.py pending`, dashboard page (all answer), `test_clamp_edge.py` (10 passed). Not run: the shopping list script and the watch; the files they use did not move.

## For the coordinator
- `docs/folders/RUN_STOPPED_STEPS.md`, with the proposed line for `CLAUDE.md` at its end.
- An auto-memory note outside the two folders names a moved path (step 7.3 there).
- The 103 different old backups are on one disk only until the new PC has its copy.
- Picture of the new layout for him: `docs/folders/new_layout.png`.
