# CAD-01 Export pack v1 for the twin (read-only)
Branch `task/CAD-01`, 2 commits, 2026-11-30. `python -m pytest -q`: exit 0, all tests pass. Read-only: no SolidWorks file was saved. No `*.SLDPRT`/`*.SLDASM` under OneDrive\PX2 is newer than the CAD-00 backup, and the PX2.SLDASM mtime is still 07:04:33.

## Result
`data/cad_exports/2026-11-30_v1/` holds, for all 211 PX2 components:
- mass properties in Load (BAL layout) and in Preload;
- the Load and Preload poses in B;
- 90 binary STL meshes in the part frame (230 k triangles, 13 MB total);
- 19 moving-part groups with the 57 mates that join them (3 of them InPlace, unreadable);
- self-checks and the raw SolidWorks reads.

The builder is `data/cad_exports/tools/build_cad01.py` and is deterministic: a rerun gives no git diff. The SolidWorks reads as run are in `tools/sw_extract_cad01.py`. All values are `measured from CAD`; densities are database values (`assumed`).

| Headline (measured from CAD) | Value |
|---|---|
| Assembly mass, hidden excluded (SolidWorks default) | **1889.32 g** |
| Same, hidden included | 2069.03 g (HandleStock 171.3 g is a master-model body, not a part) |
| Limbs | 4 × 65.88 g GFRP UD, 1.90 g/cm³ (263.5 g) |
| Cams | LeftCam 19.168 g, MirrorLeftCam 19.168 g, 6061-T6 |
| Group masses (g) | body 1215.7 · limbs 263.5 · handle_swivel 95.8 · lever 93.6 · midarm 52.8 · limb tips 2 × 43.9 · cams 2 × 19.2 · trigger 17.3 · carriage 11.0 · strings 7.2 · sear 3.5 · nut 1.98 |
| Preload world → B | pure translation x +231.724 mm (body plates agree to 3e-11 mm) |

Things noticed (all measured from CAD):
1. **Nut, sear and trigger are free in the CAD.** Each has one concentric mate plus one lateral distance or coincident mate, and nothing drives them. Their saved angles are therefore arbitrary. The Preload re-solve turned them by 0.75°, 0.82° and 1.54°. The latch zone must not take the angles of these parts from any CAD pose.
2. **HandleSwivel moves.** It lies inside the rigid subassembly A. Handles, yet it moved 0.85 mm (0.55°) between the Load and Preload solves. It is exported as its own group.
3. **Hidden parts.** HandleStock (master model, 171.3 g), BoltSpring (6061-T6, 4.75 g) and IgliCoating-5/-6 are hidden. All are excluded from the assembly mass and flagged `in_physical_total: false`, each with its reason.
4. **Inertia sign.** SolidWorks `GetMomentOfInertia(0)` returns products of inertia as +∫xy dm. This was checked against the mesh on 128 of 128 asymmetric parts. The export uses the tensor convention (−∫xy dm), as stated in the file. Anyone reading SolidWorks values directly would get the sign wrong.
5. **Strings sit on the cams in both configurations** once Preload is mapped to B: minimum vertex distance string→LeftCam 0.01 mm in Load, 0.00 mm in Preload. The Preload float does not separate them.

## Acceptance
- **Every component of PX2 has an entry keyed by its component name: PASS.** There are 211 components in PX2, with 211 entries in `mass_properties.json` and 211 in `transforms.json`. No part lacks a mesh or a group. See `checks.json → every_component_has_entry`.
- **Frame B, mm, with the world-to-B transform and residuals: PASS.**
  - Load world = B, identity. The landmark residuals are nut 0.0033, trigger 0.0033, lever 0.0033 and sear 0.0035 mm, in Load and also in Preload→B.
  - The Preload transform is in `manifest.json → frames`.
  - Rebuild with `python data/cad_exports/tools/build_cad01.py`.
- **No save, no configuration left switched: PASS.**
  - The Preload switch was discarded with `CloseAllDocuments(True)` and PX2 was reopened.
  - Comparing all 211 transforms with the first Load read gave max |dT| = 0. PX2 reopened in Load, not dirty, with What's Wrong empty.
  - PX2 was closed at the end with dirty = False, and the file mtime is unchanged.
  - Shown by `tools/sw_extract_cad01.py STEP_5` and `find OneDrive/PX2 -name '*.SLD*' -newer CAD.scratch/backup_result.json`, which returns nothing.
