# CAD export pack 2026-11-30_v1 (task CAD-01)

Read-only export of `OneDrive\PX2\Assemblies\PX2.SLDASM` (file mtime 2026-11-30 07:04:33, unchanged by this read). Frame B, mm, g.

**Provenance.** Nothing in this pack is a physical measurement, and no value from it may be carried as `measured`.

| Quantity | Label | What it is |
|---|---|---|
| Poses, volumes, meshes, landmark positions, mates | read from the CAD (the `CadSnapshot` layer) | Nominal design geometry of the SolidWorks model, not an as-built part. |
| Masses, centres of mass, inertias (parts, subassemblies, assembly, groups) | `assumed` | CAD volume × a material-database density, with the material the CAD assigns. |
| Densities | `assumed` | SolidWorks and PX2 material-database values. |
| Material assignments | CAD, not confirmed | Example: NutV2, Sear and the triggers carry 6061-T6 in the CAD, while the twin uses 7075 and steel. The sear is 3.46 g as exported; the same volume is 3.61 g in 7075 and 10.07 g in 4140. Do not put a latch-part mass from this pack into a model until that is settled. |
| Group membership | `assumed` | A declared rule table, checked against the mates and the two poses. |

The same statement is machine-readable in `source.provenance` of `manifest.json` and of both mass files (`{"geometry": "CAD", "mass_com_inertia": "assumed", "density": "assumed", ...}`), and in `provenance` of `transforms.json` and `groups.json`. "Against SolidWorks" below means against the SolidWorks model values, never against a part on a scale.

## Files

| File | Content |
|---|---|
| `mass_properties.json` | Load configuration, in the layout of request CAD-1796069835 (BAL). `components[<component path>]` gives `mass_g`, `com_B_mm`, `inertia_com_B_gmm2`, `material`, `density_g_cm3`, `volume_mm3`, `group`, `in_physical_total`. `__assembly__.mass_g` is also included. All 211 components have an entry. Components suppressed in Load have `mass_g: null`. Subassembly rows and `__assembly__`: see "Aggregates" below. |
| `mass_properties_preload.json` | The same fields for Preload as SolidWorks solved it, expressed in B. The 4 `25mm Limb Preload` parts and the 2 `Preload…String` parts have their mass properties here only. |
| `transforms.json` | Per component: `Load` and `Preload` pose in B (`R_rowvec`, `T_mm`), the `suppressed` and `hidden` flags, `kind`, the mesh file and the group. Every one of the 205 part components has a mesh link, including the 6 parts resolved only in Preload and the 3 `IgliCoating` instances suppressed in both. |
| `meshes/*.stl` | Binary STL, one per (part file, configuration): 90 files, 230 k triangles. Vertices are in the **part frame**, in mm. The SolidWorks display tessellation is used. |
| `groups.json` | Moving-part groups (the rigid links of the mechanism) and every mate that joins two groups **in the Load suppression state**. The 11 mates suppressed in Load are listed apart. See "Joints" below. |
| `checks.json` | Self-checks, listed below. |
| `manifest.json` | Source, the world-to-B transforms, landmark residuals. |
| `raw/` | The SolidWorks reads this pack is built from. |

Rebuild with `python data/cad_exports/tools/build_cad01.py` (needs numpy). The SolidWorks reads are in `data/cad_exports/tools/sw_extract_cad01.py`.

## Conventions

- **Pose.** `p_B = p_part @ R + T`, with p as a row vector, `R = reshape(R_rowvec, 3, 3)` row-major, and T in mm. Directions use `v @ R`.
- **Inertia.** `inertia_com_B_gmm2` is the tensor about the CoM on B axes. The diagonal is ∫(y²+z²) dm and so on; the off-diagonal terms are **−∫xy dm**. SolidWorks `GetMomentOfInertia(0)` returns +∫xy dm (128 of 128 asymmetric parts agree against the mesh), so the sign was flipped on export.
- **Load.** This is the saved Load pose: Load limb and string parts, with the mechanism **stowed**, not at full draw (rear pin B(−19.18, 6.0), front pin B(1.285, −4.113)). Load world = B.
- **Preload.** This is not a saved pose. SolidWorks re-solves it on activation, and the whole assembly floats (no structural part is fixed). Preload world → B is a pure translation of **x +231.724 mm**, obtained by putting `A. Slider-1/SliderBody_MidPlateV2-1` back on its Load pose. All A. Slider body plates agree to 3e-11 mm. This is a property of this solve. It is not the handoff's frame P (5.24 mm).

## Frame check (landmarks, Ø3 pivot holes)

| Landmark | Expected B (x, z) | CAD Load | Residual Load | Residual Preload→B |
|---|---|---|---|---|
| nut pivot (NutV2-1) | (−185.99, 16.00) | (−185.9867, 16.0000) | 0.0033 | 0.0033 |
| trigger pivot (TriggerLeft-1) | (−215.89, 6.00) | (−215.8867, 6.0000) | 0.0033 | 0.0033 |
| lever pivot (PlateArm-1, Ø3.05) | (−229.89, 6.00) | (−229.8867, 6.0000) | 0.0033 | 0.0033 |
| sear pivot (Sear-1) | (−195.09, 14.31) | (−195.0898, 14.3135) | 0.0035 | 0.0035 |

The residuals are the 2-decimal rounding of the landmark constants (x = −x.x867 in the CAD).

## Checks (`checks.json`)

