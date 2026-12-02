# Spec for CAD-Z: what Run 1's board said

Frozen copy made on 2026-12-02 from `ops/BOARD.json` (commit f3cedb7d), so that nobody has to open that 477 kB file.
These lines are background and constraints learned in Run 1. Your acceptance lines are the ones in your prompt; where the two differ, your prompt and `run2/DESIGN_LOCK.md` win.
Mentions of lanes, requests, the helper, `ops/reports/<ID>.md` as an output, or the supervisor describe Run 1's process: ignore the process, keep the engineering.

## Board task CAD-07: Verify, re-export, close the loop

Outputs named by the board: export pack v2; new as-built snapshot; drift report

- interference clean at catch, mid-stroke, full draw, rear stop, stowed
- zero rebuild errors
- drift detector clean against the twin
- SUP 2026-12-01 04:10 (audit CAD-10.1, out of scope): the re-exported pack has the Preload secondary string mesh with both ends in place (in pack 2026-11-30_v1 PreloadSecondaryString_PX2__Default.stl has its cam end 231.7 mm from the Preload cam), and the pack README lists any mesh that is not in its pose
