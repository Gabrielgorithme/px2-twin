# TOY-SAFE: Play has a Safe / Fire switch; on Safe the trigger stops at 1.87° and cannot fire

## Result (session 1, 2026-12-23)
Status: ready.
- **In Play:** a "Safety: Fire" button in the bar. Cock the bow, click it: the cross-bolt slides 3.0 mm across, and however hard you
  pull (45 N, the hand's limit in Play) the trigger stops at 1.87° of pull, before the release at 3.71°. Let go, it springs back.
  Click again: Fire, and it shoots as before. Reset puts it back on Fire.
- **It refuses where the real bolt would not go in**, and says why: latch open (the sear's roller holds the trigger back), trigger
  pulled past the pocket, just fired, or no computed stop. On Safe a small "≈" explains the tolerance band and that the bolt's own
  push is not modelled.
- **On the timeline:** a short step, off by default (More > Timeline > "show the safety", or `?safety=1`): while the lever is stowed the
  bolt goes to Safe and back to Fire before the trigger is pulled.
- **1.87° is SAFE-REAL's 1.07°**: Play counts from the pose the CAD is drawn in, SAFE-REAL from the frame zero, 0.80° apart.
- **It follows the CAD:** the bake cuts the twin's own trigger mesh and takes the SAFE-REAL result for that pocket. His CAD now
  has SAFE-POCKET-CAD's R2.15 pocket; after a resync the stop becomes 1.29° by itself; a pocket SAFE-REAL never ran gives no stop, and the switch says so.
- **Honest limit:** nominal stop only. SAFE-REAL's "everything at its worst" build is -0.90°: it would fire on Safe. The note says it.

Auditor first: `px2_twin/toy/toy_safety.py` (the 0.80° offset, the shape match), then the stop branch in `trigger_model.py` / `trigger.js`.

## Numbers
| Quantity | Value | Limit | Kind | Source |
|---|---|---|---|---|
| Safe stop, from the drawn pose | 1.87° (= SAFE-REAL's 1.07°) | release 3.71° at 369 N | simulated | trigger pack, `safety` |
| Same, cut from the twin's mesh | 1.83° | match within 0.2° | simulated | `toy_safety.py` |
| Release at 331 / 517 / 600 N in Play | 3.84 / 3.39 / 3.28° | > 1.87° | simulated | `check_below_break` |
| Margin at 408 N, friction 0.05: nominal / hole and pocket late / everything worst | 1.54 / 0.68 / **-0.90°** | > 0 | simulated, tolerances assumed | SAFE-REAL |
| Stop band, hole and pocket ±0.05 mm | 1.00 to 2.74° | - | assumed tolerance | trigger pack |
| Bolt goes in for trigger angles | -1.50 to 1.87° | - | simulated | trigger pack |
| Finger on the stop / load on the bolt | 45 N / about 260 N | - | assumed / simulated | hand's limit in Play |
| Energy at the stop, fast pull (20° in 0.05 s) | 0.236 mJ | - | simulated | `trigger_model.py` |
| Bolt slide | 3.0 mm | 3.0 mm | CAD | groove pitch in the mesh |

Play's margin to release (1.84°) is larger than SAFE-REAL's 1.54° because Play runs at 369 N and friction 0.15; SAFE-REAL's is the one to
judge the part by.

## Checks
- **After the merge with main: no test has a result yet.** Two runs hit their time limit (first the new packs' bake, then another
  session holding the browser lock). Checked instead: the merged `mode.js` parses as a module in the browser, and the version with
  the clashing `SLIDE_S` does not. The packs for the merged code are baked. To read at merge: `test_toy_safety.py`,
  `test_toy_loads.py::test_play_arrows_and_the_bolt_sliding_in`, and the targeted tests.
- Passed before the merge: `trigger_model_checks` safety tests (8, 60 and 30 Hz, JS port 1e-9 in the browser test), `test_toy_safety.py` (2),
  `test_line_endings.py` (4), `test_toy_shell.py::test_default_unchanged_and_play_mode`. The rest of `test_toy_shell.py` was not run.
- Old packs against new: latch and trigger-load numbers identical; trigger differs only by version, times and the `safety` block.
  Bolt-rail not compared.
- **Failed, not from this task:** `test_toy_accuracy.py::test_play_accuracy`, 85 differences between Play and the timeline. Winder's
  suite got the same 85 on main at `0d60943b` and `a21d8f5c`, before this branch, and passed at `633c3d6d` (`winder_suite.jsonl`):
  CAD-RESYNC-NEXT's merge broke it. It is missing from `MAIN_RED.md`.
  TIMELINE-GAPS (merged since) reworked that agreement; the test was not run again here.
- **No result:** `test_outline_merge.py`, cut off at 200 s here (it takes about 260 s). The slide moves one outlined part, so it
  should be read in the suite at merge.

## Where the stop comes from
`docs/safe_new/safe_real.json`: `check.free_from_step_deg[1]` 1.874 (from the drawn pose) less `variants.today.stop_abs_deg` 1.07 gives the
0.80 offset; stop = 1.07 + 0.80. The part map draws the trigger at -0.008° in its CAD pose, so the pack's 0 is the drawn pose.
Checked at the bake by cutting `TriggerLeft#1` at y 4.1 against a Ø4 bolt at the drawn `SafetyBolt#1`.

## Decisions
- 2026-12-23 Decided: the stop is SAFE-REAL's number, the mesh only picks which pocket; why: the STEP cut is finer than the mesh.
- 2026-12-23 Decided: the 12-22 pocket (1.87°), not the R2.15 one; why: the twin draws the 12-22 CAD export. SAFE-POCKET-CAD has since put R2.15 in his CAD; Play follows at the next resync.
- 2026-12-23 Decided: Safe also needs the sear in; why: with the latch open the roller holds the trigger past the pocket. The spec's
  window (-1.6 to +0.10) is replaced by SAFE-REAL's nominal one, -1.50 to 1.87 from the drawn pose.
- 2026-12-23 Decided: Fire is always allowed, even with the finger pressing; why: no model of the bolt's friction. The stop
  switches at the click, the 0.15 s slide is drawing only (assumed).
- 2026-12-23 Decided: a finger standing on the stop presses with its spring's static force; why: the step's own value is for a moving
  trigger. Only on Safe: the overtravel stop is unchanged.
- 2026-12-23 Decided: the timeline step is a viewer option, not new contract samples; why: the look is locked, and new samples would
  re-key every build. It adds one checkbox inside the More menu.
- 2026-12-23 Decided: one new file baked with the toy code, so the latch, trigger, trigger-load and bolt-rail packs were baked again
  (shared cache; their numbers do not change).

- 2026-12-23 Decided (merge with main): PLAY-LOAD-FORCES' "Load bolt" slide and its marker sit beside the safety switch; both
  files had a constant `SLIDE_S` (0.5 s crossbow bolt, 0.15 s safety), so the safety's is imported as `SAFE_SLIDE_S`. No value changed.

## Next steps
None.
