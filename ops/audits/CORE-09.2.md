# Audit CORE-09 #2 — PASS

Branch `task/CORE-09`, commit `63a9df1b576bf843a8dfca0968ac49e7d9211e9f` (base `255cf1acc9d7`), 2026-12-01, auditor AUD-M on MSI.
All commits `255cf1a..HEAD` carry `px2-winder@users.noreply.github.com`. No personal data or credentials in the diff.

Re-audit after CORE-09.1 (rework, two findings). Both are fixed. No new finding. Against the first submission the rework changes five files only: `px2_twin/core/drift.py`, `tests/test_drift.py`, `docs/core/drift.md`, the description string of `data/presets/asbuilt_2026_12_01.json`, and the report (`git diff --stat 9a8ef49 HEAD -- data docs/core px2_twin/core tests/test_drift.py tools ops/reports/CORE-09.md`).

## What it has to do (A.1, my words)

Unchanged from audit #1. After a CAD pass, every twin parameter that describes something drawn in SolidWorks stands beside the value read from the CAD, with the place it was read; an unexplained difference fails the run. For the rework in particular:

- The rear stop of the rear pin is a CAD feature (the rear end of the rear line of the PinPaths sketch on `SliderBody_OutPlateV2-1`; the mate `RearPin_TravelLimit` counts from it). CAD-02's merged snapshot reads that line. So the twin's `carriage.rear_stop_x_B` must be compared with that read, and a CAD pass that moves the line must turn a row red.
- The Winkler dowel figure must not be presented as as-built while it rests on a midarm pair the CAD does not have. The number with the CAD pair stands beside it, labelled simulated, and the owner of `slider_beam` is told.

## Assumptions: mine vs the builder's

Derived from `data/cad_snapshots/2026-12-01_asbuilt.json` before reading the reworked report.

| Item | Mine, from the primary source | Builder | Difference |
|---|---|---|---|
| Rear stop x | `pin_paths.as_drawn.sketches["PinPaths-SliderBody_SlotMaster"].lines[0]`: (−183.5197, 12.5, 6.0) to (−19.1797, 12.5, 6.0); rear end −183.5197. `PinPathsLocal` has the same rear end (front end −18.1797). `pin_paths.rear.x_from` −183.5197 is a slot-derived value, not the sketch | field row reads the master sketch line; `x_from`, `PinPathsLocal` and the quoted −183.52 are cross-checks | none |
| How the line is found | by position: the one line parallel to x at the rear pin's z that holds the saved rear pin (−19.1777, 6.0) | same; the size the twin expects is not used | none |
| Midarm pair at the rear pin | CAD: +y plate 0.5…3.0, −y plate −2.0…0.5, face to face | preset keeps ±(0.5…3.0), row red, description says "NOT confirmed by the CAD", CAD-band figures given | none; the builder declares acceptance line 5 as partly failed and says why (see "Checked and fine") |
| Loads on D2 at the worst point | draw 145.6 mm, N2 −176.05 N, fm −381.34 N, fp 557.39 N (my rerun) | same | none |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| | none | | |

## Earlier findings: are they fixed?

| # of CORE-09.1 | Status | What I ran |
|---|---|---|
| 1. Rear stop compared with a quoted value; tool says no snapshot has it | **Fixed.** `carriage.rear_stop_x_B` is `MATCH`, kind `snapshot`, twin −183.52 against CAD −183.5197, source names the sketch line. The quoted −183.52 is `cad_crosscheck:doc:rear_stop_x`. "No snapshot re-reads" appears nowhere in `px2_twin`, `tools`, `docs` or the tool output. `docs/core/drift.md` corrected. MATCH-DOC rows 10 → 9 | My audit-1 case (master line and `x_from` 1 mm forward): 4 rows change, the field row goes `drift` with CAD −182.5197, the quoted cross-check and the `PinPathsLocal` cross-check go red. Nine more cases below. From the clone, PowerShell: `$env:PYTHONPATH='.'; & C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe C:\PX2work\run\AUD-M.scratch\core09r2_mut.py` |
| 2. Winkler figure rests on the mirrored midarm band; description says "confirmed"; no request | **Fixed** as asked. The report gives D2 with the CAD band beside the 187.47, labelled simulated, and says in bold that 187.47 is not an as-built figure. The description lists `midarm_gap_half_mm 0.5` under "Kept from before … NOT confirmed by the CAD" (a test asserts it). Request `ops/requests/TRIG-1796098757.md` is on main with the numbers, addressed to TRIG-17 | `$env:PYTHONPATH='.'; & C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe C:\PX2work\run\AUD-M.scratch\core09r2_band.py` |

