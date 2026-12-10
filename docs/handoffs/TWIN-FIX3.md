# TWIN-FIX3: three twin mismatches (Gabriel 12-10)

**Margins under 1.0, read first.**
- Carriage head-spacer joint (CAR-W's M2.5 at 0.57 N m), held closed at the E 40 rear stop. With the right side load
  on the current build, the margin is **1.076 if assembled oiled** (least preload 1123 N against 1044 N needed). It is
  **0.958 if assembled dry** (1000 N), so the joint's front edge would just open. CAR-W said 1.03 oiled and 0.91 dry.
- At **600 N on the hooks** (the overload case) the joint opens: **0.70**, CAR-W's number, unchanged here.
- No CAD or screw change (Gabriel's call). The joint stays within CAR-W's accepted screw and bearing limits when open.

Frame B, mm, N, E 35 unless said; E 40 = × 40/35 (assumed). Forces and strains are `simulated` (twin sims on assumed
inputs). Seat geometry is from CAD (CAR-W). Friction and the preload band are `assumed`. Numbers come from
`docs/carriage/TWIN-FIX3/seat_and_side_load.py`. Its outputs are `pick.json` (p2_pick), `before.json` (p2_sized with
the old seat) and `after.json` (p2_sized with the tooth seat).

## Plain summary (for Gabriel)
1. **The twin opens on `p2_sized`**, the build with the sized strings. This covers the front page, the classic
   workstation, the 2D app's 3D button and the API's default. `p2_pick` stays in the Build selector. Until now,
   choosing p2_sized loaded the old 11-15 mesh. It now uses the same final CAD mesh as p2_pick, so the picture is
   unchanged.
2. **While cocking, the string now turns on the carriage's tooth** (|y| 4.4, R1.5 round), as drawn in CAR-W. Before,
   the sims had it turning at the old plate edge (|y| 10). On p2_sized this lowers the rear-stop force by 7.6 %, the
   hand force peak by 7.5 % and the cocking strain peak from 0.805 % to 0.782 %.
3. **The 197.5 N side load was wrong twice over.** It used the old |y| 10 seat. It also paired the rear-stop force
   with the string tension of a less-drawn point. On the current build the right value is **135.7 N** per side at
   E 40, against CAR-W's 142.9 N. The joint margin is 1.076 oiled and 0.958 dry (above).

## 1. Front page and default API build: p2_pick → p2_sized

### Every place that relied on the default, and what was done
| place | before | what I did |
|---|---|---|
| `px2_twin/twin/service.py` `DEFAULT_BUILD` | `"p2_pick"` | imported from the new light module `px2_twin/twin/defaults.py` (`"p2_sized"`), so there is one source |
| `px2_twin/api/server.py` `/` redirect, `TimelineRequest`, `FEScaleRequest`, `run_info`, `latch_geometry`, `mechanism_geometry` defaults, start-up warm | `p2_pick` literals | all use `DEFAULT_BUILD` (module-level import of `defaults`; the service import stays lazy) |
| `px2_twin/twin/build.py` `run_build()` default and the CLI default | `p2_pick` | `DEFAULT_BUILD` (no caller uses the bare default; every script names its build) |
| `px2_twin/web/3d/ws_v/a/index.html` (front page) and `ws.html`: `?build` when absent; the front page's Presentation / Trigger / Shot / 4:5 / Record / Classic links | `p2_pick` | `p2_sized` |
| `viewer.js` `BUILD` fallback, Build selector fallback list and "(default)" label; `ws/workstation.js` fallback | `p2_pick` | `p2_sized`. The selector label comes from `/api/twin/builds` `default`, so it now marks p2_sized "(default)" and still lists p2_pick |
| `px2_twin/web/view_switch.js` `TWIN_BUILD` (the 2D app's 3D button) | `p2_pick` | `p2_sized` |
| **Mesh**: `web/3d/meshes/index.json` `builds` | only `p2_pick → px2_2026-12-07_final`. p2_sized fell back to `default` px2_2026-11-15 (old CAD) | added `p2_sized → px2_2026-12-07_final`. Same glb, so same look, same FE fields and the same mesh hash |
| **FE fields keyed to a build** (`twin/fe_fields.active_mesh_info`) | fallback `p2_pick` | fallback `DEFAULT_BUILD`. Both builds map to the same mesh set, so the fields found (matched by glb SHA-256) are identical |
| **FE export** `tools/fe/twin.py mesh_set_info` (default: p2_pick's mesh set) | p2_pick | **left as is**: same mesh set id and hash for both builds. Changing it would only touch Winder-side tooling for no difference |
| **Warm / build caches**: `px2_twin/web/3d/conftest.py` `wait_build("p2_pick")` | waits for p2_pick | waits for `DEFAULT_BUILD` (what the server warms at start), then p2_pick (what the browser tests open by name) |
| **Perf baselines** (`test_perf.py`, `docs/handoffs/perf_baseline.json`, `checks/perf_real.py`) | URLs name `build=p2_pick` explicitly | **unchanged**: they never used the default, so the warm build and every baseline and threshold are untouched. Nothing reproduced, nothing loosened |
| **Drift** (`core/drift.py`, `tools/drift`) | does not read the default build (only CAD snapshots and named builds) | nothing to do. `test_drift.py` run |
| **Dashboard** (the coordinator's 8765 dashboard, `run2/`) | does not read the twin's default | nothing to do (and `run2/` is read-only) |
| `run_info`, `latch_geometry`, `mechanism_geometry` | default p2_pick | default p2_sized. p2_sized has the same latch spec, lever profile and plates (STR-MODEL changed only strings), so the geometry answers are the same apart from the string seat |
| tests checking "the default" | p2_pick | `tests/test_api.py` (redirect), `tests/test_twin_api.py` (`builds()['default']`), `test_ws_v_a.py` (page default), `test_twin11.py` (3D button). Tests that open p2_pick on purpose keep it |
| tests posting to `/api/twin/timeline` without a build (rework after merge) | answered on warmed p2_pick | `tests/test_twin_api.py` and `tests/test_twin_consistency.py` `_post` now name `build="p2_pick"` (their warmed reference, compared to `run_build('p2_pick')`); the 202-while-warming check expects `DEFAULT_BUILD`; the disk-hit check calls `timeline(build="p2_pick", ...)`. No assertion or threshold changed |
| docs | — | `web/3d/README.md` default lines |

Look: layout, panels, colours and controls are unchanged. No option was added and the default view is the tag's look.
The front page now draws p2_sized on the same final mesh, so only the numbers change.

### Front-page headline numbers, before and after
The page's five headline numbers. Values come from run_build on each build: shot energy (shot_dynamics `E_shot_J`),
bolt speed (the 250 gr row, the page's first shot at the build's EA), checks (run_build's list) and measured
(`twin.measured`). The "simulations" count is the engine's sim list, the same for every build.

| headline | before (p2_pick) | after (p2_sized, tooth seat) |
|---|---|---|
| shot energy | 15.07 J | **14.39 J** |
| bolt speed, 250 gr | 41.2 m/s | **39.9 m/s** |
| checks passed | 48/54, 6 warn, 0 fail | **47/54, 6 warn, 1 fail** |
| simulations coupled | unchanged | unchanged |
| measured | 3 (limb E, first damage, string datasheet) | 3 (same) |

The **1 fail** is p2_sized's known `latch_contact` R14 "solver step vs half step". STR-MODEL decision 7 recorded it as
a bisection-bracket artefact: sear break 3.780° at both step sizes, every other quantity equal. It was reported, not
fixed, because changing the check's nesting tolerance would redefine a check. It was there before this task. Opening
on p2_sized just puts it on the front page.

Other STR-MODEL headline numbers (established): full-draw nut force 331.1 → 317.6 N, stored 15.108 → 14.554 J,
154 gr 50.32 → 48.47 m/s.

## 2. Carriage string seat: |y| 10 → the CAR-W tooth

Where the sims place it: `px2_twin/core/string_seat.seat("sliders")` feeds draw_force's `hook_points` and
`overtravel_points` as (kink_y, kink_r). Through them it feeds carriage_statics (rear-stop force, hand force, cocking
strain). The build definition already had a hook for a redesigned carriage: `string_seat.sliders_edge_y_B` /
`sliders_edge_r_mm` (`twin/build.py string_seats`). The tooth, from the repo's CAR-W data
(`docs/cad/CAR-W_design.md` section 3, `car_w_study.py D`; TWIN-SNAP read the same on mesh px2_2026-12-07_final):
- tooth |y| 3.90–5.90;
- the cord turns round a vertical R1.5, centre |y| 4.40, tangent to the outer face 5.90.

In `data/twin/builds/p2_sized.json` that is `sliders_edge_y_B 5.9`, `sliders_edge_r_mm 1.5`. With the served offset
1.336 the kink becomes **(4.40, 2.836)** instead of (10.0, 1.336). This is the same construction as the nut's R0.5
roll-out, so no "equivalent kink" is needed. CAR-W's 5.05 was the equivalent for the old fixed-R1.5 construction.

On p2_sized:
| quantity | before (|y| 10 edge) | after (tooth) | limit / margin after |
|---|---|---|---|
| rear-stop force on the carriage, E 35 | 370.4 N | **342.4 N** (−7.6 %) | — |
| same, E 40 | 423.4 N | **391.3 N** | 600 N on the hooks is not a wall for the carriage (DESIGN_LOCK 2); 600/391.3 = 1.53 (was 1.42) |
| string Tp at the rear stop (draw_force rear-stop point) | 194.8 N | **182.8 N** | — |
| hand force at the rear stop, E 35 | 51.4 N | **47.5 N** | — |
| hand force peak over the whole cocking (hook-held), E 35 / E 40 | 88.2 / 100.8 N | **81.6 / 93.3 N** | 120 N: margin 1.29 (was 1.19) |
| hand force peak over the over-travel, E 35 | 58.6 N | **54.2 N** | — |
| cocking limb strain, full draw → rear stop, bending / total | 0.798 / 0.805 % | **0.775 / 0.782 %** | TWIN-CHK still WARN (> 0.77, below 1.5 FAIL); below the 0.81 % Gabriel accepted (DESIGN_LOCK 2) |
| full-draw (latched, on the nut) strain, stored energy, shot | 0.749 %, 14.554 J | unchanged | 0.77 %: margin unchanged |
| hand force brace → full draw on the 517 N curve | 79.1 N | unchanged (nut seat) | — |

Check against the spec's reference: on the old build, moving the hook band 8.1 → 10.0 mm raised the rear-stop force
572.9 → 600.8 N (+4.9 % for +1.9 mm). Here 10.0 → 4.4 lowers it by 7.6 %: same direction, similar rate. The strain
0.782 % matches CAR-W's "0.781 % with CAR-W's carriage" (DESIGN_LOCK 2) on the other build.

**p2_pick is unchanged and byte-identical** (definition untouched): rear stop 387.4 N, strain 0.812 % bending, stored
15.108 J. These reproduce STR-SEAT's and STR-MODEL's established values.

## 3. Carriage side load: twin 197.5 N vs CAR-W 142.9 N

Both use one formula per side. The cord between the two seats pulls the seat inward with Tp. The leg to the cam pulls
it forward with Tp·ux and outward with Tp·uy. So Fx = Tp·ux and Fy = Tp(1 − uy). They differ in the seat and in where
ux comes from.

| derivation | build, seat | Tp (E 35) | ux / uy | Fx / Fy per side, E 40 | preload needed | margin oiled (1123 N) / dry (1000 N) |
|---|---|---|---|---|---|---|
| **twin (FE-COCK `fe_cock.get_governing_loads`)**: F from carriage_statics' rear stop (387.4 N), Tp from `sorted(overtravel, key=string_x)[-1]`, which is the **least** drawn over-travel point, so ux = F/(2Tp) | p2_pick, \|y\| 10 | 195.0 | 0.9935 / 0.114 | **221.4 / 197.5** (reproduced) | 1331 N | 0.84 / 0.75 |
| same formula, Tp and ux at draw_force's **rear-stop** point (consistent) | p2_pick, \|y\| 10 | 203.0 | 0.954 / 0.300 | 221.4 / 162.5 | 1212 N | 0.93 / 0.83 |
| **CAR-W (`car_w_study.py`)**: draw_force's leg at the rear stop, twin-equivalent kink 5.05 | p2_pick, tooth (equivalent) | 190.3 | 0.939 / 0.343 | **204.3 / 142.9** | 1094 N | 1.03 / 0.91 |
| FE-COCK's pick | p2_sized, \|y\| 10 | 187.4 | 0.988 / 0.153 | 211.7 / 181.4 | 1248 N | 0.90 / 0.80 |
| consistent | p2_sized, \|y\| 10 | 194.8 | 0.951 / 0.310 | 211.7 / 153.7 | 1153 N | 0.97 / 0.87 |
| FE-COCK's pick | p2_sized, tooth | 176.2 | 0.972 / 0.237 | 195.6 / 153.7 | 1106 N | 1.02 / 0.90 |
| **right for the current build**: consistent, rear-stop point | **p2_sized, tooth (4.40, 2.836)** | 182.8 | 0.937 / 0.351 | **195.6 / 135.7** | **1044 N** | **1.076 / 0.958** |

**Which is right:** CAR-W's derivation, on the build's own seat. The twin's 197.5 N has two errors.
- It was solved on the pre-CAR-W seat (|y| 10). On the tooth the legs leave further inboard, so uy is larger and Fy
  smaller.
- It pairs the rear-stop force with the tension at a less-drawn over-travel point. The 8 N lower Tp pushes ux to
  0.9935, which almost zeroes uy and inflates Fy by 35 N.

The joint check is CAR-W's own `spacer_joint.preload_no_gap`. It uses the stored contact section: A 22.66 mm², xc
5.619, I 76.6 mm⁴, front x 9.25, screw x 6.0, seat x 0.215, lever 3.90. It reproduces CAR-W's 1094 N to 0.5 N. The
check is linear: needed = 2.973·Fx + 3.409·Fy.

Sensitivity (rule 2):
- Fy is worth 3.4 N of preload per N. The derivation choice alone moves the margin 1.016 ↔ 1.076, so it matters.
- The seat x is unchanged. The tooth's channel wall is CAD-11's channel (`string_model` carriage hx shift kept), so
  draw_force's across line sits at the cord centre against it. That is within the 0.16 mm CAR-W's no-sliding seat
  raises it, which is negligible against the seat-y effect.

The 600 N overload case is CAR-W's (Fx 300, Fy 209.8 → 1606 N, margin 0.70). It is not re-derived here; it is a hook
force cap, not a build state.

## Decisions
1. **One light module `px2_twin/twin/defaults.py` holds `DEFAULT_BUILD = "p2_sized"`.** Service, API, build and
   fe_fields import it. Alternatives: edit each literal (several sources of truth) or import the service in the API at
   module load (it starts a service object; the API kept that import lazy on purpose).
2. **p2_sized mapped to the 12-07_final mesh set.** Without it the default view would load the 11-15 CAD and change
   the look. It is the CAD p2_sized's strings were modelled on (STR-MODEL-CAD).
3. **Browser-test harness waits for both builds** (the server's default, then the p2_pick the pages open). Pinned perf
   and self-test URLs stay on p2_pick, so no baseline changed. Alternative: move every browser test to p2_sized. That
   would change the perf test's warm build, which the spec forbids editing by hand.
4. **Item 2 applied to p2_sized only, through the definition's existing `sliders_edge_*` hook.** p2_pick stays the
   byte-identical comparison row: Run 1's and Run 2's FE loads quote it (FE-COCK, FE-HANDLE, MID-BR, CAR-W). The
   global `string_seat.seat("sliders")` was not changed. Changing it would move p2_pick and every study keyed to it.
5. **The drawn string (cycle_adapters / cycle_smooth seat channel) still uses the global |y| 10 seat.** TWIN-SNAP
   found it draws in air without entering a part. Moving it is a drawing change, outside the three items, and would
   invalidate the smooth-answer reference. It is listed as an idea.
6. **FE-COCK's PlateSliderV3 field is not re-solved, and its manifest text ("Fy 197.5") is left as solved.** It
   scales live by hook_N against 442.8 N. On p2_sized's tooth seat the rear stop is 391.3 N at E 40, so the field
   shows 0.88 of the solved load, and the solved Fy/Fx was a bound. No resize, no Winder queue for a conservative
   field. `fe_cock.py`'s pick is recorded here, not patched, so the script still matches its solved field.
7. **The joint margin is judged with the consistent derivation on the current build (1.076 oiled).** FE-COCK's pick
   gives 1.016 on the same seat, so both are ≥ 1.0 oiled. Dry assembly is < 1.0 either way (0.90–0.96), as CAR-W
   already found (0.91). No CAD or screw change (spec).

## Tests run
- `python -m pytest tests/test_line_endings.py tests/test_drift.py tests/test_cycle_contract.py px2_twin/sims/carriage_statics/test_sim.py tests/test_api.py`: 167 passed, 1 skipped (exit 0)
- `python -m pytest tests/test_twin_ui.py tests/test_twin_api.py::test_builds_lists_the_definitions_with_notes`: 6 passed
- `python -m pytest px2_twin/web/3d/test_twin11.py::test_3d_button_opens_the_twin_build_by_default` + the three static
  `test_ws_v_a.py` tests + `tests/test_fe_export.py`: 100 passed
- Not run: the browser self-tests (`twin_server` fixture). They open p2_pick by name; the merge suite runs them.
- Rework (merge failures, 6 tests that posted without a build and got 202 for cold p2_sized): `python -m pytest tests/test_twin_api.py tests/test_twin_consistency.py::test_effort_is_opt_in_and_changes_nothing_else`: all pass except one wall-clock miss (cached 1.12 s vs 1.0 s on a loaded PC); that test re-run alone passed (cached 0.16 s). Targeted set re-run: 99 passed, 1 skipped
