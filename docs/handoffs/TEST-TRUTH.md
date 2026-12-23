# TEST-TRUTH: the three checks that could not fail now fail when the thing breaks; the string-clearance check was capped, and its old claim is false

## Result (session 2, 2026-12-22)
Status: ready.
- **`test_toy_latch.py`, static test:** latch.js may not contain `trigger.js` or `released`, in code or in a string (comments are stripped first).
- **`test_toy_latch.py`, Play test:** after `reset('cocked')` the whole Play strip must read the same as after cocking by hand, except the physics ms/frame (device timing).
- **`test_twin1b.py`, stow floor:** status PASS and margin above 0.
- Each check passes on today's code and failed under a deliberate fault (table below); every fault is restored.
- **`string_clearance.py`:** the cap was total. No GLB node is watertight as stored (0 of 214 on 12-04, 0 of 237 on 12-21), so "centre inside" was always false and no depth could exceed the string radius.
- **TWIN-UI2.1's "no contact deeper than 1.000 mm" was that cap.** On its mesh at its 2.0 mm string the deepest contact is **2.21 mm**, and drawn centrelines do lie inside parts (simulated geometry, today's p2_pick payload, not the 12-04 one).
- **On the current build** (p2_sized, mesh 12-21) the drawn string and cable go into parts by up to 2.33 mm. Not fixed here (spec step 4); see "Real contacts".
- On the merged tree, all passed: `test_toy_latch.py` 2, `test_twin1b.py` 6, `test_line_endings.py` 4, `test_string_clearance.py` 6, `test_twin_motion_check.py` 14, DRYFIRE-RING's string test 1.
- **Merge with main (rework 2):** DRYFIRE-RING had un-capped the same check. Kept: this task's depth rule (unknown on an
  open mesh, hidden CAD bolt left out) and DRYFIRE-RING's `mesh_closed` output; its `closed()` duplicated `closed_mesh()` and is gone.
  Its own test (BoltGuide front cradle, 1.34 mm, simulated path) passes on the merged file.
- Check first: `worst_depth` / `distance_winding` in `string_clearance.py`, and the strip comparison in `test_toy_latch.py`.

## Mutations
| Check | Fault put in | What the test said |
|---|---|---|
| latch.js purity | `export const RELEASED = "released";` added to latch.js | `AssertionError: latch.js uses released` |
| same, second word | `export const DYN = "./trigger.js";` added | `AssertionError: latch.js uses trigger.js` |
| strip after `reset('cocked')` | holder chip left at `string: hooks` in mode.js `doReset` | `- Play string: hooks lever 7.0°` against `+ Play string: nut lever 7.0°` |
| stow floor | `arc_centre_x_B=None` in the rule-box run (TWIN-1's old fault) | `-2.4 == -2.4 and 'FAIL' == 'PASS'`, value -7.71 |

The new margin line of the stow check was not reached by its fault: the status line before it fails first.

## Clearance depths, old and new (mm, simulated geometry; worst segment, left or right)
| Contact | Mesh 12-04, 2.0 mm string: old | new | p2_pick, mesh 12-14: old | new | p2_sized, mesh 12-21: new |
|---|---|---|---|---|---|
| Cable in the M6x16 knob screw | 0.989 | **2.21** | none | none | **2.33** |
| String in PlateSliderV3 / _M, pull-away | 0.997 | **1.95** | 0.936 | **1.94** | **1.94** |
| Cable in CableKnob | 1.000 | **1.38** | none | none | **1.50** |
| String in BoltGuide | 0.999 | **1.15** | none | none | none |
| Cable in LeftCam, after the shot | 0.187 | 0.187 | 0.299 | 0.299 | **1.20** |

The last three columns use the diameters of `data/string_spec.json` (string 1.895 mm, cable 2.243 mm). 241 samples each.
The old script was run with its winding-number step removed: its result was thrown away for every part, so the output is the same.

## Real contacts (for the coordinator, not fixed)
On p2_sized / mesh 12-21, drawn centreline inside the part:
- cable in the knob screw and CableKnob, every phase, near x -187, y ±41, z 21.29;
- string in both slider plates during pull-away, near x -181, y ±4.9, z 24.8;
- cable in LeftCam after the shot, near x -78, y 136.

TWIN-UI2 blamed contact-line paths for the first two and a held cable shape for the third. I did not re-check those
causes, nor whether real parts touch: this compares the drawn path with the CAD.

## Other `or True` / `assert True` (listed, not fixed)
- `data/cad_exports/tools/build_cad11.py:432`: `fc[0] == "cone" or True` inside a CAD build check, so its cone condition cannot fail.
- `assert True` appears only as text of dummy test files: `run2/selftest.py`, `tests/test_node_cache.py:157`, `tests/test_validation.py:117`.

## Decisions
- 2026-12-22 Decided: compare the whole strip minus the ms/frame chip; alternative: only up to "bolt", as the old line did; why: the rest is equal too, so the wider check costs nothing.
- 2026-12-22 Decided: parts still open at a few edges after merging (16 of 214, among them both cams) use the winding number where it is within 0.05 of a whole number, else `centre_inside` is null; alternative: merge only; why: merging alone keeps the cap on the cams and, from 12-14, the slider plates. On 150 sampled points per open part (12-04, 12-14) it was whole to 0.0001.
- 2026-12-22 Decided: the winding number is carried along points far from any face; why: one run did not finish in 10 min before, about 2 min on 4 processes now. Tested against the direct computation.
- 2026-12-22 Decided: the CAD's own bolt is left out of the clearance check, as the viewer hides it; why: it gave false contacts of 3.27 mm (p2_pick, mesh 12-14), left out of the table above.
- 2026-12-22 Decided: for the last two browser runs (one mutated, one clean) `test_twin1b.py` was put back to main's text; why: the build key hashes test files too, so the edit makes every Play pack bake again, and a first run timed out waiting for the build.
- 2026-12-22 Decided: on the merge, a mesh too open to tell inside from outside stays "unknown" (`centre_inside` null) instead of main's plain winding > 0.5; why: it does not claim an answer the mesh cannot give; closed parts read the same.

## Next steps
None for this task. A server killed mid-build leaves an empty `.claim` in `run2_state/twin_build_cache`, and every later server
waits 300 s on it ("p2_sized did not warm" on 12-22): `claim_or_wait` (`px2_twin/core/node_cache.py`) never checks whether the owner is alive.
