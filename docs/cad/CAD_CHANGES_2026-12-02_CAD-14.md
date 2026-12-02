# PX2 CAD change 2026-12-02 (CAD-14): carriage hook plates in 7075-T6

One material change in two part files. No geometry, mate or position changed. Backup before the first edit: `OneDrive\PX2\_backups\PX2_backup_2026-12-02_CAD-14_SW.zip` (157 SolidWorks files, `testzip()` None, sha256 30c76c9a…6bcc). Data: `data/cad_snapshots/2026-12-02_CAD-14_carriage_plate_material.json`, built by `data/cad_exports/tools/build_cad14.py` from `data/cad_exports/2026-12-02_CAD-14_raw/` (31/31 checks, rebuild byte-identical). Masses, centres of mass and inertias are `assumed` (CAD volume × SolidWorks database density). Material cards are `assumed` (SolidWorks library, typical values). Nothing measured.

## Why
Request CAD-1796125316 from STR-12. The string side load on each hook plate at the rear stop is 271.0 N (E 35) and 309.7 N (E 40) (`simulated`). A hand bracket of the notch edge in bending gives 225–450 MPa at E 35 and 257–515 MPa at E 40 (`assumed` plate model) for t 1.9. Against 6061-T6 (yield 276 typical, 240 minimum), the upper bound is past yield at every E. A thicker plate outward (t 2.5, outer face y 10.6) hits the outer body plate's inner face at y 10.5. SUP decision 2026-12-01 13:18: 7075-T6 now, because it needs no y-stack change. The decision is reversible. STR-16 replaces the bracket with a plate FE.

## What was

| Part (instance) | Material | Density | Volume | Mass |
|---|---|---|---|---|
| `Components\PlateSliderV3.SLDPRT` (`A. Slider-1/PlateSliderV3-4`, +y hook plate) | **6061-T6 (SS)**, SOLIDWORKS Materials | 2700 kg/m³ | 669.4601 mm³ | **1.807542 g** |
| `Components\PlateSliderV3_M.SLDPRT` (`A. Slider-1/PlateSliderV3_M-2`, −y hook plate; derived mirror of PlateSliderV3 with its own cut and chamfer and its own material) | **6061-T6 (SS)** | 2700 | 651.2192 mm³ | **1.758292 g** |

Card 6061-T6 (SS): E 69.0 GPa, yield 275 MPa, UTS 310 MPa.

## What is

| Part (instance) | Material | Density | Volume | Mass | Change |
|---|---|---|---|---|---|
| PlateSliderV3 (`PlateSliderV3-4`) | **7075-T6, Plate (SS)**, SOLIDWORKS Materials | 2810 kg/m³ | 669.4601 mm³ (unchanged) | **1.881183 g** | **+0.073641 g** (+4.07 %) |
| PlateSliderV3_M (`PlateSliderV3_M-2`) | **7075-T6, Plate (SS)** | 2810 | 651.2192 mm³ (unchanged) | **1.829926 g** | **+0.071634 g** (+4.07 %) |
| **Assembly PX2** (bow, physical total and carriage group) | | | | | **+0.145275 g** |

SolidWorks' own PX2 mass in Load, which counts hidden components such as HandleStock: 2069.8812 → 2070.0265 g. The difference, 0.1453 g, equals the sum of the two parts to within 1e-6 g.

Card 7075-T6, Plate (SS): E 72.0 GPa, ν 0.33, yield **505 MPa**, UTS 570 MPa (typical values). I picked the plate card rather than `7075-T6 (SN)` because the part is cut from plate. The two cards have the same E, density and yield. STR-12 uses about 455 MPa as the B209 minimum, which is not the card value.

Both parts have one configuration only (`Default`), and the PX2 Load and Preload configurations both reference it, so the material applies in both. Centres of mass are unchanged (same geometry, uniform density). The inertia tensors scale by 2810/2700 = 1.04074: Load, frame B, in the snapshot under `parts.*.inertia_com_B_gmm2_Load`, equal to the CAD-01 pack value × 1.04074 to 1e-3.

Not changed: `SliderSpacer` (`A. Slider-1/SliderSpacer-1`) is derived from PlateSliderV3 (in-context Stock feature, base body deleted) and keeps its own **6061-T6** assignment, 0.937483 g. It was not part of the request. Its geometry was not touched, and it was not saved.

## Checks (CAD audit checklist)

| Item | Result |
|---|---|
| Backup + testzip before the first edit | yes, 157 files, testzip None |
| Ping first | yes (SolidWorks 33.5.0, no hang, no restart; PX2 opened in 19.1 s and again in 16.4 s) |
| Geometry change | none: volumes equal to 1e-6 mm³ before and after, and equal to the CAD-01 pack |
| Rebuild | `EditRebuild3` only; no feature error in either plate or in SliderSpacer |
| Mates | counts unchanged (PX2 26, A. Arm 26, A. Slider 97, A. Handles 43, A. Riser 46, A. Cam 19, MirrorA. Cam 15). Errors: only the 6 known MirrorA. Cam concentric mates (error 48, since CAD-00), the same before and after |
| What's Wrong | only the known `MirrorA. Cam-3` warning |
| Positions | 211 components, saved and reopened, against the pre-edit read: max \|ΔT\| 1.4e-16 m. Nothing moved. Both plates and the three landmark components (NutV2-1, TriggerLeft-1, PlateArm-1) sit exactly on their CAD-01 Load pose, so the CAD-01 frame residuals (0.0033 mm, nut, trigger and lever pivots) stand: Load world = B |
| Interference | not rerun: there was no geometry or position change, so no clearance can have changed |
| Rename | none |
| Saved | PlateSliderV3, PlateSliderV3_M, A. Slider, PX2. A. Arm and MirrorA. Cam were flagged dirty on open, before any edit, and SliderSpacer by the in-context rebuild; none of the three was saved |

## What the twin must update
- **STR (STR-16):** the CAD now assigns 7075-T6 to both hook plates. Card yield 505 MPa (typical). Against STR-12's bracket, the upper bound at E 40 (515 MPa) is still past the card's typical yield and past the ~455 MPa minimum. At E 35, the upper bound (450 MPa) sits 1 % under that minimum. 7075 is therefore **not shown sufficient** by the bracket. STR-16's plate FE decides. If it says no, the geometry alternatives (t 2.5 with the outer plate moved, or other) need a new CAD task built on STR-16.
- **Exports / CORE / VIS:** the CAD-01 pack `2026-11-30_v1/mass_properties.json` still lists 6061-T6 and the old masses for these two instances. Use this snapshot until the pack is regenerated (CAD-07). No drift reader reads the carriage plate material or mass today. The drift readers for material read only NutV2, Sear and the limb.
- **BAL:** no effect on the launch models. `px2_twin/sims/shot_energy/masses.py` reads only the cam and limb-tip groups, and the carriage is not among them. The carriage group's mass goes up by 0.145 g, which matters only for cocking-stroke dynamics.
- **Machining (Gabriel):** both hook plates are now 7075-T6 plate, 1.9 mm. The CAD gives no stock size for these parts.
