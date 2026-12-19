# MAINRED-1219: main is red on test_toy_shot_pack.py and test_fe_move.py (coordinator 12-19)

The background full suite (12-19 13:16, `run2_state/MAIN_RED.md`) finds two slow test files failing on main, both
left out by the quick merge runs. Two independent causes, both from LIMB-TWIN. Fix the code and the data, not the
tests (one exception, part 2c, only with Gabriel's word).

## 1. `px2_twin/twin/test_toy_shot_pack.py::test_every_peak_and_its_time_exactly_as_stored`

**Failure (line 132):** column `Ts_N` at t = 7.930 ms replays as 1533.29 while the sim's peak is 1533.2855
(`pytest.approx(v, rel=1e-6)` for a peak on a record).

**Cause:** since TOY-SHOT-REF (c7afc54f), `_peak_knots` (`px2_twin/twin/toy_shot_pack.py`) adds a peak as a knot only
when it falls between records; a peak that sits exactly on a 10 us record is "a record already" and is stored through
`_build_series` at the column's quantisation (`decimals_for(tol)`, 0.01 N for `Ts_N`). The test's own comment says a
peak on a record is stored at 7 digits. LIMB-TWIN (50652c0a) moved the 154 gr `Ts_N` peak onto a record (7.930 ms), so
the 0.01 N rounding (rel 3e-6) now shows.

**Fix, code only:** in `_build_series`, at every stored index that is an on-record peak (the same peaks `_peak_knots`
skips: Tp, Ts, pin, clamp, cam, Ts min, stop and stroke peaks), write the sim's unrounded peak value (at least 7
significant digits) instead of the quantised record. An emulation of this by an earlier coordinator agent made all 8
tests of the file pass. Check that `choose_samples`' tolerance loop and the manifest's `replay_error` still hold, and
that "nothing replays above the run peaks" still holds. **Never change the test.**

**Also, propose only:** a cold `p2_sized` build in this file's module fixtures (`SERVICE.warm("p2_sized")`, then
`run_setting` at 154 gr) took 1725 s, over the 15-min per-file test timeout. Measure it (cold and warm), name where the
time goes, and propose a remedy (for example a prebuilt or warm build cache the suite reuses) in the handoff. Change
**no** timeout, time budget or test marker: those are Gabriel's.

## 2. `tests/test_fe_move.py::test_real_midplate_moving_export_shared_urls_and_check_file`

**Failure (line 368):** `governing_peak.fe_vm_MPa` pinned at 121.27 is now 135.78. LIMB-TWIN (475294a0) re-solved
MidPlateV2 on the 12-17 plates (fe_key 37470a4b, `data/fe_fields/SliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075.json`
and its Mirror). Allowable 455 MPa (7075-T6 Sy): u 0.2665 before, 0.2984 now (simulated).

### 2a. Real twin bug, the priority: the twin no longer shows the FE peak
The field now reads `twin_vm_MPa` 101.48 (u 0.223), 25 % under the FE's 135.78. Its own check says
`peak_within_one_element: false`, `peak_value_within_5pct: false`, `peak_projected_to_vertex: false`,
`nearest_vertex_to_fe_peak_mm` 0.131, `element_size_at_peak_mm` 0.077, `peak_gap_mm` 0.124. On the 12-14 plates the
same check passed: nearest vertex 0.051 mm within the 0.093 mm element, lifted 87.26 -> 121.27
(`peak_vertex_lifted_from_MPa`). In `tools/fe/twin.py` `map_to_twin`, the `"fe_node"` lift only runs when
`dv_min <= min(1.0, h_peak)`. The finer 12-17 corner mesh (0.077 mm) puts the nearest twin vertex 0.131 mm away, so
nothing is lifted, and the highest local vertex (0.255 mm away) becomes the twin peak.

Make the twin show the FE peak at the corner again, honestly: the vertex the twin shows as the peak must be at the FE
peak (within one FE element), with the FE peak's value within 5 %. Find the cleanest way that keeps both checks exactly
as they are. One option is a twin or display-mesh vertex at the FE peak node. First check which mesh the viewer
colours for this moving field (GLB vertices or display mesh `dmesh_*`, FE surface nodes) and whether the peak is there.
**Never loosen** `peak_within_one_element`, the 5 % check, their tolerances or the lift's distance rule to get a pass.
Keep the rest of the field, the other 90 fields and the twin look (locked since 12-09) unchanged. Fix both plates
(Mirror too). If it cannot be done honestly: `needs_human` with the numbers and one picture.

### 2b. Stale check data
`data/fe_fields/SliderBody_MidPlateV2/_check/moving_5samples.*` still has 58,838 vertices (the 12-14 display mesh);
the moving field now has 61,450. Regenerate with `python -m px2_twin.twin.checks.fe_move_check_data`, then check the
test's live_u comparison and that `export_all` writes nothing on a second call (the test's mini-manifest step and
`tests/test_fe_export.py`).

### 2c. Pinned numbers: only with Gabriel's word
The test pins `fe_vm_MPa` 121.27, `twin_vm_MPa` 121.27 and `twin_u` 0.2665. Changing them to the new values (FE
135.78, and the twin values after 2a) is a pinned-stress test edit, which is Gabriel's call. Change them **only once the
coordinator writes Gabriel's approval into this task (unblock note)**. Order: do 2a and 2b first, then park
`needs_human` with the old -> new values for the three pins, the check values before/after the fix, and the picture
`docs/cards/MAINRED-1219_midplate.png` (the coordinator's chart is at
`C:\PX2work\run2_state\cards\MAINRED-1219_midplate.png`: copy it, and add your after-fix twin value if you like). After
the approval, change only those three numbers and their comment (cite the 12-17 re-solve 37470a4b and Gabriel's words).

## Tests
Run these one file at a time: `px2_twin/twin/test_toy_shot_pack.py` (slow, see the cold-build note), `tests/test_fe_move.py`,
`tests/test_fe_export.py`, `tools/fe/test_fe.py` (map_to_twin lift tests on MidPlateV2). Before you park for 2c,
`test_fe_move.py` may still fail only on the three pins.

## Handoff
`docs/handoffs/MAINRED-1219.md`: one plain line first per failure (cause, fix), the peak check before/after on both
plates, the cold-build timing and the proposal, and `## Decisions`.

## Coordinator note 1 (12-19)
The earlier diagnosis found that the Mirror plate fails the same peak-lift way as MidPlateV2: nearest twin vertex 0.131 mm from the FE peak, lift window one element = 0.077 mm. The fix in 2a must cover both plates, and still never loosen the check.

## Coordinator note 2 (12-19 ~14:40)
Gabriel approved the 2c pin update, choosing "Yes, update it (Recommended)" to: "Are you okay for updating the stored check value of the mid-plate corner stress from 121 to 136 MPa, so the check follows your 12-17 plates? (Simulated FE; still 0.30 of the 455 MPa limit for 7075-T6, was 0.27.)" So the builder updates `tests/test_fe_move.py`'s pinned `fe_vm_MPa` 121.27 -> the re-solved value (135.78), and `twin_vm_MPa` / `twin_u` to the values the FIXED twin peak lift gives (they should land at or near the FE peak). If `twin_vm_MPa` stays more than one element's worth below `fe_vm_MPa`, park instead. No parking is needed for this approval itself. Recorded in `run2/lock/5_test_edits.md` (12-19 ~14:40).
