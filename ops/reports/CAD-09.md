# CAD-09 Second read: limb holder stack, string seat, carriage pins, values the drift detector still takes from documents
Branch `task/CAD-09`, rework 1 after audit CAD-09.1, 2026-12-01. Read-only: no SolidWorks file saved; `PX2.SLDASM` file time 1796018673.264 (2026-11-30 07:04:33) before and after both sessions, still the newest SolidWorks file under PX2; no `~$` lock file under PX2. Geometry read from the CAD (nominal), nothing measured; "derived" = computed from that geometry; masses `assumed`.

**PC.** First session: SolidWorks killed and restarted twice (logged with `event info`). Rework session: SolidWorks answered at the first ping; three part files read in 3 to 7 s each; nothing abnormal.

## Resubmission after CORE-19 (SUP 2026-12-01 08:10)
No content work. CORE-19 (done) classifies `data/cad_exports/2026-12-01_CAD-09_raw` and `2026-12-01_asbuilt_2.json` in drift.py. `origin/main` (07598fe) is merged into `task/CAD-09` in 8b8ac5e. The merge changes no CAD-09 output: `git diff c1a168a 8b8ac5e -- data/cad_snapshots/2026-12-01_asbuilt_2.json data/cad_exports/2026-12-01_CAD-09_raw docs/cad/CAD-09_second_read.md` is empty. `git diff origin/main 8b8ac5e` is pure additions (50 files, +26698, -0), all CAD-09's. Tests: `tests/test_drift.py` 127 passed (46.5 s). Full suite `python -m pytest -q -p no:cacheprovider -o addopts=""`: 365 passed, 4 warnings, exit 0, 846 s.

## Answer to audit CAD-09.1

