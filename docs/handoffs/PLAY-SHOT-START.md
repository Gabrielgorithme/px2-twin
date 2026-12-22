# PLAY-SHOT-START: in Play every trigger break shoots the string, or says why not and leaves the lever free

## Result (session 1, 2026-12-22)
Status: ready.
Three causes were found in the code and each one reproduced on the page; a fourth (slow drawing) is the coordinator's
measurement, reproduced here with frames of one second.
1. **Lever a hair above the stop.** Friction holds a lever let go at rest at any angle (7.05° stays at 7.05°; the stop is
   7.00°), so it looked home and every shot was refused. The drawn CAD shows the carriage clear of the bolt up to about
   10°, so the shot now runs up to 9.0°. Above that nothing is fired, and a line beside the trigger says
   "Not fired: the lever is not fully home. Push the lever fully home, then shoot."
2. **Shot pack not there at the break** (failed fetch, server restarted, no constants when Play opened): it waited for
   ever and Reset did not help. It is now fetched up to 3 times, and again at each break. The nut and sear wait with the
   string and all start together. The wait ends after 60 s at most, with the reason on the page.
3. **Slow page.** Each frame's time was cut to 0.1 s: at one frame a second the shot ran 10 times too slow. A frame now
   counts whole, up to 2 s.

The lever is locked only while a shot runs and its bolt has not left. No sim number, lever or trigger motion changed.
`mechanism_geometry` is computed once per build key (it rebuilt the design on every call).
Not found: why his page drew about one frame a second. With the GPU (RTX 3060) I measured 12.5 ms per frame during the
shot, 6.1 ms at rest, so nothing in the shot itself is that slow; his PC was at 100 % CPU.
Auditor, check first: `CLEAR_DEG` (decision 1) and the note under the state table.

## States (page's test clock; "before" is the same script on 036f5d6f)
| State | How a user gets there | Before | Now |
|---|---|---|---|
| Lever at 8.5° | let go just above the stop | nut opens, string still, lever dead | shoots |
| Lever at 12° or 60° | let go part-way, pulled back again | same | not fired, reason; pushed home it shoots, no Reset |
| Server down | restarted, network | waits for ever, lever dead | "Loading", then not fired after 3 tries; next pull asks again and shoots |
| One 5xx, then fine | server busy | waits for ever | shoots when the pack arrives |
| No answer, or 202 for ever | server warming or hung | waits for ever | not fired after 60 s, reason; a line says when the shot is ready |
| Off-grid bolt | bolt weight just changed | nut opens first, string later | loading; nut, sear and string start together |
| Lever grabbed during the wait | | ignored | wait cancelled, lever held, next pull shoots |
| No shot constants when Play opened | timeline without a shot sample | waits for ever, Reset no help | constants looked up again, shoots |
| One frame a second | loaded PC | 1.1 ms of shot in 4 s, lever dead | 10.1 ms in 4 s, bolt gone, lever free |
| Second shot after a cut-short wobble | lever grabbed in the ring-down | shoots | shoots |

String stiffness (EA) changed just before the break takes the same path as a pack not there; it has no test row of its own.
The failures were induced on the page (fetches made to fail, constants removed); which of these causes he met is not known.
The new test fails on 036f5d6f's page and passes now, `test_play_shot` passes; `test_toy_trigger.py` was not run here.
"Before" waits were watched for 20 s (70 s for the hung server), and the code has no exit from them.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Carriage under the drawn bolt, lever 9.0° | 1.51 mm | > 0 | 1.51 mm (4.38 at the stop, contact near 10.1°) | simulated (drawn CAD meshes) | `test_toy_shot.py` CLEAR_JS |
| Carriage ahead of the string's farthest forward point, 9.0° | 4.25 mm | > 0 (string radius about 1.3) | about 2.9 mm | simulated | same |
| Shot time in 4 frames of 1 s, at 1/400 | 10.1 ms | 10 ms | | measured on the page | `audit_out/toy_shot_start_report.json` |
| `mechanism_geometry`, each call before | 9.5 s, 7.8 s | | | measured, this PC | this session |

## Decisions
- 2026-12-22 Decided: shots run up to 9.0° of lever, not only at the stop; alternatives: the stop only, or 10°; why: the
  spec asks for the angle where the carriage is really clear, and 1.5 mm is kept. After such a shot the lever is drawn at
  the stop (up to 2° of jump), because the state after a shot is "rest, stowed".
- 2026-12-22 Decided: a break that fires nothing leaves the latch as it was; the trigger can break again once back at rest.
- 2026-12-22 Decided: a frame counts at most 2 s, so one long freeze cannot skip the launch (about 8 ms, 3.3 s at 1/400).
- 2026-12-22 Decided: a break waits 60 s at most; an off-grid bolt bakes in 10-50 s on an idle PC. The fetch goes on after.
- 2026-12-22 Decided: the line uses the first-use hint's style and shows only when a break did not shoot at once.
- 2026-12-22 Decided: the `mechanism_geometry` cache is in `api/server.py`; in `twin/service.py` it would change the build
  key and rebake every pack.

## Next steps
None.