## Checked and fine

- **Rear stop reader, my own cases** (`core09r2_mut.py`, scratch copy of the snapshot, real readers, preset `asbuilt_2026_12_01`):
  - all three places moved 1 mm forward: field row `drift` (−182.5197), quoted cross-check `drift`;
  - all three moved 0.02 mm rearward: field row `drift` (−183.5397);
  - all three moved behind the slot end (−186.0): field row `drift`;
  - master line endpoints swapped (same geometry): 0 rows change, so the read does not depend on point order;
  - master line raised to z 6.5, `as_drawn` removed, or a second line through the pin: the five rows go `unread`, which fails the run; nothing passes silently;
  - master line at z 6.005: `asb:rear_path_z` shows 6.005, inside the 0.01 position tolerance.
- **The tests fail when the feature is broken.** In a scratch copy (`git archive HEAD`) I pointed the field row back at the quoted value: `python -m pytest -q tests/test_drift.py` gives 5 failures, the first `test_reader_reports_a_cad_change[_read_asb_pin_paths:m_asb_rear_stop_moved->carriage.rear_stop_x_B]`. Copy in `C:\PX2work\run\AUD-M.scratch\core09r2_sab`.
- **Row counts reproduce exactly** (`python -m tools.drift --preset <p>`, exit 1 each, not 3): frozen 92 match (7 MATCH-DOC) / 27 drift / 4 explained / 5 pending / 5 info; `asbuilt_2026_11_30` 108 (9) / 11 / 4 / 5 / 5; `asbuilt_2026_12_01` 110 (9) / 9 / 4 / 5 / 5; 133 rows each. The 9 red rows are the same nine as in audit #1: nut and sear material, five Load-string rows, midarm pair, CableKnob-2.
- **Winkler figures reproduce** (simulated, scratch run of `_solve_beam_on_springs`, same loads, only the two midarm bands changed), bending / worst flank in MPa at dy 0.025, dy/2, dy/4: twin pair 187.47 / 187.81 / 187.98 and 28.91 / 29.12 / 29.23; CAD pair 214.70 / 215.09 / 215.28 and 31.37 / 31.47 / 31.52 (on the +y 2x1 flank); centred pair 216.16 / 216.52 / 216.69 and 29.73 / 29.83 / 29.88; CAD pair as one band 214.38 / 31.37. Limit 500 MPa, flank target 30 MPa. The report states that the values still move with the step and passes that to the owner.
- **Chain reproduces** (`python -m px2_twin.cli run --preset asbuilt_2026_12_01 [--set lever.grip_radius_mm=<R>]`, simulated, grip radius assumed): hand force 114.04 N at R 216.77, 121.65 N at 203.21, 108.68 N at 227.46; `beam_worst_bend_MPa` 187.47, `beam_worst_flank_MPa` 28.91.
- **Acceptance line 5, "the midarm bands from CAD-02's snapshot".** The builder marks it partly failed: `DesignSpec` holds a thickness and a half gap only, so no preset can carry the CAD's off-centre pair. I agree with the reading and do not count it as a finding: the supervisor's note of 05:05 on the task limits the rework to the request to TRIG and the D2 figure in the report ("Nothing else is added to this task"), `px2_twin/sims/slider_beam/` is TRIG's (TRIG-17), the row `derived:midarm_neg_band_y` stays red, and the alternative that would fit the schema (half gap 0.0, pair −2.5…2.5) matches neither the CAD nor the twin and hides the 31.37 MPa flank. The builder's choice is the honest one.
- **Gaming (F).** Three test assertions changed in the rework, each following from finding 1 and each logged in `ops/decisions/CORE.md` (2026-12-01T05:19:21): kind `document` → `snapshot`; CLI tag `MATCH-DOC` → `MATCH`; the old case that edits the envelope's quoted rear stop now expects `cad_crosscheck:doc:rear_stop_x` and `derived:alpha_rear_stop` red. None is looser. No tolerance changed (`git diff 9a8ef49 HEAD -- px2_twin/core/drift.py` touches no `tol`). No comparison removed: 129 → 133 rows.
- **`derived:alpha_rear_stop` keeps the quoted x.** Right: the envelope's α was computed with that x, so comparing it with a different x would compare two different things. A moved CAD stop is seen by the field row and by `doc:rear_stop_x`.
- **Frozen files and other lanes.** `git diff --stat 255cf1acc9d7 HEAD -- data/presets data/cad_snapshots data/cad_exports px2_twin/sims` shows one new file, the preset. Nothing under `px2_twin/sims` changed.
- **Labels (H).** The CAD-band figures are labelled simulated in the report, the preset description, `docs/core/drift.md` and the request. "Validated" is not used.
- **Tests.** `python -m pytest -q` from the clone at `63a9df1`: exit 0, no failure, one third-party deprecation warning (`C:\PX2work\run\AUD-M.scratch\core09r2_pytest_full.txt`).

