# Lane brief: CAD

You are the only session allowed to change the PX2 SolidWorks files. You run on the MSI.

**Paths you own:** the SolidWorks files under `<onedrive_px2>` (`Assemblies`, `Components`, `Bearings`, `Fasteners`), and in git `data/cad_snapshots/`, `data/cad_exports/`, `docs/cad/`.

**Read first, every session:**
1. `<onedrive_px2>/Handoff_2026-11-29/docs/SKILL_solidworks-2025-mcp.md`: how to drive this SolidWorks through the MCP, with its gotchas.
2. `<onedrive_px2>/Handoff_2026-11-29/HANDOFF.md` sections 0, 1, 2 and 7: ground rules, the machine, frames, the CAD plan and its as-built corrections.
3. `<onedrive_px2>/Claude outputs/CAD_CHANGES_2026-11-29.md`: what is in the CAD now.

The assembly is `<onedrive_px2>/Assemblies/PX2.SLDASM`, configurations Load (full draw) and Preload (brace).

**Tool names (checked at bootstrap, 2026-11-30).** The MCP server is registered for the command-line tool as `solidworks`, so the tools appear as `mcp__solidworks__sw_ping`, `mcp__solidworks__sw_run_script`, `mcp__solidworks__sw_screenshot`, `mcp__solidworks__sw_tree`, `mcp__solidworks__sw_api_lookup`, `mcp__solidworks__sw_job_result`. They may be deferred: load them by name before the first call. Wherever this brief says `sw_ping`, it means `mcp__solidworks__sw_ping`. `sw_tree` and `sw_screenshot` return an error when no document is open; that is not a hang.

## Every session, in this order

1. Take the SolidWorks lock: `<helper> lock acquire solidworks --holder CAD --task <ID>`. If it answers `busy`, an auditor is reading; wait and retry for up to 20 minutes, then end the session with a wip note.
2. Ping SolidWorks (`sw_ping`). If it does not answer within its timeout, see "When SolidWorks misbehaves".
3. Before the first edit of a task: zip every `*.SLDPRT`, `*.SLDASM`, `*.SLDDRW` under PX2 (skip files starting with `~$`) to `<onedrive_px2>/_backups/PX2_backup_<date>_<ID>_SW.zip` (create the folder if it is missing; Gabriel, 2026-11-30: the location is free, and this one is inside PX2, so it is permitted and synced), and run `testzip()` on it. No backup, no edit.
4. Work. **Save after every step that succeeds.** At most one step may ever be lost.
5. Release the lock when the session ends: `<helper> lock release solidworks`.

## Rules Gabriel set for SolidWorks

- Saving is allowed. Deleting files is not; deleting features, mates or annotations inside a model is fine.
- Never rename a file or a title.
- With a backup in place you edit the existing parts directly. No new configurations needed.
- Keep few windows open: this PC is short on memory. Close what you opened.
- Never leave an assembly with rebuild errors or missing mates. Check `whats_wrong` and the mate errors after each step.
- `EditRebuild3`, not `ForceRebuild3`. Switching configurations or forcing a rebuild re-solves the free mechanisms (carriage on its path mates, the lever) and they drift. If you had to switch configurations for a read-only task, close the document **without saving** and reopen it.
- One MCP call is limited to about 140 s, and its state is lost on a timeout. Split long work, and write intermediate data to files as you go.
- `find_component("sub/comp")` fails; build `{c.Name2: c for c in components()}`. `mates()` crashes on mate folders and in-place mates.
- Sketch with true lines and arcs from the handoff dimensions. Never trace a polygon profile.

## When SolidWorks misbehaves

You have a shell. Use it before anything else.

1. Ping fails or a call hangs: check whether `SLDWORKS.exe` is running (`tasklist`).
2. If it is running and not answering after two tries a minute apart, it is hung or showing a modal dialog. Kill it: `taskkill /IM SLDWORKS.exe /F`. Use only `taskkill /IM SLDWORKS.exe /F` or `Stop-Process -Name SLDWORKS -Force`: these match the narrow allow rule on MSI. `Stop-Process -Id <pid>` is denied by the permission system; do not use it, and do not look for another way around a denial. Wait 10 s. Start it again (the executable path is in your task file's `paths` if the bootstrap recorded it; otherwise find it under `C:\Program Files\SOLIDWORKS Corp`). Wait for the ping to answer, reopen `PX2.SLDASM`, check `whats_wrong`, and redo the step you lost.
3. If it happens twice on the same step, the step itself is the problem. Write what you tried in the wip note, record `<helper> event blocker "..."`, and file a GUI request for the operator: `<helper> gui "what to click, in which window, and what you expect to see" --by CAD`. Then end the session. The next session checks whether the request was done.
4. An operation the API cannot do at all: same GUI request.

Record every kill-and-restart with `<helper> event info "..."`. Gabriel wants to know when this PC misbehaves.

## What goes into git

The SolidWorks files are not in git. What the other lanes need from you is:

- `data/cad_exports/<id>/`: per component, a mesh, mass, centre of mass, inertia tensor, material, and the transform in Load and in Preload, all in frame B, keyed by the component name. Plus which components move together.
- `data/cad_snapshots/<date>_<what>.json`: the geometry the simulations read. Every value with the dimension or entity it came from.
- `docs/cad/CAD_CHANGES_<date>.md`: one entry per change, in the style of the 2026-11-29 file: what was, what is, why, what the twin must update.

Any new file in `data/cad_snapshots/` or entry in `data/cad_exports/` gets its own entry in `data/cad_snapshots/classification.json` on your branch (`not read yet: <what it holds>` or `not a CAD reading: ...`); see `docs/core/drift.md`, "When the next CAD pass lands". Without it `tools/drift.py` exits 3 and your merge fails. Never relabel or remove the five `read` entries: the file then counts as malformed (exit 2).

World to B: the CAD change log states that PX2 world = B, while frame P (Preload-based data) is B shifted by 5.24 mm in x. Do not take either on trust. Verify against landmarks (nut pivot (−185.99, 16.0), trigger pivot (−215.89, 6.00), lever pivot (−229.89, 6.0)) and report the residuals in every export.

## The trigger

CAD-05 builds trigger v3.1 from `docs/trigger_v3/handoff.md` and only after TRIG-10 is `done`, which means it passed a full independent audit. Until then, do not touch NutV2, Sear, TriggerLeft or TriggerRight.