- **Masses sum to the assembly mass within 1 %: PASS.**
  - Σ visible parts = 1889.3224 g against the SolidWorks assembly mass of 1889.3224 g (0.000 %). With hidden parts included, 2069.0346 against 2069.0346.
  - Independent check: Σ density × mesh volume = 1887.594 g (−0.09 %). The worst single part is within 1.0 % on volume.
  - See `checks.json → mass_sum, mesh_vs_solidworks`.
- **Request CAD-1796069835 (BAL): PASS.**
  - `mass_properties.json` follows the requested layout: `components[path]` = {mass_g, com_B_mm, inertia_com_B_gmm2 (3×3 about the CoM, B axes), material, density_g_cm3}, plus `__assembly__.mass_g`.
  - All 24 children of A. Cam-1 and all 24 of MirrorA. Cam-3 are present. The limb parts carry their material ("GFRP UD glass-epoxy (bow limb)", 1.9 g/cm³).
  - The fields are a superset of the request, so no layout-change request was needed.

## Assumptions
- **Landmark constants** (nut (−185.99, 16.0), trigger (−215.89, 6.0), lever (−229.89, 6.0), sear (−195.09, 14.31)) come from the HANDOFF §2 and the lane brief: `assumed` reference values, checked here.
- **Densities** come from the SolidWorks and PX2 material databases: `assumed`. Examples: GFRP 1.90, iglidur W300, TPU 95A, Dyneema, 6061/7075, Alloy Steel.
- **Group membership** is a rule table by component name (`build_cad01.group_of`), not a kinematic solve. It is checked against the mates (every mate is intra-group or a listed joint) and against the Load→Preload motion (rigid within each group to 0.0005 mm).
- **Body reference for Preload → B** is `A. Slider-1/SliderBody_MidPlateV2-1`.

## Alternatives considered
- **Meshes in the part frame plus per-configuration transforms, or one mesh per component already in B.** I chose the part frame: one file serves both configurations and every future pose. Pre-transformed meshes would double the size and be wrong as soon as anything moves.
- **Moving groups from a pairwise mate-DOF union-find, or from the rule table.** Pairwise rules cannot see multi-body closure (a carriage plate on two pins), so I chose the rule table with three automatic checks.

## What I did not do or check
- **The motion check is weak for most groups.** Only two poses exist, and between them the carriage, lever, midarm, sliders and closer bushings do not move relative to the body. For those groups the check proves nothing; it only discriminates cams, limb tips, nut, sear, trigger and HandleSwivel. A third pose (full draw) is CAD-02 work.
- **No full-draw pose was exported.** "Load" is the saved pose with the mechanism stowed.
- **InPlace1–3 (the in-context virtual strings)** cannot be read through IMate2. Their joint partner is not identified.
- **IgliCoating-2/-3/-4** are suppressed in both configurations. They have a mesh and transforms but no mass.
- **Meshes use the SolidWorks display tessellation.** Volume error is ≤ 1.0 %, and the worst cases are Ø3 round parts. No finer tessellation was requested.
- **Whether hidden IgliCoating-5/-6 and BoltSpring are real parts** is not decided here.
- **Interference was not checked.** That is out of scope for an export.

## For the next lane
- **VIS-02.**
  - Mesh files are `transforms.json → components[name].mesh`. Pose: `p_B = p_part @ R + T` (row vector).
  - Use `Load` for the saved stowed pose. `Preload` is already in B.
  - Draw only components with `suppressed: false` in the chosen configuration. Skip `hidden: true`: HandleStock overlays the handles.
  - The groups in `groups.json` are the rigid links; `joints_between_groups` lists the mates that join them.
- **BAL-01.**
  - Use `__assembly__.mass_g` = 1889.32 g, not 2069 g.
  - The inertia is the tensor convention (off-diagonal −∫xy dm).
  - Moving masses: cam 19.168 g each; the limb tip hardware moves with each limb tip (43.89 g per side); each limb part is 65.88 g.
- **TRIG.** NutV2, Sear and the triggers are rotationally free in the CAD. Do not take their angles from a CAD pose.
- **CAD-02.** Ground a body part, or note it, so that Preload stops floating (−231.72 mm). Export a full-draw pose so the group motion check can discriminate carriage, lever and midarm.
