# CAD-SYNC2 handoff: the cad_sync refusal backlog, classified (phase 1), and the mesh set (phase 2)

**Status (session 4, 12-12 12:54): phase 2 built and checked; ends at `needs_human` on one point.** The mesh set
`px2_2026-12-12` (guard PASS on `data/cad_sync/records/2026-12-12_sync2.json`), its part map, cam and slider outlines
are committed, and the twin is checked by numbers below. The twin's **default** (`builds.p2_pick` in
`px2_twin/web/3d/meshes/index.json`) is left on `px2_2026-12-07_final`: on the new CAD the FE stress fields of the
parts whose shape changed (relieved midarms, R300 limb retainers, release block) no longer pass their own field check,
and `tests/test_fe_export.py` pins the default to `px2_2026-12-07_final` (a test this task may not edit). See
"Session 4" and the decision card. This task did not write `data/cad_sync/reference.json`. No SolidWorks document
was opened or saved: the CAD file list (168 files, sha256 `aaf66470...`) is identical to the sync2 read's.

## Session 4 (12-12, 12:54): phase 2

`git merge main` first (PERF-FE3 on it). SolidWorks: running, 0 documents open (sw_ping), so nothing of Gabriel's
was at risk; this session never used it.

### Mesh set and part map
- `python -m tools.cad_sync cosmetic --record data/cad_sync/records/2026-12-12_sync2.json`: guard **PASS** (113 parts
  read, 114 in the reference: `BoltSpring` left the CAD); mesh set `px2_2026-12-12`, 232 parts, 280 457 faces, frame
  check PASS 0.0003 mm; part map 232/232 nodes, residuals as on 12-07_final (lever 0.0033, nut 0.2983, sear 0.0237,
  cams 0.0003, limb tips 0.06 mm; trigger 1.552 mm, animated false, as before, TWIN-13). Its own viewer check timed
  out (`p2_pick did not warm` in 600 s on a loaded PC); rerun with one server, see "Viewer".
- `python -m tools.twin_cushions --mesh px2_2026-12-12 --build p2_pick`: TWIN-COCK's three cushion parts (the
  cad_sync map step does not run it). Every rigid part's nodes and `cad_pose` equal 12-07_final's to 0.0002 mm / 0.0002 deg.
- `checks/cam_outline.py`, `checks/slider_outlines.py --mesh px2_2026-12-12` (as TWIN-EXP2 did for 12-07_final):
  rear slot 6.2 mm, front bore 2.988, rear bore 4.981 (unchanged); the rear cushion's position along its pin moved
  0.034 mm (re-tessellation).