| # | Finding | What was done | Where |
|---|---|---|---|
| 1 | Screw M3x6: "creep does not close the gap" contradicted the seating read | **Fixed, conclusion reversed.** The head seats on TPU (underside n +6.0, 3.5 mm of TPU to the holder, 2.5 mm of thread, through hole). Answer is now "yes, the CAD does not prevent it", with two paths: back-out (cushion squeezed 0.50 to 0.85 of 7.5 mm = 7 to 11 %, head seat unloads, gap 0.50 / 0.15 mm = 1.0 / 0.3 turn at pitch 0.5 `assumed`) and limb lift-off (0.15 to 0.50 mm). Both labelled `assumed` mechanisms. The old sentence is withdrawn in the doc and in the snapshot | doc §1 Screw; `limb_root.screw_M3x6.what_seats_the_screw`, `.can_it_reach_the_limb`; check `screw_head_seats_on_TPU_not_metal` |
| 2 | String seat valid for low friction only; "channel 3.0 wide" | **Fixed.** Hook described from the raw sketch: one wall (`Line14`, 2.0905) tilted 10.18°, quarter arcs −79.8…10.2° and 10.2…100.2°, open to the rear. Two seats: C(−2.6559, 18.6693) for μ < 0.180, C(−2.7851, 19.3888) for μ > 0.180 (0.731 up the wall, 0.112 from the handoff point), 0.72 mm apart in z_B. Choice labelled `assumed`. Auditor's no-sliding point C(−2.784, 19.389): mine differs by 0.001 (I anchor on CAD-02's arc centre) | doc §2; `string_seat.hook_C`, `.friction_limit`, `.seats`; checks `hook_is_one_wall_two_quarter_arcs_open_to_the_rear`, `string_seat_friction_limit`, `carriage_upright_at_full_draw` |
| 3 | `normal_B` not outward; three faces misnamed; contacts hidden behind "no treatment" | **Fixed.** Every plane normal in `latch.treatments` is now outward (sign from the CAD-01 mesh; 90 faces, 0 without a sign). Names corrected: sear nose **underside** flat (−0.10, 0, −0.995), sear nose **end face** (+x), nut sloped top (−0.42, 0, 0.91); sear sides −y / +y. Contacts described by surface: nut–sear = nut's untreated corner (lobe flat × R 5.4652) on the sear's concave R 1.25 about B(−191.261, 15.780), 0.25 past the end of the 0.92 mm underside flat; sear–trigger = sear's concave R 1.25 about B(−205.813, 7.597) on the trigger's `Fillet1` R 0.25 | doc §7; `latch.edge_treatments_summary`, `latch.contacts_vs_treatments`; checks `plane_normals_outward_sign_found_for_every_face`, `nut_sear_contact_surfaces`, `sear_trigger_contact_surfaces` |
| 4 | `check("closer_rod…", True, …)` tested nothing | **Fixed.** Replaced by a computed check: 3x7.5 Dowel-1/-2 at B(−7.1105, 7.9264) → C(5.3225, 11.0000) from this read's pin axes, against CAD-02 `linkage.closer_rod_C` [5.3225, 11.0], tilt −55.1091°, pin pitch 22.8254 | check `closer_rod_C_computed_vs_CAD02` |
| 5 | Drift fields typed into the builder | **Fixed.** Plate thickness and y bands, slider flat / across flats / bore / flange, pin dimensions, post and flange, crown and blend radii, groove floor z, rear end-arc x, wall clearance are now read from the raw `part*_*.json` dimensions and faces by `dim()` or computed; the values quoted inside text strings are compared with the raw dimensions in one check. Outer-curve clearance now printed as 0.04995 (was rounded 0.0499) | `build_cad09.py`; checks `limb_root_literals_equal_raw_dims`, `pin_dimensions_from_raw_sketch`, `slider_stadium_same_on_the_three_plain_sliders`, `carriage_plate_band_from_faces`, `carriage_holes_equal_CAD02_pins_at_stow`, `wall_clearance_0.05_per_side`, `groove_floor_z_latched_from_raw_face` |
| 6 | Line 2 marked PASS, LimbClamp not read | **Read.** `LimbClamp`, `ExtLimbClamp`, `LimbClampSpacer` part files, read-only, one per call. Result below and in doc §1b | `limb_tip_clamp`; raw `part3_*.json`; checks `limb_tip_clamp_slot_equals_limb_thickness`, `tip_clamp_exit_edges_carry_no_fillet_or_chamfer` |

Auditor's "out of scope" notes taken in: sear `Sketch3` unused (`latch.sear_Sketch3`); limb `Fillet1` R 2.0 placed (butt end, s −58…−55.8, `limb_root.limb_as_drawn.root_end_fillet`); left/right clamp points y +72.7404 / −72.8404 stated (`limb_root.left_right`); the `~$` lock-file sentence corrected (none exist). Note 1 (nut–sear engagement) is now in the snapshot and requested from TRIG.

