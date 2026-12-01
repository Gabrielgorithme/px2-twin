# CAD-11 Read from the sketches: where the cam grooves end, and the hook edge the string bears on (read-only)

Branch `task/CAD-11`, 3 commits, 2026-12-01, MSI.
- **Read-only.** Thirteen part documents were opened read-only in SolidWorks 33.5, one script each or fewer, and closed unsaved (save flag False every time).
- **Assemblies.** PX2.SLDASM and the other assemblies were not opened. No configuration was touched and nothing was rebuilt.
- **Files untouched.** The newest `*.SLD*` under PX2 is still PX2.SLDASM, 2026-11-30 07:04. `find -newer` against 2026-12-01 10:00 prints nothing.
- **Lock.** Taken and released.
- **PC.** Ping answered at once. No hang, every call under 5 s, no kill.

All values are CAD geometry: sketch entities, feature dimensions and analytic faces of the part documents, with placement from the CAD-01 SolidWorks transforms. Derived values are computed from that geometry by the builder. Nothing is measured and no display mesh is used. The labels used below:
- `assumed`: inputs not derived from the CAD;
- `simulated`: none in this task.

## Result

Outputs:
- `data/cad_snapshots/2026-12-01_cam_grooves_hooks.json`, built by `data/cad_exports/tools/build_cad11.py` from `data/cad_exports/2026-12-01_CAD-11_raw/`. 24/24 self-checks pass; a rerun is byte-identical.
- `docs/cad/cam_grooves_hooks.md`, with two figures: the cam tracks, and the hook profile plus a plan section with the Ø3 cord.

