# PX2 digital twin — Run 2 (MSI)

Public repository for PX2, Gabriel's pistol-scale reverse-draw compound crossbow. Gabriel is usually not there while you work. Decide from the files.

- Never commit credentials, tokens, personal data or anything from outside PX2.
- Never touch anything outside `C:\PX2work` and the PX2 folder in OneDrive.
- Never post, send or publish anything, anywhere.

## Read first
1. `run2/DESIGN_LOCK.md`: Gabriel's decisions, the hard limits, the SolidWorks rules. Read it in full, then each section file in `run2/lock/` that its index names for what your task touches.
2. `AGENT_GUIDE.md`: frame B, the three-layer state, where each simulator lives.
3. `docs/established/` once it exists: what each finished Run 2 task established, one short audited file per task.
4. `ops/NORTH_STAR.md`: what Gabriel wants from the project, for the spirit. Where it and the design lock differ, the lock is newer and wins.
5. For your task: the spec named in your prompt. `ops/` is Run 1's record (reports, audits, the board's acceptance lines). Read it, never write it.

## Which model does what
You run on the run's strongest model (Opus 5.5 since Run 3; a lighter one on some first-pass Tier 2 tasks) because the engineering needs it. If your tool has subagents, delegate ONLY heavy read-only exploration/grep across Run 1's 4 MB `ops/` record to one on a lighter model. Run short `git`, `pytest`, and file commands directly in your session — spawning a subagent for small chores pays a cold-cache token penalty. Never delegate a derivation, a sizing, a comparison against a limit, a SolidWorks edit or an audit verdict, and check yourself anything a subagent reports that feeds a number.

## How Run 2 works
- One task, one branch `run2/<ID>`, one worktree. An orchestrator (`run2/run2.py`) starts you, runs the targeted tests, has Tier 2 and Tier 3 work audited, merges, and runs the whole suite at merge. You never merge, never push, never touch `main`.
- There are no lanes and no path ownership: edit any code or doc your task needs. Exceptions: `run2/`, `CLAUDE.md`, `.gitattributes` and everything under `ops/` are strictly enforced read-only by the orchestrator (the orchestrator files passed audits under `ops/audits/` at merge; you never write under `ops/`).
- No status files, no request files, no extra reports: write `docs/handoffs/<ID>.md` when your acceptance lines name it (and any file explicitly named in acceptance). Your final `run2_result` block is the session report.
- **Never write `docs/established/`.** The orchestrator writes `docs/established/<ID>.md` itself after a passed audit, in the form `# <ID>: established (audit round N passed, YYYY-MM-DD)`. A hand-written one breaks `tests/test_twin_ui.py` at merge (LIMB-CLEAN and BROWSER-LOCK, 12-10).
- Run only your targeted tests and the tests of the package you changed, with `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m pytest ...`. Never the whole suite. While you iterate, run one test (`file::test`) or a file with `-m "not slow"`; run the complete targeted list once at the end, one pytest at a time. A browser or timing test that fails while the PC is busy is rerun once alone before anything is changed.
- Python is always called as `python -m ...` with the interpreter above: Windows blocks pip's `.exe` shims on this PC. A missing package: `python -m pip install --no-warn-script-location <pkg>`, and name it in your result block.
- Heavy computation: at most 4 worker processes, and **at most about 3 GB of memory per script** (the PC has 16 GB shared with SolidWorks, three other agents and the merge suite; a 9 GB FE run on 12-05 brought it to 31.8 of 33.5 GB committed). FE: sparse matrices and solvers, mesh refined only where the stress peaks, a two-density convergence check to justify it, arrays freed between cases. Close every browser you start in a `finally`. Large outputs go in `scratch/` or `audit_out/` (ignored by git).
- New FE studies use `tools/fe` (CalculiX, Winder by default; how-to `docs/fe/CALCULIX.md`); in-house Python FE only for quick estimates. Register your studies in `data/fe_fields/manifest.d/<ID>.json`, never in `manifest.json` (several FE tasks run at once). Winder runs one solve at a time: batch your cases, never relaunch a solve that is cached. Never send your own delete or `cd X && ...` to Winder.
- Text files are written with LF line endings (`newline="\n"` in Python).
- Make choices yourself under `run2/DESIGN_LOCK.md` section 0: the option that works and disturbs the least of what is done; rethink a rule your evidence disproves; record the choice. Stop early with `needs_human` only for what section 0 reserves for Gabriel, with a plain-language card.
- **No pictures for Gabriel of what he can see in the twin** (Gabriel 12-05: saves tokens and time). He looks at the twin himself. Check visual results with numbers (distances, positions, colours read from the scene, per-frame tables), not screenshots. Take a screenshot only when you need it yourself and no number can check it, and keep it to one. Renders are only for designs that aren't in the twin yet (a new part before its CAD). One exception (Gabriel 12-17): every question put to Gabriel (a `needs_human` card) comes with one simple picture of the issue, as `run2/prompts/builder.md` says.
- **Deleting is the most dangerous thing you do** (12-05 23:51: a cleanup string where `\f` in `C:\PX2work\fe_jobs` became a form-feed ran `rmdir /s /q C:\PX2work` on Winder and wiped 11.4 GB). Never build a delete command (`rmdir /s`, `rd /s`, `del /s`, `rm -rf`, `Remove-Item -Recurse`, `shutil.rmtree`) from a string with Windows backslashes: use forward slashes or raw strings, pass arguments as a list, never through `cmd /c` text. Delete only a single folder you created in this task, by its full path, after checking the path is under your worktree's scratch or a job folder (`tools/fe` has a guarded helper for Winder: use it). Anything else that needs deleting goes to `_archive/` or is left for the coordinator. If a delete goes wrong, stop and report it at once, as FE-CCX did.
