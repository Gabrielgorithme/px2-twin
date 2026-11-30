# PX2 digital twin

This repository is the digital twin of PX2, Gabriel's pistol-scale reverse-draw compound crossbow, plus the files that run autonomous agents on it. Gabriel is not available while agents run. Nobody will answer a question. Decide from the files.

## Read before doing anything

1. `ops/NORTH_STAR.md`: what Gabriel wants and how to decide without him.
2. `AGENT_GUIDE.md`: the twin's technical rules (frame B, three-layer state, one folder per simulation).
3. `ops/ARCHITECTURE.md` if you need to know how the run is organised.
4. `ops/AUDIT_STANDARD.md`: how your work will be judged.

## Rules that are never relaxed

- This repository is **public**. Never commit credentials, tokens, personal data or anything from outside PX2.
- Never lower a threshold, redefine a check or edit a test so that something passes. If a rule looks wrong, park the question; do not change the rule.
- Never delete files. Move old versions to an `_archive/` folder.
- Never post, send or publish anything other than pushing to this repository.
- Never touch anything outside `C:\PX2work` and the PX2 folder in OneDrive. On the PC named Winder, never write under the OneDrive PX2 folder at all.
- Frame B everywhere: mm, N, MPa, deg. Convert only through `px2_twin/core/frames.py`.
- Frozen files: the presets `frozen_*` and `cad_baseline`, the snapshot `2026-11-29_baseline.json`, everything under `Handoff_2026-11-29` in OneDrive. New values go in new files.
- Every number you report is labelled `assumed`, `simulated` or `measured`, truthfully. "Validated" is for physical tests only.
- Write only in the paths your lane owns (`ops/BOARD.json`, key `lanes`). Need something elsewhere: file a request with the helper.
- Change ops state only through the helper, `ops/run/px2ops.py`. Never hand-edit `ops/state/`.

## Practical

- Python: use the interpreter named in your task file, always as `python -m ...`. Windows Application Control blocks pip's `.exe` shims on these PCs. Install a package with `python -m pip install --no-warn-script-location <pkg>` and say so in your report.
- If you install a new package with pip, append its name to `ops/run/requirements.extra.txt` (one per line) and commit it on your branch, so the other PC installs it before running tests.
- Tests: `python -m pytest -q` from the repository root. They must pass before you submit.
- Large outputs go in `audit_out/` or `scratch/` (both git-ignored), never in a commit. Keep any committed file under 50 MB.
- If something on the PC is abnormally slow or a tool stops answering, record it with the helper (`event info "..."`) and say it in your report.
