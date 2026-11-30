You are the tooling agent for the PX2 crossbow digital twin in `C:\Users\gabri\OneDrive\PX2\DigitalTwin\` on Gabriel's Windows PC ("msi"). Read `AGENT_GUIDE.md` first. A separate trigger agent is redesigning the trigger/sear/nut and is waiting on your two deliverables. Gabriel is usually away from the PC. You may take control of it (computer use) and use the SolidWorks 2025 MCP. Report any blocked tool immediately instead of retrying silently.

## Task A — a command runner the trigger agent can use from the cloud

The trigger agent can write files into `C:\Users\gabri\OneDrive\PX2\` and read them back, but has no shell on the PC. Terminals are click-only under computer use (no typing). Build a small, safe, file-based runner:

- `DigitalTwin\tools\runner\runner.py`, started by `DigitalTwin\tools\runner\start_runner.bat` (double-click). It runs with the venv `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. Windows Application Control blocks pip `.exe` shims, so always call `python.exe -m ...`.
- It polls `DigitalTwin\scratch\runner\queue\` for `<id>.json` = `{"argv": [...], "timeout_s": N}`, runs the command with cwd = `DigitalTwin\`, and writes `DigitalTwin\scratch\runner\out\<id>.json` with stdout, stderr, exit code, start/end time and duration. Each finished job moves to `queue\done\`.
- **Allowlist only.** `argv[0]` must be `python`, mapped to the venv python. The allowed forms are `-m pytest ...`, `-m tools.<name> ...`, `-m px2_twin.cli ...`, and running a `.py` file under `DigitalTwin\scratch\` or `DigitalTwin\docs\`. Reject everything else with an error result. No shell=True. Kill on timeout (default 900 s).
- Single instance (lock file); a heartbeat file `scratch\runner\heartbeat.json` updated every 5 s, so a caller can see it's alive; clean exit on `scratch\runner\STOP`.
- `scratch\` is gitignored; the runner code under `tools\runner\` is not, so keep it small and documented (`tools\runner\README.md`: how to start it, the job format, the allowlist, how to stop it).
- **Test it:**
  1. Start it via File Explorer, using computer use.
  2. Submit `python -m pytest -q` from the cloud side: write the job with `device_commit_files`, read the result with `device_stage_files`.
  3. Show the result. Leave it running, and tell Gabriel it stops on reboot.
- Don't change any other file in `DigitalTwin\`.

## Task B — side-view envelope of the trigger zone from the CAD (read-only)

The trigger agent needs the real geometry around the trigger to check its new parts. SolidWorks is shared with a CAD agent: **read-only**.
- No saves, no edits, no dimension changes.
- `EditRebuild3` only, never `ForceRebuild3`.
- Close only the windows you opened.
- Ping first, keep few windows open (low memory), and follow the skill `solidworks-2025-mcp`.

1. **Frame.** Output everything in Frame B (mm): +x forward, +z up, +y = LeftCam side. Establish the SolidWorks-world → B transform from landmarks in the **Load** configuration, and report the residuals:
   - nut pivot (−185.99, 16.0);
   - sear pivot (−195.093, 14.313);
   - trigger pivot (−215.89, 6.00);
   - lever pivot (−229.89, 6.0).

   Earlier position dumps suggest x_B = x_world + 5.24, z_B = z_world; verify it.
2. **Midarm plates** (`PlateMidarmV2`, `PlateMidarmV2_M` in A. Arm): side-view outline of each, outer loop and every inner loop/pocket, in the part frame, from the real edges. Use lines and arcs (chord error ≤ 0.02 mm if you polygonise). Also: the two pin-hole centres, and each plate's y-range in B.
3. **Sweep.**
   - The linkage: crank R = `D6@Sketch1@PlateArm`, midarm L = `D14@Sketch1@PlateMidarmV2` (read both, expected 86.4 / 125.4); lever pivot P = (−229.89, 6.0); the rear pin runs on z_B = 6.0 between stow x_B −19.18 and rear stop −183.52; the crank is capped at 140°.
   - Move the midarm plates through the full stroke in ≤ 0.5 mm steps of rear-pin x. Do it by kinematics in Python, not by moving the CAD.
   - Validate one pose against the assembly as it is saved.
   - Output the swept area per plate in B, plus the y-range.
4. **Neighbours in the trigger zone** (x_B −235 … −175, z_B −50 … 30), side-view outlines in B with y-ranges:
   - SliderBody_MidPlateV2 / OutPlateV2 and their mirrors, including the bottom edge and trigger opening;
   - SliderBody_MidPlate2 rear spacer plates;
   - HandleLeft / Right / Middle and HandleSwivel;
   - TriggerSpringSupport;
   - any fastener or dowel in that box.
5. **Write** `DigitalTwin\data\cad_snapshots\2026-11-30_trigger_zone_envelope.json`: frame transform + residuals; per part its name, file, config, y-range, loops; the midarm sweep per plate; the source dims; a note of anything you could not read.
   - Add a quick-look PNG `DigitalTwin\scratch\envelope.png`: today's nut/sear/trigger at latch from `data\cad_snapshots\2026-11-29_baseline.json`, plus the sweep and the neighbours.
   - Don't edit any existing snapshot or preset.
6. **Report to Gabriel in a few lines:** what you produced, the transform residuals, and anything doubtful.

## Boundaries

- Don't touch `px2_twin\sims\latch_contact\`, `tools\latch_audit.py`, `docs\trigger_v2\`, the presets, or the snapshots. Those belong to the trigger agent or are frozen.
- `Handoff_2026-11-29\` is read-only.
- Don't commit or push anything.
