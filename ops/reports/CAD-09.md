# CAD-09 Second read: limb holder stack, string seat, carriage pins, values the drift detector still takes from documents
Branch `task/CAD-09`, 5 commits, 2026-12-01. Read-only: no SolidWorks file saved; `PX2.SLDASM` file time 1796018673.264 (2026-11-30 07:04:33) before and after, still the newest of the 159 SolidWorks files under PX2. Geometry read from the CAD (nominal), nothing measured; "derived" = computed from that geometry; masses `assumed`.

**PC: SolidWorks was killed and restarted twice** (both logged with `event info`): (1) a face + tessellation dump of 9 A. Riser components through the assembly did not return in 14 min; redone on the part files, seconds each; (2) `EditRebuild3` + `whats_wrong` + `snapshot_positions/compare_positions` + a feature-error scan did not return in 11 min; redone as `EditRebuild3` alone (0.4 s). Both calls were read-only; nothing was open for writing. The kills left `~$` lock files in `Components` and `Assemblies`; not deleted, SolidWorks reopened the files without prompting.

## Result
`data/cad_snapshots/2026-12-01_asbuilt_2.json` (140 kB, new; CAD-02's file not edited), built by `data/cad_exports/tools/build_cad09.py` from the committed raw reads in `data/cad_exports/2026-12-01_CAD-09_raw/` (18/18 self-checks, rebuild byte-identical). Write-up `docs/cad/CAD-09_second_read.md`; section drawings `docs/cad/CAD-09_figures/` (limb root, nut-sear).

| Headline | Value |
|---|---|
| Retainer crown | **R 100.0** (`D1@Sketch4@CylLimbRetainerStock`), apex s **15.3429**, face s 10.727–19.959, end blends **R 1.0** (`D1@Fillet2`) to s 9.773–20.913, crown-to-flange R 2.6 (`D1@Fillet1`); same on all four limbs |
| Limb | 5.0 × 25.0, straight axis **15.000000°**; the CAD limb is **curved from s = 0** (R 260.6958 arc starts at the clamp point) |
| Opening / squeeze | 4.15 / **0.85** = 0.35 metal crown (set by the RiserLeft holes, no dimension) + 0.50 TPU (pocket 9.5 − cushion 7.5) |
| Cushion vs FrontLimbHolder | flush both ends (s 3.435–20.435) |
| Screw M3x6 | 2.5 mm thread in FrontLimbHolder; head 0.50 from the straight-limb face, **0.15** from a straight limb seated on the crown apex; creep does not close it, limb lift-off does |
| Stray retainer | **TopCylLimbRetainer-2** (MirrorComponent1 instance, no mate) inside BottomCylLimbRetainer-1: 3161 mm³ overlap, **+8.535 g** in the 1889.32 g export (`assumed`) |
| String seat | seated string centre **C(−2.6559, 18.6693)** (lower R 1.5 seat arc); handoff point 0.84 up the channel; latch_contact's point **0.75 mm into the hook wall** |
| Carriage pins | 3x33 Dowel-1 front / -2 rear: Ø3, 33 head→clip, 37 overall; 3x7.5 Dowel-1/-2 closer rod Ø3 × 7.5 at C(5.323, 11.0), y 2.5…10.0 / −10.0…−2.5; all resolved |
| Slots | identical on all four plates (rear z 6.0, width 4.2, ends −184.9697 / −17.7297; front z 17.0; walls R 14.9 / 19.166) |
| Midarm at stow | 41.87 + 8.65 mm³ into the MidPlates' bottom edge; **not** caused by the +0.5 offset (centred: 26.39 + 17.44) |
| Primary kink reference | D3 attaches to the **NutV2 +y claw-tip vertex**, B(−182.878, 3.4, 28.597) |
| Preload primary | handoff-convention half **194.018** (handoff 194.02) |
| Groove floor latched | z_B **22.5004** |
| MirrorA. Cam-3 warning | not reproduced (error 0, warning False after EditRebuild3) |

Noticed and reported (not fixed, read-only; requests filed):
1. The stray retainer above (SUP-1796095707, BAL-1796095711).
2. The Preload secondary string sketch is drawn across two frames 231.72 mm apart (knob side vs cam side); its 3D line (327.98) and construction line (340.46) are not physical lengths.
3. No trigger return spring and nothing in the sear's Ø1.6 hole are modelled; TriggerSpringSupport-1 carries a Ø4.2 × 1.0 seat facing the trigger's spot face, 11.32 mm away.
4. The sear–trigger contact edge is the trigger's `Fillet1` **R 0.25**; the nut–sear contact edges carry no treatment.
5. The mirror OutPlate has Ø2.5 holes at the three latch pivots where the +y OutPlate has Ø3.0.
6. RearLimbHolder's R 2.5 channel edges are centred 0.05 mm off the limb's edge radius (1.42 mm³ interference per limb).

## Acceptance
`PY` = task interpreter; all commands from the clone root. Values in `data/cad_snapshots/2026-12-01_asbuilt_2.json` under the key named.

| # | Line | Result | Number | Where / command |
|---|---|---|---|---|
| 1 | Read-only, same proof as CAD-01; CAD-02 values cited | **PASS** | file time unchanged; Preload switch and rebuild discarded with `CloseAllDocuments(True)`; CAD-02 values marked *(CAD-02)* | `source.read`; raw `session_reads_printed.json` |
| 2 | Limb root (STR-05.2 f2, CAD-1796080744) | **PASS** | faces bearing: crown on the compression face s 9.77–20.91; rear holder flat on the tension face s −56.3…−43.0; cushion on the tension face s ≈ 6.7–15.8. Cushion flush with FrontLimbHolder. Edge radii listed per part. Gap at the cushion: cushion flat n +2.00 vs straight-limb face +2.50. Retainer post Ø9.7 × 22.5, flange Ø24.7 × 4.0, axis (s 15.3429, n −7.00). At s = 0 nothing touches the limb. Section drawn | `limb_root`; `docs/cad/CAD-09_figures/limb_root_lower_left_section.png` |
| 3 | String seat (TRIG-1796081896) | **PASS** | C(−2.6559, 18.6693) from the lower R 1.5 arc of PlateSliderV3 Sketch1, beside handoff C(−2.8, 19.5) (0.843 along the axis) and latch_contact (−1.921, 18.813) (0.749 off the axis) | `string_seat` |
| 4 | Carriage pins (CORE-01.2 f1, f3) | **PASS** | table in the doc §3; all four resolved in Load | `carriage_pins` |
| 5 | Drift fields | **PASS**, 1 not readable with reason | nock tang: no bolt part in the CAD; all others with source feature; T y 10.0 = outer face | `drift_fields` |
| 6 | Slots of all four plates (CORE-01.2 f2) | **PASS** | identical; 4 checks `slots_*` | `slots_all_plates` |
| 7 | One look: PlateSliderV3_M-2; midarm interference | **PASS** | derived-part origin, not misplaced; interference located, offset not the cause | `carriage_plate`, `midarm_stow_interference` |
| 8 | Provenance vocabulary of the CAD-01 pack | **PASS** | snapshot `provenance`: geometry CAD, derived, masses assumed, measured 0; no "measured from CAD" | `grep -c -i "measured from CAD" data/cad_snapshots/2026-12-01_asbuilt_2.json docs/cad/CAD-09_second_read.md` prints 0, 0 |
| 9 | CAD-1796083096 items 1, 2, 5 (3, 4 per SUP 02:05) | **PASS** | (1) crown R 100 confirmed, flat/0.4 corners do not exist; rear flat on the tension face s −56.3…−43.0; cushion opposite the crown. (2) screw 0.50 / 0.66 / 0.15 mm, seated by its head on the counterbore floor, 2.5 mm thread; creep cannot close it, limb lift-off can. (3) thickness 5.0 from `Sketch3`, opening 4.15, squeeze 0.85, set by `Concentric26/27` + `D1@Sketch2` 4.85 and pocket 9.5 − `D1@Boss-Extrude1@LimbCushion` 7.5. (4) 15.000000° from the transform, path `D3@Sketch1` 58.0. (5) no 20 mm limb in the CAD; 22.5 is the post length | `limb_root` |
| 10 | CAD-1796083011 | **PASS** (cited) | PinPaths / PinPathsLocal end points and RearPin_TravelLimit 0…165.340 *(CAD-02)*; other items = lines 3–5 | `drift_fields.pin_paths_and_travel_limit` |
| 11 | SUP 02:05: crown, apex, length, blend with dimension names; stray retainer | **PASS** | R 100 `D1@Sketch4`, apex 15.3429, face 10.727–19.959, blend R 1.0 `D1@Fillet2`; Top and Bottom identical (both derived from the stock). Stray = TopCylLimbRetainer-2, held by MirrorComponent1 only; 8.535 g | `limb_root.retainer_sketch`, `.stray_retainer` |
| 12 | SUP 02:25: treatments, contacts, y bands, CableKnob, Preload strings, kink relation | **PASS**, 1 item not established | treatments by edge and the faces they join; contact edges: nut–sear none, sear–trigger trigger R 0.25; y overlap 6.8 with section; CableKnob groove *(CAD-02)*; Preload strings per segment; kink relation *(CAD-02)* | `latch`, `strings.Preload`; `docs/cad/CAD-09_figures/nut_sear_section_x.png` |
| 13 | SUP 02:40: sear hole, spot face, trigger radii, MirrorA. Cam warning | **PASS** | hole empty; spot face faces TriggerSpringSupport's Ø4.2 seat, no spring; VarFillet1 0→5→1, Fillet7 R 20, chamfers 0.5; warning not reproduced | `latch`, `mirror_cam_warning` |
| 14 | SUP 03:00: NutV2 vertex, 2026-11-29 reference, hook width, spring/plunger | **PASS** except one item **not established** | vertex: +y claw tip B(−182.878, 3.4, 28.597). Hook width 1.9 per plate. No spring or plunger component. The 2026-11-29 y 5.25 reference is not established: the old files are only in `OneDrive\PX2_backup_2026-11-29_SW.zip`, outside the PX2 folder this lane may touch | `strings.primary_kink_reference`, `strings.reference_2026-11-29_at_y_5.25` |

Tests: `PY -m pytest -q`: exit code 0, no F or E, no "failed" line (this run prints no count line), run on commit 42f219e + the doc edit; later commits change only the report and the write-up. No test, threshold, check, preset or `ops/` file touched: `git diff origin/main HEAD --name-only` lists only `data/cad_exports/`, `data/cad_snapshots/`, `docs/cad/` and this report.

## Assumptions
- **Latched nut** = NutV2 part axes parallel to B (angle 0), as change log §10 uses for z_B 22.5. The nut is free in the CAD.
- **Seated string centre**: a pull with a +x component in C and the carriage upright or near it. At a large tilt the end the string bears on may change.
- **Straight-limb reference** (squeeze, screw gap): a straight 5.0 limb on the n = ±2.5 lines or seated on the crown apex. The CAD limb is curved from s = 0, so "as drawn" overlaps are given separately.
- **Sear–trigger contact** from CAD-01 mesh vertices (0.049 mm), saved pose; triggers and sear are free in the CAD.
- **Trigger return spring** between the two Ø4.2 seats: `assumed` from the matching seats; no spring part exists.
- **Stray mass** 8.535 g: CAD-01 `assumed` (CAD volume × 6061-T6 density).
- Preload strings mapped to B by x + 231.7239 (CAD-02 `frame.preload_to_B`).

## Alternatives considered
- **Face reads through the assembly vs part files.** The assembly route hung (kill 1); the part files plus component transforms give the same geometry in seconds, checked: this read's transforms equal CAD-01's to < 1e-3 mm.
- **Retrying the 2026-11-29 reference from the root-level backup zip.** Not done: the zip is outside the PX2 folder (CLAUDE.md). Left as not established.

## What I did not do or check
- **No CAD edit**: the stray retainer, midarm clash, string frame split and 0.05 channel offset are reported, not fixed.
- **Under-draw contact** at the limb root (where the limb bears, lift-off, screw contact): geometry only; STR-10 computes it.
- **Preload secondary in the handoff convention**: not given (frame split above).
- **Edge treatments of TriggerRight**: it is derived from TriggerLeft; its own faces were not mapped.
- **Sear–trigger contact** is a mesh-vertex read, not an exact surface distance.
- **The Preload switch** re-solved free mechanisms in memory; positions from that solve were not used (only string sketches, which are drawn geometry).
- **CAD-1796091403 (BAL, tip clamps 25 vs 20 mm)** and **CAD-1796092216 (STR, cam groove end angles)** are open requests outside this task's lines; not done.

## For the next lane
- **STR** (STR-1796095696): key `limb_root`; crown R 100 apex s 15.3429; screw gap 0.15 for a seated straight limb; the drawn limb is curved from s = 0.
- **TRIG** (TRIG-1796095700): `string_seat.seated_string_centre_C`; `latch.contacts_vs_treatments`; `latch.trigger_spot_face`; groove floor 22.5004.
- **CORE** (CORE-1796095704): add the snapshot to `KNOWN_SNAPSHOTS`; `drift_fields`, `slots_all_plates`, `carriage_pins`, `carriage_plate`.
- **BAL** (BAL-1796095711): 1880.79 g until the stray retainer is removed.
- **SUP** (SUP-1796095707): CAD edit candidates listed there.
- **VIS**: `docs/cad/CAD-09_figures/` are real-geometry sections.
