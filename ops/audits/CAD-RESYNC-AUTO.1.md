# Audit CAD-RESYNC-AUTO #1 — PASS-WITH-NOTES
Run 2, 2026-12-19T23:02:49+01:00, branch `run2/CAD-RESYNC-AUTO`.

I'm passing this with notes. Nothing would produce a wrong part, a wrong number or an unsafe mechanism.

**What I checked**
- **Protected files:** the branch changes only five files: `tools/cad_resync.py`, `docs/cad/CAD-RESYNC.md`, `px2_twin/cad_stale.py` (adds `--parts`), `tests/test_cad_resync.py` and the handoff. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed. No guard threshold or existing test changed.
- **The run2 patch in the handoff:** `git apply --check` against main's `run2/run2.py` is clean. The settings it uses (`MAIN`, `QUEUE_PATH`, `cad_dir`, `cad_backup_dir`) exist in run2. run2 only reads `QUEUE.json` and reloads it when the file's time changes, and never writes it, so adding a task there is safe. `validate_queue` accepts the extra `resync` block, and the hook can never stop a merge.
- **The recorded file counts:** I re-ran `cad_written` read-only on the real backup zips in `OneDrive\PX2\_backups`. They match: SEAR-CAD 9, SEAR-BUSH 10, STOPS-CAD 15, TRIG-STOCK 13, LIMB-PATH 22, CAD-STALE 0. CAM-H1-OVAL also comes out at 0 against the live CAD folder, which shows the full-folder hash works on the real files.
- **Trigger logic:** a task that only read the CAD queues nothing, a task never gets a second resync, a resync never queues another, and each session is measured up to the next backup. This holds because run2 lets only one SolidWorks task run at a time.
- **Tests:** `tests/test_cad_resync.py` passes, 11 of 11. `python -m px2_twin.cad_stale --parts Sear --json` runs and gives the expected report with exit 0.

**Notes (none blocking)**
1. **The automatic queuing is not live yet.** The acceptance says "run2 adds" the resync task, but the hook exists only as a patch in the handoff. Builders cannot write `run2/`, so this was the only option. The coordinator has to apply the patch and restart run2; until then nothing is queued automatically.
2. **The template is not where the acceptance names it.** It is at `docs/cad/CAD-RESYNC.md` instead of `run2/specs/CAD-RESYNC.md`, for the same reason. The module will use the `run2/specs` path once the coordinator moves the file there.
3. **The changed-file check only looks inside the folders the backup covers.** A CAD file saved in a new top-level folder outside the backup would be missed. This is harmless while the configured backup folders cover everything.
4. **CUT-READY's spec doesn't give the stale command's path.** The handoff gives it; the coordinator may want to copy that line into `run2/specs/CUT-READY.md`.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The acceptance's 'run2 adds one resync task' is delivered as a 24-line run2.py patch in the handoff (run2/ is protected for builders); git apply --check is clean on main. Nothing is queued automatically until the coordinator applies it and restarts run2.",
    "Template is at docs/cad/CAD-RESYNC.md instead of run2/specs/CAD-RESYNC.md (protected path); TEMPLATE_PATHS uses the run2/specs location once the coordinator moves it.",
    "folder_index looks only inside the backup zip's top-level folders and the root's CAD files; a part saved in a new top-level folder outside cad_backup_folders would be missed. Harmless while the configured folders cover the CAD.",
    "CUT-READY's spec does not give the command path; the handoff gives it (python -m px2_twin.cad_stale --json, exit 0/1/2). The coordinator may want to copy it into run2/specs/CUT-READY.md."
  ],
  "summary": "Read the diff and the run2.py patch (git apply --check clean, settings keys, QUEUE.json only read and hot-reloaded by run2, validate_queue accepts the task), re-ran cad_written read-only on the real backup zips (SEAR-CAD 9, SEAR-BUSH 10, STOPS-CAD 15, TRIG-STOCK 13, LIMB-PATH 22, CAD-STALE 0, CAM-H1-OVAL 0 against the live folder: all match the recorded fact), ran tests/test_cad_resync.py (11 passed) and cad_stale --parts --json. No protected file, guard or existing test touched; PASS-WITH-NOTES, as the run2 hook takes effect only once the coordinator applies the patch."
}
```
