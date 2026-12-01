# CAD-11 Read from the sketches: where the cam grooves end, and the hook edge the string bears on (read-only)

Branch `task/CAD-11`, 9 commits of its own (plus merges of origin/main), 2026-12-01, MSI. Rework after audit CAD-11.1 (session 5, 17:27): no SolidWorks opened, builder and texts only; see "Audit CAD-11.1 answered".
- **Read-only.** Thirteen part documents were opened read-only in SolidWorks 33.5, one script each or fewer, and closed unsaved (save flag False every time).
- **Assemblies.** PX2.SLDASM and the other assemblies were not opened. No configuration was touched and nothing was rebuilt.
- **Files untouched by this task.** At the end of the reads (session 1, about 11:00) no `*.SLD*` under PX2 was newer than 2026-12-01 10:00.
  - Since then CAD-03, an edit task with its own backup at 13:09, saved six files between 13:27 and 13:41: PX2, A. Arm, A. Handles and A. Slider assemblies, and (Mirror)SliderBody_MidPlateV2.
  - None of them is a part this task read. All 13 read parts are unchanged since 2026-11-30 06:44 or earlier.
  - The MidPlateV2 outer face at |y| 7.5, cited below, is unchanged by CAD-03: its change log, C3-1 on its unmerged branch, says the outer face stays at |y| 7.5 over the full length.
- **Lock.** Taken and released (session 1). Sessions 2 to 4 did not open SolidWorks.
- **PC.** Ping answered at once. No hang, every call under 5 s, no kill.

All values are CAD geometry: sketch entities, feature dimensions and analytic faces of the part documents, with placement from the CAD-01 SolidWorks transforms. Derived values are computed from that geometry by the builder. Nothing is measured and no display mesh is used. The labels used below:
- `assumed`: inputs not derived from the CAD (listed under Assumptions);
- `simulated`: none in this task.

## Result

Outputs:
- `data/cad_snapshots/2026-12-01_cam_grooves_hooks.json`, built by `data/cad_exports/tools/build_cad11.py` from `data/cad_exports/2026-12-01_CAD-11_raw/`. **32/32** self-checks pass; a rerun is byte-identical (snapshot and both figures).
- `docs/cad/cam_grooves_hooks.md`, with two figures: the cam tracks, and the hook profile plus a plan section with the Ø3 cord.

