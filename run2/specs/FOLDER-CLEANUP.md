# FOLDER-CLEANUP: both folders in order, by the plan

## Why
Gabriel, 12-29: "queue a deep cleanup and organizing of both PX2 and PX2Work folders". The plan is FOLDER-PLAN's. The coordinator releases this task when Gabriel has seen the new layout once and no other task runs.

## Inputs to use, not re-derive
- `docs/folders/PLAN.md`, `docs/folders/actions.json`, `C:/PX2work/run2_state/folders_private.json`; the coordinator's release note (what he wants otherwise)

## His answer
Gabriel 12-30 08:06, through the asker, with the before/after picture of the PX2 folder: "Yes, tidy it like the picture" (the recommendation, accepted): CAD folders stay, nothing deleted, old CAD backups leave OneDrive for the laptop's second disk and then get a copy on the new PC. Not asked yet: whether things that can be made again may be deleted for good.

## Known before you start (FOLDER-PLAN)
- Save first: commit `d8c6c9f2e` (on no branch) and the 78 uncommitted lines of `wt2/scr_perffe3_lrt`: a named branch and a patch file.
- Never delete `cad_scratch/unsaved_2026-12-03` and `dirty_copies_20261205_2128` (CAD that was open unsaved); don't open the test browser profiles.
- `start_twin.bat` holds a private address: it never goes into the repository.
- Sizes and lists are of 12-30 03:10: read them again before each batch; the hand_* worktrees are gone or merged by then, check.
- The 103 unique old backups: on D: with checksums, listed in the new-PC checklist to be copied there.

## Rules
- **Nothing is deleted.** Old things go to `D:/PX2_archive/2026-12_cleanup/` with a list (path before, path after, size, hash). Regenerable caches and solver leftovers too: the coordinator empties that archive later, only with his yes. CLAUDE.md's rules on deleting hold.
- Copy, compare hashes, then remove the original by its single full path, one entry at a time, each written to the log before it happens. The log can put everything back.
- Never: `NutV2` and the frozen files, git history, `ops/`, anything open in a program, his Bambu or Blender work while the program runs, files outside the two folders.
- OneDrive: small batches, wait until synced between them; online-only files are moved inside OneDrive, never downloaded to be archived unless the plan says so.
- CAD files move only through SolidWorks with their assemblies, after a tested backup zip, and only those the plan names. Afterwards PX2 opens in both configurations with 0 errors, cams in place, no file missing or found at an old path.

## Steps
1. PX2 folder first, then `C:/PX2work` outside the live run (scratch, sw_jobs, loose notes, old logs, media).
2. Change every reference in the plan's list in the same step as its move; run what uses it (dashboard, twin start, shopping list script, watch, asker) once.
3. A short README.md at the top of each folder: what is where, what may be thrown away, where new things go. Add the rule for agents to `CLAUDE.md`'s "Where things are" as a proposal to the coordinator (workers don't write that file).
4. What only works with the run stopped (worktrees, `run2_state`, live logs) goes as an exact list of steps to the coordinator: `docs/folders/RUN_STOPPED_STEPS.md`.

## Done when
Every row of actions.json is done, or skipped with its reason; hashes compared; the twin starts, PX2 opens, quick tests green; GB freed before and after; one picture of the new layout for him.

## Size and budget
- Size: 5 agent-hours. Test budget: 20 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
A file changed since the plan was made, a hash differs after a copy, or something not in the plan would have to move.
