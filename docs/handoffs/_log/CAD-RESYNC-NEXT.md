# CAD-RESYNC-NEXT: session history

# Session 1 (2026-12-22, day)

## Result (session 1, 2026-12-22)
Status: ready, with one known red test outside the targeted list:
`test_fe_export.py::test_tensioner_and_limbclamp_sit_on_the_final_cad` (2.63 mm against 0.5 mm). It is right to fail: the Tensioner's three
stress fields are of the shape before the slot nose. TENSIONER-FIELD replaces them but waits for this task: coordinator, see Next steps.
- **Unlisted finding, first: rebuilding PX2 in `Load` throws the sear's stop block and its steel backer 240 mm away.** The saved file
  has both in place, so this is not a design change. Cause and values: "Stop block" below. The read and the STEP use the saved places.
- Read of 12-22 (120 parts, What's Wrong empty): every other change belongs to a listed task. No SolidWorks file changed during the task.
- New set `px2_2026-12-22`, `p2_sized` on it: 237 nodes, frame check 0.0002 mm. All changed parts within 0.004 % of SolidWorks' volume;
  6 instances of unchanged parts are not within 0.01 % (Numbers).
- Latch spec cut from it: R4 block face, sear zero -2.7905 deg, stops 5.31 / 51.6 deg. Every value of TRIG-SELFHOLD's table is met.
- Pull at 331 / 408 N latched: 11.62 -> **15.59 N** / 13.44 -> **18.35 N**; creep 4.09 -> 3.84 / 3.74 -> 3.60 deg; every pose on the exact roller contact.
- **Over-travel margin 1.77 deg = 0.57 mm** (0.71 deg = 0.23 mm on the 12-21 set by the same script); worst stack 1.06 deg.
- `cad_stale`: 8 stale and 2 governing -> 1 stale (`reference.json`, waiting for the accepts) and 0 governing.
- 91 FE fields re-mapped, peaks within 5 %. Viewer: 237 parts, 0 missing, pose 0.099 mm (limit 1.0).
- Step 2b (exports for machining): not done, Gabriel 12-22.
Auditor first: `step_as_saved.py`, the test edit in `test_cad_contact.py`, `overtravel.py` (all scripts in `docs/cad/CAD-RESYNC-NEXT/`).

## Session notes
- The first read was stopped by me and left a STEP in `OneDrive/PX2/STEP` (the coordinator removes it). The second ended in a SolidWorks crash;
  my stop may have caused it. The third, used here, ran before the no-redraw guard existed, so **that guard is tested offline only**.
- Not in any mesh set, before or now: two of the four IgliCoating liners and HandleStock (the STEP export leaves them out).
- Baked: packs trigger and trigger_loads; latch, cocking and lever bake on the first Play. `reference.json` was not touched.
- Fields still of an older shape, within 0.5 mm: PlateSliderV3_M (0.38 mm; the newer solve 4187590c626daff2 is not registered). The fields of
  TriggerLeft, TriggerRight and TriggerReleaseBlock are also solves of the shape before their edits; no test sees it.

## Next steps
- Coordinator: the red Tensioner test. Either a temporary exemption with TENSIONER-FIELD as the task that removes it (rule of 12-16), or
  TENSIONER-FIELD before the merge. Its spec names TENSIONER-FILLET-REJUDGE's solves, whose shape TENSIONER-SLOT-NOSE has since replaced.
- Coordinator: the accept commands above, after the merge.
- The toy trigger's over-travel clamp is a constant, 20.51 deg (`px2_twin/toy/toy_trigger.py:47`, assumed); the CAD's stop is now 21.6 to 21.75.
- SLIDER-STOP-MATE: SolidWorks work here is finished, no document open, nothing saved.
## Accept commands (for the coordinator; not run; order replayed by `accept_order_check.py`, guard then passes)
```
R=data/cad_sync/pending/2026-12-22_resyncnext.json
python -m tools.cad_sync accept Tensioner TriggerLeft TriggerRight TriggerReleaseBlock --by CAD-RESYNC-NEXT --record $R
python -m tools.cad_sync accept "M6x16 Countersunk" "M6x20 Countersunk" --by CAD-RESYNC-NEXT --record $R
python -m tools.cad_sync accept SearNeedle M4x14 --by CAD-RESYNC-NEXT --record $R
python -m tools.cad_sync accept BoltGuide HandleLeft HandleRight IgliCoating PlateSliderV3_M M2.5x16 --by CAD-RESYNC-NEXT --record $R
python -m tools.cad_sync pending --close data/cad_sync/pending/2026-12-22_resyncnext.pending.json --by CAD-RESYNC-NEXT
python docs/cad/CAD-RESYNC-NEXT/reference_row_after_accept.py
```
SearNeedle (0.146 mm) and M4x14 (5.6e-4 turn) re-solve each time the assembly opens; cosmetic. The others were validated by their own tasks.

# Save of 2026-12-23 00:37 (coordinator's check, read-only; colour_save_*.py and .json in docs/cad/CAD-RESYNC-NEXT/)
- Against the 12-22 backup (its CAD files hash equal to the accepted read): 174 of 179 files byte-identical, every part among them. In the five
  re-saved assemblies: same 263 components, files, configurations, suppression, assembly features, mates and dimensions.
- Not only colour: the file is now saved in Preload, and its Preload places are solved. In the backup, opened in Preload, StopBlock98A and
  BackerFlatHSS2x4 sit 132.44 mm off and SearSpring, its two spacers and StopDowel3x24-4 2.5 mm off; one rebuild of the backup copy gives the new places.
- No colour difference was found: same appearances in Load in both files, both display states, and the same picture from the same camera.
- Load: opening the new file in Load makes SolidWorks solve it, which throws the stop block and backer to (22.138, -98.856, 9.59) and
  (22.138, -94.056, 9.59). The backup does the same after Preload -> Load. The places stored for Load cannot be read without that solve.
- Beyond 0.001 mm in the new Load: those two and the nine sear needles (1.5 to 2.1 mm, still on their 1.5 mm circle; the backup's roll as much).
- cad_sync asks for Load by name, so what it reads does not depend on the saved configuration; it rebuilds, so it meets the stop block fault either way.
- Re-stamped by the coordinator, 12-23 01:25 (parts byte-identical, mates and dimensions unchanged, Preload places now the right ones; `cad_sync` reads Load by name). The check first left it open, because more than colour changed: `python docs/cad/CAD-RESYNC-NEXT/colour_save_restamp.py --write` does it. Tried and undone:
  merge_problems [], test_cad_sync, test_cad_stale, test_drift, test_line_endings pass.