- New nodes: `Bolt_B250_B250#1`, `BoltFletch#1` (BOLT-VANES' bolt, now in the CAD). Removed: none.

### The twin by numbers (`docs/cad/CAD-SYNC2/phase2_mesh_checks.py`, measured on the GLB)
| check | old set 12-07_final | new set 12-12 | CAD read (sync2) |
|---|---|---|---|
| left / right cam plane tilt | 0.029 / 0.047 deg | 0.029 / 0.047 deg | the 9.66 deg roll was Preload only (CAD-GAB3); the twin's mesh is the Load pose: not tilted |
| CableKnob centres | (-190.4962, +38.4992 / -38.5992, 20.0002) | same, moved 0.0000 mm | CAD-STR Path_EyeKnob (-190.496, +38.499 / -38.599) |
| cable loop at the knob | - | r 6.000-8.958 mm (centre 7.479), z 18.53-21.47 (centre 20.00) | CAD-STR groove centreline r 7.479, z 20.0: **in the groove** |
| midarm reliefs PlateMidarmV2 / _M | 8110.5 / 7919.0 mm3 | 7762.9 / 7566.4 (-347.6 / -352.6) | 7775.0 / 7575.7 (mesh -0.16 / -0.12 %) |
| handle crank relief HandleLeft / Right | 62832.7 / 60806.1 mm3 | 62557.8 / 60537.8 (-274.9 / -268.4) | CAD-GAB3 -274.3 / -267.8 |
| 3x27 dowel trimmed | 235.8 mm3 | 189.0 | 190.9 |
| R300 limb retainers Top / Bottom | 3640.9 / 4075.7 mm3 | 4267.5 / 4702.7 (+627) | 4259.9 / 4697.7 |
| Tensioner (Gabriel's 11:13 root) | 15551.6 mm3 | 15597.5 (+46) | 15594.1 |
| release block | class aluminium (name rule), look **tool steel** | class aluminium, look **7075** (`looks.js`) | 7075-T6 (SN), 39.48 mm3 (mesh 39.28) |
| bolt + fletch | not in the mesh | 3455.0 + 556.6 mm3, hidden (shot.js draws them) | 3487.9 Ti-6Al-4V + 556.1 PLA |

- `parts.json` has no alloy, only name-rule classes: the release block is `aluminium` (it was already, by the
  `Trigger` rule); the 7075 shows in the realistic look, where `looks.js` had kept `TriggerReleaseBlock` on tool
  steel. Changed to `al7075`.
- The bolt and fletch had no class (magenta, and `test_va_look` forbids that): realistic keys `ti64` (new, display
  choice) and `pla`. They are static CAD bodies at the rest pose, while `shot.js` already draws the same bolt, nock
  groove and vanes from the bolt sim and moves it; `animate.js hideCadBolt()` keeps the CAD copies hidden, so the
  twin looks as it did.

### Viewer (`scratch/viewer2.py`: one app server, p2_pick warmed in 2390 s on a saturated PC)
- Anim self-test `index.html?build=p2_pick&mesh=px2_2026-12-12&selftest=anim`: **pass true**, mesh_id
  `px2_2026-12-12`, 232 parts loaded, 0 missing, badge "geometry: CAD of 2026-12-12 ... matches this build",
  simulated full-draw axle vs CAD axle 0.296 mm (limit 1.0). It runs the edited `animate.js` / `looks.js`.
- `swivel_rule_px2_2026-12-12.json` (`checks/swivel_clearance.py`): rear stop -87.0 deg against TopHandle, clash onset
  -138.55 deg, as on 12-07_final; the 248 lever angles both tables share give the same swivel angle (0.0 deg
  difference); 18 more rows (lever -7.5 to -16.5 deg) come from today's p2_pick timeline.
- TWIN-FIX4 (knob cable and string ends from CAD-STR): the knobs did not move (0.0000 mm) and the CAD cable loop sits
  on CAD-STR's groove (table above), so it holds. PERF-FE3 (back-face cull on closed FE meshes): the FE layer of
  the default view is unchanged (default on 12-07_final); on the new set it holds only after the FE refit.

Tests: `tests/test_line_endings.py tests/test_cad_sync.py tests/test_twin_partmap.py tests/test_drift.py
tests/test_drift_classification.py` 187 passed, 0 failed; `px2_twin/web/3d/ws_v/a/test_va_look.py -k "not dark_cue"`
3 passed (the browser test was stopped: it waits for the same 40-min warm-up). The 12-12 parts all get a realistic
key (none magenta; block al7075, bolt ti64, fletch pla).

### FE fields on the new set (`docs/cad/CAD-SYNC2/fe_remap_probe.py`, result `fe_remap_1212.json`)
All 67 registered studies map onto `px2_2026-12-12` from the FE cache (no solve, into `scratch/`, nothing written in
`data/fe_fields/`). Fields that would be wrong on the new CAD (simulated on the old shape):
- **5 limb retainers** (Top x3, Bottom x2): the FE solid is the pre-R300 crown; twin vertices up to 6.3 mm from it
  (0.03 mm on 12-07_final); Top_2/Top_3 fail the peak-value check (> 5 %).
- **PlateMidarmV2 / _M** (FE-COCK rear stop): the relieved outline; part max 130.8 -> 103.8 MPa on the twin,
  `_M` flagged `cad_glb_mismatch` (1.55 mm), `PlateMidarmV2` fails the peak-value check.
- **TriggerReleaseBlock** (FE-TRIG L2): fails the peak-value check (117.6 -> 105.2 MPa on the twin mesh).
- Tensioner: still within the tests' 0.5 mm (0.446 mm max) on the TENS-ROOT2 field; the 11:13 FE (margin 1.07) is
  not a registered field.
`tools/fe/test_fe.py` would fail on these, and `tests/test_fe_export.py::test_default_mesh_set_is_the_final_cad`
pins `px2_2026-12-07_final`. So flipping `p2_pick` now breaks the merge suite in tests this task may not change.

## Session 3 (12-12, 11:14): Gabriel's Tensioner, re-validated

### Fresh read `2026-12-12_sync2` (after `git merge main`, TWIN-FIX4 on it)

`python -m tools.cad_sync cosmetic --no-mesh --tag sync2` -> `data/cad_sync/records/2026-12-12_sync2.json`
(STEP copy `OneDrive/PX2/STEP/PX2_2026-12-12_b.STEP`, rebuild OK with only the known `A. Riser-1` warning, CAD
identical). The only SolidWorks file saved since the morning read is `Components/Tensioner.SLDPRT` (11:13).
The guard refuses only placement noise against the reference the coordinator accepted this morning:
- **SearNeedle (9):** each moved 0.0235 mm. Ring centre B(-201.8643, 0.6511) and radius 1.500 mm identical (fit
  residual 0.0000 mm): the ring turned 0.90 deg about its own axle. Cosmetic, as in session 2.
- **M4x14 (8):** rotation 1.81e-4 rad, moved <= 0.00002 mm. Screw axis dot 1.00000000: spun on its own axis. Cosmetic.
  (`docs/cad/CAD-SYNC2/noise_sync2.py` -> `noise_sync2.json`.)
- **Tensioner:** 44.249 -> 43.819 g (-0.97 %), so the guard's 1 % mass test lets it through as cosmetic. It is
  re-validated anyway, below: a 1 % mass change can still hide a notch (the 12-04 reshape was -1.26 %).
- For the record: HandleLeft/Right -0.44 %, IgliCoating -1.0 %: these are not new; the same values were in the morning record.

### What Gabriel changed (geometry, `docs/cad/CAD-SYNC2/tens_diff.py`)

STEP copy of the 11:13 part (read-only export, CAD identical):
`data/cad_exports/2026-12-12_CAD-SYNC2_raw/Tensioner_2026-12-12_1113.step`, 15594.18 mm³. Placed in frame B as
`sync_fe` does and compared by OCC booleans with the 12-04 reshape (15548.15 mm³) and with CAD-A3's part
(15747.15 mm³), plus the faces within 2.5 mm of B(-217.67, 10.5, 17.99):
- **The root notch is gone.** The 12-04 cone face (the ~1 mm chamfer, z 17.9-18.9) no longer exists. The take-up-leg
  root fillet (cylinder x -219.79..-217.85, y 10.5..12.0) runs the **full height z 17.9 -> 23.0**, the same face as
  CAD-A3's (12-04: z 18.9 -> 22.0). The y 10.5 leg face again reaches z 23.0. The faces at the root are now CAD-A3's set,
  except for one small corner blend: A3 has a 0.12 mm³ B-spline vertex blend at the end of the R1.5 under-plate
  fillet (y 11.6-14.2), which the new part does not have.
- Against the 12-04 part: +5.89 mm³ per side at the root (the chamfer filled, z 12.9-18.9), +20.83 mm³ per side
  along the leg top (x -250.7..-214.9, z 19.1-23.0: the 12-04 top chamfer of the leg removed), -3.69 mm³ per side
  at x -203.6..-196.2, z 17.7-18.9 (the new `Chamfer1`, on the front of the lower block). The balance is +46.03 mm³,
  which equals the volume change. (One spurious 15540 mm³ piece of the old-minus-new boolean is the coincident-face
  failure; the balance closes without it.)
- Against CAD-A3, everything else of the 12-04 reshape stays (about 176 mm³ lighter at x -217..-194, |y| 9-21).
  The FE below covers it.

### `sim Tensioner` on the 11:13 part (local, not Winder)

`python -m tools.cad_sync sim Tensioner --record data/cad_sync/records/2026-12-12_sync2.json --step-part
data/cad_exports/2026-12-12_CAD-SYNC2_raw/Tensioner_2026-12-12_1113.step --record-only --no-mesh`
(TENS-ROOT2's model through `docs/tens_root/sync_fe.py`, TET10, L0-L2. `--record-only`, so the reference is not
written. Log `scratch/tens_sim.log`; records `scratch/cad_sync/fe/Tensioner_2026-12-12_1113.jsonl`, cached by tag.)

Levels: L0 54885 / L1 97031 / L2 142043 TET10, peak memory 2.85 GB, 51 min in all. Loads at E40 (TENS-ROOT2).
7075-T6 yield 503 MPa. Numbers: `docs/cad/CAD-SYNC2/tens_fe_1113.json` (`tens_fe_summary.py`). Simulated.

| case | part | MPa (L2) | margin 7075 | last halving % | CAD-A3 margin | at (frame B) |
|---|---|---|---|---|---|---|
| b brace | root | 273 | 1.84 | 4.4 | 1.87 | (-218.63, 10.54, 17.9) |
| b brace | wing | 303 | 1.66 | -0.9 | 1.65 | (-188.28, 34.02, 18.0) |
| b rear stop | root | 177 | 2.84 | 1.2 | 2.86 | (-218.63, 10.54, 17.9) |
| b rear stop | wing | 144 | 3.48 | 2.8 | 3.6 | (-214.52, 21.01, 17.95) |
| c brace | root | 429 | 1.17 | 0.7 | 1.17 | (-214.61, 20.68, 18.04) |
| c brace | wing | 426 | 1.18 | 0.6 | 1.19 | (-203.62, 39.77, 17.0) |
| c rear stop | root | 248 | 2.03 | 0.2 | 1.96 | (-218.63, 10.54, 17.9) |
| c rear stop | wing | 212 | 2.37 | 6.3 | 2.51 | (-214.52, 21.01, 17.95) |
| c leg2 brace | root | 466 | 1.08 | -0.1 | 1.1 | (-214.61, 20.68, 18.04) |
| c leg2 brace | wing | 441 | 1.14 | 0.8 | 1.13 | (-203.81, 39.55, 17.0) |
| c leg2 rear stop | root | 227 | 2.21 | 2.0 | 2.19 | (-218.63, 10.54, 17.9) |
| c leg2 rear stop | wing | 189 | 2.66 | 6.4 | 2.82 | (-214.52, 21.01, 17.95) |
| c L brace | root | 445 | 1.13 | -0.9 | 1.12 | (-214.61, 20.68, 18.04) |
| c L brace | wing | 413 | 1.22 | 3.9 | 1.27 | (-214.52, 21.01, 17.95) |
| c L rear stop | root | 251 | 2.01 | 8.4 | 2.1 | (-218.63, 10.54, 17.9) |
| c L rear stop | wing | 157 | 3.21 | 2.0 | 3.35 | (-214.52, 21.01, 17.95) |

- **Every margin >= 1.0. The worst is 1.08: c leg2 brace, root at B(-214.61, 20.68, 18.04), 466 MPa (CAD-A3 1.10).**
  The worst wing is c leg2 brace, 1.14 (A3 1.13). Dry fire at the cam's limit: 1.16 or more. Every row is within
  -0.15 / +0.07 of CAD-A3's margin. The 12-04 notch rows (0.81-0.87, +31-36 % per halving) are gone.
- The old notch point B(-217.67, 10.5, 17.99) is no longer a peak. The root peaks now sit on the vertical root
  fillet's foot (-218.63, 10.54, 17.9), A3's own spot (A3 -218.86, 10.55, 17.9), or at the leg2 point
  (-214.61, 20.68, 18.04), A3's spot (-214.62, 20.67).
- **Convergence: 13 of 16 rows changed < 5 % at the last halving. Three rear-stop rows did not:** c rear stop wing
  +6.3 % (margin 2.37), c leg2 rear stop wing +6.4 % (2.66), c L rear stop root +8.4 % (2.01). Their L2 peaks moved
  to (-218.63, 10.54, 17.9) and (-214.52, 21.01, 17.95). Those points are about 1 mm from the L0 peaks the L1/L2 balls were
  centred on, so the fine mesh did not reach them. The same root point converges in the brace and other rear-stop
  cases (0.2-4.4 %), so this is not a re-entrant edge. A targeted check settles it (next section).


### Targeted convergence check (L2p): converged, worst margin 1.07

Same L2 mesh, plus h 0.15 balls (r 1.5) at the two L2 peaks that lay off the fine balls. The job is
`docs/cad/CAD-SYNC2/tens_L2p_job.json`, run with `docs/tens_root/root_fe.py`: 147060 TET10, about 32 min on the
loaded PC. It is a separate tag, so the `sim` cache stays untouched. Results are in `tens_fe_1113.json`,
`L2p_targeted_check`.
- **All 16 rows within 5 %** between L2 and L2p. The three open rows came down: c rear stop wing -2.2 %
  (margin 2.42), c leg2 rear stop wing -3.2 % (2.74), c L rear stop root -4.9 % (2.11, at -218.49, 10.57, 17.9).
- Governing rows on the finer mesh: **c leg2 brace root 471 MPa, margin 1.07** (+1.1 %); c L brace root 1.12; c brace
  1.18 / 1.18; c leg2 brace wing 1.15. At knob (b), where the twin's knob is: root 1.84, wing 1.65.
- **Verdict: PASS, converged, every case margin >= 1.07** against the loads checked (which cover main's by
  0.82-0.98, below). `sim`'s own table says NOT CONVERGED on the three rear-stop rows, because its refinement
  centres sit on the L0 peaks. L2p is the halving at the spots where those peaks actually are.

### Do the load cases cover the cable loads now on main (TWIN-FIX4)?

The twin's knob is at (b) (-190.5, 38.5). TWIN-FIX4's re-sized cable at E35 (the twin's nominal, DESIGN_LOCK):
shot peak 1404 N (154 gr), dry fire 1457 N, 250 gr 983 N. The FE cases (TENS-ROOT2 loads, `report.loads()`, all at
E40): (b) shot 1708 N, dry fire 1701 N, rear stop 753 N; (c) shot 1830 N, dry fire 1700 N.
- At E35: shot 1404 / 1708 = **0.82**, dry fire 1457 / 1701 = **0.86** of the loads checked.
- Scaled to E40 (x 40/35, the way TENS-OPT scales): shot 1605 N (**0.94**), dry fire 1665 N (**0.98**). Still covered.
  The (c) cases (1830 N) cover them by more.
- Rear stop: TWIN-FIX4 set the cable for 0.749 % limb strain at full draw, below TENS-OPT's 0.770 % that set the
  753 / 805 N rear-stop loads. The rear-stop cable load is therefore no higher than the FE's. These rows have margin
  >= 1.6 anyway.
- So the margins below hold for main's loads, and they are conservative by the ratios above (stress is linear in
  the load: at the twin's E35 peaks, the (b) margins are 1/0.82 higher).

## Session 2 (12-12, 08:41): the fresh record

The coordinator closed the 26 leftover documents without saving (Gabriel: "Yes, close them"); SolidWorks crashed
at 08:43 and was restarted at 08:45. My first export (08:42) died with the crash (RPC server unavailable, nothing
written, only stale `~$` lock files left). The retry ran clean:

- `python -m tools.cad_sync cosmetic --no-mesh --tag sync` -> `data/cad_sync/records/2026-12-12_sync.json`, committed
  as **`docs/cad/CAD-SYNC2/2026-12-12_sync.json`** (decision 7), STEP copy `OneDrive/PX2/STEP/PX2_2026-12-12.STEP`, rebuild OK with only the known `A. Riser-1`
  warning, "168 SolidWorks files, size and time identical before and after".
- **Same refusal set as the s4 classification, same verdicts.** No new refused part; the registry gaps filled in
  session 1 (2x10 Dowel, BoltHold*, E-clip, set screw, Bolt_B250, BoltFletch) now show only as "new, for the
  record". `BoltSpring` reads absent (replaced by the BoltHold arm, BOLT-G/CAD-E).
- What moved against the s4 values, all re-checked on the fresh record, verdicts unchanged:
  - **M4x14:** guard rotation 2.22e-3 (s4 2.02e-3), position moved 0.0000 mm. The part z axis (screw axis, cylinders r 2.0 / 3.5
    on z) keeps dot 1.000000009: still a screw turned on its own axis.
  - **SearNeedle:** each moved 0.0950 mm (s4 0.114-0.129). The 9 positions keep ring centre B(-201.8643, 0, 0.6511)
    and radius 1.500 mm exactly: the ring turned 3.6 deg about its own axle.
  - **PlateArm / ArmSpacer:** moved 0.0010 mm, guard rotation 9.15e-6 (x 120 mm = 0.0011 mm), total <= 0.0021 mm
    against drift's 0.01 mm. PlateSliderV3 0.0002-0.0003 mm.
  - **TopCylLimbRetainer +16.88 % (11.502 g), BottomCylLimbRetainer +15.07 % (12.684 g):** exactly the masses in
    `data/cad_snapshots/2026-12-12_LIMB-CROWN2_retainer_crown.json`.
  - Midarm pair, TriggerReleaseBlock, MidPlateV2 pair, 3x27 Dowel, LimbClampSpacer pair, FrontSpacer, strings,
    Tensioner: same values as s4 (Tensioner 44.249 -> 43.690 g).
- **BoltGuide, the open item of session 1, is now re-validated: PASS** (section below), so it joins the accept list.

The s4-based classification of session 1 follows unchanged except the BoltGuide row.

## Classification of every refusal (s4 record against reference.json)

| part(s) | guard line | class | evidence (values read) | verdict |
|---|---|---|---|---|
| LoadCableP_ext, LoadCableM_ext, LoadPrimaryString_ext | mass −34.6 / −34.7 % | cosmetic | registry `no_sim_use`: drawn FROM the sims (STR-MODEL-CAD sized cords Ø2.673); the twin draws strings from the sims | accept |
| FrontSpacer | mass 1.507 → 1.229 g (−18.5 %) | cosmetic | registry `no_sim_use` (no model); CAD-GAB2 item 7: inset flush, same bolt holes, same R5.8 inner; CAD-STOW stow sweep clears it by ≥ 0.5148 mm | accept |
| ArmSpacer, PlateArm / `PlateArm_ M`, PlateSliderV3 / _M | placement moved 0.0001–0.0007 mm, rotation 4.5e-6–6.6e-6 rad | cosmetic | translation ≤ 0.0007 mm and rotation × 120 mm ≤ 0.0008 mm, both under drift's 0.01 mm; the guard refuses on its 1e-6 rad rotation test alone; bores unchanged | accept |
| M4x14 (8 instances) | rotation 2.02e-3 rad, moved 0.0000 mm | cosmetic | the rotation is about the screw's own axis: the part z axis (the screw axis, cylinders r 2.0 / 3.5 along z) keeps dot 1.000000009 with its old direction; position unchanged. A screw turned on its axis: CAD-GAB2B's stack and TIP-PIN read nothing new | accept |
| SearNeedle (9 instances in A. Slider) | each moved 0.1137–0.1288 mm | cosmetic | the 9 needles turned as a ring about the roller axle: ring centre B (−201.8643, 0, 0.6511) and radius 1.500 mm identical before and after (to 1e-4 mm), mass 0.029 g unchanged. The sear pivot (drift `sear_pivot`) is the ring centre | accept |
| TriggerReleaseBlock | material 90MnCrV8 → 7075-T6, 0.305 → 0.111 g | re-validated (TRIG-NOBLOCK, audited 12-10) | same profile, so the pull and safety geometry are unchanged; contact 906 MPa < 1162 MPa shakedown at 600 N (`assumed` model); block mass enters no sim | accept `--by TRIG-NOBLOCK` |
| SliderBody_MidPlateV2 + mirror | material 6061-T6 → 7075-T6, 34.783 → 35.656 g | re-validated (CAD-STOW, audited 12-06) | no cylinder, box or position finding: slots and plate levels unchanged; CAD-STOW: stow bridge SF 3.61 (E40), abuse 2.62, fatigue 2.158 in 7075 | accept `--by CAD-STOW` |
| 3x27 Dowel | mass 1.830 → 1.470 g; r 3.0 cylinder gone (2 → 1) | re-validated (CAD-GAB3, TWIN-12's row) | the remaining cylinder is the Ø3 shank r 1.5 on the same axis; the lost r 3.0 was the modelled E-clip. TWIN-12's row uses Ø3 simply supported over 27 mm: k = 0.9007 MPa/N unchanged, dowel row u = 0.447 at the E40 rear stop (581 / 1300 MPa) | accept `--by CAD-GAB3` |
| 2x10 Dowel, BoltHoldArm, BoltHoldBracket, BoltHoldSpring | new, not in the registry | registry gap filled | registered as `BoltHoldArm` (also Bracket, Spring, 2x10 Dowel): BOLT-G retention (foot 1.54 N, lift 5.25 mm, push 3.1 N) and BOLT-VANES' 2.133 mm fletch gap read them; drawn by CAD-E to BOLT-G | accept `--by CAD-E` (reference entry) |
| DIN6799_EClip_2mm, M2x4 SetScrew | new, not in the registry | registry gap filled | `no_sim_use`: standard hold hardware, no sizing row | accept |
| Bolt_B250, BoltFletch (after s4) | new | registry gap filled | registered (bolt seat, fletch gaps, fletch 0.690 g PLA) | accept `--by BOLT-VANES` |
| LimbClampSpacer + mirror | material 6061 → PLA, 1.696 → 0.779 g | re-validated, **with one open check** | auto recipe `tip_mass`, record-only: tip assembly 71.27 → 69.44 g per side, inside the shot model's 55–70 g band (assumed 63 g): **PASS**. Its TO DO line stays: no model checks a PLA spacer under the M4 clamp preload (≈ 60 MPa at a usual 3.7 kN M4 8.8 preload vs PLA ≈ 50 MPa, both `assumed`) | accept `--by CAD-GAB2` for the twin; preload check = new task (ideas) |
| BoltGuide | mass 9.339 → 8.498 g (−9.0 %) | re-validated (this task, session 2) | fresh read 3147.4 mm³ vs CAD-E's 3062.3: the part was saved again at 12-06 20:49, after CAD-E's commit; +86.5 mm³ = zone B 4.36 mm longer forward and an R1.5 fillet at the zone A→B step; zone A unchanged. String clearances read today: Load 4.167, Preload 0.467 mm (CAD-E 0.402 / 0.300); no interference in Load or Preload (section below) | accept `--by CAD-SYNC2-boltguide` |
| TopCylLimbRetainer (and Bottom on the fresh read) | mass −2.21 % (s4), changed again 12-12 | re-validated (LIMB-CROWN2, audited 12-12) | LIMB-CROWN2: compression face ≤ 0.70 % at full draw, worst −0.695 %, drawn in CAD | accept `--by LIMB-CROWN2` on the fresh record |
| PlateMidarmV2 / _M | mass −4.27 / −4.45 %; M3 tie hole moved (38.44, 2.57) → (37.07, 4.22), 2.14 mm; placement 0.0003 mm | re-validated (section scan, this task) | TWIN-12 shank f +0.71 / +0.79 %; drift's bores, L and levels unchanged (section below) | accept `--by CAD-SYNC2-midarm-scan` |
| **Tensioner** | mass 44.249 → 43.690 g (−1.26 %) | **re-validation FAILS** | Gabriel's 12-04 reshape. `Tensioner.SLDPRT` has not been saved since 12-04 19:54. Today's copy reads 43.690 g, 15548.158 mm³: the same part CAD-SYNC ran on 12-05/06. Its `sim Tensioner` (TENS-ROOT2 FE, L0–L2): root peaks 580–623 MPa, **margin 0.81–0.87**, +31–36 % per mesh halving (not converging) at one sharp edge B(−217.67, 10.5, 17.99). That is where a new ~1 mm chamfer crosses the take-up-leg root fillet. CAD-A3's shape: 445 MPa, margin 1.13, converged (docs/handoffs/CAD-SYNC.md, docs/cad/CAD-SYNC/fe_summary.json) | **needs_human** (no recorded decision since 12-06) |

The Tensioner FE was started on today's STEP copy and stopped by me after the identity check above: an 80-min
repeat of a run on the same geometry would buy nothing.

## Accept commands, session 3 (for the coordinator)

Run from the repository root, on the sync2 record (dry run: `docs/cad/CAD-SYNC2/dry_accept2.py`; guard PASS after
both, nothing missing from the reference):

```
python -m tools.cad_sync accept M4x14 SearNeedle --by CAD-SYNC2-placement --record data/cad_sync/records/2026-12-12_sync2.json
python -m tools.cad_sync accept Tensioner --by CAD-SYNC2-tensioner-fe --record data/cad_sync/records/2026-12-12_sync2.json
```
1. Placement noise again: the needle ring turned 0.90 deg on its own axle (centre and R1.5 unchanged); the M4x14
   screws spun about their own axis (moved <= 0.00002 mm).
2. Gabriel's 11:13 Tensioner: root chamfer removed, root fillet full height as CAD-A3. FE on the part converged,
   every case margin >= 1.07 (worst c leg2 brace root, 471 MPa; A3 1.10). The load cases cover TWIN-FIX4's cable
   loads (1404 / 1457 N at E35, 1605 / 1665 N at E40, against 1708 / 1701 N checked).

## Midarm reliefs (PlateMidarmV2 pair): TWIN-12's shank row re-run

TWIN-12's `midarm_shank` row is `σ = C/n · max_s (1/A + |e| c / I)` over stations normal to the crank→rear pin
line. I re-ran that scan with one method on both shapes:
- **before:** the 12-07 twin mesh, mapped into the part frame with the reference placement (bounding boxes agree to
  0.02 mm);
- **after:** STEP copies of today's parts (volumes 7775.004 / 7575.706 mm³, as CAD-GAB3 recorded).

Script: `docs/cad/CAD-SYNC2/midarm_old2.py`. Numbers: `docs/cad/CAD-SYNC2/midarm_before_after.json` (simulated,
geometry from CAD).

| plate | worst f before (1/mm²) | after | change | least area before → after (mm²) |
|---|---|---|---|---|
| PlateMidarmV2 | 0.3141 at s 105.25 | 0.3164 at s 105.35 | **+0.71 %** | 38.49 → 34.30 at s 120.6 (the reshaped lobe under the rear eye; f there 0.068) |
| PlateMidarmV2_M | 0.3139 at s 105.15 | 0.3164 at s 105.35 | **+0.79 %** | 36.06 → 25.91 at s 33 (the moved M3 counterbored tie hole; f there 0.118) |

- On the same old geometry, my absolute f is 1.89 × TWIN-12's 0.1663. TWIN-12 scanned the 11-30 slab outline;
  this scan runs on the full mesh. So I use only the ratio.
- With the ratio, TWIN-12's E40 rear-stop row goes u 0.1066 → **0.107** (margin 9.3).
- Bound case, if my absolute f were the right one: u = 0.1066 × 0.3164 / 0.1663 = **0.203**, margin 4.9.
- Either way the shank passes by a wide margin. The rear-eye rows are unaffected: the eye ring is uncut, smallest
  loaded wall 2.20 mm (CAD-GAB3 3.1).
- Drift keys are unaffected:
  - `midarm_L` (D14): no dims finding.
  - `midarm_attach_offset` and `midarm_rear_bore_d`: they read the rear bore r 2.55 at (−54.916, 3.4556), unchanged.
  - Plate levels: z −0.95…5.5, unchanged.
  - The hole that moved, (38.44, 2.57) → (37.07, 4.22), is the M3 tie screw between the plates. No sim reads it.
- **Verdict: re-validated, PASS.**

## BoltGuide (session 2): re-validated on the fresh read, PASS

Numbers: `docs/cad/CAD-SYNC2/boltguide_2026-12-12.json`. Scripts: `bg_export.py`, `bg_clear.py`, `bg_interf.py`
(SolidWorks, read-only, CAD list identical after each) and `bg_step.py` (gmsh/trimesh), all in `docs/cad/CAD-SYNC2/`.

- **Where the +85 mm³ comes from.** `BoltGuide.SLDPRT` was saved at 12-06 20:49, an hour after CAD-E's commit
  (19:51, 3062.3 mm³ / 8.268 g); no handoff records that save. Its tree today has `Sketch_RearArc` but no
  `Cut-RearArc`, plus `Fillet1-3`. Today's STEP copy against CAD-E's `STEP/BoltGuide.step` (boolean): **+86.5 mm³,
  -1.45 mm³** (`cad_read`):
  - zone B (cradle, 1.78 high) runs 4.36 mm further forward: part x 157.10 -> 161.46, B x -16.0 -> -11.64 (the
    pre-CAD-E reference also ended at 157.10);
  - an ~R1.5 concave fillet at the zone A -> B step on the walls (1 < |y| < 3), part x 147.3-149.1
    (B x -25.8 to -24.0); the centre band |y| <= 1 is unchanged;
  - zone A from x 2 to 146: unchanged (differences <= 0.03 mm, i.e. mesh faceting);
  - 1.45 mm³ trimmed at the rear (x 0.96-17.1, z <= 0.3): material only removed, so CAD-E's 1.093 mm to the
    NutV2 swept circle can only grow. Measured today at 0°: 7.091 mm.
- **String clearances, IMeasure on today's CAD** (`cad_read`):
  - Load string: **4.167 mm**. CAD-E had 0.402 before STR-MODEL-CAD redrew the strings and BOLT-NOCK moved the latch.
  - Preload string (Ø3): **0.467 mm** (CAD-E 0.300).
  - BoltFletch: 3.236 mm static. The swept minimum stays BOLT-VANES' 1.716, which was measured on this same
    geometry on 12-11.
  - Bolt_B250 rests on the guide, as designed.
- **Mid-shot (CAD-E 0.237 mm with a Ø3 string, simulated over zone A):** zone A is unchanged, so the value holds.
  The step fillet against the farthest dry-fire string (centre at B x -27.14, r 1.5, bottom 0.26 mm above zone A;
  BOLT-G F15 / DRY-PAST C): smallest gap to the fillet **0.82 mm**, against CAD-E's 1.64 mm to the square step.
  The governing gap is still the 0.26 mm under the string (`simulated`, 2D x-z, fillet profile read from the STEP).
- **Interference** (SolidWorks interference detection, coincidence not counted): **none with BoltGuide-1** in Load
  (155 interferences in PX2, none with the guide) or in Preload (144).
  - Minimum distances: FrontLock 18.036 mm, FrontSpacers 18.496, BoltHoldArm 4.325, BoltHoldBracket 30.862,
    NutV2 7.091. It touches the MidPlateV2 pair (the lugs sit in their pockets).
  - CAD-STOW's stow sweep (12-06 23:06), BOLT-VANES and BOLT-NOCK (12-11) all ran after the 20:49 save, so their
    audited gaps already include this shape.
- **Verdict: re-validated, PASS.** One residual, not a limit: BOLT-G's x-z guidance model (F6, front hold bound
  0.239 mm) used zone B ending at B x -16.0. The cradle now holds the bolt 4.36 mm longer; the effect is not
  quantified (`ideas`).

## Accept commands for the coordinator (phase 1 → phase 2)

Run from the repository root, on the fresh record. Dry-run in memory on a copy of the reference
(`docs/cad/CAD-SYNC2/dry_accept.py`): after these 11 commands the guard refuses **only the Tensioner**, and no part
of the record is missing from the reference.

```
python -m tools.cad_sync accept LoadCableP_ext LoadCableM_ext LoadPrimaryString_ext FrontSpacer DIN6799_EClip_2mm "M2x4 SetScrew" --by CAD-SYNC2-cosmetic --record docs/cad/CAD-SYNC2/2026-12-12_sync.json
python -m tools.cad_sync accept ArmSpacer PlateArm PlateSliderV3 M4x14 SearNeedle --by CAD-SYNC2-placement --record docs/cad/CAD-SYNC2/2026-12-12_sync.json
python -m tools.cad_sync accept TriggerReleaseBlock --by TRIG-NOBLOCK --record docs/cad/CAD-SYNC2/2026-12-12_sync.json
python -m tools.cad_sync accept SliderBody_MidPlateV2 --by CAD-STOW --record docs/cad/CAD-SYNC2/2026-12-12_sync.json
python -m tools.cad_sync accept "3x27 Dowel" --by CAD-GAB3 --record docs/cad/CAD-SYNC2/2026-12-12_sync.json
python -m tools.cad_sync accept BoltHoldArm --by CAD-E --record docs/cad/CAD-SYNC2/2026-12-12_sync.json
python -m tools.cad_sync accept Bolt_B250 --by BOLT-VANES --record docs/cad/CAD-SYNC2/2026-12-12_sync.json
python -m tools.cad_sync accept LimbClampSpacer --by CAD-GAB2 --record docs/cad/CAD-SYNC2/2026-12-12_sync.json
python -m tools.cad_sync accept TopCylLimbRetainer BottomCylLimbRetainer --by LIMB-CROWN2 --record docs/cad/CAD-SYNC2/2026-12-12_sync.json
python -m tools.cad_sync accept PlateMidarmV2 --by CAD-SYNC2-midarm-scan --record docs/cad/CAD-SYNC2/2026-12-12_sync.json
python -m tools.cad_sync accept BoltGuide --by CAD-SYNC2-boltguide --record docs/cad/CAD-SYNC2/2026-12-12_sync.json
```
What each command takes, from the dry run. Registry `also` groups expand:
- line 2 takes PlateArm_ M and PlateSliderV3_M;
- line 4 takes the MidPlateV2 mirror, plus the OutPlateV2 pair and SliderBody_MidPlate2, which are identical to
  the reference (only their source label changes);
- line 6 takes 2x10 Dowel, BoltHoldBracket and BoltHoldSpring;
- line 7 takes BoltFletch;
- line 8 takes MirrorLimbClampSpacer;
- line 10 takes PlateMidarmV2_M.

Reasons, one line each:
1. Cosmetic: no sim reads them (strings drawn from the sims, FrontSpacer with no model, standard hold hardware).
2. Placement noise: ≤ 0.0021 mm, a screw spun on its own axis, a needle ring turned 3.6° on its own axle.
3. Steel to 7075 block, re-validated by TRIG-NOBLOCK (audited).
4. MidPlateV2 pair in 7075, slots unchanged, re-validated by CAD-STOW (audited).
5. Plain ISO 8734 pin, same Ø3 shank: TWIN-12's crank pin row unchanged (u 0.447).
6. CAD-E's bolt hold, designed and checked by BOLT-G.
7. Bolt and fletch drawn by BOLT-VANES/BOLT-NOCK (audited).
8. PLA spacer: tip mass PASS (69.44 g in 55–70 g); the preload check is a separate open item.
9. Retainer crown re-validated by LIMB-CROWN2 (audited); masses equal its snapshot.
10. Midarm reliefs: TWIN-12's shank scan +0.7 % (u 0.107 at E40), drift keys unchanged (section above).
11. BoltGuide: string clearances ≥ CAD-E's, no interference, zone A unchanged (section above).

**Not on the list: the Tensioner.** Its re-validation FAILS (root margin 0.81–0.87, not converging, at the new
chamfer). Gabriel looks at the chamfer himself (coordinator 12-12 09:00); the CAD is not changed by this task.

## Decisions

1. **Session 1 classified on CAD-GAB3's 12-11 record, not a fresh export.** The fresh export needed the 26 unsaved
   SolidWorks documents dropped, and the permission guard refused that. In session 2 the coordinator closed
   them, and the fresh record gives the same refusal set and verdicts (section "Session 2").
2. **Tensioner not re-run, left refused.** The part is byte-for-byte the one CAD-SYNC failed: same SLDPRT save time
   (12-04 19:54) and the same volume to 0.001 mm³. The FAIL stands, and Gabriel looks at the chamfer himself.
3. **Registry entries for the bolt hold and bolt as `needs a task`, not `no_sim_use`.** BOLT-G's retention numbers
   and BOLT-VANES' gaps read their geometry. Alternative `no_sim_use`: rejected, because it would let a reshaped
   arm through the guard unchecked. The E-clip and set screw are `no_sim_use`, like the other standard fasteners.
4. **Placement-noise refusals called cosmetic from the read values,** not by changing the guard's 1e-6 rotation
   test (no threshold changes).
5. **Accept commands are grouped by reason, and they name product names**, so a registry `also` group does not
   pull in a part that should stay out. Example: `TriggerReleaseBlock` alone, not `TriggerLeft`. Each command was
   dry-run on a copy, so what it takes is listed above.
6. **BoltGuide accepted on today's geometry, not sent back to CAD-E's shape.** Alternatives:
   - (a) restore CAD-E's front end and remove the step fillet in the CAD: it would change saved CAD, which this
     task must not do, and it would undo geometry that BOLT-VANES, BOLT-NOCK and CAD-STOW have measured on since
     12-06;
   - (b) leave it refused until someone explains the 20:49 save.

   Kept: every clearance it is checked for is equal or better (Load 4.167, Preload 0.467, mid-shot zone A
   unchanged, dry-fire gap 0.26 under the string unchanged, no interference). The unexplained save is noted here
   for the record.
7. **The fresh record is committed as `docs/cad/CAD-SYNC2/2026-12-12_sync.json`, not in `data/cad_sync/records/`.**
   `tests/test_cad_sync.py::test_reference_holds_every_part_of_the_newest_read` requires every part of the newest
   record in `records/` to be in the reference. That holds only after the coordinator's accepts (which this task
   must not run), so a record committed there now would fail the merge suite. Alternatives: edit the test (not
   allowed), or keep the record uncommitted (the coordinator would not have it). The accept commands read it with
   `--record`. In phase 2 it moves to `data/cad_sync/records/` together with the reference update.

8. **The Tensioner re-validated by FE although the guard passes it on mass (-0.97 %, inside 1 %).** Alternatives:
   take the guard's cosmetic pass as is, or change the guard's mass rule. The first would have passed the 12-04
   notch too, since a notch barely moves the mass. The second is a threshold change, which is not allowed. Kept: FE
   as the coordinator asked, then an explicit `accept --by`, so the reference names the check behind it.
9. **FE fed with a committed STEP copy (`--step-part`) and the sync2 record (`--record`, `--record-only`), not a
   second SolidWorks export.** Alternative: `sim Tensioner` without options re-reads the whole assembly (7 min) and
   writes the reference on a PASS. That write is for the coordinator to do, not this task. Same FE, same part bytes
   (exported read-only at about 11:24 from the 11:13 save, which is the only CAD change since the morning read).
10. **The sync2 needle and screw refusals are cosmetic again, accepted by the same reason as session 2.** Each read
   catches these free-spinning parts at a slightly different angle. Changing the guard to skip them would be a
   check redefinition, which is not allowed, so they go on the accept list with the read values.

11. **The three rear-stop rows that `sim` called NOT CONVERGED were settled by one targeted level (L2p), not by
   an accept over them and not by changing the convergence rule.** Their L2 peaks lay about 1 mm off the
   refinement balls. L2p puts h 0.15 balls on them: all rows within 5 % (-4.9 % worst), margins 2.11-2.74.
   Alternatives: a full L3 (past the 3 GB memory cap), or calling 6-8 % on rows with margin >= 2 "good enough" (a
   check redefinition, not allowed). `sim`'s own table is left as it printed. The accept is by name
   (`CAD-SYNC2-tensioner-fe`), and it points here.

12. **Session 4: the twin's default left on `px2_2026-12-07_final`; the new set is committed and listed, not made the
   default.** Alternatives: (a) flip `builds.p2_pick` and commit the 67 fields re-mapped onto the new set. That shows
   stresses simulated on the old midarm, retainer and release-block shapes on the new ones (6.3 mm off at the
   retainers), and it fails `tools/fe/test_fe.py` and `tests/test_fe_export.py` at merge, tests this task may not
   edit; (b) flip and leave the fields stale: the FE colours go dark on every part. Kept: what passes every test and
   changes nothing in the default view. Moving the default needs an FE refit of three studies and one test constant,
   which is the coordinator's call (decision card).
13. **The CAD bolt and fletch hidden in the viewer, not drawn as static CAD.** `shot.js` already draws that bolt from
   the bolt sim (BOLT-NOCK groove, BOLT-VANES fletch) and moves it through the shot; a static CAD copy would stay on
   the rail after the bolt leaves. Alternative: a hide group in the part map (`tools/twin_partmap.py`), which changes
   the map format every committed map and `test_twin_partmap` read. Kept: a product-name rule in `animate.js`, like
   the strings' `hide`. They also get realistic keys (`ti64`, `pla`) so no part is magenta.
14. **The release block's realistic look is set to 7075, from the CAD read.** `looks.js` still had it on tool steel
   (the 90MnCrV8 block). This is the CAD material change the lock allows; no other look changed.
15. **Cushion parts and cam/slider outlines rebuilt for the new set** with their own tools (`twin_cushions`,
   `cam_outline`, `slider_outlines`), as TWIN-COCK and TWIN-EXP2 did, since `cad_sync`'s map step does not run them.

## Next steps (after the coordinator's answer)

Done and committed: mesh set `px2_2026-12-12` (`data/meshes/`, `px2_twin/web/3d/meshes/`), `partmap_`,
`cam_outline_`, `slider_outlines_`, `swivel_rule_px2_2026-12-12.json`, `index.json` ids, looks, sync2 record (committed by the
coordinator).

Left:
1. If the coordinator picks the FE refit: re-solve (or re-tag) FE-COCK's midarm rear-stop pair, the five limb
   retainer studies (crown R300) and FE-TRIG's release block L2 on the 12-12 shapes; then `python -m tools.fe
   export-all` with `p2_pick` moved to `px2_2026-12-12`, `python -m tools.fe.mesh_edges`, and the one-line change
   of `FINAL` in `tests/test_fe_export.py` (authorised by the coordinator), then `test_fe_*`, `tools/fe/test_fe.py`,
   `px2_twin/web/3d` tests. The scratch re-map (`docs/cad/CAD-SYNC2/fe_remap_probe.py`, about 15 min, no solve) shows
   the other 59 fields map as before.

Scratch, git-ignored, reusable: `scratch/fe_remap/out/` (the 67 fields on 12-12), `scratch/phase2.log`,
`scratch/viewer2.log`.
