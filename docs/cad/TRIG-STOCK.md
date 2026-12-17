# TRIG-STOCK change log: plain Ø4 stop bolt, TriggerRight slot, detent wire out, Ø3 plunger, bush OD 6.0 (2026-12-16)

Backup checked before the first save: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-16_TRIG-STOCK_run2.zip`
(made by the orchestrator at 21:40; 231 entries, `testzip` clean; it holds every file saved below). Free commit before
the saves: 22.3 GB. Every part: `part_check` clean, `inventory_diff` read, `save_verified` 0 errors / 0 warnings, STEP
after the last save. Record: `data/cad_snapshots/2026-12-16_TRIG-STOCK.json`. Decisions: `docs/handoffs/TRIG-STOCK.md`.
Values are read from the CAD (`measured from CAD`); stresses are hand checks (`assumed`).

| File | Edit | Volume mm³ before → after | Checks |
|---|---|---|---|
| `Components/TriggerLeft.SLDPRT` | **ChannelSketch** (dimension values only, same entities and relations): plunger section 2.9 → **3.1** wide (D6), spring section 3.9 → **4.3** wide (D2, D3, D4, D5, D8 for the R1.1 transition arcs), R0.6 seat reliefs moved out with the walls (D13, D14), flat seat 1.5 → 1.9 (D15). D13 changed side (0.230755 → −0.173141): a positive value put the seat 3.5 mm too deep, caught on the read-back. Seat stays 33.16 from the channel start (31.16 from the plunger tip). **Spring channel** depth 1.95 → **2.15** per half. Config **RightBlank**: feature `TriggerLeft slot` unsuppressed (it was suppressed only there, CAD-D5 decision 7) | 3444.882 → **3399.314** | inventory_diff clean. flat_mill z: 0 FAIL, the 5 WARNs as before. Tower walls: plunger (5.3 − 3.1)/2 = 1.10, spring (6.3 − 4.3)/2 = 1.00 (HW-BUY S1 accepts 1.0). Read back: walls at ±1.55 and ±2.15 from the channel axis, seat 1.900 wide |
| `Components/TriggerRight.SLDPRT` | Derived from TriggerLeft's RightBlank config, so it now carries **TriggerLeft's 4.4 slot** (R4.9278–9.3278 about the pivot, caps R2.2 at the same centres) and the new channel. `KeyholeSketch` and the `TriggerRight keyhole` cut deleted | 3352.645 (SEAR-BUSH) → 3284.724 (channel) → **3286.654** | inventory_diff: cylinder 57 → 54, plane 31 → 30, concave R2.080 2 → 0, concave R2.200 3 → 2: the keyhole's faces; the slot's two R2.2 caps are there. flat_mill z: 0 FAIL, 5 WARN |
| `Components/SafetyStopBolt.SLDPRT` | **Sketch1** redrawn in place (same sketch, same revolve, same axis line): plain Ø4 × 24 with 0.5 × 45° chamfers, from part Y 0.5 to 24.5 (part origin stays on the +y plate face), fully defined by `sketch_define` (D2 0.5 recess, D3 R2, D4 24, D5/D6 135°, D7 1.5, D8 23). `Groove roots R0.3` fillet deleted (its grooves are gone). Description: ISO 8734 4 × 24 as bought, or a Ø4 HSS drill shank cut to 24 ± 0.1 | 267.050 → **298.713** (2.056 → 2.300 g, Alloy Steel) | inventory_diff: the fillet, the neck and groove faces (cone 5 → 2, cylinder 3 → 1, torus 2 → 0, concave R0.3, convex R1.3) gone: intended |
| `Components/TriggerPlunger.SLDPRT` | Sketch1 D1 1.4 → 1.5, D7 1.3 → 1.4: **Ø3.0 × 6.5**, cut from the P14 Ø3 dowel stock | 39.938 → **45.854** | convex R1.4 → R1.5 |
| `Components/TriggerSpring.SLDPRT` | Sketch1 D1 1.2 → 1.3: tube **De 4.0 / Di 2.6** × 24.66 (the bought S1 spring) | 168.114 → **178.960** | radii only |
| `Components/EccentricBush.SLDPRT` | Sketch1 D1 **6.5 → 6.0**. Bore Ø4 offset 0.20 and the two face slots (0.8 deep axially, SEAR-BUSH's 40° fan included) unchanged | 134.660 → **102.168** | thin wall 1.05 → 0.80 (TRIG-REVIEW-CHK) |
| `Components/SliderBody_OutPlateV2.SLDPRT` | Sketch7 D1 bush hole 6.5 → **6.0** H7. `Detent anchor hole`, `DetentAnchorSketch`, `Detent groove`, `DetentGrooveSketch` deleted (the P04 wire is gone). SAFE-NEW's `Safety detent` features untouched | 7854.757 → **7867.484** | inventory_diff: plane 28 → 22, cylinder 37 → 33, concave R0.4, R0.6 ×2, R3.25 and convex R0.6 gone: the detent features and the Ø6.5 hole. flat_mill z: 1 FAIL pre-existing (Boss-Extrude2/Cut-Extrude3, CAD-R's), 2 WARN |
| `Components/SliderBody_MidPlate2.SLDPRT` | Sketch10 D1 6.5 → **6.0** | 8110.321 → **8125.048** | concave R3.25 → R3.0; flat_mill z clean |
| `Components/SliderBody_MidPlateV2.SLDPRT` | Sketch19 D1 6.5 → **6.0** | 12686.899 → **12696.717** | concave R3.25 → R3.0; flat_mill z: 1 FAIL pre-existing (Cut-Slots/Cut-StowGroove), 4 WARN |
| `MirrorSliderBody_OutPlateV2`, `MirrorSliderBody_MidPlateV2` | follow their sources (mirror stock), rebuilt and saved | 7867.484, 12696.717 | — |
| `Assemblies/A. Slider.SLDASM` | below | — | 0 mate errors, What's Wrong empty |
| `Assemblies/PX2.SLDASM` | rebuilt in Load and Preload, saved | — | What's Wrong empty in both |

Volume checks: the plate holes add π/4 (6.5² − 6.0²) × t = 4.909 t mm³: 14.727 (t 3.0) and 9.818 (t 2.0) ✓; the
bolt is π·2²·23 + two 0.5 frustums = 298.71 ✓.

## A. Slider
- **DetentWire-1 deleted** with its three mates (Distance73–75). `DetentWire.SLDPRT` and `STEP/DetentWire.step` are
  kept (never delete a file); nothing references them now.
- **Bolt:** Concentric71 and Coincident139 broke (new faces). Replaced by **Concentric88** (bolt cylinder in
  EccentricBush-1's bore) and **Coincident169** (the bolt's Right Plane, part Y 0, on OutPlateV2-1's outer face, the
  face Coincident139 used). Read back: bolt ends at B y +12.0 / −12.0 (0.5 below both outer faces), axis at
  B(−223.0811, 6.4225), the same as before.
- **Plunger:** Distance32/33 went "ill-defined" after the channel edit. Two findings:
  - The plunger had been mated **upside down since CAD-D5**: its body ran from the tip plane up through the bolt
    (B z 4.33 → 10.99) instead of down the channel to the spring (z 4.42 → −2.08). That was the "plunger in the bolt,
    10.3–10.9 mm³" that CAD-D5 and SEAR-BUSH listed as designed. It is turned 180° about y now: tip on the bolt, back
    end on the spring's front end.
  - The channel's plunger walls and spring walls are 7 µrad off parallel in the sketch (dimension rounding, also in
    CAD-D5's sketch). A lateral mate on one and an axial mate on the other over-define the plunger. Both mates now use
    the spring section: **Distance99** (plunger Top Plane 2.15 from the spring wall, centred) and **Distance100** (tip
    plane 31.16 from the seat). Plunger tip at B(−364.5796, 0, 4.4184) in A. Slider (x_A), 0.0016 mm from before.
- **Spring:** Distance38 1.95 → 2.15 (centred in the 4.3 channel); Distance39 (24.66 from the seat) unchanged.
- Angle4 (trigger rest −0.80°, 2.3346°, not flipped) restored after the sweeps; Angle15/16 (bushes 22.8°) untouched.

## PX2
- Load, rebuilt: What's Wrong empty. Moved: the nine SearNeedles 1.406 mm (free roll about the axle, as in
  SEAR-BUSH), plunger and spring 0.0016 mm, fastener spins in A. Handles and A. Cam, A. Arm under 0.5 µm. Nothing else.
- Preload, rebuilt: What's Wrong empty, nothing moved by more than 1 µm.
- Saved PX2 only. The ~128 documents SolidWorks flags as modified after loading PX2 were not saved: the file times of
  all 211 CAD files were compared before and after the save, and only `PX2.SLDASM` changed. PX2 was then closed.

## Interference (IInterferenceDetectionMgr on A. Slider, coincident faces not counted)
- **At rest (−0.80°):** nothing involving the bolt, the bushes, the plunger, the spring or the trigger halves. The rest
  is pre-existing and not this task's: M3x6/M3x4 threads in TriggerLeft (8.10, 7.02), the iglidur sliders in
  MidPlateV2 (7.9 ×4), M2.5x16 in PlateSliderV3 (7.56), SearStopSleeve on its dowel (3.87), Sear vs SearSpring (0.10,
  leg S1 preload), the nose dowel (0.002), FrontSpacer (0.001), SafetyBolt vs SafetyDetentWire (1e-5, SAFE-NEW preload).
- **Rest stop** (trigger angle, twin convention; Angle4 = 1.5346 − θ):

| θ | −0.800 | −0.805 | −0.810 | −0.820 | −0.830 |
|---|---|---|---|---|---|
| bolt vs TriggerLeft, mm³ | 0 | 0 | 0.00039 | 0.00215 | 0.00467 |
| bolt vs TriggerRight, mm³ | 0 | 0 | 0.00039 | 0.00215 | 0.00467 |
| SEAR-BUSH (before), TriggerLeft | 0 | 0 | 0.00034 | 0.00186 | 0.00404 |

  V^(2/3) is linear in θ: first contact at **−0.8053°** now, −0.8052° before. Both halves now stop together.
- **Overtravel stop:** 19.85° nothing; 19.88° 0.0010; 19.95° 0.0250; 20.00° 0.0504 mm³ (each half). First contact
  **19.871°** (V^(2/3) extrapolated). SEAR-BUSH: 19.80° nothing, 20.00° 0.054 mm³, about 19.86°. Change 0.006°.
- **In the pull,** the plunger overlaps the bolt (16.2 mm³ at 19.85°): the plunger is a rigid solid held to the trigger
  in the CAD; on the bench it slides back on the spring. Same kind as CAD-D5's 10.9 mm³, now with the plunger the right
  way round. Spring vs anything: none.
- **Safety:** SAFE-NEW's features (`Safety keyhole` in TriggerLeft, `Safety slot` in TriggerRight, the safety detent in
  OutPlateV2) were not edited; the edits are 13 mm or more away (channel and stop bolt at B x −223 … −228 against the
  safety bolt at x −209.5). The safe stop angle is unchanged by construction.

## STEP
After the last saves, in `OneDrive\PX2\STEP`: TriggerLeft, TriggerRight, SafetyStopBolt, TriggerPlunger,
TriggerSpring, EccentricBush, SliderBody_OutPlateV2, SliderBody_MidPlate2, SliderBody_MidPlateV2,
MirrorSliderBody_OutPlateV2, MirrorSliderBody_MidPlateV2. Assembly STEP by the twin re-read (below).