## Out of scope (does not change the verdict)

- The front end of the PinPaths rear line (−19.1797 master, −18.1797 in `PinPathsLocal`) is not compared: moving it 1 mm changes no row. The builder declares that only the rear line's rear end is read from `pin_paths`. For CORE-13.
- `asb:rear_path_z` can only ever show a difference under 0.01 mm: beyond that the line is no longer found and the rows go `unread`. The run still fails, so nothing is hidden; the message is "line not found" where "line moved in z" would be clearer.
- The +y 2x1 flank is at 31.4 to 31.5 MPa with the CAD midarm pair against a 30 MPa target, and the `slider_beam` results still move with the step, same direction each time. Both are in request TRIG-1796098757 for TRIG-17. Until TRIG-17 runs, the chain's 187.47 / 28.91 on the as-built preset is optimistic by 14.5 % in bending and the flank check passes where the CAD band would not.
- Hand force 108.7 to 121.7 N against the 100 N default; the twin's limit is still 150 N. For CORE-02.
- The report again gives a scratch path with lost characters (`C:\PX2workun\CORE.scratchework\pytest_full.txt`, a `\r` swallowed twice).
- Carried from audit #1 and still true: the −y limbs sit 0.1 mm off the mirror and no row looks at it; the stale gate goes by folder and file name only; the merged snapshot's `linkage`, `slots` and `full_draw_pose` blocks are not read; the secondary cable length is not compared with its sketch.

## Not checked, and why

- SolidWorks was not opened. CORE task; the snapshot is taken as merged and was audited in CAD-02.1 to CAD-02.3. In particular I did not re-read the PinPaths sketch in the CAD, and which of the two sketches the path mates reference is not known (CAD-02 says so in the snapshot).
- The stale gate (exit 3 on an unknown snapshot or export) was not rerun by hand this round. `tools/drift.py` is unchanged since the commit I tested in audit #1, and its tests are in the green suite.
- The builder's five new mutation cases were read, not each sabotage-tested; my ten cases and the one sabotage run stand in for that.
- Everything listed under "Not checked" in audit #1 that the rework did not touch: the raw CAD-02 reads, the quoted document values in OneDrive, the twin side of the string rows, groove floor z / slider flat / slider bore, the chain on `frozen_2026_11_29`.
- The hand force convergence was not rerun (unchanged code; 114.0417 / 114.0423 N at half and quarter steps in audit #1).
