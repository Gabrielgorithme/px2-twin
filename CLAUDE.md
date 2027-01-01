# PX2 digital twin

Public repository for PX2, Gabriel's pistol-scale reverse-draw compound crossbow. Gabriel is usually not there while you work. Decide from the files.

- Never commit credentials, tokens, personal data or anything from outside PX2.
- Never touch anything outside `C:\PX2work` and the PX2 folder in OneDrive.
- Never post, send or publish anything, anywhere.

## Where things are
- The standing design rules are `run2/DESIGN_LOCK.md`, loaded below. Their history, decision by decision, is in `run2/lock/`: search it by part or date.
- `AGENT_GUIDE.md`: frame B, the three-layer state, where each simulator lives. Open it when your task touches those.
- `docs/established/`: what each finished task established, one short audited file per task. Grep it for a number before you re-derive one.
- `ops/` is Run 1's record (reports, audits, the board's acceptance lines): search it, never write it.

## How the run works
- One task, one branch `run2/<ID>`, one worktree. An orchestrator (`run2/run2.py`) starts you, runs the targeted tests, has the work audited, merges, and runs the whole suite. You never merge, push or touch `main`.
- Edit any code or doc your task needs, except `run2/`, `CLAUDE.md`, `.gitattributes` and `ops/`: the orchestrator sends a branch that touches them back.
- **Never write `docs/established/`.** The orchestrator writes `docs/established/<ID>.md` after a passed audit; a hand-written one breaks `tests/test_twin_ui.py` at merge (12-10).
- No status files, request files or extra reports. Your handoff `docs/handoffs/<ID>.md` (format in `docs/handoffs/_FORMAT.md`) and your closing block are the report.
- Do the work in your own session. At most one read-only subagent, for a broad search of `ops/` or the web; it starts none of its own. Never delegate a derivation, a sizing, a comparison against a limit, a SolidWorks edit or an audit verdict, and check anything a subagent reports that feeds a number.

## Practical rules
- Python is always `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m ...`: Windows blocks pip's `.exe` shims here. A missing package: `python -m pip install --no-warn-script-location <pkg>`, named in your closing block.
- Memory: at most 4 worker processes and about 3 GB per script. The PC has 16 GB shared with SolidWorks, other agents and the merge suite; a 9 GB FE run on 12-05 nearly exhausted it. The hard limit is Windows' commit charge, not free RAM: when commit is full, processes fail. A script that peaks above about 3 GB runs through `python -m tools.fe.pyjob` (on Winder, or here behind `tools/fe/memgate.py`, which waits until its peak fits). Free arrays between cases and close every browser you start in a `finally`. Large outputs go in `scratch/` or `audit_out/` (ignored by git).
- FE: new studies use `tools/fe` (CalculiX, Winder by default; `docs/fe/CALCULIX.md`), mesh refined where the stress peaks, convergence as the lock's "Precision" says. Register studies in `data/fe_fields/manifest.d/<ID>.json`, never `manifest.json`. Winder's queue runs a short solve beside a long one: batch your cases, never relaunch a cached solve, never send your own delete or `cd X && ...` there.
- Tests marked `nightly` (`tests/nightly_tests.txt`) run only in the nightly full run or with `PX2_RUN_NIGHTLY=1`.
- **Every program an agent opens (SolidWorks, Fusion, a viewer, a browser) goes on the right display and stays there** (Gabriel 2027-01-01: "agent softwares should be opened on the right display so left OLED doesn't get persistent interfaces"). After opening one, and for its dialogs: `python -I run2/coord/right_display.py <program>.exe`. No window of yours stays open when your task is done.
- Text files use LF line endings (`newline="\n"` in Python).
- Check what the twin shows with numbers (distances, positions, colours read from the scene, per-frame tables), not screenshots: Gabriel looks at the twin himself (12-05). The one picture you make is the one that goes with a question to him (12-17).

## Deleting is the most dangerous thing you do
On 12-05 a cleanup string in which `\f` (from `C:\PX2work\fe_jobs`) became a form-feed ran `rmdir /s /q C:\PX2work` on Winder and wiped 11.4 GB. So:
- Never build a delete command (`rmdir /s`, `rd /s`, `del /s`, `rm -rf`, `Remove-Item -Recurse`, `shutil.rmtree`) from a string with Windows backslashes: use forward slashes or raw strings, pass arguments as a list, never through `cmd /c` text.
- Delete only a single folder you created in this task, by its full path, after checking it is under your worktree's scratch or a job folder (`tools/fe` has a guarded helper for Winder). Anything else goes to `_archive/` or is left for the coordinator.
- If a delete goes wrong, stop and report it at once.

@run2/DESIGN_LOCK.md
