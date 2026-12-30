# What is left for when the run is stopped

For the coordinator. Made 30 December 2026 by FOLDER-CLEANUP. Nothing here deletes anything: everything moves to `D:/PX2_archive/2026-12_cleanup/`, logged with hashes.
Sizes: about 108 GB off C:, of which 36 GB can be made again by a program. D: needs that much free (it had 634 GB before the clean-up).

Work from `C:/PX2work/main`, with `PY = C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe`. `mover.py check <row>` changes nothing and says whether a row still is as planned; `go` refuses a row that differs unless `--changed-ok "<why>"` is given. A `go` that stops halfway can be started again: it takes what is still there. One `mover.py` at a time (they share the log).

**Done on 30 December 2026, 14:31 to 16:20, with the run stopped.** Sections 3, 4, 5 and 6 went as written; git shows every moved copy on D:, none lost.
Left out on purpose: section 2 (two notes agents read, 55 kB). Moving them would change paths in Gabriel's own notes and in the asker's brief for nothing.
The rest of this page is kept as the record.

## 1. Stop
1. No task open, asker idle, then stop the run, the twin server and its helpers as `run2/coord/README.md` says. The dashboard may stay.
2. Note `df -h /c`, and check that no program works in `C:/PX2work/wt2`, `scratch`, `sw_jobs` or `cad_scratch` (their command lines).

## 2. The two notes agents use (row A30)
1. `PY docs/folders/mover.py go A30` moves `RUN3_LOG.md` and `px2_asker_brief.md` to `PX2/Run notes/`.
2. In the same step, change the path in:
   - `PX2/CLAUDE.md`, lines 61, 75 and 86; `PX2/README.md`, the line "CLAUDE.md, RUN3_LOG.md, px2_asker_brief.md"
   - `C:/PX2work/COORDINATOR.md`, line 19 ("new log lines go there")
   - `run2/coord/asker.py`, docstring line 5; `run2/coord/README.md`, lines 19 and 181 (workers may not edit `run2/`)
3. Start the px2-asker session from the new path of its brief, and check it with `asker.py pending`.

## 3. Work files inside the run (rows by size)
| Row | What | GB | Command after `PY docs/folders/mover.py` |
|---|---|---|---|
| A40 | work files of finished tasks, 9 copies | 43.4 | `go A40 --changed-ok "newer work files of merged tasks"` |
| A38 | test browser profiles, 9 copies | 13.9 | `go A38` |
| A39 | old twin builds, 9 copies | 13.4 | `go A39` |
| A45 | twin build cache | 6.1 | `go A45 --changed-ok "builds since the plan"` (the next start is slower) |
| A34 | old builds and profiles in `main/scratch` | 2.5 | `go A34` |
| A46 | raw files of a 3 December study | 0.1 | `go A46` |

A40 includes this task's own `wt2/w2/scratch`. Before A40, check that no audit or rework still needs a file there.

## 4. SolidWorks scratch (row A49, 1.7 GB; SolidWorks closed)
`go A49 --changed-ok "two folders stay"`. The mover leaves `unsaved_2026-12-03` and `dirty_copies_20261205_2128` where they are: never move or delete them. Then make `cad_scratch/swmcp_scratch` again (empty): SolidWorks scripts write there.

## 5. Old copies of the program (rows A41, A42, X1 and the two in `scratch`)
`git worktree move` cannot go from C: to D: (tried on a dummy: "Improper link"). What works, tried on the same dummy: move the files, then tell git the new place.
1. `go A41` (5 copies, 8.7 GB), `go A42` (1 copy, 3.0 GB), `go A47 --only toy_gemini_repo tpf_merge --changed-ok "the two git copies"` (1.6 GB).
2. `go X1 --changed-ok "merged on 30 December"` (14.4 GB): `coord_motion` and the five `hand_*` copies. All six were merged with nothing uncommitted at 13:44 on 30 December. Check again first: `git -C <copy> status --short` empty, `git merge-base --is-ancestor <its HEAD> main`.
3. From `main`, once per copy: `git worktree repair "D:/PX2_archive/2026-12_cleanup/PX2work/wt2/<name>"` (for the two of A47: `.../PX2work/scratch/<name>`). Then `git worktree list` must show each on D:, and none as `prunable`. Never run `git worktree prune` before that.
- Already saved: commit `d8c6c9f2e` of `scr_perffe3_lrt` is on the branch `archive/perffe3-lrt-2026-12-12`; its uncommitted lines (78 added, 4 removed) are in `C:/PX2work/_archive/scr_perffe3_lrt_uncommitted.patch`, with a copy on D:.
- `tpf_merge` stood on a commit that was on no branch: it is now on `archive/tpf-merge` (`9c6bf17a5`).
- `coord_paper` was in use on 30 December: leave it until it is merged.

## 6. Entries of `scratch` and `sw_jobs` newer than the plan
Left in place because they changed after the plan: in `scratch` `audit_parts_ring`, `audit_post_swing`, `can_i_cut_it.md`, `dryfire_ring`, `folders_plan`, `riser_corner_old_new.png`; in `sw_jobs` `RISER-CORNER-CAD`, `TENSIONER-EDGE-CAD`. When nobody uses them: `go A47 --changed-ok "finished since"` and `go A48 --changed-ok "finished since"` take whatever is left.

## 7. Check, then start again
1. `PY docs/folders/mover.py verify` (reads every moved file again, about 100 GB: let it run alone) must end with `bad 0`. `list` gives the GB per row.
2. Start the run and the twin; the first twin start builds again.
3. Auto-memory note `question-numeric-rules.md` names `C:\PX2work\scratch\audit_next_run\...`: it is now under `D:\PX2_archive\2026-12_cleanup\PX2work\scratch\audit_next_run\...`.

## Proposed line for `CLAUDE.md`, "Where things are"
> - Folders: `C:/PX2work/README.md` and the PX2 folder's `README.md` say what goes where. Temporary work goes in `scratch/<TASK-ID>/`, nothing loose at the top of either folder, and old things move to `D:/PX2_archive/` with `docs/folders/mover.py`, never by hand.