- **Mass sum.** The SolidWorks assembly mass is 1889.322 g with hidden components excluded (the SolidWorks default). The sum of the visible parts is 1889.322 g (0.000 %). As an independent check, Σ density × mesh volume = 1887.594 g (−0.09 %). With hidden components included: 2069.035 g = sum of all resolved parts.
- **Mesh against SolidWorks**, every part instance resolved in a configuration, against the SolidWorks values read in that configuration (196 in Load + 196 in Preload, all 90 mesh files covered):
  - Load: volume within 1.00 %, CoM within 0.11 mm, inertia within 1.03 % of the largest principal term.
  - Preload: 88 of 90 mesh files within the same bounds. **The two Preload string meshes are outside 1 %**: `PreloadPrimaryString` −1.26 % volume, 1.32 % inertia, CoM 0.02 mm; `PreloadSecondaryString` −1.17 %, 1.31 %, 0.09 mm. `25mm Limb Preload`: −0.19 %, 0.18 %, 0.01 mm.
  - The error is chordal (Ø3 round sections in the display tessellation). The meshes are for drawing. Masses and inertias come from the SolidWorks values in the json files, never from the meshes.
- **Every part has a mesh.** The check covers all 205 part components whatever their suppression state, and also fails on an STL file that nothing references (`checks.json → every_component_has_entry`).
- **Aggregates.** Composed subassembly and assembly values against SolidWorks: mass to 1e-12 g, CoM to 1e-12 mm, inertia to 1e-13 % (6 subassembly rows and the Load assembly, hidden counted); visible-only CoM to 5e-5 mm in Load (against the auditor's 4-decimal SolidWorks read) and 4e-13 mm in Preload.
- **Groups.** Within each group, the Load→Preload motion is rigid to 0.0005 mm. Exception: axisymmetric hardware is free to spin and is compared on its origin only.

The builder exits with an error if the entry, aggregate or mass-sum check fails.

## Aggregates: subassembly rows and `__assembly__`

SolidWorks counts hidden children in a subassembly's mass properties. Four hidden components are resolved in PX2 (table below), and one of them, HandleStock, is a 171.3 g master-model body that is not a part. So in both mass files:

- A subassembly row (`kind: "assembly"`) gives in `mass_g`, `com_B_mm`, `inertia_com_B_gmm2` the **physical content**: the child parts with `in_physical_total`, composed with the parallel-axis theorem. The six top-level rows plus the two strings sum to `__assembly__.mass_g` (1889.322 g in Load, 1892.188 g in Preload).
- The SolidWorks row with hidden children counted is kept under `including_hidden`, with the list of hidden children. Only two rows differ: `A. Handles-1` 701.156 g physical against 877.197 g, and `A. Slider-1` 233.051 g against 236.722 g.
- `__assembly__` gives mass, CoM and inertia of the physical content: Load CoM B(−229.250, 0.408, 1.129), Preload CoM B(−228.339, 0.408, 1.169). The SolidWorks values with hidden counted (2069.035 g, CoM (−233.939, 1.851, −1.636)) are under `__assembly__.including_hidden`. They are not the bow.
- In Preload no SolidWorks subassembly rows were read; every aggregate there is composed. The composed assembly CoM matches the SolidWorks Preload CoM.

## Joints (`groups.json`)

- The mate graph was read with Load active. `joints_between_groups` holds the mates active in Load. `mates_suppressed_in_Load` holds the 11 that are suppressed there (9 at PX2 level, 2 in A. Slider), each with its groups. Their state in Preload was **not read**.
- Suppressed in Load, so missing from the Load joints: `Concentric10` and `Coincident18` (25mm Limb Preload ↔ LimbClamp: the Preload limb-to-limb-tip joint), `Concentric4` and `Concentric5` (midarm ↔ carriage plates), `Parallel3` and `Parallel4` (LeftCam ↔ PX2, cam angle), `Parallel6` and `Parallel7` (TriggerRight and Sear ↔ A. Slider), and three body-to-body mates.
- `Concentric8` and `Parallel1` name `SliderBody_MidPlate2-1`, which is a component of A. Slider (group body).
- **Right-hand side.** `MirrorA. Cam-3` is placed by a mirror-components feature, not by mates. No PX2-level mate references it, so `limb_tip_right` and `cam_right` have no joint to the limbs or the body in the file. Use the mirror image (plane y = 0) of the left-hand joints.

## Hidden components (excluded from `__assembly__.mass_g`)

| Component | Mass g | Why it matters |
|---|---|---|
| A. Handles-1/HandleStock-1 | 171.29 | Master-model stock body for the handle parts. Not physical: counting it would double-count the handles. |
| A. Handles-1/BoltSpring-1 | 4.75 | Hidden. Its assigned material is 6061-T6, which is odd for a part named spring. |
| A. Slider-1/IgliCoating-5, -6 | 1.84 each | Hidden. Mated to the body plates like the visible -1 and -7. Whether they are real parts is not decided here. |

## Groups

body (ground) · carriage · front_pin_sliders · rear_pin_sliders · closer_bushings · nut · sear · trigger · lever · midarm · cam_left (+Y) · limb_tip_left · cam_right · limb_tip_right · limbs_Load / limbs_Preload (one deformed part per configuration) · strings_Load / strings_Preload (virtual, in-place) · handle_swivel.

The groups come from a rule table by component name, so they are a declared input, not a solver output. They are checked three ways:
1. every resolved part is in exactly one group;
2. every mate active in Load is either internal to a group or listed as a joint between two groups;
3. the motion between the two configurations is rigid within each group.

Only the cams, limb tips, nut, sear, trigger and HandleSwivel move between Load and Preload. The carriage, lever and midarm do not move relative to the body in either pose, so check 3 cannot tell those groups apart from the body.
