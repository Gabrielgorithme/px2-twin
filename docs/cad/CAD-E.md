# CAD-E change log: BoltGuide option R, BoltHold assembly, MidPlateV2 pocket dog-bones (2026-12-06)

- **Backups:**
  - Pre-CAD-E: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-06_CAD-E_run2.zip`
  - Pre-round-2: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-06_CAD-E_run2_round2.zip`
- **Design spec:** `docs/cad/BOLT-G_design.md` (Gabriel's pick: option **R**, 2026-12-05 21:00); study: `docs/handoffs/BOLT-G.md`.
- **Snapshot:** `data/cad_snapshots/2026-12-06_CAD-E_bolt_guide.json`.
- **Frame & labels:** Frame B (x forward, y left, z up), mm, mm³, g, deg. **cad_read** = read from SolidWorks 33.5 rebuild / `InterferenceDetectionManager` / `part_check` / `flat_mill_check`; **simulated** = `guide_g.py` / `hold_arm_check.py` evaluated on the drawn CAD coordinates; **assumed** = design parameters.

## 1. Parts created or modified (`OneDrive\PX2\Components\` and `Fasteners\M2\`)

| Part | Change summary | Material | Volume (mm³) | Mass (g) | `sketch_audit` | `part_check` |
|---|---|---|---|---|---|---|
| `BoltGuide.SLDPRT` | Option R: `Sketch1` trough R3.00 (`D1=3.0`, `D2=6.8`, `D3=2.68`, `D4=1.78`); `Boss-Extrude1` (`d=156.14`, `from_off=0.96`); `Boss-Lugs` square lugs `3.05×0.50` at `x_part=4.475..7.525` & `135.903..138.953`; `Cut-ZoneA` (`0.30→0.15` above trough floor up to `x_part=149.101`, B `x=-24.004`); `Cut-LugReliefs` (8× Ø1.2 / R0.6 dog-bone reliefs); `Cut-RearArc` (`R4.68` vertical through-cut centred at `y=0`, `x_part=-2.256`, passing through `(0.96, ±3.40)`); `Chamfer1` (`0.3×45°` on zone B front edge) | 6061-T6 (SS) | 3062.345 | 8.268 | `[]` | clean |
| `SliderBody_MidPlateV2.SLDPRT` | `Sketch18` (`Cut-Extrude12` BoltGuide pockets) edited only: replaced R0.75/R1.575 bottom corners with 4× Ø1.8 (`R0.90`) dog-bone reliefs; CAD-STOW's `Cut-StowGroove`, `Cut-StowStep1`, `Cut-StowStep2` untouched | 7075-T6, Plate (SS) | 12688.921 | 35.656 | `[]` | clean |
| `MirrorSliderBody_MidPlateV2.SLDPRT` | Mirror of `SliderBody_MidPlateV2` rebuilt cleanly | 7075-T6, Plate (SS) | 12688.921 | 35.656 | `[]` | clean |
| `BoltHoldArm.SLDPRT` | New part: 3.0 mm plate (`|y|≤1.5` in part), Ø2.0 H7 pivot at `B(-206.0, 35.5)` (`R2.2` boss tangent to underside `z_B=33.30`), tail at `B x=-211.0` (`D7=5.0`), front at `B x=-154.8` (`D8=51.2`), R3.0 foot pad at `B(-162.635, 27.709)` with 45° ramps + R1.1 fillets, `Cut-M2TapHole` Ø1.6 at `B x=-209.0` (`D1=3.0`), `Fillet-PadEdgeBreak` | 7075-T6, Plate (SS) | 636.601 | 1.789 | `[]` | clean |
| `BoltHoldBracket.SLDPRT` | New part: 2.5 mm bent bracket, base on Tensioner top `z_B=23.0` with 3× Ø3.1 + CSK M3 holes (`Cut-MountHoles` Blind `2.6 mm`, never notching ear); ear at `y_part=-7.5..-5.0` (`B y=-7.55..-5.05`, `Boss-EarUpper` flush `FromOffsetDistance=7.5`, upper back `x_part=10.25` / `B x=-210.90`); Ø2 pivot hole at `(15.147, 12.5)`, Ø2 stop hole at `(12.147, 15.0)` (`B x=-209.0`), Ø1.2 spring hole at `(15.147, 8.5)` | 5052-H32 | 1220.054 | 3.270 | `[]` | clean |
| `BoltHoldSpring.SLDPRT` | New part: Ø1.0 mm wire torsion spring, `Sketch_HelixCircle` mean Ø4.5 mm (`D1=4.5`, `OD=5.5`, `ID=3.5`), `1.75` turns at `pitch=1.08 mm` (`y_local=-2.39..+0.50`), `Sketch3D_EarLeg` from `(2.25, -1.89, 0)` to `(0, -3.7, -4.0)`, `Sketch3D_ArmLeg` from `(0, 0, 2.25)` to `(10.0, 2.3, 1.3)` | Alloy Steel | 32.514 | 0.250 | `[]` | clean |
| `2x10 Dowel.SLDPRT` | New fastener (`Fasteners\M2\`): Ø2×10 ISO 8734 dowel with `Cut-EClipGroove` (Ø1.48 × 0.44 mm wide at `y=9.18..9.62 mm`) | Alloy Steel | 30.556 | 0.235 | `[]` | clean |
| `M2x4 SetScrew.SLDPRT` | New fastener (`Fasteners\M2\`): M2×4 cone-point set screw | Alloy Steel | 9.998 | 0.077 | `[]` | clean |
| `DIN6799_EClip_2mm.SLDPRT` | New fastener (`Fasteners\M2\`): DIN 6799 E-clip for Ø2 shaft (`R_in=0.75`, `R_out=2.50`, `t=0.40`) | Alloy Steel | 5.757 | 0.044 | `[]` | clean |
| `BoltSpring.SLDPRT` | Untouched on disk; suppressed in `A. Handles` and `PX2` (`Load` and `Preload`) | — | — | — | — | — |

Note: `2x8 Dowel.SLDPRT` remains on disk (`Fasteners\M2\`, never deleted) and is unused after standardizing both pins to `2x10 Dowel` (Decision D2).

## 2. `inventory_diff` vs pre-CAD-E backup & `MidPlateV2` pocket walls

- **`SliderBody_MidPlateV2.SLDPRT` and `MirrorSliderBody_MidPlateV2.SLDPRT` vs pre-CAD-E backup (`cad_read`):**
  - `body 0: cylinder faces 64 -> 62`
  - `body 0: concave R0.750 faces 4 -> 0`
  - `body 0: concave R1.575 faces 2 -> 0`
  - **Explanation:** The 4 `R0.750` pocket corner fillets and 2 `R1.575` transition arcs (6 cylindrical faces) in `Sketch18` (`Cut-Extrude12`) were replaced by 4 `R0.900` (`Ø1.8`) dog-bone relief cylindrical faces, giving a net reduction of 2 cylindrical faces. Every other feature, including CAD-STOW's `Cut-StowGroove`, `Cut-StowStep1`, and `Cut-StowStep2`, is unchanged.
  - **Minimum wall below dog-bone reliefs (`cad_read`):** `Cut-Extrude12` dog-bone arcs reach `x_part = -20.133 mm` (rear pocket, `y_part = 66.951..70.629`) and `x_part = -20.553 mm` (front pocket, `y_part = 198.379..202.057`). The nearest inner wall (`Cut-Slots`) is at `x_part = -19.100 mm`, leaving **`1.033 mm`** (rear) and **`1.453 mm`** (front), both ≥ `0.9 mm` (`BOLT-G_design.md` §2).
- **`BoltGuide.SLDPRT` vs pre-CAD-E backup (`cad_read`):**
  - `Chamfer1: dist_mm 0.5 -> 0.3` (changed from 0.5 side break to 0.3×45° front zone B step break).
  - `Chamfer Chamfer2 disappeared`, `Fillet Fillet3/Fillet4/Fillet1 disappeared`, `body 0: cylinder faces 24 -> 9`, `sphere 2 -> 0`, `blend 2 -> 0`, `concave R3.300 2 -> 0`, `convex R0.300/R0.600/R1.525/R5.000 -> 0`.
  - **Explanation:** Option R replaces the original R3.3 trough + slanted rear face (`Chamfer2`) + rounded side tabs (`Boss-Extrude2` / `Fillet1`) with the one-set-up R3.0 ball-nose trough (`Boss-Extrude1`), square lugs (`Boss-Lugs`), 8× R0.6 plan reliefs (`Cut-LugReliefs`), `Cut-ZoneA`, and vertical `Cut-RearArc` (`R4.68`).

## 3. `flat_mill_check` results (`cad_read`)

| Part | Best axis | Counts | Items and explanation |
|---|---|---|---|
| `BoltGuide.SLDPRT` | `z` `(0,0,1)` | `FAIL: 2, WARN: 8` | 1× `FAIL` (`Boss-Extrude1`, `concave R3.0 round not along the tool axis`): intended R3.0 trough cut with a Ø6 ball-nose end mill along the same Z tool axis (one set-up). 1× `FAIL` (`Boss-Extrude1/Cut-ZoneA`, `sharp internal corner at (149.101, 3.4, -0.815)`): false positive on an **external** 270° convex corner where the zone B step face (`n=(-1,0,0)`) meets the outer bar side (`n=(0,1,0)`). 8× `WARN` (`Cut-LugReliefs`, `R0.6 < R1.1`): intended Ø1.2 dog-bone lug root reliefs (`BOLT-G_design.md` §1 strict minimum). |
| `SliderBody_MidPlateV2.SLDPRT` | `z` `(0,0,1)` | `WARN: 4, FAIL: 1` | 4× `WARN` (`Cut-Extrude12`, `R0.9 < R1.1`): intended Ø1.8 dog-bone reliefs (`BOLT-G_design.md` §2). 1× `FAIL` (`Cut-Slots/Cut-StowGroove` at `(-18.793, 224.438, 1.3)`): pre-existing from CAD-STOW, untouched. |
| `MirrorSliderBody_MidPlateV2.SLDPRT` | `z` `(0,0,1)` | `WARN: 4, FAIL: 1` | Mirror of the 4× `R0.9` dog-bones + 1 pre-existing baseline sharp corner at `(0, 47.887, -1.0)`. |
| `BoltHoldArm.SLDPRT` | `y` `(0,1,0)` | `INFO: 1, FAIL: 0` | Zero FAILs; 1× `INFO` (`Cut-M2TapHole` Ø1.6 along Z, drilled/tapped on the drill press after profile milling). |
| `BoltHoldBracket.SLDPRT` | `x` `(1,0,0)` | `INFO: 6, FAIL: 1` | 5052-H32 bent sheet-metal bracket (cut flat and bent 90°, not CNC-milled from solid); `Cut-MountHoles` FAIL eliminated; remaining `FAIL` is the `Boss-EarBend/Boss-EarUpper` step along the sheet bend axis. |

## 4. Assemblies (`A. Handles`, `A. Slider`, `PX2`)

- **`A. Handles.SLDASM` (`cad_read`):** `whats_wrong: []`, zero mate errors, `BoltSpring-1` suppressed, `2x8 Dowel-1` removed from assembly and replaced by `2x10 Dowel-2` (stop dowel), `2x10 Dowel-1` (pivot) and `2x10 Dowel-2` (stop) mated flush with the ear outer face (`B y = -7.55`, spanning `B y = -7.55..+2.45`), `DIN6799_EClip_2mm-1` centred inside `2x10 Dowel-1`'s groove at `B y = +1.65..+2.05` (`0.20 mm` outside `BoltHoldArm-1`), `BoltHoldSpring-1` coils at `B y = -4.74..-1.85` (`0.31 mm` clear of ear, `0.30 mm` clear of arm).
- **`A. Slider.SLDASM` (`cad_read`):** `whats_wrong: []`, `BoltGuide-1` mates (`Coincident19`, `Coincident_BG_Floor`, `Distance_BG_X`) unsuppressed and error-free, zero `BoltGuide` interference.
- **`PX2.SLDASM` (`Load` and `Preload`, `cad_read`):**
  - Both configurations rebuild with `whats_wrong: []` and zero mate errors; active config saved as `Load`.
  - `BoltSpring-1` is suppressed in both `Load` and `Preload`.
  - All new mates (`BoltGuide`, `BoltHoldBracket`, `BoltHoldArm`, `BoltHoldSpring`, `2x10 Dowel-1/-2`, `DIN6799_EClip_2mm-1`, `M2x4 SetScrew-1`) are unsuppressed and error-free in both `Load` and `Preload`.
  - Frame grounding preserved (`A. Strings-1` and per-config string parts fixed; Load vs Preload shift across `MidPlateV2`, `BoltGuide`, `Tensioner`, `BoltHold*` is `0.0001 mm` max).

## 5. Interference & Clearance Table (Frame B, mm / mm³)

| Check / Pair | Condition / Pose | Interference (mm³) | Min clearance (mm) | Source / Label |
|---|---|---|---|---|
| `BoltGuide` vs `LoadPrimaryString_ext` | Latched (`Load`, served Ø2.673) | 0.0000 | +0.402 | `cad_read` (`PX2` `Load`) |
| `BoltGuide` vs `PreloadPrimaryString_ext` | Brace / stowed (`Preload`, Ø3.00) | 0.0000 | +0.300 | `cad_read` (`PX2` `Preload`) |
| `BoltGuide` zone A vs shot string path | Mid-shot (`guide_g`, drawn floor) | — | +0.237 (Ø3.0) / +0.400 (Ø2.673) | `simulated` (`guide_g.py`) |
| `BoltGuide` zone A vs cocking string | On carriage (`z_B=25.3888`, Ø3.0) | — | +0.240 | `simulated` (`guide_g.py`) |
| `BoltGuide` vs `LoadCableP/M_ext` & `PreloadCableP/M_ext` | `Load` & `Preload` (`|y|≥29.5, z≤22.75`) | 0.0000 | ≥ 4.950 (in y/z) | `cad_read` (`PX2`) |
| `BoltGuide` zone B (`x=-24.004..-16.010`) vs dry-fire string | DRY-PAST case C front (`x=-25.64`) | — | 1.636 | `simulated` (`BOLT-G`) |
| `BoltGuide` zone B (`z_top=25.343`) vs carriage spacer stow swing | Stow arc (`z_min=25.83`, CAR-W) | — | 0.487 | `cad_read` / `simulated` |
| `BoltGuide` side walls (`|y|=3.40`) vs carriage `PlateSliderV3/_M` | Straight stroke (`|y|=3.90`) / `Load` stowed (`3.852`) | 0.0000 | 0.500 (stroke) / 0.452 (stowed) | `cad_read` |
| `BoltGuide` rear bottom (`(-172.135, ±3.4, 20.384)` / `(-170.671, 0, 20.389)`) vs `NutV2` | `0°` (`Load`) and swept circle (`r=13.436` about `B(-185.987, 16.0)`) | 0.0000 | 1.093 (`|y|=3.4`) / 2.496 (`y=0`) | `cad_read` |
| `BoltGuide` lugs vs `MidPlateV2` / `MirrorMidPlateV2` pockets | `Load` & `Preload` | 0.0000 | 0.10 / side (y), flush z | `cad_read` |
| `BoltHoldArm` vs `LoadPrimaryString_ext` / `PreloadPrimaryString_ext` | `Load` & `Preload` (foot `z_min=27.709`) | 0.0000 | 0.955 (`Load`) / 0.759 (`Preload`) | `cad_read` |
| `BoltHoldArm` vs `NutV2` | `0°` and swept circle (`r=13.436`) | 0.0000 | 10.491 | `cad_read` / `simulated` |
| `BoltHoldArm` vs `SliderSpacer` | Rear stop & full draw | 0.0000 | 0.416 | `simulated` (`hold_arm_check.py`) |
| `BoltHoldArm` vs `SliderSpacer` over cocking stroke | Full straight stroke (`turn_deg≤6.85°`) | 0.0000 | Foot ramps only (0 body hits) | `simulated` (`hold_arm_check.py`) |
| `BoltHoldBracket` / `Arm` / `Spring` / `2x10 Dowel-1/-2` / `EClip` mutual pairs | `Load` & `Preload` (except M2 set screw) | 0.0000 | 0.155 (spring OD to stop pin) | `cad_read` |
| `BoltHoldArm-1` vs `M2x4 SetScrew-1` | Engaged in `Cut-M2TapHole` (`Ø1.6` tap) | 3.2191 | — (thread engagement) | `cad_read` |
| Bolt B250 seated (`Ø5.0` shaft on floor, `2.5×4.0×18.0` tang rear `x=-181.635`, latched) | vs `BoltGuide` R3.0 trough & zone B | 0.0000 | ±0.46 lateral play in zone B | `cad_read` / `simulated` |
| Bolt B250 seated | vs `NutV2` 3.0 mm groove | 0.0000 | ±0.25 lateral play | `cad_read` |
| Bolt B250 seated | vs `BoltHoldArm` (`x=-162.635`, 1 mm ahead of step) | 0.0000 (lifted) | 0.118 tang gap on stop; 0.385 shaft lift | `cad_read` |

*Pre-existing assembly interferences untouched by CAD-E (`cad_read`, `Load`/`Preload`):* `Tensioner-1` vs `MidPlateV2` (`4.06 mm³`), `M3x8 Countersunk-4/-5` shafts vs `MidPlateV2` (`0.192 / 0.220 mm³` inside the pre-existing `Tensioner`/`MidPlateV2` overlap zone, identical to the replaced `BoltSpring` fasteners).

## 6. STEP Exports (`OneDrive\PX2\STEP\`, exported after final saves)

| File | Size (bytes) |
|---|---|
| `SliderBody_MidPlateV2.step` | 311,183 |
| `MirrorSliderBody_MidPlateV2.step` | 311,402 |
| `BoltGuide.step` | 115,894 |
| `BoltHoldArm.step` | 86,643 |
| `BoltHoldBracket.step` | 84,915 |
| `BoltHoldSpring.step` | 157,377 |
| `2x10 Dowel.step` | 28,285 |