## Result
`data/cad_snapshots/2026-12-01_asbuilt_2.json` (new file; CAD-02's file not edited), built by `data/cad_exports/tools/build_cad09.py` from the committed raw reads in `data/cad_exports/2026-12-01_CAD-09_raw/` (**34/34 self-checks**, rebuild byte-identical, sha1 7cf5eeac215b24f288bc034971b7aea1d123561d). Write-up `docs/cad/CAD-09_second_read.md`; section drawings `docs/cad/CAD-09_figures/` (unchanged by the rework).

| Headline | Value |
|---|---|
| Retainer crown | **R 100.0** (`D1@Sketch4@CylLimbRetainerStock`), apex s **15.3429**, face s 10.727–19.959, end blends **R 1.0** (`D1@Fillet2`) to s 9.773–20.913, crown-to-flange R 2.6 (`D1@Fillet1`); same on all four limbs |
| Limb | 5.0 × 25.0, straight axis **15.000000°**; the CAD limb is **curved from s = 0** (R 260.6958 arc starts at the clamp point) |
| Opening / squeeze | 4.15 / **0.85** = 0.35 metal crown (set by the RiserLeft holes, no dimension) + 0.50 TPU (pocket 9.5 − cushion 7.5) |
| Cushion vs FrontLimbHolder | flush both ends (s 3.435–20.435) |
| Screw M3x6 | head on **TPU** (3.5 mm under it), 2.5 mm thread; gap to the limb 0.50 / **0.15**; **can reach the limb**: 1.0 / 0.3 turn of back-out, or 0.15–0.50 mm of limb lift-off (`assumed` mechanisms) |
| Stray retainer | **TopCylLimbRetainer-2** (MirrorComponent1 instance, no mate) inside BottomCylLimbRetainer-1: 3161 mm³ overlap, **+8.535 g** in the 1889.32 g export (`assumed`) |
| **Tip clamp (new)** | LimbClamp slot 5.0 = limb 5.0, both walls bear flat on the limb over the last 20.0 mm (400 mm² per face), exit edges **sharp**, walls **2.0 mm** 6061; **LimbClamp-2's slot end overlaps the lower left limb's edge radius by 0.1213 mm** (A. Cam 0.1213 low in z); cam axle bore Ø6.05, 2.225 from the tension face |
| String seat | **two seats**: C(−2.6559, 18.6693) for μ < **0.180**, C(−2.7851, 19.3888) above it; 0.72 mm apart in z; latch_contact's point 0.75 mm into the hook wall in both cases |
| Latch contacts (saved pose) | nut–sear: **nut's untreated corner on the sear's concave R 1.25, 0.25 past a 0.92 mm flat**; sear–trigger: trigger `Fillet1` R 0.25 in the sear's concave R 1.25 |
| Carriage pins | 3x33 Dowel-1 front / -2 rear: Ø3, 33 head→clip, 37 overall; 3x7.5 Dowel-1/-2 closer rod Ø3 × 7.5 at C(5.3225, 11.0), y 2.5…10.0 / −10.0…−2.5; all resolved |
| Slots | identical on all four plates (rear z 6.0, width 4.2, ends −184.9697 / −17.7297; front z 17.0; walls R 14.9 / 19.166) |
| Midarm at stow | 41.87 + 8.65 mm³ into the MidPlates' bottom edge; **not** caused by the +0.5 offset (centred: 26.39 + 17.44) |
| Primary kink reference | D3 attaches to the **NutV2 +y claw-tip vertex**, B(−182.878, 3.4, 28.597) |
| Preload primary | handoff-convention half **194.018** (handoff 194.02) |
| Groove floor latched | z_B **22.5004** |
| MirrorA. Cam-3 warning | not reproduced in the first session (error 0, warning False after EditRebuild3) |

Noticed and reported (not fixed, read-only; requests filed):
1. The stray retainer above (SUP-1796095707, BAL-1796095711).
2. **New:** LimbClamp-2 overlaps the lower left limb's edge radius by 0.1213 mm while the upper left limb is 0.1213 clear of LimbClamp-1: A. Cam sits 0.1213 low against the limb pair. CAD-02's change log lists the same 0.1213 as two flat faces "apart, no contact"; on the R 2.5 edge it is an overlap (derived from face axes; mesh z extents agree; no body boolean run).
3. **New:** the limb leaves the tip clamp over two sharp 6061 edges; the clamp's slot walls are 2.0 mm.
4. **New (auditor's note 1):** nut–sear in the saved pose is a corner on a notch radius, not flat on flat.
5. The Preload secondary string sketch is drawn across two frames 231.72 mm apart; its 3D line (327.98) and construction line (340.46) are not physical lengths.
6. No trigger return spring and nothing in the sear's Ø1.6 hole are modelled; TriggerSpringSupport-1 carries a Ø4.2 × 1.0 seat facing the trigger's spot face, 11.32 mm away. Sear `Sketch3` is used by no feature.
7. The mirror OutPlate has Ø2.5 holes at the three latch pivots where the +y OutPlate has Ø3.0.
8. RearLimbHolder's R 2.5 channel edges are centred 0.05 mm off the limb's edge radius (1.42 mm³ interference per limb).

## Acceptance
`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`; all commands from the clone root. `PY data/cad_exports/tools/build_cad09.py` prints `34/34 checks pass` and rewrites the snapshot identically. Values are in `data/cad_snapshots/2026-12-01_asbuilt_2.json` under the key named.

| # | Line | Result | Number | Where / command |
|---|---|---|---|---|
| 1 | Read-only, same proof as CAD-01; CAD-02 values cited | **PASS** | file time unchanged in both sessions; `cd C:\Users\gabri\OneDrive\PX2 && find Assemblies Components Fasteners Bearings -type f -newer Assemblies/PX2.SLDASM` prints nothing; no `~$` files; CAD-02 values marked *(CAD-02)* | `source.read`, `source.rework_1`; raw `session_reads_printed.json`, `part3_*.json` (`mtime_before` = `mtime_after`) |
| 2 | Limb root (STR-05.2 f2, CAD-1796080744) | **PASS** | faces bearing: crown on the compression face s 9.77–20.91; rear holder flat on the tension face s −56.3…−43.0; cushion on the tension face s ≈ 6.7–15.8. Cushion flush with FrontLimbHolder. Edge radii listed per part. Gap at the cushion: cushion flat n +2.00 vs straight-limb face +2.50. Retainer post Ø9.7 × 22.5, flange Ø24.7 × 4.0, axis (s 15.3429, n −7.00). At s = 0 nothing touches the limb. Section drawn. **LimbClamp** (tip clamp, left side): both slot walls on the limb, a −20…0, gap 0, sharp exit edges; right-hand mirror parts not read | `limb_root`, `limb_tip_clamp`; `docs/cad/CAD-09_figures/limb_root_lower_left_section.png` |
| 3 | String seat (TRIG-1796081896) | **PASS** | two seats with their condition (μ 0.180), from `Arc13`/`Arc14` R 1.5 and `Line14` of PlateSliderV3 Sketch1, beside handoff C(−2.8, 19.5) (0.843 / 0.112 from the two seats) and latch_contact (−1.921, 18.813) (0.749 off the axis, into the wall). Which seat applies: `assumed` | `string_seat` |
| 4 | Carriage pins (CORE-01.2 f1, f3) | **PASS** | table in the doc §3; all four resolved in Load; dimensions from the raw sketch | `carriage_pins` |
| 5 | Drift fields | **PASS**, 1 not readable with reason | nock tang: no bolt part in the CAD; all others with source feature, computed from raw reads; T y 10.0 = outer face | `drift_fields` |
| 6 | Slots of all four plates (CORE-01.2 f2) | **PASS** | identical; 4 checks `slots_*` | `slots_all_plates` |
| 7 | One look: PlateSliderV3_M-2; midarm interference | **PASS** | derived-part origin, not misplaced; interference located, offset not the cause | `carriage_plate`, `midarm_stow_interference` |
| 8 | Provenance vocabulary of the CAD-01 pack | **PASS** | snapshot `provenance`: geometry CAD, derived, masses assumed, measured 0; mechanisms and the seat choice `assumed` | `grep -c -i "measured from CAD" data/cad_snapshots/2026-12-01_asbuilt_2.json docs/cad/CAD-09_second_read.md` prints 0, 0 |
| 9 | CAD-1796083096 items 1, 2, 5 (3, 4 per SUP 02:05) | **PASS** | (1) crown R 100 confirmed, flat/0.4 corners do not exist; rear flat on the tension face s −56.3…−43.0; cushion opposite the crown. (2) screw 0.50 / 0.66 / 0.15 mm; **seated by its head on TPU**, 2.5 mm thread; **it can reach the limb** (back-out 1.0 / 0.3 turn, or lift-off 0.15–0.50 mm). (3) thickness 5.0 from `Sketch3`, opening 4.15, squeeze 0.85, set by `Concentric26/27` + `D1@Sketch2` 4.85 and pocket 9.5 − `D1@Boss-Extrude1@LimbCushion` 7.5. (4) 15.000000° from the transform, path `D3@Sketch1` 58.0. (5) no 20 mm limb in the CAD; 22.5 is the post length | `limb_root` |
| 10 | CAD-1796083011 | **PASS** (cited) | PinPaths / PinPathsLocal end points and RearPin_TravelLimit 0…165.340 *(CAD-02)*; other items = lines 3–5 | `drift_fields.pin_paths_and_travel_limit` |
| 11 | SUP 02:05: crown, apex, length, blend with dimension names; stray retainer | **PASS** | R 100 `D1@Sketch4`, apex 15.3429, face 10.727–19.959, blend R 1.0 `D1@Fillet2`; Top and Bottom identical (both derived from the stock). Stray = TopCylLimbRetainer-2, held by MirrorComponent1 only; 8.535 g | `limb_root.retainer_sketch`, `.stray_retainer` |
| 12 | SUP 02:25: treatments, contacts, y bands, CableKnob, Preload strings, kink relation | **PASS**, 1 item not established | treatments by edge and the faces they join (outward normals); contact edges: nut–sear = nut's plain corner, not treated, on the sear's concave R 1.25 (not an edge); sear–trigger = trigger `Fillet1` R 0.25 on the sear's concave R 1.25; y overlap 6.8 with section; CableKnob groove *(CAD-02)*; Preload strings per segment; kink relation *(CAD-02)* | `latch`, `strings.Preload`; `docs/cad/CAD-09_figures/nut_sear_section_x.png` |
| 13 | SUP 02:40: sear hole, spot face, trigger radii, MirrorA. Cam warning | **PASS** | hole empty; spot face faces TriggerSpringSupport's Ø4.2 seat, no spring; VarFillet1 0→5→1, Fillet7 R 20, chamfers 0.5; warning not reproduced | `latch`, `mirror_cam_warning` |
| 14 | SUP 03:00: NutV2 vertex, 2026-11-29 reference, hook width, spring/plunger | **PASS** except one item **not established** | vertex: +y claw tip B(−182.878, 3.4, 28.597). Hook width 1.9 per plate. No spring or plunger component. The 2026-11-29 y 5.25 reference is not established: the old files are only in `OneDrive\PX2_backup_2026-11-29_SW.zip`, outside the PX2 folder this lane may touch | `strings.primary_kink_reference`, `strings.reference_2026-11-29_at_y_5.25` |

Tests: `PY -m pytest -q` on the rework commit: No test, threshold, check, preset or `ops/` file touched other than this report: `git diff origin/main HEAD --name-only` lists only `data/cad_exports/`, `data/cad_snapshots/`, `docs/cad/` and `ops/reports/CAD-09.md`.

Result: exit code 0, 219 tests, no F or E (this run prints no count line), on commit a125a0b; the only later change is this report. The run took about 22 min; a first run was stopped at 82 % by the session's 25 min background limit with no failure up to there (PC loaded by other lanes, logged with `event info`).

## Assumptions
- **Latched nut** = NutV2 part axes parallel to B (angle 0), as change log §10 uses for z_B 22.5. The nut is free in the CAD.
- **String seat**: load direction along C +x with the carriage upright (it is upright at full draw, check `carriage_upright_at_full_draw`); friction decides between the two seats; both `assumed`.
- **Screw back-out and loss of preload**: `assumed` mechanisms; M3 pitch 0.5 `assumed` (ISO coarse, thread not modelled).
- **Straight-limb reference** (squeeze, screw gap): a straight 5.0 limb on the n = ±2.5 lines or seated on the crown apex. The CAD limb is curved from s = 0, so "as drawn" overlaps are given separately.
- **Latch contacts** in the saved pose; nut, sear and triggers are free in the CAD. Sear–trigger from CAD-01 mesh vertices (0.049 mm).
- **Outward side of faces** from the CAD-01 meshes (export of the same model).
- **Trigger return spring** between the two Ø4.2 seats: `assumed` from the matching seats; no spring part exists.
- **Stray mass** 8.535 g: CAD-01 `assumed` (CAD volume × 6061-T6 density).
- Preload strings mapped to B by x + 231.7239 (CAD-02 `frame.preload_to_B`).

## Alternatives considered
- **Finding 6, read LimbClamp or mark the line short.** Read: one part file per call is inside the supervisor's 04:20 rules and took 3 to 7 s; it turned up the 0.1213 overlap and the sharp exit edges. Decision logged.
- **String seat, one value or two.** Two, with the friction limit: a single value would be an assumption presented as CAD.
- **Outward normals from SolidWorks (`IFace2.Normal`) or from the mesh.** Mesh: no assembly or part needs reopening, and the auditor used the same source.
- **Face reads through the assembly vs part files** (first session): the assembly route hung; part files plus transforms give the same geometry in seconds.
- **The 2026-11-29 reference from the root-level backup zip.** Not done: the zip is outside the PX2 folder (CLAUDE.md).

## What I did not do or check
- **No CAD edit**: stray retainer, A. Cam 0.1213 z offset, midarm clash, string frame split and 0.05 channel offset are reported, not fixed.
- **Right-hand tip clamp parts** (MirrorLimbClamp, MirrorExtLimbClamp, MirrorLimbClampSpacer): not read.
- **LimbClamp-2 overlap 0.1213**: from face axes and mesh extents, not a body boolean (that needs the assembly open).
- **Which of `D2` / `D8` / `D14@Sketch1@Sear`** drives each R 1.25 notch arc: not read.
- **Under-load behaviour** of the limb root, the hook and the latch (where the limb bears, whether the screw backs out, which seat the string takes): geometry only.
- **Preload secondary in the handoff convention**: not given (frame split).
- **MirrorA. Cam-3 warning**: first-session result only; not re-read (no rebuild on the assembly, supervisor's rule).
- **D3 attachment vertex on NutV2**: first-session read, not repeated.
- **CAD-1796092216 (STR, cam groove end angles)**: open request outside this task's lines. CAD-1796091403 (BAL, tip clamp width) is answered in part by `limb_tip_clamp.width_question_CAD-1796091403`.

## For the next lane
- **STR** (STR-1796101137, corrects STR-1796095696): `limb_root` (crown R 100, apex s 15.3429; the screw **can** reach the limb, see `screw_M3x6.can_it_reach_the_limb`); `limb_tip_clamp` (zero-clearance slot, sharp exit edges at a = −20, 0.1213 overlap at the lower left).
- **TRIG** (TRIG-1796101133, corrects TRIG-1796095700): `string_seat.seats` (two seats, μ limit 0.180; `seated_string_centre_C` is kept but is the low-friction seat only); `latch.contacts_vs_treatments` (nut corner on the sear's notch radius); groove floor 22.5004.
- **CORE** (CORE-1796101143, corrects CORE-1796095704): add the snapshot to `KNOWN_SNAPSHOTS`; `drift_fields.string_seat_C` now holds two keyed seats instead of `value`; `drift_fields`, `slots_all_plates`, `carriage_pins`, `carriage_plate`.
- **BAL** (BAL-1796101147): 1880.79 g until the stray retainer is removed; `limb_tip_clamp` for the tip clamp width question.
- **SUP** (SUP-1796101152): CAD edit candidates: stray retainer; A. Cam 0.1213 low in z.
- **VIS**: `docs/cad/CAD-09_figures/` are real-geometry sections.
