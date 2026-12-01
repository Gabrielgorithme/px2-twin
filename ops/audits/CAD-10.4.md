# Audit CAD-10 #4 — PASS
Branch `task/CAD-10`, commit 16aed42 (base 775b0be), 2026-12-01, AUD-M on MSI. SolidWorks not opened (pack, CAD-02 snapshot, the builder's chain and my own scripts were enough); the lock was not taken.

Audit #3's one finding (the post band skipped the Tensioner ear top face at z 18.000) is fixed, and I reproduced the fix with my own code, independent of the builder's tools. The new point handed to STR, B(−170.5, ±31.0), holds its 3.5 mm flange rule against every Load and Preload part and the mechanism. The merge brought nothing else. One observation for the bracket designer (the rear-pin dowel passes 2.00 mm from the post's screw-stack column mid-stroke) does not change any conclusion and is listed under "Outside the task's scope".

Scripts are in `C:\PX2work\run\AUD-M.scratch\cad10\`, new this round: `r4_roomy.py`, `r4_dowel.py`; the chain rerun is in `rerun4\`. `PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`, `S` = the scratch folder, `TOOLS` = `data/cad_exports/tools/cad10`, `SNAP` = `data/cad_snapshots/2026-12-01_anchor_envelope.json`.

## What it has to do (A.1, my words)
Unchanged from audits #1–#3. From the CAD, without touching it: where a cable post can stand (air at post height through the whole motion, and something to hold it), the z band the cable can use, whether STR-02's three anchors and their cables are clear (with the nearest clear point if not), and what a 30 mm limb needs. This round, in addition: the post band must start at or under z 18.00 so that a face at 18.00 under the flange (the Tensioner ear top flat) is an obstacle for every carrier except the ear itself; the pocket at B(−165, −15) and the point handed to STR must be redone on that basis; and the merge must change nothing else (supervisor 14:15: fix only that defect, do not reopen the rest).

## Assumptions: mine vs the builder's
The tables of audits #1–#3 stand. New or changed rows:

| Item | Mine | Builder | Verdict |
|---|---|---|---|
| Post band start | z 18.00 inclusive (flange bottom = ear top) | z 17.99 section added (`Z_EAR`), `Z_BAND_LO` 17.985; ear (Tensioner-1 below 18.005) excluded only in `STAT_BAND_EAR_CARRIER` for the ear-carrier rows | agree |
| What gains footprint at 17.99 | Tensioner-1 only of note (audit #3, `r3_band.py`) | Tensioner-1 630.3 mm², others ≤ 2.0 mm² slivers | agree |
| Point for the B(−165, −15) direction | B(−176.5, ±21.0) is over the ear (audit #3) | withdrawn; B(−174.5, ±21.0) boxed in; B(−170.5, ±31.0) handed to STR under a 3.5 mm flange rule (assumed, same as the B(−95, …) points) | agree; rule labelled `assumed` |
| Mechanism near B(−170.5, ±31.0) | carriage translated from the rear stop through the stroke (my sweep, all carriage parts) | full draw and rear stop poses, plus the front-pin travel | flange band: agree. Screw-stack column z 6.4–22: see "Outside the task's scope" |

## Findings
None.

## Checked and fine
- **Audit #3 finding 1 (band start): fixed.**
  - Code (`git diff 26e41ba HEAD -- TOOLS`): `analyse.py` adds the 17.99 level; `envelope.py` sets `Z_BAND_LO = Z_EAR − 0.005` and builds `STAT_BAND_EAR_CARRIER` with Tensioner-1 excluded only below z 18.005; `main.occupied/free_post(..., ear_carrier=True)` is used only for the ear rows in `carriers.py`. Every other carrier uses `STAT_BAND`, which contains the ear top flat.
  - (c) Body-plate regions: my `r3_ear_overlap3.py` on the r4 snapshot gives flange over the ear top 0.0 / 0.0 mm² (audit #3: 585.6 / 607.9), centre on the ear 0.0 / 0.0 (156.2 / 164.3). The residual 3.0 / 3.2 mm² "within 0.5 mm" (worst centre 7.78 mm from the ear against 8.0) is the 0.25 mm polygon simplification stated in the snapshot's provenance; the builder's cut, 619.0 / 642.9 mm², matches my 620.6 / 643.2. `cd S && PY r3_ear_overlap3.py SNAP`.
  - (a) Pocket: my own mesh sections, Load and Preload, give at B(−174.5, ±21.0) the ear top flat 1.27 / 1.31 (builder 1.26 / 1.30), ear under the flange 0.28 / 0.32 (0.28 / 0.32), OutPlateV2 1.0 (1.0). B(−176.5) is withdrawn everywhere, including request STR-1796140882 on main and the SUP 17:25 board line. `cd S && PY r4_roomy.py`.
  - (b) "Held from z 9 upward" is removed; doc §1 now says nothing of the column below z 18.0 at B(−174.5, ±21.0). Correct: the rear-pin dowel overlaps that column (−1.10 at the rear stop, −3.59 at full draw, down to −7.42 mm mid-stroke in my sweep; the doc's "up to 3.58" is the two-pose figure, the conclusion is the same).
  - (d) Third correction filed: `ops/requests/done/STR-1796140882.md`, turned into a board line by SUP at 17:25.
  - (e) Far anchors: B(−115, 45), B(−102.5, 60.2), B(−100.5, 75.4) rows unchanged (see reproduction).
- **The new point B(−170.5, ±31.0), independently.** R 7.5 flange, z 17.99–22 and 17.99–23, against every Load and Preload mesh except today's knob hardware: Tensioner 4.00 / 3.98 (builder 3.99 on +Y), OutPlateV2 11.0, limbs and cams beyond (builder: limb footprint 37.66, cams with margin 61.24). The only thing closer is today's secondary string (−3.79 Load, −2.56 Preload), which is the cable being moved, not an obstacle. Ear below the flange, z 6.4–18: 3.00 / 2.98 (builder 3.00 / 2.98). Mechanism in the flange band: the front-pin dowel's most rearward position is the rear stop (it only moves forward from there), 3.67 on −Y, as reported. Full draw with lever and midarm, column z 6.4–22: 9.76 / 5.06 (builder 9.76 / 5.06). `cd S && PY r4_roomy.py`.
- **Cable to B(−170.5, ±31.0).** `check()` is the same function audited in rounds 1–3; at this point every state (288): no static hit, no other-cable, bolt-strip or other-side crossing, primary string not reached in XY, lower limb 2.43 mm in z, own tip clamps 11.34 mm. Read from SNAP `anchors["roomy_pair_for_B(-165,-15)"].cable`; reproduced by the chain rerun.
- **Merge (supervisor's line).** The merge parent 775b0be is an ancestor of origin/main. `git diff --name-only 775b0be HEAD` lists 32 paths, all CAD-10 (tools, snapshot, doc, figure, report, archived reports). No other path differs.
- **Gaming (F).** No test, threshold, check, preset or frozen file touched. The band change adds coverage; 0.5 mm, 3.0 mm and the new 3.5 mm roomy rule are labelled `assumed`. Decision logged (`ops/decisions/CAD.md`, 17:01).
- **Read-only.** SolidWorks not opened by the builder; no CAD file in OneDrive PX2 newer than 2026-11-30 07:05 (as in audit #3; see reproduction line).
- **Provenance (H).** Poses `simulated`, rear stop "derived from CAD geometry", margins and post size `assumed`, nothing `measured`, no "validated".
- **Reproduction (C).** `bash TOOLS/run_chain.sh TOOLS PY` in the empty folder `S\rerun4` (18 min, exit 0). `snap.json` and `anchor_envelope_top.png` are byte-identical to the committed SNAP and figure (`cmp`). So the far-anchor rows, z band, limb width and today's-hardware tables are the committed ones.
- **CAD files newer than the baseline.** Six files in OneDrive PX2 were saved 2026-12-01 13:27–13:41 (`A. Arm`, `A. Handles`, `A. Slider`, `PX2.SLDASM`, both `SliderBody_MidPlateV2`). Those are CAD-03's logged edits (decisions CAD.md 14:00). CAD-10 r4 started at 16:24, and no CAD file is newer than 13:42. CAD-10 stays read-only. `find <OneDrive PX2> -name "*.SLD*" -newermt "2026-11-30 07:05" ! -name '~$*'` then `ls -l --time-style=full-iso`.
- **pytest.** `PY -m pytest -q -p no:cacheprovider` in the clone: 440 passed, no F or E, exit 0, 26 min, ran alongside the chain rerun (`S\pytest_r4.txt`). The clone is clean afterwards.

## Not checked, and why
- **SolidWorks itself, and an interference check at full draw or the rear stop.** Pack 2026-11-30_v1 and CAD-02's snapshot only, as in rounds 1–3.
- **Convergence at `CAD10_DZ=0.125` for revision 4.** Not rerun by me or the builder. The change is one added level (17.99) at a fixed z, not a step change; the band-start defect is not a step effect, and my mesh-direct numbers (sampled triangles, no z step) agree with the builder's to 0.01 mm.
- **The pocket scan around B(−174.5, ±21.5) (1.03 mm)** is the builder's scratch check, not in the chain. Not reproduced: the point is not recommended.
- **Lever and midarm between full draw and the rear stop.** Not swept by either of us; below z 15.1 and rear of x −225, about 55 mm from B(−170.5, ±31.0).
- **Whether the roomy-pair search is the nearest 3.5 mm point.** It stops at the first clean point on a 0.5 mm grid. I checked that the point it gives meets its rule, not that no nearer point does; a nearer point would only help STR.
- **The −Y side through the stroke** for cams and limbs: mirrored from +Y, as before. Mechanism and static parts are checked on both sides.
- **Everything audit #3 passed** (limb width §4, z band, the B(−115, 45) and B(−95, …) rows, today's hardware): not re-derived, per the supervisor's line; covered only by the byte comparison of the rerun.

## Outside the task's scope (does not change the verdict)
- **Rear-pin dowel under the roomy pair, mid-stroke.** `3x33 Dowel-2` (rear pin, z 3–9, y −21.5…+15.5, longer on −Y) passes under B(−170.5, −31.0) when the carriage is about 12–14 mm forward of the rear stop. Its gap to the R 7.5 column at z 6.4–22 is **2.00 mm** there (dowel end at y −21.5, column edge at y −23.5), against the 3.47 mm the doc's §2b table and §1 give "at the rear stop". The doc's number is right for that pose, and 2.00 still clears the 0.5 mm rule, so a stack like today's still fits. A bracket designer for B(−170.5, ±31.0) should use 2.00 on −Y (8.0 on +Y). `cd S && PY r4_dowel.py`.
- **The export pack is now behind the CAD.** CAD-03 moved the MidPlateV2 support up 0.23 mm in z and the midarm 0.5 mm in −y. Both are inside the body or rear of x −225, away from every post in this file. CAD-10 is still from pack v1. After CAD-03 merges, the drift detector and the next pack should confirm this.
- **Raised post and the primary string** (z 21.18 groove, a head near 23.68 against 23.89): now a line in doc §2, as audit #3 suggested.