| Question | Answer (CAD) |
|---|---|
| Primary track after the R6 | R6 (centre (−26.5606, 7.3720)) runs 180° → **132.079°**, then a **tangent straight of 23.046 mm**, then the **R8 hub** (centre (−8.1149, 21.3320)) to −21.794°. The groove ends there with a flat cap at (−0.6867, 18.3618). The twin's R6 from 132.079° to 61.9° has no groove: it is an outline of Sketch9 only, inside Boss-Extrude7 |
| Primary guided length | **108.264 mm** from the fixed point to the groove end (twin 71.083). CAD = twin up to 63.733 mm |
| CAD string model | The CAD's own Preload primary string (CAD-09 `strings.Preload`) wraps R33 51.8363, flat 6.8788, R6 5.0183 and then lies along the **23.0462 straight**: the same lengths as the groove, difference 0. The CAD's string and groove agree; the twin's R6 to 61.9° matches neither |
| Flat at 180° | x −32.5606, y 0.4932 → 7.3720, 6.879 mm, direction +y from R33 to R6, **grooved**. R33 is grooved too, so no groove ends in the rear-stop wrap (STR-09's 179.94°) |
| Cable R28 end | **56.528°** (twin 56.5). Next comes an **R5 corner**, internally tangent (centres 23.000 apart). Cut-Sweep1 runs on it to 166.12° (3.9540, 19.9565), but the groove has full depth only to **148.80°**: Fillet4 rounds the floor/end-cap corner (z-axis cylinder r 1.49, axis on the R5 pitch at 148.80°), and the depth falls to 0.33 at the cap. **A seated cord bears on R5 from 56.53° to 148.80°, 8.052 mm**; fixed point to last seated position 69.073 mm (to the sweep end 70.584) |
| Groove section | 3.0 × 1.5 (D2/D1 of Sketch4 and Sketch3), Fillet4 R1.49 on both bottom corners. The cord centre lies on the outline = pitch curve (0.007). Lips sharp |
| −y cam | MirrorLeftCam = MirrorStock of LeftCam, 303/303 faces equal after z → −z. Difference 0 |
| Hook: what the string touches | Each 1.9 mm plate has a rear-open seat notch: two R1.5 quarter arcs plus a straight leaning back 10.18°, under an R0.82 lip. A forward pull presses the cord on that straight. **Seat: C(−2.656, 18.669) (notch bottom) for μ < 0.1795, C(−2.785, 19.389) (0.731 up the axis) above it** (friction limit and second seat cited from CAD-09, same arcs). The cord leaves each plate at the outer face, **\|y\| 10.000**, at either seat |
| Hook edge break | **None, sharp 90°**, on both plates. Every V3 fillet has its axis along the plate normal (profile corners only). V3_M adds only a countersunk Ø3 hole |
| Kink construction | One rule: arc R = 1.5 + break, about the edge's centre of curvature. **Hooks: y ±10.000, R1.5. Nut: y ±2.900, R2.0** (NutV2 concave R2.25 face, Fillet4 R0.5 on its edges at ±3.4). The CAD string sketch has 3.5236, R1.5 |
| Seat points | Handoff C(−2.8, 19.5) is on the notch axis (0.005): 0.112 from the no-sliding seat and 0.843 above the notch bottom. **latch_contact C(−1.914, 18.760) is 0.746 off the axis: a Ø3 cord drawn there overlaps the plate by 0.746**, at either seat (CAD-09, from another twin key, (−1.921, 18.813): 0.749) |
| Between the plates | Nothing touches the string. SliderSpacer (y ±8.1, gap 0) is the nearest part: least gap **5.605** (notch-bottom seat, to its R3 corner at C(3.198, 22.696)), **5.327** (no-sliding seat). Nothing in the carriage sits at \|y\| 5.352 |
| Backing against y load at the seat | SliderSpacer strut, 4.84 forward of and **2.728** above the notch bottom (z_C 21.397…26.912), clamped by M3x20. Body MidPlateV2 faces 0.6 inside the plates (cited). Free height of the plate above the body top: 1.669 (notch bottom), 2.389 (no-sliding seat), 2.500 (handoff), with the carriage upright. Same on both sides |
| Nock | **No bolt modelled.** Nock width and y have to be asked of Gabriel |
| Right tip clamps | Confirmed. MirrorLimbClamp walls at m −2.5907 / +2.4093: **0.0907 interference** with Limb-3/-4 (36.3 mm³ over 20 × 20), 0.0907 clearance on the other side, **0.0422 past the limb end**. Left: on the faces, flush (equal to CAD-09). Mirror planes from the SW transforms: cam side y 0.0000, limbs y −0.0500 |

**Noticed and fixed in this task.** CAD-09 (`2026-12-01_asbuilt_2.json`) merged at 12:21, after this task's reads. Session 4 added `cross_check_CAD_09` to the snapshot and five builder checks (`CAD09_*`):
- Every overlapping quantity is equal: hook arcs, wall lean, plate bands, handoff seat, left clamps, and the Preload string sketch against the cam track. The only difference is latch_contact, 0.0024, because the two snapshots take its point from different twin keys.
- **Correction.** The first version of this snapshot said a forward pull always seats the cord at the notch bottom. CAD-09 shows that is true only below μ 0.1795. Both seats are now given, and the choice between them is labelled `assumed`.

### Findings for the supervisor (reported, not edited)

All are in request SUP-1796117578.

1. **Sharp hook edge under the string.** On both PlateSliderV3 plates, the edge at |y| 10.000 is unbroken. The string turns there under the full hook load.
2. **The twin's and HANDOFF 3.1's primary pitch curve is wrong past 132.079°.** STR-02 rows that wrap past it at brace are on geometry the part does not have. The auditor already saw this in the mesh. The cam sketch confirms it, and so does the CAD's own Preload string sketch.
3. **latch_contact's seat is 0.746 mm inside the hook plate**, whichever of the two CAD seats applies.
4. **The right tip clamps interfere with the limbs**, 0.0907 mm per limb. The cause is that the cam side is mirrored about y 0 and the limbs about y −0.05.
5. **No bolt or nock is in the CAD.**

## Audit CAD-11.1 answered

All three findings hold and are fixed. Builder rerun: 32/32 checks (3 new: `F1_three_end_rounds_found`, `F1_R5_seated_end_is_asin_rule`, `F2_spacer_R3_arcs_have_two_tangent_points`), byte-identical on a second run. Commit f8a3f84.

| # | Finding | Fix | Number now (was) |
|---|---|---|---|
| F1 | Cable groove after R28 reported full depth to 166.12° | `end_rounds()` reads the Fillet4 z-axis cylinders r 1.49 (raw `cad11_leftcam_faces.json`), places each on its pitch arc and gives the seated end and the depth along the round. Three found: R5 cable end, R7.5 cable anchor end, R7.5 primary anchor end. The R8 hub primary end has none | R5 seated end **148.798°** (166.118, now `sweep_end_deg`); seated length **8.0521** (9.5636); fixed point to last seated **69.073** (70.584, kept as the sweep-end length with its meaning stated). Depth 1.406 at 155.7°, 1.176 at 160.9°, 0.838 at 164.4°, 0.333 at the cap. Primary anchor end seated to 74.20° (sweep 85.69°), beyond the fixed point. Auditor: 148.80, 8.052, 69.072 |
| F2 | SliderSpacer gap and height | R3 corners taken as arcs over their own spans (tangent points of the straight sides), cord radius subtracted once from every element; z range over the full outline | least gap **5.605** (5.85) at the notch bottom, to C(3.198, 22.696); **5.327** (5.487) at the no-sliding seat; lower edge **2.728** (2.89) above the notch bottom; z_C **21.397…26.912** (21.563…26.746). 4.84 forward unchanged. Auditor: same to 0.001 |
| F3 | Requests still carried one seat and the old numbers | Correction requests superseding the 10:32 ones | **STR-1796142691** (two seats, R5 seated end and keys, spacer numbers, STR-12's 2.89 → 2.728); **TRIG-1796142703** (two seats, O1 line of action) |
| O1 | `point_C_at_seated_string` is not the line of action | Note added: `hooks.bearing_edge.line_of_action_note`, C(−1.156, 18.669) at the low-friction seat, 0.27 lower | text only |

O2 (MidPlate backs the plate only after 0.6 mm deflection; NutV2 and BoltGuide sit between the plates with 4.7 / 4.2 gaps and back nothing): agreed, no change to keys.

## Acceptance

`PY` = the interpreter in the task file (`paths.python`), run from the clone root.

| # | Line | Result | Number | Command |
|---|---|---|---|---|
| 1 | Read-only; no save; no configuration left switched; values from sketches, features or faces, not the mesh; CAD-02 and CAD-09 cited, not re-read | **PASS** | 13 part docs opened read-only and closed with save flag False. No assembly opened. All 13 read parts are dated 2026-11-30 06:44 or earlier. The six SLD files saved after 13:00 are CAD-03's edits; see the header. CAD-02 cited: notch axis (`string_seat.seat_channel_C`), y levels, full-draw placement. CAD-09 merged after the reads. It is now cited, with no SolidWorks re-read, for the friction limit and second seat, and compared on every overlap (`cross_check_CAD_09`, 5 checks, all differences 0 except latch_contact 0.0024) | `date -r` on each of the 13 `.SLDPRT` files under `<onedrive_px2>/Components`; snapshot `provenance.mesh_used = false`; `PY data/cad_exports/tools/build_cad11.py` → 32/32 |
| 2 | CAD-1796092216 item 1 (cable) | **PASS** | R28 end 56.528°. R5 corner follows, R5 pitch: full depth 1.5 (bottom R3.5) and a seated cord from 56.53° to **148.80°** (8.052 mm); Fillet4 end round from there to the sweep end 166.12°, depth 1.5 → 0.33, solid beyond | `PY data/cad_exports/tools/build_cad11.py`; keys `cam.cable_track.R5_corner`, `.end_rounds`, `.length_fixed_point_to_last_seated_cord_mm` |
| 3 | Item 2 (primary) and STR-09.1 O3 | **PASS** | R6 to 132.079°, straight 23.046, R8 hub; groove ends at (−0.6867, 18.3618) and at the axle hub (0.5638, 7.4788). Guided 108.264. Flat at 180° grooved, 6.879 | key `cam.primary_track` |
| 4 | STR-09.1 finding 1 (hooks) | **PASS** | Bearing edge at \|y\| 10.000, sharp. Profile in C (`hooks.hook_profile_C`). Seats C(−2.656, 18.669) / C(−2.785, 19.389), set against handoff (−2.8, 19.5) and latch_contact (−1.914, 18.760). Nothing between the plates touches the string. B values at Load and full draw, for both seats. Section drawn with a Ø3 cord | keys `hooks.*`, `between_and_behind_hook_plates.parts_between_plates`; figure `docs/cad/cam_grooves_hooks_hook.png` |
| 5 | Both sides read, difference reported; sources; nothing measured; pytest green | **PASS** | pytest: 422 passed, 0 failed, 0 errors, exit 0 (commit 6091329). Cams: difference 0 (303/303 faces). Hooks: same profile; V3_M differs only by the countersunk screw hole. Clamps: left 0, right 0.0907 / 0.0422 | `PY -m pytest -q` |
| 6 | Requests to STR and TRIG with file and keys; nothing edited; findings reported | **PASS** | STR-1796117535, TRIG-1796117545, CORE-1796117554 (drift classification, done by CORE-27), SUP-1796117578 (findings). Corrections after audit CAD-11.1, superseding the 10:32 texts: **STR-1796142691** (R5 seated end, two seats, spacer 2.728 / 5.605 / 5.327, STR-12's 2.89) and **TRIG-1796142703** (two seats, line of action) | `ls C:/PX2work/main/ops/requests` |
| 7 | SUP 05:50: (a) primary from the sketch, as keys; (b) the groove at the rear stop; (c) nock | **PASS** | (a) The part has the straight + R8 hub, not the R6 to 61.9. Keys `cam.primary_track.pitch_curve_for_twin.segments_from_fixed_point`. (b) At 179.94° and beyond the string is on the grooved flat and R33. (c) No bolt in the CAD: ask Gabriel | keys as listed; `nock` |
| 8 | SUP 06:55: (a) construction per kink; (b) what backs the plates | **PASS** | (a) Hook R1.5 about y 10.000 (sharp). Nut on the same rule R2.0 about y 2.900; the sketch has 3.5236 R1.5. (b) SliderSpacer strut (gap 0, lower edge 2.728 above the notch bottom), MidPlate 0.6 inside up to z_C 17.0, free height 1.669 / 2.389 / 2.500 (notch bottom / no-sliding seat / handoff); both sides the same | keys `hooks.kink_construction`, `between_and_behind_hook_plates.side_load_backing_at_seat_height` |
| 9 | SUP 07:15: right tip clamps | **PASS** | Walls −2.5907 / +2.4093 (auditor −2.5906 / +2.4094). End 0.0422 past (auditor 0.0423). Mirror planes y 0.0000 (cam side), y −0.0500 (limbs). Mirror parts are MirrorStock, same volume | key `tip_clamps_right`; checks `right_clamp_walls_match_auditor`, `left_clamp_walls_on_limb_faces`, `CAD09_left_clamps_equal` |

## Assumptions

- **Which hook seat applies** is `assumed`. The CAD gives two seats and the friction limit between them, tan 10.18° = 0.1795 (CAD-09, reproduced from the same arcs). The CAD holds no friction value. Both seats assume a pull along C +x with the carriage upright. The cam string z is 25.39, against 24.67 (notch bottom) and 25.39 (no-sliding seat) at the hook, over about 120 mm. No contact solve was run.
- **Body MidPlateV2 outer face y ±7.5 and body top z_B 23.0** are cited from CAD_CHANGES_2026-11-29 step 1 and HANDOFF §2. I did not re-read them.
- **The 83° turn drawn in the plan figure is illustrative.** STR's solved turn applies.
- **Mirror planes** are derived from the CAD-01 SolidWorks transforms of original/mirror instance pairs. The assembly mirror features were not opened (rule: one part document per script, no assembly).
- **The cam frame** is the LeftCam part x-y. This is checked: the part x axis in B equals the handoff r0 to 2e-5.

## Alternatives considered

None needed. Every question had one CAD answer. "Channel" (the CAD-02 wording) against "rear-open notch" was settled by cutting the Sketch1 profile at the seat height: plate material exists only for x_C ≥ −1.156. The one open choice, the hook seat, is not a CAD question. Both seats are given, and the choice is left to the friction case the consumer runs.

## What I did not do or check

- **No contact or force computation** at the hook, the nut or the clamps.
- **NutV2 was read only for its string-face edge break.** It was not edited (TRIG-10 rule).
- **The A. Riser / MirrorA. Cam mirror features were not opened.** Planes come from transforms.
- **Which part carries the side load on the hook plates** is not computed. Geometry only.
- **The Preload configuration** was not looked at in SolidWorks by this task. The Preload string sketch comparison uses CAD-09's read.
- **The cord diameter is the CAD's Ø3.** Serving or a real string diameter is not in the CAD.
- **No interference check** at the rear stop between the string and the outer sliders (y 10.5 to 14.5). The string leaves the plate face at y 10.0 and runs outward past them. Put on CAD-04 by SUP; not done here.
- **The CAD-02 snapshot's `seat_channel_C` wording ("channel")** is kept there. This snapshot says notch.
- **The latch_contact point.** I did not decide which of the two twin sources (−1.914, 18.760) or (−1.921, 18.813) is current. Both are 0.75 into the wall.

## For the next lane

- **STR** (STR-1796117535, corrected by STR-1796142691): load `cam.primary_track.pitch_curve_for_twin`; for the cable, `cam.cable_track.path_from_open_end` is the sweep path, and the seated range on R5 ends at `R5_corner.a_to_deg` 148.798. SliderSpacer lower edge 2.728 (not 2.89). Hook kink y 10.000, R1.5, sharp, at either seat. Nut on the same rule: 2.900, R2.0. Side-load keys under `between_and_behind_hook_plates`.
- **TRIG** (TRIG-1796117545, corrected by TRIG-1796142703): `hooks.hook_profile_C`, `hooks.seat_points`, `hooks.seat_points_vs_channel`, `hooks.seat_choice`. There are two seats, C(−2.656, 18.669) below μ 0.1795 and C(−2.785, 19.389) above it; this agrees with CAD-09 `string_seat.for_TRIG-13`. latch_contact's seat overlaps the plate by 0.746.
- **CORE**: CORE-27 classified the snapshot and raw folder in drift as "not read yet". The snapshot now also has `cross_check_CAD_09`; no new file name.
- **Gabriel**: nock width and y. No bolt exists in the CAD.
- **CAD-03**: the right tip clamp offset (0.1 mm in y) goes with the 0.1213 mm A. Cam z offset (SUP-1796101152).

## pytest

**`python -m pytest -q -p no:cacheprovider`: exit 0, 483 progress dots, 0 F, 0 E**, on the rework merged with origin/main (88f7716 plus the report/doc text commits, which change no code). The repo's `addopts = "-q"` plus `-q` suppresses the count line, so the count is from the progress dots. Only warning: IntegrationWarning in `test_sections_ripped.py` (from main). Log: `C:\PX2work\run\CAD.scratch\pytest_cad11_rework.log`.
- `tests/test_drift.py` is in that run. CORE-27 classifies `2026-12-01_cam_grooves_hooks.json` and `2026-12-01_CAD-11_raw` by name; the rework keeps both names.
- No test, threshold or check was touched: `git diff --name-only origin/main...HEAD` lists no file under `tests/`, `px2_twin/`, `ops/run/` or `ops/state/`.
- After the run, origin/main was merged again (063b1d7). It brought only `ops/` files (audits, state, health, requests), no code, test or data, so the run stands.
