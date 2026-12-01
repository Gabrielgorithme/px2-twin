# Audit CAD-11 #1 — REWORK

Branch `task/CAD-11`, commit `b80ecbb3567beb3f10afee9a94b34c3e93647ba0` (base `b8ad133d6a9c`), 2026-12-01, auditor AUD-M on MSI.
Scripts in `C:\PX2work\run\AUD-M.scratch\CAD-11\`. `PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`.

Three findings, all small in magnitude, none of which changes the task's main answers. Two are wrong numbers in keys that STR is told to load (F1, F2), and F2 has already reached STR-12. The third is a stale request that contradicts the snapshot. The main answers stand and I reproduced them from an independent source: the primary track (R6 only to 132.08°, then a 23.046 straight and the R8 hub), the sharp hook edge at |y| 10.0, the kink rule, the right tip clamps and the missing nock.

## What it has to do (A.1, my words)

This is a read-only measurement task. It must take, from the part documents (sketches, feature dimensions, analytic faces, not the display mesh), the numbers the string sims and the trigger need, and hand them over as loadable keys and requests:
- **LeftCam cable track:** where R28 ends, what follows it, and whether a seated cord can bear there (groove present, depth).
- **LeftCam primary track:** where the R6 really ends, what follows, both groove ends, and the guided length. Also the flat at 180° and the groove at the rear-stop wrap (179.94°), and the primary pitch curve as keys.
- **Carriage hooks (PlateSliderV3 / _M):**
  - what the Ø3 cord touches, and the y of the edge where it leaves toward the cam, with its edge break;
  - the x-z seat profile, set against handoff C(−2.8, 19.5) and latch_contact;
  - whether anything between the plates touches the string;
  - what backs each 1.9 mm plate against an inward y load at seat height;
  - one section with the cord drawn.
- **Kink construction:** hook and nut on one rule.
- **Nock:** in the CAD, or ask Gabriel.
- **Right-hand tip clamps and mirror planes:** confirm or correct audit CAD-09.2 out-of-scope 1.
- **Process:** both sides read, sources on every value, nothing measured, no save, pytest green. Requests go to STR and TRIG with keys, and findings go to SUP.

## Assumptions: mine vs the builder's

| Item | Mine (primary source) | Builder | Agree? |
|---|---|---|---|
| Cam frame | LeftCam part x-y; HANDOFF §2 r0 (0.175003, 0.984568) | same, checked to 2e-5 | yes |
| Groove section | STEP: tube R1.49 split at part z ±2.09/±2.11, width 3.0 (z 0.6..3.6 primary, −3.6..−0.6 cable); cord centre on outline | 3.0 × 1.5, Fillet4 R1.49, cord centre on outline to 0.007 | yes |
| Primary track | STEP (PX2.STEP, 2026-11-15, independent of the builder's API dumps): R33 270→180; flat x −32.55 (tube centre, 0.007 inside the outline), 6.86 between the 0.02 mm split slivers, i.e. 6.88 on the pitch; R6 180→132.08 (tangent foot; bottom vertex 131.83 is the 0.02 mm split band); straight dir (0.7422, 0.6702), **23.046** between tangent feet; R8 hub centre (−8.1149, 21.332), groove to ≈ −21.8° with a cap plane through (−0.6867, 18.3618) | same to 0.001 mm / 0.01° | yes |
| Cable track | STEP: R8 204.3→326.7; R28 −33.3→56.53; R5 (8.808, 18.7569) internally tangent (centres 23.0003 apart); **full-depth floor ends at 148.8°, where a Fillet4 z-axis cylinder r 1.49 rounds the end**; the round reaches the cap at 166.1° | R5 56.53→166.12, "grooved to the same depth", 9.564 mm | **no → F1** |
| Hook edge break | STEP PlateSliderV3 (28 faces) and _M (30 faces): every cylinder axis along the plate normal, only the countersink cone added on _M, so the edges at the faces are sharp. Seat arc spacing 2.0906 (builder 2.0905), lip to upper arc 2.3202 (2.3203) | sharp, same arcs | yes |
| Kink, hook | sharp edge at \|y\| 10.0, cord arc R1.5 about it | same | yes |
| Kink, nut | builder's raw NutV2: Boss-Extrude1 6.8 (±3.4), concave R2.25 face, Fillet4 torus R2.75/r0.5 centred at part z ±2.9, so the cord arc is R2.0 about y ±2.9 | same | yes |
| What backs the plates | SliderSpacer is the only zero-gap neighbour; its R3 corner comes **2.728** above the notch bottom, least gap to the cord **5.605** | 2.89 above, gap 5.85 | **no → F2** |
| Seat | two seats, by friction (CAD-09) | snapshot: two seats; requests to TRIG/STR: one seat | **no → F3** |
| Nock | none of 211 components in CAD-01 transforms; no bolt/nock part in `Components\` | none | yes |
| Parts unchanged | 13 parts dated 2026-11-29 16:05 … 2026-11-30 06:44; today's saves are CAD-03's (4 assemblies, MidPlateV2 pair) | same | yes |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| F1 | **The cable groove after R28 is reported as full depth to 166.12°. A seated cord can only reach 148.80°** (acceptance line 2, "whether a cable may bear on it (groove present there or not, groove depth)"). Cut-Sweep1 ends at 166.12°, but Fillet4 R1.49 rounds the end-wall/floor corner. Its face is a z-axis cylinder r 1.49 whose axis lies on the R5 pitch circle at 148.80°: 166.12 − asin(1.49/4.99) = 148.75. From there the floor rises toward the lip. Depth below the outline is 1.43 at 155°, 1.23 at 160°, 0.89 at 164° and 0.35 at 166.1°, then solid past the cap; a seated cord needs 1.5. A Ø3 cord centred on the pitch past 148.80° is in solid. The builder names the round ("Fillet4 rounds that end") but does not apply it. Keys STR is told to load are affected:<br>• `cam.cable_track.R5_corner` (`a_to_deg` 166.118, `len_mm` 9.5636, `cable_may_bear` "grooved to the same depth");<br>• `path_from_open_end[0]`;<br>• `length_fixed_point_to_groove_end_mm`.<br>Request STR-1796117535 (2) carries the same "to 166.118 deg". Same pattern at the primary's anchor end (`open_end_2`, stated 85.689° on R7.5): the round is at (2.04, 7.21), cord limit 74.2°. That end is past the twin's fixed point, so no consequence there. Today's consequence is nil: in every STR-02.2 solve the cable leaves R28 at −6.8° to 48.7°. But this is the exact question asked, in a key that is loaded. | Cord-seated end on R5: **148.80°** (stated 166.118).<br>Seated R5 length: **8.052** (stated 9.5636).<br>Fixed point to last seated position: **69.072** (stated 70.584).<br>Fillet4 face in the builder's own raw read: z-cyl r 1.49 at (4.5368, 21.3438), r 4.9935 from the R5 centre. The STEP has the same face (#94407), with groove-bottom vertex (5.8112, 20.5719) at 148.8°. | `PY C:\PX2work\run\AUD-M.scratch\CAD-11\cable_end.py` (reads `cad11_leftcam_faces.json` and the snapshot).<br>Independent: `PY C:\PX2work\run\AUD-M.scratch\CAD-11\step_cam.py LeftCam`, then face 94407 and torus 12597/20491 in `step_LeftCam_faces.json` |
| F2 | **SliderSpacer clearance and height are wrong; STR-12 already quotes them** (acceptance lines 4 and SUP 06:55 (b): "the parts between and beside the plates at that height, the gaps in y"). Two errors in `build_cad11.py`:<br>• `cord_gap()` measures the R3 corners as `|p − c| − 3`, then adds and subtracts 1.5, so the corners never lose the cord radius. It also takes the min over full circles, not the arc spans.<br>• `C_z_range`, and the "lower edge 2.89 above" derived from it, take the straight-side ends and miss the R3 arc extremes.<br>The conclusion "nothing touches the string" stands. The numbers do not, and STR-12 (`docs/strings/baseline.md` lines 613 and 623 on `task/STR-12`, and request CAD-1796125316) uses "2.89 (spacer lower edge)" to bracket the notch-edge bending span. | Least gap to the cord at the notch-bottom seat: **5.605**, stated 5.85; the nearest point is the R3 corner at C(3.198, 22.696).<br>At the no-sliding seat: **5.327**, stated 5.487.<br>Spacer lower edge above the notch bottom: **2.728**, stated 2.89.<br>Spacer z_C range: **21.397…26.912**, stated 21.563…26.746. The top is flush with the plate top 26.91.<br>The x figure, 4.84, is right. | Scratch copy: `git -C C:\PX2work\wt\AUD-M archive b80ecbb data/cad_exports/2026-12-01_CAD-11_raw data/cad_exports/tools/build_cad11.py data/cad_exports/2026-11-30_v1/transforms.json data/cad_snapshots docs/cad \| tar -x -C C:\PX2work\run\AUD-M.scratch\CAD-11\repo`, then from `...\CAD-11\repo`: `PY ..\spacer_gap2.py` (runs the builder in-process; samples the two R3 cylinders inside their face boxes) |
| F3 | **The requests to TRIG and STR still carry the single-seat claim that the builder withdrew** (acceptance line 6, the requests are deliverables; North Star 6). TRIG-1796117545 says "Cord seated under a forward pull: centre C(−2.656, 18.669)". STR-1796117535 (4) says "Seated cord centre C(−2.656, 18.669)". After CAD-09 merged, the snapshot and report replaced this with two seats: μ < 0.1795 → (−2.656, 18.669), above that → (−2.785, 19.389). The report says the first text "holds only below μ 0.1795". No correction request was filed. TRIG now holds CAD-09's correct two-seat request (TRIG-1796101133, 05:58) followed by CAD-11's later single-seat one (10:32), which contradicts it. TRIG-13, the consumer, has not started yet, so a correction costs nothing now. The STR request also carries the F1 and F2 numbers. | Seats differ by 0.72 mm in z at the handover to the nut (CAD-09). No request after 10:33 from CAD mentions 19.389 or 0.1795. | `type C:\PX2work\main\ops\requests\done\TRIG-1796117545.md`; `type ...\done\STR-1796117535.md`; against snapshot key `hooks.seat_choice` and report line 43; `grep -l -E "19\.389\|0\.1795" C:\PX2work\main\ops\requests\*.md C:\PX2work\main\ops\requests\done\*.md` → only CAD-09's TRIG-1796101133 and CORE-1796101143 |

**What would close them.**
- **F1:** give the R5 cord-seated end (148.80°) and the length to it. Say that 148.80 → 166.12 is the Fillet4 end round, where the depth tapers to 0. Treat the primary anchor end the same way, marked as beyond the fixed point.
- **F2:** fix `cord_gap()` and the z range, then rebuild.
- **F1 to F3, requests:** one correction request each to STR and TRIG, superseding the 10:32 ones (two seats, the F1 end, the F2 numbers). Say in it that STR-12's 2.89 is 2.728.

## Checked and fine

- **C. Reproduction.** `build_cad11.py` rerun in a scratch copy of b80ecbb gives 29/29 checks. The snapshot and both PNGs are byte-identical to the branch.
- **Primary track, against an independent source.** I read the LeftCam B-rep from `OneDrive\PX2\STEP\PX2.STEP` with my own parser (`step_cam.py`). The R6 runs 180 → 132.08° (tangent foot). The straight is 23.046 between the tangent feet of the R6 and R8 tubes. The R8 hub groove ends at the cap plane through (−0.6867, 18.3618). Guided length: 51.836 + 6.879 + 5.018 + 23.046 + 21.485 = 108.264. The twin's R6 past 132.08° has no face on the body. So finding 2 to SUP stands: the twin and HANDOFF 3.1 pitch curve is wrong past 132.08°.
- **Flat at 180° and R33.** Both are grooved (STEP cylinder #138315, axis (0, −1, 0)), so nothing ends in the rear-stop wrap at 179.94°.
- **Cable track, apart from F1.** R8 204.1 → 326.7, R28 to 56.528, and the R5 internally tangent (23.0003). STR's mesh samples are reproduced from the R5 floor: r 26.17 at 60°, 23.64 at 65°, against STR's 26.18 and 23.7.
- **Hook edge break.** Sharp on both plates, from the STEP faces. This is independent of the builder's feature read.
- **Hook seat geometry.** In-plane distances between seat arcs and lip match the STEP to 1e-4.
- **Kink construction.** Hooks: y ±10.0, R1.5. Nut: y ±2.9, R2.0, from the builder's raw NutV2 faces (torus centre z ±2.9, R2.75, r 0.5). This is a consistent single rule, as SUP 06:55 (a) asked.
- **Nothing between the plates touches the cord.** True; the least gap is 5.33 (F2 only corrects the value). Nothing in the carriage sits at |y| 5.352.
- **Nock.** No bolt or nock component (211 in CAD-01 transforms; none in `Components\`). The "ask Gabriel" item is right.
- **Right tip clamps.** Walls −2.5907 / +2.4093, interference 0.0907 (36.3 mm³), end 0.0422. These agree with my own mesh-based figures from audit CAD-09.2 to 1e-4, from part-document dimensions (slot D2 5.0) rather than meshes. Mirror planes: y 0 on the cam side, −0.05 on the limbs.
- **Read-only.** All 13 parts read have file times 2026-11-29 16:05 to 2026-11-30 06:44 (`date -r`). The SLD files saved today are CAD-03's: PX2, A. Arm, A. Handles, A. Slider, and (Mirror)SliderBody_MidPlateV2. No assembly was opened.
- **F. Gaming.** `git diff --name-only b8ad133 HEAD` shows 19 files, none under `tests/`, `px2_twin/`, `ops/run/` or `ops/state/`. No threshold or check is touched. Commit identity is the px2-msi noreply address. No personal data in the diff.
- **H. Provenance.** CAD geometry, derived, or `assumed` (the seat choice). No `measured` or "validated" values.
- **Figures.** The cam figure is to scale in the cam frame. The hook section draws the Ø3 cord at the four seat points and the plan section. The 83° turn is labelled illustrative.
- **pytest.** `PY -m pytest -q -p no:cacheprovider` on b80ecbb (the merge with main) exits 0: 422 progress dots, no F or E, in 13 min 19 s, as the builder reports (log `pytest_full.log` in my scratch). The only warnings are an IntegrationWarning in `test_sections_ripped.py`, which comes from main.

## Observations (do not change the verdict)

- **O1. `hooks.bearing_edge.point_C_at_seated_string` (−1.1795, 18.9344)** is the junction of the lower arc and the wall, at 10.18° on the arc. Below μ 0.1795 the cord sits concentric in the lower R1.5 arc, and under a pull along C +x the resultant bears at 0° on that arc: C(−1.156, 18.669), 0.27 lower. Only the edge y and its sharpness matter to STR. TRIG-13 should not take that point as the line of action without saying so.
- **O2. Free height above the body top (1.669 / 2.389 / 2.5)** is labelled correctly. Note, though, that the MidPlate is 0.6 mm away in y and does not back the plate until it has deflected 0.6. At seat height the only zero-gap neighbour is the SliderSpacer, 2.73 above and 4.84 forward of the notch bottom. STR-12 read it that way. NutV2 (|y| ≤ 3.4) and BoltGuide (≤ 3.9) sit between the plates at the rear stop with 4.7 and 4.2 gaps; they are not listed and do not back anything.

## Out of scope (for the supervisor)

- **Hook plates.** 1.9 mm thick, under the 2.0 mm look-closely line. CAD material is 6061-T6 (STR-12, CAD-1796125316). The cord bends about 83° over a sharp 90° edge at 600 N-class loads. CAD-11 reported the sharp edge (SUP-1796117578 (a)). STR-12 and CAD-05 have the stress and material.
- **Cam groove z.** Primary groove centre at part z 2.1 → z_B 25.379 (Load), cable 21.179. The frozen snapshot has 25.51 and 21.29. This is the 0.12 mm A. Cam z offset already open (SUP-1796101152), for drift.

## Not checked, and why

- **SolidWorks.** Not opened. The lock was held by CAD (CAD-03, an edit task) from 14:42, and my tries at 14:51, 15:06 and 15:07 all got `busy`. That is more than the 20 minutes the auditor protocol allows, so I audited from exports.
  - My independent source is the 2026-11-15 STEP. It is older than the parts' 2026-11-29 saves, but every value I compared agrees with the builder's 2026-12-01 read.
  - I did not see the Fillet4 edge list or the Sketch2/Sketch9 dimensions directly. The F1 interpretation rests on the face geometry (two sources agree) and on the fillet construction: axis exactly asin(1.49/4.99) before the sweep end.
- **NutV2.** Checked only from the builder's raw faces. The STEP predates NutV2's 2026-11-30 save.
- **MirrorLeftCam.** The 303/303 face match was reproduced (it runs on the raw read) but not checked against another source.
- **Right clamps.** Mine and the builder's figures share the CAD-01 transforms, so a transform error would be common to both.
- **Full-draw B values.** The bearing edge at full draw uses CAD-02's offline placement, which I did not re-derive.
- **Per-document ping and save flags.** Not visible after the fact, except through file times (checked). The raw files record `dirty: false` only for the clamp parts.
- **Which latch_contact source is current**, (−1.914, 18.760) or (−1.921, 18.813). Not decided; both are 0.75 into the wall.
