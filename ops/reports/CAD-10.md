# CAD-10 Cable-anchor envelope and limb width room (read-only)
Branch `task/CAD-10`, 2026-12-01, MSI. Revision 4: answers audit `ops/audits/CAD-10.3.md` (REWORK, one finding; the supervisor unparked the task to fix only that, "do not reopen the rest"). Four commits on top of revision 3 (tools, roomy-pair tool, snapshot/doc/figure, report); 23 on the branch since origin/main. Earlier reports: `ops/reports/_archive/CAD-10_v1_2026-12-01.md`, `_v2_`, `_v3_` (v3 holds the answers to audit CAD-10.2, confirmed fixed by audit 3).

SolidWorks was not opened and the lock was not taken: everything comes from the export pack and from CAD-02's merged snapshot.

## Result

**Outputs.**
- `data/cad_snapshots/2026-12-01_anchor_envelope.json` (revision r4).
- `docs/cad/anchor_envelope.md`, with one top view `docs/cad/anchor_envelope_top.png`.
- Tools: `data/cad_exports/tools/cad10/` (README gives the order; `run_chain.sh` runs it all).

**Provenance.** Geometry is read from the CAD (pack `2026-11-30_v1`; CAD-02 snapshot `2026-12-01_asbuilt.json`). Poses through the stroke are `simulated` (`draw_force` with STR-02's picks at c76c4d3; STR-02 is in rework, not audited). The mechanism at full draw is CAD-02's placement; the rear stop is placed from it here. Both are derived from CAD geometry, not a SolidWorks solve. Post size, 0.5 mm clearance, 3.0 mm pose margin and hole-wall rule are `assumed`. Nothing is `measured`.

**What changed since revision 3** (the whole effect of moving the post band start from z 18.01 to 17.99; `compare_runs.py cad10_r11 cad10_r12`):

| | Revision 3 | Revision 4 |
|---|---|---|
| Post band | z 18.01–23.0; the Tensioner ear top flat (z 18.000) never an obstacle | **z 17.99–23.0**; the ear top flat is an obstacle for every carrier except a post on the ear (`envelope.STAT_BAND_EAR_CARRIER`) |
| What gains footprint at 17.99 | – | Tensioner-1: 630.3 mm². Every other part ≤ 2.0 mm² (chamfer and round-head slivers; `CAD.scratch/r4_newat1799.py`) |
| Point handed to STR for the B(−165, −15) direction | B(−176.5, ±21.0) | **Withdrawn**: flange 0.54 / 0.50 mm over the ear top flat. Now **B(−170.5, ±31.0)**: flange ≥ 3.67 mm to everything, cable clean in all 288 states |
| Nearest clean pair | B(−174.5, ±21.0), "pocket 3 mm long, closed by the screw head" | B(−174.5, ±21.0) unchanged; pocket ends at x −175.3 (+Y) / −175.4 (−Y), closed by the **ear**; 0.28 / 0.32 mm to the ear under the flange |
| "Held from z 9 upward" | stated | **wrong, removed**: the ear is under the flange's rear at z 12.9–18.0; the post must be held at z 18–23 or by a fastener that keeps 0.5 mm to the ear |
| Body-plate regions | 14 720.2 / 13 837.1 mm² | **14 101.2 / 13 194.2** (−619.0 / −642.9: the area over the ears); with margin 12 646.1 / 11 871.0 |
| Everything else (B(−115, 45), B(−95, …) rows, z band, ear-carrier rows 18.05 / 17.03 mm², §4, today's hardware) | | unchanged; largest change 0.01 mm (anchors2 `recommended_nearest` x of B(−165, −15), −174.19 → −174.20). `anchors_check`, `limbw`, `contact`, `passes`, `knobslot`, `posemargin` byte-identical |

**Answer for STR-03.**

| STR-02 anchor | Verdict | Key numbers | Nearest point a post can take |
|---|---|---|---|
| B(−165, −15), max energy | **Not feasible** | 10.71 mm outside. Its cable crosses both body-plate stacks, the BoltGuide, the bolt strip and the other cable at the same z in 288 of 288 states | Nearest clean pair B(−174.5, ±21.0) (37.2 mm), boxed in: 0.90 mm to the front-pin dowel at the rear stop, 1.26 / 1.30 to the ear top flat, 0.28 / 0.32 to the ear below the flange. **Solve at B(−170.5, ±31.0)** (46.3 mm): ≥ 3.67 mm to everything, clean cable, flange clear of the limbs, bracket 18.5 mm from the OutPlateV2 face. A different anchor, needs a new STR solve. Latch zone: waits for TRIG-10 |
| B(−115, 45), max fill | **In free space, no carrier** | 7.40 mm inside (4.40 with the pose margin). Clean cable, 2.28 mm above the lower limb. Mechanism never closer than 42.7 mm | Itself. Needs a bracket from the OutPlateV2 face, 32.5 mm reach. Not buildable until one is drawn and sized |
| B(−95, 60) | **Outside** by 4.47 (7.47 with the margin) | Its own cam sweeps the post from pin x −162.1 to full draw | **B(−102.5, 60.2)**, moved 7.47 mm, flange 3.50 mm from the cam sweep, between the limbs, clean cable |
| B(−95, 75) | **Outside** by 2.54 (5.54 with the margin) | Own cam from pin x −153.6 | **B(−100.5, 75.4)**, moved 5.55 mm, flange gap 3.51, between the limbs, clean cable |
| B(−95, 67.5), not an STR-02 pick | Outside by 3.3–3.5 (6.3–6.5) on its two neighbours' cam paths | No solve exists at this anchor | B(−101.3, 67.8) or B(−101.4, 68.5), depending on the path |

- **Carriers as drawn.** Only the Tensioner ears, and only along the knob slot: a 5.0 mm line per side, B(−188.19, ±27.68/27.78) to B(−192.97, ±26.23/26.33). Today's knob is at the forward end.
- **Anywhere else on the ear is a new Tensioner:** 18.1 / 17.0 mm² per side, and a new hole breaks into today's slot in all of it.
- **Handles: none.** Body plates and between the limbs: no material, new bracket.
- **Free z band for the cable: 16.80 to 23.89.** Track 21.18 (Load) / 21.30 (Preload); knob groove 20.00; limb faces 16.80 and 30.00; primary string from 23.89.
- **Real gaps of today's cable (3D):** lower limb 2.52 mm (Load) and 2.77 (Preload); primary string 1.20 (Preload, at the cam); Tensioner ear 0.75; upper limb 7.43–7.67.
- **Limb width.** Unchanged since revision 1 and confirmed by audit 1: the tip clamps accept 25.0 mm with 0.1 mm of room; a 30 mm strip grows outward only; parts to change are LimbClamp ×4, LimbClampSpacer ×4, M4x12 ×8, the limb parts; retainers and rear holders bear on 22.4 / 22.3 mm.

**Noticed in this revision, beyond the finding.**
1. **A raised post crowds the primary string** (raised in audit 3's "outside the scope"). The groove at z 21.18 recommended for a moved post puts today's knob shape at z 19.18–23.18, and a screw head like today's near 23.68, 0.21 mm under the primary string (23.89). It is now a line in doc §2. Not checked per point, because no post is drawn.

**Noticed and fixed in revision 3, beyond the two findings of audit 2.**
1. **The post band started 0.25 mm above the flange bottom** (z 18.25; the knob flange is z 18.00–22.00). Found when the first rerun gave a "clean" point with 0.42 mm to the front-pin dowel against a 0.5 mm rule: the dowel is round and wider at z 18.0. The band now starts at z 18.01. Effect: nearest clean pair −174.0 → −174.5; new-Tensioner area 27.7 → 18.1 mm²; body-plate areas −0.4 %; no verdict changes. The convergence runs of revisions 1 and 2 could not see this, because both steps started at 18.25.
2. **Moving-part sections had a fixed 0.5 mm step.** They now follow `CAD10_DZ`, so the convergence run halves them too.
3. **The lever and midarm are placed at the rear stop** (audit 2 listed this under "not checked"). Lever top z 13.1 → 15.1, at x −248; they do not reach post height.
4. **The pocket rearward of the nearest clean pair is measured** (doc §1): 3 mm long, closed by the nut-pivot screw head on +Y.

**Noticed, in my lane, not edited (read-only).** Requests on main: STR-1796097306, STR-1796099652, VIS-1796097310, CAD-1796097315, and the correction filed with this revision (see "For the next lane").
1. `TopCylLimbRetainer-2` duplicates `BottomCylLimbRetainer-1` (same transform, 100 % overlap, a stray 8.53 g).
2. OutPlateV2 pivot holes: Ø3.0 on +Y, Ø2.5 on −Y. Latch zone, reported only.
3. Today's knob screw is at the forward end of its slot, and the R 7.5 flange overhangs the ear's top flat by 1.04 mm.
4. **Today's −Y knob nut is 1.40 mm from the rear-pin dowel at the rear stop** (mesh to mesh, as drawn). Nothing touches. A case for the interference check CAD-02 could not run.
5. `draw_force` with the CAD strings ends 2.12 mm and 0.63° from the CAD Load pose; the limbs differ by 5.37 mm at mid-span.
6. The pack mesh `PreloadSecondaryString_PX2__Default.stl` has its cam end 231.7 mm too far forward. Not used here.

## Answers to audit CAD-10.3

| # | Finding / request | What was done | Number now | Where |
|---|---|---|---|---|
| 1 | Post band starts at 18.01 and skips the Tensioner ear top face (18.000) | A section at z 17.99 is added for static parts and the mechanism. `Z_BAND_LO` = 17.985. Tensioner-1 below z 18.005 is excluded only in `STAT_BAND_EAR_CARRIER`, used for the ear-carrier rows (`free_post(..., ear_carrier=True)`) | Ear rows unchanged (18.05 / 17.03 mm², slot axis 5.0 mm free) | `analyse.py` `Z_EAR`, `envelope.py`, `main.py`, `carriers.py` |
| 1a | B(−176.5, ±21.0) is over the ear; the pocket's rearward limit is wrong; the alternatives table is built on it | Withdrawn. Gaps redone at the five pocket points, both sides, to the ear top flat, the ear under the flange and the screw head. The audit's numbers are reproduced to 0.01 mm | B(−174.5): 1.26 / 1.30 (audit 1.27 / 1.31), below 0.28 / 0.32 (0.28 / 0.32). B(−175.5): 0.35 / 0.39 (0.36 / 0.40). B(−176.5): −0.54 / −0.50 (−0.53 / −0.49), below −1.53 / −1.48 (same) | `pocket.py` → `pocket.json` → json `anchors.pocket_static_gaps`; doc §1 |
| 1a' | The point to hand to STR | The pocket is under 1 mm long, and no point near it keeps more than 1.03 mm. `roomy165.py` finds the nearest pair with a 3.5 mm flange gap to everything (the same gap as the recommended B(−95, …) points) and a cable clean in every state | **B(−170.5, ±31.0)**, 46.3 mm from the anchor; 3.67 mm (−Y, front-pin dowel at the rear stop), 3.99 (+Y, Tensioner), ear below 3.00 / 2.98; R 7.5 column z 6.4–22 ≥ 3.47 to the mechanism | `roomy165.py`, json `anchors["roomy_pair_for_B(-165,-15)"]`, `full_draw.posts_against_the_mechanism`; doc §1, §2b |
| 1b | "Held from z 9 upward" cannot be met | Restated: nothing of the R 7.5 column below z 18.0 at B(−174.5, ±21.0). At B(−170.5, ±31.0) a screw stack like today's fits below | 0.28 / 0.32 to the ear; rear-pin dowel overlap up to 3.58 | doc §1 |
| 1c | Body-plate regions include post centres over the ears | Cut out by the new band, not labelled | −619.0 / −642.9 mm² (audit: 585.6 / 607.9 with the flange over the ear top, 620.6 / 643.2 within 0.5 mm of it: the cut matches the 0.5 mm figure) | `carriers.py`; doc §3 |
| 1d | File a third correction to STR | Filed | | request **STR-1796140882** |
| 1e | Say that the far anchors do not move | Said, with the comparison | largest change 0.01 mm | doc header, this report |

The answers to audit CAD-10.2 (all confirmed fixed by audit 3) are in `ops/reports/_archive/CAD-10_v3_2026-12-01.md`.

## Acceptance
- **Read-only; pack first; CAD-02 cited if merged: PASS.**
  - SolidWorks not opened. `find <OneDrive PX2> \( -name "*.SLDPRT" -o -name "*.SLDASM" -o -name "*.SLDDRW" \) -newermt "2026-11-30 07:05" ! -name "~$*"` prints nothing.
  - CAD-02 is merged: cited in json `cad02_cited`, differences ≤ 0.0012 mm (`build_snapshot.py` fails above 0.005).
- **Regions per carrier: PASS.** Tensioner (slot axis as drawn; new-Tensioner area), handles (none), body plates, between the limbs; both sides; bounding part, material, z, holes within 5 mm. The 0.100 mm asymmetry is kept and explained (the Tensioner sits at y −0.050). `carriers.py`, `knobslot.py`; doc §3.
- **Free z band: PASS for Load, Preload, the simulated stroke, CAD-02's full-draw placement and the rear stop.** Unchanged in revision 4. `passes.py`, `fulldraw.py`; doc §2, §2b. Limit: two placed poses, not a SolidWorks solve.
- **Three moved anchors: PASS.** Inside or outside, in the way, nearest point with margin, what the cable crosses, for the pair of posts. B(−165, −15) is reported not feasible; its nearest clean pair and a roomy pair are given with every gap, the Tensioner ear included. `anchors.py`, `anchors2.py`, `search165.py`; doc §1.
- **Limb width room: PASS.** Unchanged. `limbw.py`, `contact.py`; doc §4.
- **Provenance; sources; pytest green: PASS.**
  - Provenance and sources: PASS (every value in the json carries its source; labels as in the header).
  - `python -m pytest -q -p no:cacheprovider` on the final tree: **440 passed, 0 failed**, exit 0 (counted from the 440 progress dots, none F or E; `-q` set twice prints no count line) (log `CAD.scratch/pytest_cad10_r4.txt`).
  - Request **CORE-1796110814** was done by CORE-23 (state `done`, merged into main): `px2_twin/core/drift.py` now lists `2026-12-01_anchor_envelope.json` in `KNOWN_SNAPSHOTS` as "not a CAD reading". The earlier failure (`tests/test_drift.py::test_cad02_snapshot_and_cad01_pack_are_classified_and_read`, 278 passed / 1 failed, log `CAD.scratch/pytest_cad10_r3.txt`) is gone. Nothing in this lane's content was edited to get there.
  - The merges of origin/main since revision 3 (`c7e4c1a..HEAD`) touched none of `px2_twin/sims/draw_force`, `data/cad_exports`, `data/cad_snapshots`, `docs/cad` (`git diff --stat c7e4c1a HEAD -- <those>` prints nothing). The chain rerun after the 10:02 merge (`CAD.scratch/cad10_r11`) gave a byte-identical snapshot and figure.
  - The tools of this task are not imported by any test.
  - Reproduction and convergence: last section.

## Assumptions
- **Post.** Today's CableKnob: flange R 7.5 (CAD). Keep-out R 8.0 = 7.5 + 0.5 clearance, `assumed`. Groove at z 20.00 as today's, `assumed` for moved posts (21.18 recommended).
- **Pose margin 3.0 mm,** `assumed`, sized on a `simulated`-against-CAD difference of 2.30 mm. Applied to the cams, clamp stacks and limbs. Not applied to static parts or to the mechanism (those keep 0.5 mm): the rear stop is the end of the slot, the pin cannot pass it.
- **Rear stop.** Rear pin at `pin_paths.rear.x_from` (CAD-02, from the OutPlateV2 slot end cap). Carriage groups translated; lever and midarm by closure. Derived from CAD geometry.
- **New hole on the ear.** M6 clearance R 3.2 + 3.0 mm wall, `assumed`.
- **Post height band.** z 17.99–23.0. Static parts and the mechanism sectioned at 17.99, 18.0, 18.01 and every 0.25 mm from 18.25. A face at 18.00 under the flange (zero clearance) is an obstacle unless it is the post's own carrier.
- **Roomy-pair rule.** Flange ≥ 3.5 mm (0.5 clearance + 3.0) from everything, `assumed`, the same gap the B(−95, …) recommendations keep.
- **Moving parts.** CAD Load meshes of the cam and tip clamp stack re-posed on the `draw_force` path, `simulated`. Every third state for the sweeps, every state for the cable checks.
- **Limb footprint.** Sim centreline plus a 45 mm rigid extension, ±2.5 mm, united with the CAD Load and Preload limbs.
- **Bolt path.** No bolt part in the CAD: the strip \|y\| ≤ 3.40 from the string at the nut forward.
- **STR-02 picks.** From `docs/strings/map.md` §5 at c76c4d3. If the picks move, `runsims.py` needs the new values and the chain reruns in about 10 minutes.
- **−Y side.** The +Y stroke mirrored. The 0.100 mm is in the static regions only.

## Alternatives considered
- **Which point to hand to STR for the B(−165, −15) direction** (revision 4).

| Candidate | Smallest flange gaps | Distance from the anchor | Cable | Pick |
|---|---|---|---|---|
| B(−174.5, ±21.0), the nearest clean | 0.90 (front-pin dowel, rear stop), 1.26 (ear top flat), 0.28 (ear under the flange; holding from below impossible) | 37.2 | clean, all states | no: under 1.3 mm to three parts |
| B(−174.5, ±21.5), best in that pocket | 1.03 to everything (scratch scan) | 37.7 | clean, every 4th state | no: same box |
| B(−176.5, ±21.0), revision 3 | −0.54 (over the ear) | 37.8 | – | withdrawn |
| **B(−170.5, ±31.0)** | 3.67 (front-pin dowel, rear stop), 3.99 (Tensioner), 2.98 (ear below) | 46.3 | clean, all states | **yes** |

- **Band start in revision 4: 17.99, or 18.00 exactly.** A section exactly on a face is degenerate. 17.99 catches the face under the flange and nothing else of note (≤ 2 mm² for other parts). Chosen: 17.99, with the ear excluded only for ear-carried posts. Logged as a decision.
- **(Revision 3) Band start: leave at 18.25 and add only the mechanism at 18.0, or start the whole band at 18.01.** The first hides the same defect for static parts (chamfers and round heads are wider below 18.25 too). Chosen: the whole band. Logged as a decision.
- **Margin on the mechanism: 0.5 mm clearance, or the 3.0 mm pose margin.** The pose margin covers a simulated pose; the rear stop is a hard geometric end. Chosen: 0.5 mm, with the gaps at each pose in the table and the mid-pocket point recommended.

## What I did not do or check
- **No SolidWorks solve or interference check at full draw or at the rear stop.** Both poses are placed from CAD geometry. CAD-02's open points (closer-bushing orientation) carry over.
- **Between the two rear poses the lever and midarm are not swept** (they turn 6.1°). They are below z 15.1 and rear of x −225 above z 6.4, away from every post in this file.
- **Between stow and the rear stop** only the front pin's travel is swept. A bracket that hangs below the plate top is not checked against the lever's swing. No bracket is drawn.
- **The pocket scan around B(−174.5, ±21.0)** (best 1.03 mm at B(−174.5, ±21.5)) is a scratch check (`CAD.scratch/r4_scan.py`), not part of the chain. Its cable was checked every fourth state.
- **Roomy-pair search** stops at the first clean point on a 0.5 mm grid. It is not optimised beyond that. The bracket for it (18.5 mm from the OutPlateV2 face, latch zone) is not drawn.
- **A post resting on both a bracket and the ear corner by design** is not offered. That is a design choice for STR-03 and CAD.
- **The convergence run at `CAD10_DZ=0.125`** was not redone for revision 4. The change is one added level (17.99), not a step change; the revision 3 run showed 0.02 % on areas and 0.08 mm on points.
- **Bracket design, strength and stiffness.** Not done.
- **The cam path at a moved post.** Only STR can re-solve.
- **The second pick at B(−95, 75)** (6 mm limb, Ls 64.05) and the 0.77 % anchors. Not run.
- **The pose margin away from full draw.** 3.0 mm covers the one comparison that exists.
- **The −Y side through the stroke** is a mirror of +Y.
- **Sweep sampling** (every third state): checked by audit 1 against every state, not redone.
- **The pack README** was not edited for the wrong Preload cable mesh (request CAD-1796097315).

## For the next lane
- **STR-03.**
  - B(−165, −15): not feasible. If the direction is wanted, re-solve at **B(−170.5, ±31.0)**. Do not use B(−176.5, ±21.0) (request STR-1796109602; over the Tensioner ear) or B(−171.5, ±21.0) (STR-1796099652; collides at the rear stop). Third correction filed: **STR-1796140882**.
  - A raised post (groove 21.18) must keep its top and any screw head clear of the primary string at 23.89.
  - B(−115, 45): free space, clean cable, no carrier. Not buildable until a bracket exists. Its seat on the plate face is z 20.0–23.0 or z 9.0–14.0.
  - B(−95, 60) and B(−95, 75): use B(−102.5, 60.2) and B(−100.5, 75.4), both between the limbs, and re-solve there. STR-02's rework keep-out (42.57 mm from the axle path) is stricter and excludes these too (35.4–36.6 mm).
  - New posts: groove at z 21.18.
  - Limb width above 25 mm: the parts in doc §4.
- **CAD (later edit tasks).** Stray `TopCylLimbRetainer-2`; Ø3.0 / Ø2.5 pivot holes (after TRIG-10); knob flange overhang and slot end; the −Y nut 1.40 mm from the rear-pin dowel; the Preload cable mesh; a bracket for B(−115, 45) if STR-03 picks it; an interference check at the rear stop once a task may drive the linkage.
- **VIS.** Do not draw `PreloadSecondaryString` in Preload from pack v1.
- **Everyone.** Snapshot keys: `z_band`, `carriers`, `anchors`, `limb_width`, `full_draw` (now with `rear_stop` and a `rear_stop` column in every table), `pose_margin`, `cad02_cited`. Polygons are GeoJSON-like in B (x, y).

## Reproduction and convergence
- **Reproduction.** Revision 4's chain ran from empty folders with the committed tools: `CAD.scratch/cad10_r13` (the committed snapshot and figure) and `cad10_r14`. The snapshot, the figure and all 14 json outputs of `cad10_r14` are byte-identical to `cad10_r13` and to the committed files (`cmp`). `cad10_r12` (the same tools before `roomy165.py` was added) gives byte-identical `carriers`, `anchors2`, `search165`, `pocket` and `roomy165` json.
- **Convergence.** Not rerun for revision 4 (see above). Revision 3's run (`cad10_r9` against `cad10_r9dz`): areas at most 0.02 %, distances 0.01 mm, recommended points 0.08 mm.
- **Independent cross-check.** Audit 3's ear gaps (its own section code, `r3_posts.py`) are reproduced to 0.01 mm, and its region overlap (620.6 / 643.2 mm² within 0.5 mm of the ear) matches the area cut here (619.0 / 642.9) to 1.6 mm².
- **PC.** The full pytest took about 30 minutes with 28–36 python processes on the PC (event recorded). Each chain took about 20 minutes with three running side by side (about 8 alone in revision 2); `fulldraw.py` is the slow step. No SolidWorks call was made, so no hang to report.
