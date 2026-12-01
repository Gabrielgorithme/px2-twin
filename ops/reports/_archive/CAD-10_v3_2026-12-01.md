# CAD-10 Cable-anchor envelope and limb width room (read-only)
Branch `task/CAD-10`, 2026-12-01, MSI. Revision 3: answers audit `ops/audits/CAD-10.2.md` (REWORK, two findings). Three rework commits on top of revision 2; resubmitted after CORE-23 merged (no content change). Earlier reports: `ops/reports/_archive/CAD-10_v1_2026-12-01.md`, `CAD-10_v2_2026-12-01.md` (v2 holds the answers to audit CAD-10.1, all confirmed fixed by audit 2).

SolidWorks was not opened and the lock was not taken: everything comes from the export pack and from CAD-02's merged snapshot.

## Result

**Outputs.**
- `data/cad_snapshots/2026-12-01_anchor_envelope.json` (revision r3).
- `docs/cad/anchor_envelope.md`, with one top view `docs/cad/anchor_envelope_top.png`.
- Tools: `data/cad_exports/tools/cad10/` (README gives the order; `run_chain.sh` runs it all).

**Provenance.** Geometry is read from the CAD (pack `2026-11-30_v1`; CAD-02 snapshot `2026-12-01_asbuilt.json`). Poses through the stroke are `simulated` (`draw_force` with STR-02's picks at c76c4d3; STR-02 is in rework, not audited). The mechanism at full draw is CAD-02's placement; the rear stop is placed from it here. Both are derived from CAD geometry, not a SolidWorks solve. Post size, 0.5 mm clearance, 3.0 mm pose margin and hole-wall rule are `assumed`. Nothing is `measured`.

**What changed since revision 2.**

| | Revision 2 | Revision 3 |
|---|---|---|
| Rearmost pose of the mechanism in the keep-out | full draw, rear pin x −180.79 | **rear stop, rear pin x −183.52**, 2.7253 mm further back; lever and midarm placed there too (crank 139.7°) |
| Nearest clean pair for B(−165, −15) | B(−171.5, ±21.0): −Y flange **1.95 mm inside** the front-pin dowel at the rear stop | **B(−174.5, ±21.0)**, 37.2 mm from the anchor; −Y flange 0.90 mm from that dowel at the rear stop. Suggested instead: **B(−176.5, ±21.0)**, 2.86 mm there and 1.96 mm to the nut-pivot screw head |
| B(−165, −15) to the envelope | 8.42 mm outside | 10.71 mm outside |
| Today's −Y M6 nut to the rear-pin dowel | 3.29 mm (full draw only) | 3.29 mm at full draw, **1.40 mm at the rear stop** |
| Post band | z 18.25–23.0 | z 18.01–23.0 (the flange starts at 18.00) |
| New-Tensioner area on the ear | 27.7 / 27.8 mm² | 18.1 / 17.0 mm² |
| Body-plate regions | 14 782 / 13 925 mm² | 14 720 / 13 837 mm² |
| B(−115, 45), B(−95, 60), B(−95, 75): verdicts and recommended points | | unchanged (largest change 0.01 mm; own tip clamp gap of B(−115, 45) 6.96 → 6.83) |

**Answer for STR-03.**

| STR-02 anchor | Verdict | Key numbers | Nearest point a post can take |
|---|---|---|---|
| B(−165, −15), max energy | **Not feasible** | 10.71 mm outside. Its cable crosses both body-plate stacks, the BoltGuide, the bolt strip and the other cable at the same z in 288 of 288 states | A pocket at \|y\| 21.0 from x −174.5 to −177.5, each post on its own cam's side. Nearest B(−174.5, ±21.0); **solve at B(−176.5, ±21.0)**. A different anchor, needs a new STR solve. Nothing may hang below z 9 there. Latch zone: waits for TRIG-10 |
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

**Noticed and fixed in this revision, beyond the two findings.**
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

## Answers to audit CAD-10.2

| # | Finding | What was done | Number now | Where |
|---|---|---|---|---|
| 1 | Keep-out stopped at full draw; the carriage goes 2.73 mm further, to the rear stop | `mech.py` places a rear-stop pose and sweeps every part of the groups `carriage`, `front_pin_sliders`, `rear_pin_sliders`, `closer_bushings` from full draw to it. The front-pin hardware is swept from the rear stop forward. Lever and midarm are kept out in both poses | Rear pin −183.5197, front pin −163.5197, crank 139.7° | `mech.py` (`DX_REAR`, `placed(…, 'rear_stop')`, `slices`), json `full_draw.rear_stop` |
| 1a | B(−171.5, ±21.0) collides at the rear stop | Replaced everywhere. The first rerun reproduced the audit's B(−174.0, ±21.0); with the band fix it is B(−174.5, ±21.0). Flange, screw-stack and bracket-seat numbers redone there and at 1, 2, 3, 4 mm further rearward | Flange gap at the rear stop 2.93 (+Y) / 0.90 (−Y); R 7.5 column z 6.4–22: −0.60 / −3.58 at full draw, 1.26 / −1.09 at the rear stop | `search165.py`, `fulldraw.py`; doc §1, §2b |
| 1b | Inner edge of the body-plate regions rear of x −164 | Follows from the sweep | 14 773.3 / 13 900.1 mm² with the rear stop alone (audit: 14 773.3 / 13 899.9); 14 720.2 / 13 837.1 with the band fix | `carriers.py`; doc §3 |
| 1c | Today's hardware quoted at full draw only | Tables at stow, full draw and rear stop | −Y nut 3.29 → 1.40; −Y screw 5.63 → 4.06; −Y washer 5.18 → 4.27; +Y nut 7.64 → 7.18. The audit's four numbers exactly | `fulldraw.py`, json `full_draw.todays_knob_hardware_nearest_mechanism_part`; doc §2b, §5 |
| 1d | Doc said "whole straight travel", code started at full draw | Code and doc now both start at the rear stop (pin x −163.52; hardware back to x −167.06) | | `mech.py` `DX_STRAIGHT`, doc §2b |
| 1e | Second correction to STR for request STR-1796099652 | Filed with this revision | | `ops/requests` |
| 1f | Say that lever and midarm are not placed at the rear stop | They are placed now, by closure (crank 86.40, midarm 125.40) | Lever top z 15.09, midarm 9.99 | `mech.py` `_closure`, `rear_stop_summary` |
| 2 | z-band gaps missed the top of the band | `footprint()` sections both ends of the band (1e-4 inside a part's own end face) | Today's knob at full draw 11.47 (+Y) / 11.56 (−Y); audit: at most 11.49 / 11.58. Was 11.66 / 11.75 | `fulldraw.py` |

## Acceptance
- **Read-only; pack first; CAD-02 cited if merged: PASS.**
  - SolidWorks not opened. `find <OneDrive PX2> \( -name "*.SLDPRT" -o -name "*.SLDASM" -o -name "*.SLDDRW" \) -newermt "2026-11-30 07:05" ! -name "~$*"` prints nothing.
  - CAD-02 is merged: cited in json `cad02_cited`, differences ≤ 0.0012 mm (`build_snapshot.py` fails above 0.005).
- **Regions per carrier: PASS.** Tensioner (slot axis as drawn; new-Tensioner area), handles (none), body plates, between the limbs; both sides; bounding part, material, z, holes within 5 mm. The 0.100 mm asymmetry is kept and explained (the Tensioner sits at y −0.050). `carriers.py`, `knobslot.py`; doc §3.
- **Free z band: PASS for Load, Preload, the simulated stroke, CAD-02's full-draw placement and the rear stop.** `passes.py`, `fulldraw.py`; doc §2, §2b. Limit: two placed poses, not a SolidWorks solve.
- **Three moved anchors: PASS.** Inside or outside, in the way, nearest point with margin, what the cable crosses, for the pair of posts. B(−165, −15) is reported not feasible. `anchors.py`, `anchors2.py`, `search165.py`; doc §1.
- **Limb width room: PASS.** Unchanged. `limbw.py`, `contact.py`; doc §4.
- **Provenance; sources; pytest green: PASS.**
  - Provenance and sources: PASS (every value in the json carries its source; labels as in the header).
  - `python -m pytest -q` on the final tree, after merging origin/main with CORE-23: **365 passed, 0 failed**, exit 0 (log `CAD.scratch/pytest_cad10_r3b.txt`; pytest prints no count line with `-q` twice, the count is the 365 progress dots, none F or E).
  - Request **CORE-1796110814** was done by CORE-23 (state `done`, merged into main): `px2_twin/core/drift.py` now lists `2026-12-01_anchor_envelope.json` in `KNOWN_SNAPSHOTS` as "not a CAD reading". The earlier failure (`tests/test_drift.py::test_cad02_snapshot_and_cad01_pack_are_classified_and_read`, 278 passed / 1 failed, log `CAD.scratch/pytest_cad10_r3.txt`) is gone. Nothing in this lane's content was edited to get there.
  - The merges of origin/main since revision 3 (`c7e4c1a..HEAD`) touched none of `px2_twin/sims/draw_force`, `data/cad_exports`, `data/cad_snapshots`, `docs/cad` (`git diff --stat c7e4c1a HEAD -- <those>` prints nothing). The chain rerun after the 10:02 merge (`CAD.scratch/cad10_r11`) gave a byte-identical snapshot and figure.
  - The tools of this task are not imported by any test.
  - Reproduction and convergence: last section.

## Assumptions
- **Post.** Today's CableKnob: flange R 7.5 (CAD). Keep-out R 8.0 = 7.5 + 0.5 clearance, `assumed`. Groove at z 20.00 as today's, `assumed` for moved posts (21.18 recommended).
- **Pose margin 3.0 mm,** `assumed`, sized on a `simulated`-against-CAD difference of 2.30 mm. Applied to the cams, clamp stacks and limbs. Not applied to static parts or to the mechanism (those keep 0.5 mm): the rear stop is the end of the slot, the pin cannot pass it.
- **Rear stop.** Rear pin at `pin_paths.rear.x_from` (CAD-02, from the OutPlateV2 slot end cap). Carriage groups translated; lever and midarm by closure. Derived from CAD geometry.
- **New hole on the ear.** M6 clearance R 3.2 + 3.0 mm wall, `assumed`.
- **Post height band.** z 18.01–23.0. Static parts and the mechanism sectioned at 18.01 and every 0.25 mm from 18.25.
- **Moving parts.** CAD Load meshes of the cam and tip clamp stack re-posed on the `draw_force` path, `simulated`. Every third state for the sweeps, every state for the cable checks.
- **Limb footprint.** Sim centreline plus a 45 mm rigid extension, ±2.5 mm, united with the CAD Load and Preload limbs.
- **Bolt path.** No bolt part in the CAD: the strip \|y\| ≤ 3.40 from the string at the nut forward.
- **STR-02 picks.** From `docs/strings/map.md` §5 at c76c4d3. If the picks move, `runsims.py` needs the new values and the chain reruns in about 10 minutes.
- **−Y side.** The +Y stroke mirrored. The 0.100 mm is in the static regions only.

## Alternatives considered
- **Which point to hand to STR for the B(−165, −15) direction.**

| Candidate | Flange to the mechanism, worst pose | To the nut-pivot screw head (static; `pocket.py`) | Pick |
|---|---|---|---|
| B(−174.5, ±21.0), the nearest | 0.90 mm (−Y, rear stop) | 3.63 mm | no: under 1 mm to a part that moves |
| B(−176.5, ±21.0) | 2.86 mm | 1.96 mm | **yes**: the larger gap goes to the part that moves |
| B(−177.5, ±21.0), rear end | 3.50 mm | 1.17 mm | no: trades one tight gap for another |

- **Band start: leave at 18.25 and add only the mechanism at 18.0, or start the whole band at 18.01.** The first hides the same defect for static parts (chamfers and round heads are wider below 18.25 too). Chosen: the whole band. Logged as a decision.
- **Margin on the mechanism: 0.5 mm clearance, or the 3.0 mm pose margin.** The pose margin covers a simulated pose; the rear stop is a hard geometric end. Chosen: 0.5 mm, with the gaps at each pose in the table and the mid-pocket point recommended.

## What I did not do or check
- **No SolidWorks solve or interference check at full draw or at the rear stop.** Both poses are placed from CAD geometry. CAD-02's open points (closer-bushing orientation) carry over.
- **Between the two rear poses the lever and midarm are not swept** (they turn 6.1°). They are below z 15.1 and rear of x −225 above z 6.4, away from every post in this file.
- **Between stow and the rear stop** only the front pin's travel is swept. A bracket that hangs below the plate top is not checked against the lever's swing. No bracket is drawn.
- **Cable at the rearward pocket points** (B(−175.5 … −177.5, ±21.0)): checked every fourth state, not every state. The nearest point is checked at every state.
- **Bracket design, strength and stiffness.** Not done.
- **The cam path at a moved post.** Only STR can re-solve.
- **The second pick at B(−95, 75)** (6 mm limb, Ls 64.05) and the 0.77 % anchors. Not run.
- **The pose margin away from full draw.** 3.0 mm covers the one comparison that exists.
- **The −Y side through the stroke** is a mirror of +Y.
- **Sweep sampling** (every third state): checked by audit 1 against every state, not redone.
- **The pack README** was not edited for the wrong Preload cable mesh (request CAD-1796097315).

## For the next lane
- **STR-03.**
  - B(−165, −15): not feasible. If the direction is wanted, re-solve at **B(−176.5, ±21.0)**. Do not use B(−171.5, ±21.0) from request STR-1796099652: it collides with the front-pin dowel at the rear stop. A correcting request is filed.
  - B(−115, 45): free space, clean cable, no carrier. Not buildable until a bracket exists. Its seat on the plate face is z 20.0–23.0 or z 9.0–14.0.
  - B(−95, 60) and B(−95, 75): use B(−102.5, 60.2) and B(−100.5, 75.4), both between the limbs, and re-solve there. STR-02's rework keep-out (42.57 mm from the axle path) is stricter and excludes these too (35.4–36.6 mm).
  - New posts: groove at z 21.18.
  - Limb width above 25 mm: the parts in doc §4.
- **CAD (later edit tasks).** Stray `TopCylLimbRetainer-2`; Ø3.0 / Ø2.5 pivot holes (after TRIG-10); knob flange overhang and slot end; the −Y nut 1.40 mm from the rear-pin dowel; the Preload cable mesh; a bracket for B(−115, 45) if STR-03 picks it; an interference check at the rear stop once a task may drive the linkage.
- **VIS.** Do not draw `PreloadSecondaryString` in Preload from pack v1.
- **Everyone.** Snapshot keys: `z_band`, `carriers`, `anchors`, `limb_width`, `full_draw` (now with `rear_stop` and a `rear_stop` column in every table), `pose_margin`, `cad02_cited`. Polygons are GeoJSON-like in B (x, y).

## Reproduction and convergence
- **Reproduction.** The chain was run twice from empty folders with the committed tools (`bash data/cad_exports/tools/cad10/run_chain.sh <tools/cad10> <python>`; folders `CAD.scratch/cad10_r9` and `cad10_r10`). All 12 json outputs and the figure are byte-identical between the two runs (`cmp`, 13 of 13). The committed snapshot and figure are those of `cad10_r9`.
- **Convergence** (section step 0.25 mm against 0.125 mm for static and moving parts, `CAD10_DZ=0.125`, `compare_runs.py cad10_r9 cad10_r9dz`):
  - region areas change by at most 3.1 mm² of 13 837 (0.02 %);
  - envelope distances by at most 0.01 mm;
  - recommended points by at most 0.08 mm (the B(−95, 67.5) point on the 75 path, in y);
  - the nearest clean pair stays B(−174.5, ±21.0); no inside/outside or clean/not-clean verdict changes.
- **Independent cross-check.** The rear-stop numbers of audit 2 (its own placement and distance code) are reproduced by the committed tools: hardware gaps 1.40, 4.06, 4.27, 7.18; body-plate areas to 0.2 mm²; nearest clean pair B(−174.0, ±21.0) before the band fix.
- **PC.** The full pytest took about 30 minutes with 28–36 python processes on the PC (event recorded). Each chain took about 20 minutes with three running side by side (about 8 alone in revision 2); `fulldraw.py` is the slow step. No SolidWorks call was made, so no hang to report.
