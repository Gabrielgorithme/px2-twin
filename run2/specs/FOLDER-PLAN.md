# FOLDER-PLAN: what is in the PX2 folder and in C:/PX2work, and where each thing should live

## Why
Gabriel, 12-29: "For when there's no more tasks in the run, queue a deep cleanup and organizing of both PX2 and PX2Work folders". This is the look before the move: nothing is moved, renamed or deleted here. FOLDER-CLEANUP does it afterwards. The project also moves to his new PC in January, so what is tidy then is less to carry.

## Scope
- `C:/Users/gabri/OneDrive/PX2`: his folder, on his phone too. CAD (Assemblies, Components, Fasteners, Bearings, Materials, Fixture, SDSliderTest, STEP), Quotes, LinkedIn, pictures, mock-up, reviews and lists lying loose at the top, `_archive`, `_archive_run1`, `_backups`
- `C:/PX2work`: the repo's checkout, worktrees, run state, scratch, jobs, caches, loose notes. Also `D:/PX2_archive` and `D:/PX2_cache`, only as the place where old things go

## Steps
1. Inventory both, two levels deep, with a script: size, count, newest date, what it is, who uses it (person, run, twin, SolidWorks, a scheduled job, the dashboard, a skill). Read OneDrive entries without downloading online-only files (file attributes, no opening). No recursive listing printed; tables to files.
2. For each entry one word and one reason: keep, move (where), archive (old, wanted for history), duplicate (hash equal to what), regenerable (which command makes it again), his to decide.
3. References: everything that names a path which would move. Repo (`git grep -I`), `run2_state`, dashboard, skills_src and the installed skill, the SolidWorks server, `.bat` files, shortcuts, scheduled tasks, Winder, CLAUDE.md and memory files, artifact sources. For CAD: which assembly refers to which file (from the latest CAD record). A CAD file moves only through SolidWorks with its assemblies, and only if the gain is clear: the default is that the CAD folders stay where they are.
4. The proposed layout: few folders, plain names he understands on his phone, each with one line that says what belongs there. In PX2 the top level holds what he opens: CAD, shopping list, build sheet, pictures, LinkedIn, quotes, and one `_archive`. His own sketches, pictures, `.blend` files, notes and drawings are never called junk: they get a place or stay.
5. What it frees on C: and in OneDrive, in GB, per action.

## Files
- `docs/folders/PLAN.md` (two pages: old tree, new tree, table of actions with sizes), `docs/folders/actions.json` (one row per action: from, to, kind, size, hash or count, references to change, how to undo it). No private file names, mail addresses or people's names in either: the repo is public. Rows that need them go to `C:/PX2work/run2_state/folders_private.json`.
- One picture for him: today's top level beside the new one, for a phone

## Done when
Every entry of the two top levels has its word and reason, every move has its references and its way back, and the picture is readable at phone size.

## Size and budget
- Size: 3 agent-hours. Test budget: 5 min. Memory class: light. needs_sw: none. Audit tier hint: quick

## Out of scope; stop and park if
Something looks like it holds passwords, keys or personal papers: don't open it, name the place to COORDINATOR.
