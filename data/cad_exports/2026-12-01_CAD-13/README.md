# CAD export 2026-12-01_CAD-13 (delta to the CAD-01 pack)

The parts changed by CAD-13 (limb-root M3 screw). Every other component is unchanged from `data/cad_exports/2026-11-30_v1`. Frame B, mm, g. Nothing here is measured. Geometry is CAD. Masses are `assumed` (CAD volume × material density). Preload screw poses are `derived`.

| File | Content |
|---|---|
| `meshes/FrontLimbHolder__Default.stl`, `LimbCushion__Default.stl`, `M3x8__Default.stl` | Binary STL in the part frame, mm, SolidWorks display tessellation (same writer as CAD-01). These replace the CAD-01 meshes of the same holder and cushion, and `M3x6__Default.stl` for the four `A. Riser-1/M3x6-n` instances. |
| `transforms.json` | `A. Riser-1/M3x8-1..4` (replace `M3x6-1..4`): Load pose read after the edit; Preload pose = Load pose carried by its FrontLimbHolder's Load→Preload motion from the CAD-01 pack. Holders and cushions: pose unchanged. |
| `mass_properties_delta.json` | Volume, mass, CoM (part frame), material for the three parts; before values from CAD-01; bow delta +0.847 g. |
| `checks.json` | The 37 self-checks of `data/cad_exports/tools/build_cad13.py`. |
| `raw/` | The part reads after the edit (`sw_reads_cad13.py`), the PX2 Load transforms after the edit, the A. Riser transforms before it, and the session values printed by SolidWorks (`session_cad13.json`). |

Landmarks: NutV2-1, TriggerLeft-1, PlateArm-1 and Sear-1 did not move (max 0 mm against the CAD-01 Load poses, check `landmark_parts_unmoved_so_CAD01_residuals_hold`), so the CAD-01 residuals hold (≤ 0.0035 mm, Load world = B).

Rebuild: `python data/cad_exports/tools/build_cad13.py` (needs numpy), which prints `37/37 checks pass` and also writes `data/cad_snapshots/2026-12-01_CAD-13_limb_root_screw.json`.

The mass file is named `mass_properties_delta.json` on purpose: `px2_twin/sims/shot_energy/masses.py` takes the newest `data/cad_exports/<id>` holding a `mass_properties.json` as a full CAD pack. This folder is a delta, not a pack.
