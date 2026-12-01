# Audit CAD-02 #1 — REWORK

Branch `task/CAD-02`, commit `6c13c72`, base `0eeb7a8`, 2026-12-01. Auditor AUD-M on the MSI.

Six findings. Two of them put wrong or missing geometry into the file the simulations read (the trigger outline, the string). The rest of the snapshot checks out against my own reads of SolidWorks.

All numbers below are geometry read from the CAD (nominal), by me, read-only, unless labelled otherwise. Nothing is measured. PX2.SLDASM was opened read-only and closed without saving; its file time is still 2026-11-30 07:04:33, and no SolidWorks file under `OneDrive\PX2` is newer than that.

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. Commands run from the clone root. My scripts are in `C:\PX2work\run\AUD-M.scratch\cad02\`.

## What it has to do (A.1, my words)

CAD-02 makes no part. It makes the one file the simulations take their geometry from, and they will not re-read the CAD behind it. So:

- every value is what the saved CAD holds today, not a handoff value restated and not the value of a pose that drifted;
- every value names the dimension or entity it came from, so it can be read again;
- a part that is a stack of layers is given with its layers, because a 2D outline of one face is not the part;
- a value that is derived says so, a value that could not be read says why, and the reason is true;
- nothing in the CAD is edited or saved, and nothing is called measured.

## Assumptions: mine vs the builder's

| Subject | Mine, from HANDOFF, CAD_CHANGES_2026-11-29 and my reads | Builder | Result |
|---|---|---|---|
| Frame | Load world = B; nut, sear, trigger, lever pivots | same, residual 0.0035 mm | agrees |
| Linkage | R 86.4 (`D6@Sketch1@PlateArm`), L 125.4 (`D14@Sketch1@PlateMidarmV2`), pivot (−229.89, 6.0) | same | agrees |
| Pin paths | sketch `PinPaths`: rear −183.5197…−19.1797 at z 6; front −163.5197…−15.2097 at z 17, then R17 about (−15.2097, 0) to (1.2853, −4.1127) | derived from the slot end caps ∓ 1.45, same numbers to 1e-4 | agrees |
| Full draw | α 133.6° gives rear pin −180.794; string seat then at x −183.60, CAD string at the nut −183.643 | same | agrees |
| Trigger | two halves, each a stepped part: full outline at the mid-plane, upper lobe only at the outer face | one outline per half, taken at the outer face | **differs, finding 1** |
| Load primary string | to be read from the sketch: kink arc, span, cam wrap; compare with HANDOFF 166.50 per half | body volume and area only; sketch "could not be read" | **differs, findings 2 and 3** |
| Cable anchors | CableKnob post centres, from the knob cylinders | not in the file; points to another snapshot | **differs, finding 2** |
| Limb section | 25 × 5 stadium, from the sweep profile dimensions | width from a mesh bounding box, thickness "not readable" | **differs, finding 4** |
| Nut pivot | bore and five plate holes at z 16.0; the simulator's nut is an older shape | "the simulator outline is in the right place, only the pivot is wrong" | **differs in the explanation, finding 5** |
| Nut stops | none in the CAD (two mates on NutV2, neither limits rotation) | same | agrees |
| Materials | nut, sear, triggers 6061-T6 (SS); midarm 7075-T6 (SN); limb card E 40 GPa | same | agrees |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The trigger outline and the finger values describe the upper lobe of the trigger only.** `latch_polygons.TriggerLeft-1` and `TriggerRight-1` are the outer loop of the face at y ±5.25. Each trigger half is stepped: that face stops at z −17.67. The mid-plane face (y 0) carries the whole part, down to the finger blade tip at z −42.94. `trigger_finger` is computed from the same upper face, so its `lowest_point_B` (−218.91, −17.67), `max_radius_below_pivot_mm` 23.61 and the report's "trigger edge below the pivot spans R 17.86–23.61" are not the finger blade. The front edge the finger pulls on is an R 26 arc about B(−190.99, −23.42), from (−204.26, −1.06) to (−211.27, −39.68). A pull computed as torque over 23.6 mm would be 1.7 to 1.9 times too high if the finger sits 40 to 46 mm from the pivot (where on the blade the finger sits is `assumed`). This is the layer problem of North Star section 6, on a part that holds the string. Both layers are already in the builder's own raw file. | Face y ±5.25: 18 segments, lowest z −17.671, max radius from the pivot 23.892. Face y 0: 25 segments, lowest z −42.935, max radius 49.034. Face y ±3.75 (blade): lowest z −42.895. Front edge on the y 0 face: radius from the pivot 12.54…45.92. | `PY C:\PX2work\run\AUD-M.scratch\cad02\chk_trigger.py`. Picture: `C:\PX2work\run\AUD-M.scratch\cad02\trigger_layers.png` (blue = snapshot polygon, red = y 0 face, green = y 3.75 face). |
| 2 | **String anchors are not in the snapshot, and the reason given is not true.** Acceptance line 1 asks for the string anchors read from the CAD with their source. The builder marks them "partial" and says the sketch segments could not be read (`ISketchLine` cast, "Member not found"). `ISketch.GetLines2` and `GetArcs2` return the same sketches as plain numbers in one call of a few seconds. The cable post centres are plain cylinders of CableKnob-1/-2 and are not in the file either (it points to `2026-11-30_trigger_zone_envelope.json`). What the file gives instead, two x values of body boxes, locates no anchor. Because the sketch was not read, the file also misses that the CAD's Load primary string is no longer the string of the handoff: see the numbers. | Read today, B: primary string leaves the centreline at x −183.6434, straight 3.5236, then an R 1.5 arc about **(−182.1434, 3.5236)**, sweep 85.08°, then a 115.863 span from (−182.2721, 5.0181) to (−66.8367, 14.9580), all at z 25.389. The 2026-11-29 read of the same sketch (`Handoff data/cad_temp/px2_strings_load.json`, and `code/draw_force/geom.py` `PIN_Y = CROSS = 5.352`): arc about (−182.143, **5.352**), span from (−182.248, 6.848) to (−67.356, 14.917), z 25.51. Secondary: end loop R 7.5 about (−188.1868, 27.6769, z 20.0), straight run to (−79.589, 69.5503, 21.1689). Posts: CableKnob-1 (−188.1868, +27.6769), CableKnob-2 (−188.1868, −27.7769), R 7.5, z 18.0…22.0. | `PY C:\PX2work\run\AUD-M.scratch\cad02\chk_strings.py`. The SolidWorks read is block 1 and 2 of `sw_reads.py` in the same folder; its output is `aud_string_sketches.json`. `PY -c "import json;print(json.load(open('data/cad_snapshots/2026-12-01_asbuilt.json',encoding='utf-8'))['strings']['anchors'])"` |
| 3 | **The Load string lengths cannot be used or compared, and the stated bracket has no basis.** The file gives body volume ÷ section and lateral area ÷ perimeter, and says the two "bound the centreline length". Nothing shows that either is a bound; they differ by 1.28 mm on the primary. The bodies include the solid helper lines at the cam end (two of 10.119 mm per half), so the figure is not a string length in any model's sense: HANDOFF 3.1 gives 166.50 per half, the snapshot gives 460.0…461.3 for the whole body. In the handoff's own convention (straight + pin arc + span + cam spline) the CAD today reads **164.81 per half against 166.50**: the Load primary string in the CAD is 1.69 mm shorter per half than the one every draw-force number was built on. With the handoff's sensitivity (about −15 % force per +10 mm per half) that is about +2.5 % force, about +13 N on 517 N: `assumed`, an estimate from the handoff's slope, not a solve. The peak-force default is "about 520 N". The request already sent to STR (STR-1796084566) carries the 460.0…461.3 and 288.0…289.3 figures. | Primary half today: 3.5236 + 2.2274 + 115.8626 + 43.1967 = 164.810. 2026-11-29 read: 5.352 + 2.251 + 115.175 + 43.717 = 166.495. Difference −1.685 mm. Sum of the solid sketch segments per half: 232.056. Snapshot body ÷ 2: 230.001 (area) and 230.643 (volume). | `PY C:\PX2work\run\AUD-M.scratch\cad02\chk_strings.py` (last four lines) |
| 4 | **Limb thickness is reported as not readable, and the width comes from a mesh.** `limb.thickness_mm` is null with the reason "not readable from the bounding box of a bent limb". The section is two dimensions of the sweep profile. The width 25.0 is right but its source is the STL bounding box of the CAD-01 export, not the dimension. Limb width and thickness are knobs Gabriel named. | `D2@Sketch3@25mm Limb` = 20.0 (flat), `D1@Sketch3@25mm Limb` = 2.5 (end radius): stadium 25.0 × 5.0. Also `D3@Sketch1` = 58.0 and `D5@Sketch1` = 50.0 (the straight ends of the sweep path). | Block 3 of `C:\PX2work\run\AUD-M.scratch\cad02\sw_reads.py`; output in `aud_dims.json`. `PY -c "import json;print(json.load(open('data/cad_snapshots/2026-12-01_asbuilt.json',encoding='utf-8'))['limb'])"` |
| 5 | **The nut pivot is right at z 16.0, but the explanation written into the snapshot and sent to TRIG is not supported.** The file says the simulator's nut polygon "sits where the CAD nut is … only the pivot point was set to the N-frame origin". The simulator polygon is a different nut shape. Its lower flank is an exact R 6.750 arc about N(−1.249, −0.028). NutV2 has an R 5.4652 arc about the bore there. The two-point test in the builder (shift 0 or 1 mm, mean distance 0.25 or 0.52 mm) cannot tell "same outline, wrong pivot" from "older nut". What does hold: in the simulator the pivot lies on the sear shelf line (0.002 mm off it); in the CAD the bore is 1.0000 mm below the shelf line; both shelves are at z ≈ 17 in B. So a simulator result is on an outline up to 0.6 mm from NutV2 and about a pivot 1 mm from the bore. TRIG-1796084562 item 1 tells TRIG the outline "is in the right place"; it should not be reused. | Simulator points 6…30: circle centre N(−1.249, −0.028), R 6.750, residual 0.0005. CAD: R 5.4652 about N(−0.003, −1.000), span 122.0°. Simulator-to-CAD outline distance: mean 0.252, max 0.605 mm. | `PY C:\PX2work\run\AUD-M.scratch\cad02\chk_nutfit.py` |
| 6 | **The builder is not the same on both PCs, and says nothing when it is not.** `build_cad02.py` reads `Path.home()/OneDrive/PX2/Handoff_2026-11-29/data/latch_config_new_carriage_nut_frame.json` inside a `try/except OSError: pass`. Without that file it still prints 18/18, exits 0, and writes a different snapshot (`nut_pivot.discrepancy_1mm.comparison` becomes null). The report calls the build deterministic. Several values are also typed into the script with no raw read behind them in `2026-12-01_CAD-02_raw/` (the material table `MAT_RAW`, the limb card, the 3DSketch1 line, the line "202 resolved components, max 5e-6"). I checked each of these against SolidWorks and they are true; they are just not reproducible from the committed raw files. | With the home folder pointed elsewhere: exit 0, 18/18, output differs from the committed file from line 1423. | In a scratch copy (`git archive HEAD data \| tar -x -C <dir>`): `USERPROFILE=C:\PX2work\run\AUD-M.scratch\nohome PY data/cad_exports/tools/build_cad02.py`, then `cmp` with the committed json |

What the rework needs, as I read it: export every distinct y-face outline of the latch parts with its y band (finding 1), and recompute the finger values on the blade; read the string sketches and the knob cylinders into the snapshot and state the difference from the handoff read (2); give the string lengths as sketch segments in the handoff's convention, or say plainly which segments are included (3); read the limb section from its dimensions (4); correct the nut-pivot wording in the file, the change log and by a correction request to TRIG, and one to STR for the lengths (3, 5); commit the comparison input or fail loudly without it, and put the typed values into a raw file (6).

## Checked and fine

- **Reproduction.** `build_cad02.py` in a scratch copy of the commit: 18/18, output byte-identical to the committed snapshot.
- **Nothing saved.** PX2.SLDASM 2026-11-30 07:04:33 before and after my session. My read of the saved Load pose against `2026-11-30_CAD-00_positions.json`: 202 resolved components, max |dR| 5e-11, max |dT| 5.0e-6 mm. The builder's figure is true.
- **Backup zip.** 157 files, `testzip()` None, sha256 `0c6b1d17…543e` as reported.
- **Gaming (F).** `git diff 0eeb7a8 HEAD -- tests tools px2_twin data/presets ops/run` is empty. No test, threshold or check definition was touched. The 18 self-checks are the builder's own and new.
- **Linkage, slots, pin paths.** R, L, the pins and the end caps agree with my reads. The `PinPaths` master sketch and `PinPathsLocal` give the same lines and arc as the derived paths to 1e-4. `RearPin_TravelLimit` reads 0…165.34 mm (the file says "limits not read"; they can be).
- **Full-draw pose.** Kinematics recomputed by hand: crank pin (−289.47, −56.57), rear pin −180.794. All 31 transforms are proper rotations about y. Each of the 31 components sits on the pin of the group it was moved with, at stow and at full draw (checked from the meshes), so the rule-table groups are right for these parts. The pose is an offline placement and the file says so.
- **Closer bushing (builder's finding 2).** Confirmed. `2x1 Oblong Slider Trimmed-1`: Ø4.1 end arcs at z 8.826 and 7.026, same x, so the 5.9 mm axis is vertical at stow; `Parallel14` ties a bushing plane to an A. Slider plane (normals along z), so it cannot turn. It does not fit a 4.2 mm slot at z 17.
- **Midarm and handle offsets.** A. Arm `Coincident3` (faces at y 0.5) and `Distance1` = 0.55 mm to PlateArm-1 at y 7.5; PX2 `Coincident5` at y 10.5. As reported.
- **Cam and string z.** `Parallel2` faces at z 14.3003 and 14.1790, `Concentric19` active in Load, `Coincident18` suppressed in Load. As reported. The 2026-11-29 read of the same Load sketch had z 25.51, which supports reading the Load state as the faulty one.
- **Nut stops.** NutV2 has `Concentric27` and `Coincident105` only. The empty Ø3 hole at (−184.7863, 19.8156) is in both SliderBody_MidPlate2 instances.
- **Materials.** Read from the part documents: as reported. Limb card in `PX2 Materials.sldmat`: EX 40 GPa, SIGXT 900 MPa, DENS 1900. Labelled `assumed`, which is right.
- **Nut/sear gap.** 0.09493 mm at 400, 800 and 1600 samples per segment (D).
- **Wording edits (line 8).** 0 hits of "measured from CAD" in the three files. The positions json is identical to the base commit once `provenance` is removed.
- **Provenance (H).** No value is called measured or validated. Derived values are marked.
- **Tests.** `PY -m pytest -q` exit code 0. I did not capture the pass count.

## Not checked, and why

- **No SolidWorks solve at full draw, no interference there.** I did not move the mechanism in memory either: after the builder's hang I kept my session to short reads. Whether the mates let the lever reach 133.6° is therefore still not shown by a solve. A drag (`IDragOperator`) needs no mate edit and was not tried by the builder or by me.
- **Slot loops and latch outlines segment by segment.** I checked end caps, arc centres and closure, not every segment against a face.
- **The string seat channel and the lever grip centroid** were not re-read in SolidWorks. They rebuild from the raw faces, and the raw faces I spot-checked match.
- **Preload values** (string z 24.0…27.0, the 231.7239 shift). I did not switch configuration.
- **Spline edges.** 22 of 102 have loose ends in the raw read. I did not re-tessellate them. The trigger faces at y ±5.25 and ±3.75 contain spline edges; the y 0 face is lines and arcs only.
- **The drift detector.** `tools/drift.py` is not in this commit.
- **Secondary string length in the handoff convention.** The splines read the same as on 2026-11-29 (31.512, 13.962, 5.896, 34.865); I did not establish which segments make up the 165.02.

## Out of scope, no effect on the verdict

- **CAD-03 candidate "Parallel2 → coincident".** With `Concentric19` active, both mates would fix the cam z, 0.1213 mm apart. That would over-define. LimbClamp-2's part box is 20.1213 mm in z against `D1@Boss-Extrude1` = 20.0: the same 0.1213 sits inside the part. Look there first.
- **The CAD limb is 25 mm wide; the target build is 20 mm (ripped).** The snapshot is right to report 25.0. Whoever reads it must not take it as the build width.
- **SolidWorks.** `MirrorA. Cam` shows a save flag as soon as the read-only assembly is open. Closed without saving.