| Question | Answer (CAD) |
|---|---|
| Primary track after the R6 | R6 (centre (−26.5606, 7.3720)) runs 180° → **132.079°**, then a **tangent straight of 23.046 mm**, then the **R8 hub** (centre (−8.1149, 21.3320)) to −21.794°. The groove ends there with a flat cap at (−0.6867, 18.3618). The twin's R6 from 132.079° to 61.9° has no groove: it is an outline of Sketch9 only, inside Boss-Extrude7 |
| Primary guided length | **108.264 mm** from the fixed point to the groove end (twin 71.083). CAD = twin up to 63.733 mm |
| Flat at 180° | x −32.5606, y 0.4932 → 7.3720, 6.879 mm, direction +y from R33 to R6, **grooved**. R33 is grooved too, so no groove ends in the rear-stop wrap (STR-09's 179.94°) |
| Cable R28 end | **56.528°** (twin 56.5). Next comes an **R5 corner**, internally tangent (centres 23.000 apart), 56.53° → 166.12°, 9.564 mm, **grooved** (bottom R3.5). A cable may bear on it. The groove ends at the end of R5, at (3.9540, 19.9565) |
| Groove section | 3.0 × 1.5 (D2/D1 of Sketch4 and Sketch3), Fillet4 R1.49 on both bottom corners. The cord centre lies on the outline = pitch curve (0.007). Lips sharp |
| −y cam | MirrorLeftCam = MirrorStock of LeftCam, 303/303 faces equal after z → −z. Difference 0 |
| Hook: what the string touches | Each 1.9 mm plate has a rear-open seat notch: two R1.5 quarter arcs plus a straight leaning back 10.18°, under an R0.82 lip. Under a forward pull the cord seats at the notch bottom, **C(−2.656, 18.669)**. It leaves each plate at the outer face, **\|y\| 10.000** |
| Hook edge break | **None, sharp 90°**, on both plates. Every V3 fillet has its axis along the plate normal (profile corners only). V3_M adds only a countersunk Ø3 hole |
| Kink construction | One rule: arc R = 1.5 + break, about the edge's centre of curvature. **Hooks: y ±10.000, R1.5. Nut: y ±2.900, R2.0** (NutV2 concave R2.25 face, Fillet4 R0.5 on its edges at ±3.4). The CAD string sketch has 3.5236, R1.5 |
| Seat points | Handoff C(−2.8, 19.5) is on the notch axis (0.005) but 0.843 up from where a forward pull seats the cord. **latch_contact C(−1.914, 18.760) is 0.746 off the axis: a Ø3 cord drawn there overlaps the plate by 0.746** |
| Between the plates | Nothing touches the string. SliderSpacer (y ±8.1, gap 0) is the nearest part, least gap 5.85. Nothing in the carriage sits at \|y\| 5.352 |
| Backing against y load at the seat | SliderSpacer strut, 4.84 forward of and 2.89 above the notch bottom, clamped by M3x20. Body MidPlateV2 faces 0.6 inside the plates (cited), top 1.669 below the notch bottom with the carriage upright. Same on both sides |
| Nock | **No bolt modelled.** Nock width and y have to be asked of Gabriel |
| Right tip clamps | Confirmed. MirrorLimbClamp walls at m −2.5907 / +2.4093: **0.0907 interference** with Limb-3/-4 (36.3 mm³ over 20 × 20), 0.0907 clearance on the other side, **0.0422 past the limb end**. Left: on the faces, flush. Mirror planes from the SW transforms: cam side y 0.0000, limbs y −0.0500 |

### Findings for the supervisor (reported, not edited)

All are in request SUP-1796117578.

1. **Sharp hook edge under the string.** On both PlateSliderV3 plates, the edge at |y| 10.000 is unbroken. The string turns there under the full hook load.
2. **The twin's and HANDOFF 3.1's primary pitch curve is wrong past 132.079°.** STR-02 rows that wrap past it at brace are on geometry the part does not have. The auditor already saw this in the mesh, and the CAD confirms it.
3. **latch_contact's seat is 0.746 mm inside the hook plate.**
4. **The right tip clamps interfere with the limbs**, 0.0907 mm per limb. The cause is that the cam side is mirrored about y 0 and the limbs about y −0.05.
5. **No bolt or nock is in the CAD.**

## Acceptance

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`, run from the clone root.

| # | Line | Result | Number | Command |
|---|---|---|---|---|
| 1 | Read-only; no save; no configuration left switched; values from sketches, features or faces, not the mesh; CAD-02 cited, not re-read | **PASS** | 13 part docs opened read-only and closed with save flag False. No assembly opened. Newest SLD file is still 2026-11-30 07:04. CAD-02 cited: notch axis (`string_seat.seat_channel_C`), y levels, full-draw placement. CAD-09 is not merged, so nothing was cited from it | `find "C:/Users/gabri/OneDrive/PX2" -name "*.SLD*" -newer <file dated 2026-12-01 10:00>` prints nothing; snapshot `provenance.mesh_used = false` |
| 2 | CAD-1796092216 item 1 (cable) | **PASS** | R28 end 56.528°. R5 corner follows, grooved, R5 pitch (bottom R3.5), to 166.118°. Depth 1.5 | `PY data/cad_exports/tools/build_cad11.py`; key `cam.cable_track` |
| 3 | Item 2 (primary) and STR-09.1 O3 | **PASS** | R6 to 132.079°, straight 23.046, R8 hub; groove ends at (−0.6867, 18.3618) and at the axle hub (0.5638, 7.4788). Guided 108.264. Flat at 180° grooved, 6.879 | key `cam.primary_track` |
| 4 | STR-09.1 finding 1 (hooks) | **PASS** | Bearing edge at \|y\| 10.000, sharp. Profile in C (`hooks.hook_profile_C`). Seat C(−2.656, 18.669) against handoff (−2.8, 19.5) and latch_contact (−1.914, 18.760). Nothing between the plates touches the string. B values at Load and full draw. Section drawn with a Ø3 cord | keys `hooks.*`, `between_and_behind_hook_plates.parts_between_plates`; figure `docs/cad/cam_grooves_hooks_hook.png` |
| 5 | Both sides read, difference reported; sources; nothing measured; pytest green | **FAIL on pytest only** (drift guard, see pytest below); rest PASS | Cams: difference 0 (303/303 faces). Hooks: same profile; V3_M differs only by the countersunk screw hole. Clamps: left 0, right 0.0907 / 0.0422. pytest: see the end of this report | `PY -m pytest -q` |
| 6 | Requests to STR and TRIG with file and keys; nothing edited; findings reported | **PASS** | STR-1796117535, TRIG-1796117545, CORE-1796117554 (drift classification), SUP-1796117578 (findings) | `ls C:/PX2work/main/ops/requests` after the helper pushes |
| 7 | SUP 05:50: (a) primary from the sketch, as keys; (b) the groove at the rear stop; (c) nock | **PASS** | (a) The part has the straight + R8 hub, not the R6 to 61.9. Keys `cam.primary_track.pitch_curve_for_twin.segments_from_fixed_point`. (b) At 179.94° and beyond the string is on the grooved flat and R33. (c) No bolt in the CAD: ask Gabriel | keys as listed; `nock` |
| 8 | SUP 06:55: (a) construction per kink; (b) what backs the plates | **PASS** | (a) Hook R1.5 about y 10.000 (sharp). Nut on the same rule R2.0 about y 2.900; the sketch has 3.5236 R1.5. (b) SliderSpacer strut (gap 0), MidPlate 0.6 inside up to z_C 17.0, free height 1.669 / 2.500; both sides the same | keys `hooks.kink_construction`, `between_and_behind_hook_plates.side_load_backing_at_seat_height` |
| 9 | SUP 07:15: right tip clamps | **PASS** | Walls −2.5907 / +2.4093 (auditor −2.5906 / +2.4094). End 0.0422 past (auditor 0.0423). Mirror planes y 0.0000 (cam side), y −0.0500 (limbs). Mirror parts are MirrorStock, same volume | key `tip_clamps_right`; checks `right_clamp_walls_match_auditor`, `left_clamp_walls_on_limb_faces` |

## Assumptions

- **Seated position of the cord in the hook** is the notch bottom. This is derived from the notch geometry and a forward pull whose upward component is small: the cam string z is 25.39 against a seated z of 24.67, over about 120 mm. It is not a contact solve. Label `assumed` for any force use.
- **Body MidPlateV2 outer face y ±7.5 and body top z_B 23.0** are cited from CAD_CHANGES_2026-11-29 step 1 and HANDOFF §2. I did not re-read them.
- **The 83° turn drawn in the plan figure is illustrative.** STR's solved turn applies.
- **Mirror planes** are derived from the CAD-01 SolidWorks transforms of original/mirror instance pairs. The assembly mirror features were not opened (rule: one part document per script, no assembly).
- **The cam frame** is the LeftCam part x-y. This is checked: the part x axis in B equals the handoff r0 to 2e-5.

## Alternatives considered

None needed. Every question had one CAD answer. "Channel" (the CAD-02 wording) against "rear-open notch" was settled by cutting the Sketch1 profile at the seat height: plate material exists only for x_C ≥ −1.156.

## What I did not do or check

- **No contact or force computation** at the hook, the nut or the clamps.
- **NutV2 was read only for its string-face edge break.** It was not edited (TRIG-10 rule).
- **The A. Riser / MirrorA. Cam mirror features were not opened.** Planes come from transforms.
- **Which part carries the side load on the hook plates** is not computed. Geometry only.
- **The Preload configuration** was not looked at.
- **The cord diameter is the CAD's Ø3.** Serving or a real string diameter is not in the CAD.
- **No interference check** at the rear stop between the string and the outer sliders (y 10.5 to 14.5). The string leaves the plate face at y 10.0 and runs outward past them. Put on CAD-04 by SUP; not done here.
- **The CAD-02 snapshot's `seat_channel_C` wording ("channel")** is kept there. This snapshot says notch.

## For the next lane

- **STR** (STR-1796117535): load `cam.primary_track.pitch_curve_for_twin` and `cam.cable_track.path_from_open_end`. Hook kink y 10.000, R1.5, sharp. Nut on the same rule: 2.900, R2.0. Side-load keys under `between_and_behind_hook_plates`.
- **TRIG** (TRIG-1796117545): `hooks.hook_profile_C`, `hooks.seat_points_vs_channel` (latch_contact seat overlaps the plate by 0.746).
- **CORE** (CORE-1796117554): classify the new snapshot and the raw folder in drift. Until then the drift CLI exits 3 by design.
- **Gabriel**: nock width and y. No bolt exists in the CAD.
- **CAD-03**: the right tip clamp offset (0.1 mm in y) goes with the 0.1213 mm A. Cam z offset (SUP-1796101152).

## pytest

**`python -m pytest -q` exits 1 with 5 failures, all in `tests/test_drift.py`.** All five are the drift stale guard: `STALE: snapshot file(s) ['2026-12-01_cam_grooves_hooks.json']` and `CAD export(s) ['2026-12-01_CAD-11_raw']` are not classified in `px2_twin/core/drift.py`, which is CORE's path. On main the same file passes (`tests/test_drift.py`, 127 dots, exit 0). Every other test passed. Same deadlock as CAD-09/CORE-19 and CAD-10/CORE-23. Requests CORE-1796117554 and SUP-1796119442. Not submitted until CORE classifies the two names; no test or guard was touched.
