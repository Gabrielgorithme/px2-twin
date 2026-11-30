# CAD-01 Export pack v1 for the twin (read-only)
Branch `task/CAD-01`, 6 commits, rework after audits #1 and #2, 2026-12-01. `python -m pytest -q`: exit 0, no failure line (the doubled `-q` hides the count) (log in `CAD.scratch/pytest_cad01_r3.txt`). Read-only: no SolidWorks file was saved. Neither rework opened SolidWorks (no lock taken); both are rebuilds from the committed raw reads.

## Answer to audit #2 (`ops/audits/CAD-01.2.md`)
The one finding holds and is fixed. Strings only: every json file of the pack is identical to the audited commit `69a9a29` once the `provenance` keys are removed (command below), so no number moved.

| # | Finding | Fix | Number now | Command (repo root, `PY` = the venv python) |
|---|---|---|---|---|
| 1 | The pack labelled its numbers "measured from CAD". Nothing was measured; masses are CAD volume × an assumed density with an unconfirmed material | `build_cad01.py`: the free-text label is replaced by a machine-readable `source.provenance` in `manifest.json` and both mass files: `geometry: "CAD"`, `mass_com_inertia: "assumed"`, `density: "assumed"`, `material_assignment: "CAD, not confirmed"`, `measured_values_in_pack: 0`, plus a `text`. `transforms.json` and `groups.json` gain a `provenance` key (geometry CAD; group membership `assumed`). README line 3 is now a provenance table per quantity, with the sear example. This report: the three places corrected | 0 uses of "measured from CAD" in the pack and in this report's own statements (was 6); the only hits left are this row quoting the finding. 0 values labelled `measured`. 6 of 6 json files unchanged apart from `provenance` | `grep -n -i "measured from CAD" data/cad_exports/2026-11-30_v1/README.md data/cad_exports/2026-11-30_v1/*.json` prints nothing; `PY -c "import json;print(json.load(open('data/cad_exports/2026-11-30_v1/mass_properties.json',encoding='utf-8'))['source']['provenance'])"`; unchanged numbers: `PY data/cad_exports/tools/cmp_provenance_only.py 69a9a29` (strips `provenance`, compares each json with `git show 69a9a29:<file>`) |

Same label outside this task's files, not changed here:
- `docs/cad/CAD-00_baseline_2026-11-30.md` line 3 and `data/cad_snapshots/2026-11-30_CAD-00_positions.json → provenance` (merged CAD-00 outputs, CAD lane paths) and `ops/reports/CAD-00.md` line 10. The auditor ruled this another task; request CAD-1796080841 asks for it.
- Requests `TRIG-1796079951` and `STR-1796079948` quote "measured from CAD". Corrections sent: TRIG-1796080834, STR-1796080838 (the nut 1.98 g and sear 3.46 g are `assumed`, 6061-T6 as assigned in the CAD; 2.06 / 3.61 g in 7075, 5.75 / 10.07 g in 4140).

## Answer to audit #1 (`ops/audits/CAD-01.1.md`)
All four findings hold and are fixed in `data/cad_exports/tools/build_cad01.py`; the pack was rebuilt. No threshold or check was loosened: the checks were widened, and the builder now exits with an error if one fails.

| # | Finding | Fix | Number now | Command (repo root, `PY` = the venv python) |
|---|---|---|---|---|
| 1 | 6 Preload-only parts had `mesh: null`, `kind: null`; the check could not see them; strings carried a temp path | Kind, file and mesh key now come from the file path, which is known in every suppression state. The check covers all 205 part components and also fails on an unreferenced STL or a temp path | 0 parts without mesh (was 6 unseen), 90 of 90 STL referenced (was 87), 0 `kind: null`, 0 temp paths. The 3 `IgliCoating` instances suppressed in both configurations also gained their mesh link | the auditor's command for finding 1 prints `[]`; `checks.json → every_component_has_entry.pass = true` |
| 2 | Subassembly rows and the only assembly CoM counted hidden parts; `__assembly__.mass_g` did not | Subassembly rows now give the physical content (children with `in_physical_total`, parallel-axis composition). The SolidWorks row is kept under `including_hidden`. `__assembly__` gains the visible-only CoM and inertia. Same in the Preload file | `A. Handles-1` 701.156 g (877.197 under `including_hidden`), `A. Slider-1` 233.051 g (236.722). Top-level rows sum to 1889.3224 g = `__assembly__.mass_g`. Assembly CoM Load B(−229.2497, 0.4083, 1.1286): 5e-5 mm from the auditor's SolidWorks read | the auditor's command for finding 2 prints `1889.322 … 701.156372 701.156`; `checks.json → aggregates` |
| 3 | Mesh check covered Load only; the Preload strings are outside 1.0 % | The check runs on every part resolved in Load and on every part resolved in Preload (392 instance checks, 90 of 90 mesh files). The README states the two exceptions | Load: 1.00 % volume, 0.11 mm, 1.03 % inertia. Preload: PreloadPrimaryString −1.26 % / 1.32 %, PreloadSecondaryString −1.17 % / 1.31 % / 0.09 mm, limb −0.19 % / 0.18 % / 0.01 mm. Same as the auditor's numbers | `checks.json → mesh_vs_solidworks.Preload_only_parts, mesh_files_over_1pct_volume` |
| 4 | Joints were Load-only without saying so; the mirrored side has no joints | `groups.json` gains `joints_configuration` ("Load suppression state"), `mates_suppressed_in_Load` (11 mates with their groups, each flagged) and `mirrored_side` | 57 joints active in Load (unchanged), 11 suppressed mates listed (9 at PX2 level, 2 in A. Slider), 0 PX2-level mates on `MirrorA. Cam-3` (stated) | `PY -c "import json;g=json.load(open('data/cad_exports/2026-11-30_v1/groups.json',encoding='utf-8'));print(len(g['mates_suppressed_in_Load']),g['joints_configuration'])"` |

The two string meshes were not re-tessellated: that needs a new SolidWorks read, the auditor judged them usable for drawing, and no mass or inertia is taken from a mesh. The claim was corrected instead.

## Result
`data/cad_exports/2026-11-30_v1/` holds, for all 211 PX2 components (205 parts, 6 subassemblies):
- mass properties in Load (BAL layout) and in Preload;
- the Load and Preload poses in B;
- 90 binary STL meshes in the part frame (230 k triangles, 13 MB), each referenced by at least one component;
- 19 moving-part groups, the 57 mates that join them in Load (3 InPlace, unreadable) and the 11 mates suppressed in Load;
- self-checks and the raw SolidWorks reads.

The builder is `data/cad_exports/tools/build_cad01.py`, deterministic (a rerun is byte-identical). The SolidWorks reads as run are in `tools/sw_extract_cad01.py`. Provenance: geometry is read from the CAD (nominal design geometry); every mass, centre of mass and inertia is `assumed` (CAD volume × database density, with the CAD's material assignment, not confirmed). Nothing is `measured`.

| Headline (masses and CoM `assumed`: CAD volume × database density; geometry read from the CAD) | Value |
|---|---|
| Assembly mass, physical (hidden excluded, SolidWorks default) | **1889.32 g** Load, 1892.19 g Preload |
| Assembly CoM, physical | Load B(−229.250, 0.408, 1.129), Preload B(−228.339, 0.408, 1.169) mm |
| Same with hidden counted (not the bow) | 2069.03 g, CoM (−233.939, 1.851, −1.636); HandleStock 171.3 g is a master-model body |
| Subassemblies, physical (g) | A. Handles 701.16 · A. Riser 675.48 · A. Slider 233.05 · A. Arm 146.35 · A. Cam 63.06 · MirrorA. Cam 63.06 · strings 7.17 |
| Limbs | 4 × 65.88 g GFRP UD, 1.90 g/cm³ (263.5 g) |
| Cams | LeftCam 19.168 g, MirrorLeftCam 19.168 g, 6061-T6 |
| Group masses (g) | body 1215.7 · limbs 263.5 · handle_swivel 95.8 · lever 93.6 · midarm 52.8 · limb tips 2 × 43.9 · cams 2 × 19.2 · trigger 17.3 · carriage 11.0 · strings 7.2 · sear 3.5 · nut 1.98 |
| Preload world → B | pure translation x +231.724 mm (body plates agree to 3e-11 mm) |

Things noticed (all read from the CAD model; masses `assumed`):
1. **Nut, sear and trigger are free in the CAD.** Each has one concentric mate plus one lateral mate, and nothing drives them. Two angle mates exist, `Parallel6` (TriggerRight ↔ A. Slider) and `Parallel7` (Sear ↔ A. Slider), but both are suppressed in Load. The Preload re-solve turned nut, sear and trigger by 0.75°, 0.82° and 1.54°. The latch zone must not take the angles of these parts from any CAD pose.
2. **The midarm is not joined to the carriage in Load.** `Concentric4` and `Concentric5` (PlateMidarmV2 ↔ PlateSliderV3) are suppressed in Load. This fits a stowed pose, but it means the Load mate graph does not contain the cocking linkage's last joint. New in this rework; for CAD-02.
3. **HandleSwivel moves.** It lies inside the rigid subassembly A. Handles, yet it moved 0.85 mm (0.55°) between the Load and Preload solves. It is exported as its own group.
4. **Hidden parts.** HandleStock (master model, 171.3 g), BoltSpring (6061-T6, 4.75 g) and IgliCoating-5/-6 are hidden. All are excluded from every physical total and flagged `in_physical_total: false`, each with its reason.
5. **Inertia sign.** SolidWorks `GetMomentOfInertia(0)` returns products of inertia as +∫xy dm (256 of 256 asymmetric instance checks against the mesh, Load and Preload). The export uses the tensor convention (−∫xy dm).
6. **Strings sit on the cams in both configurations** once Preload is mapped to B: minimum vertex distance string→LeftCam 0.01 mm in Load, 0.00 mm in Preload.

## Acceptance
- **Every component of PX2 has an entry keyed by its component name: PASS.** 211 components, 211 entries in `mass_properties.json`, `mass_properties_preload.json` and `transforms.json`. All 205 part components have a kind, a group and an existing mesh file, whatever their suppression state. `checks.json → every_component_has_entry` (`pass: true`); rebuild with `python data/cad_exports/tools/build_cad01.py`.
- **Frame B, mm, with the world-to-B transform and residuals: PASS.**
  - Load world = B, identity. Landmark residuals: nut 0.0033, trigger 0.0033, lever 0.0033, sear 0.0035 mm, in Load and in Preload→B.
  - The Preload transform is in `manifest.json → frames`.
- **No save, no configuration left switched: PASS.**
  - First pass: the Preload switch was discarded with `CloseAllDocuments(True)`, PX2 reopened in Load, all 211 transforms identical to the first Load read (max |dT| = 0), not dirty, What's Wrong empty. The auditor confirmed that no `*.SLD*` file is newer than 2026-11-30 07:05.
  - This rework did not open SolidWorks.
- **Masses sum to the assembly mass within 1 %: PASS.**
  - Σ physical parts = 1889.3224 g against the SolidWorks assembly mass of 1889.3224 g (0.000 %). Top-level rows now sum to the same 1889.3224 g. Preload: 1892.1881 against 1892.1881 g.
  - Independent: Σ density × mesh volume = 1887.594 g (−0.09 %).
  - `checks.json → mass_sum, aggregates`.
- **Request CAD-1796069835 (BAL): PASS.**
  - `mass_properties.json` follows the requested layout: `components[path]` = {mass_g, com_B_mm, inertia_com_B_gmm2, material, density_g_cm3}, plus `__assembly__.mass_g`.
  - All 24 children of A. Cam-1 and all 24 of MirrorA. Cam-3 are present. The limb parts carry their material ("GFRP UD glass-epoxy (bow limb)", 1.9 g/cm³).
  - The fields are a superset of the request, so no layout-change request was needed. Subassembly rows have `material: null` and a mean density.

## Assumptions
- **Landmark constants** (nut (−185.99, 16.0), trigger (−215.89, 6.0), lever (−229.89, 6.0), sear (−195.09, 14.31)) come from HANDOFF §2 and the lane brief: `assumed` reference values, checked here.
- **Densities** come from the SolidWorks and PX2 material databases: `assumed`. **Material assignments** are those of the CAD and are not confirmed, so every mass, CoM and inertia in the pack is `assumed`. Known mismatch: NutV2, Sear, TriggerLeft/Right are 6061-T6 in the CAD; the twin uses 7075 for the nut and steel for the sear.
- **"Physical" means visible.** A part counts in the totals if it is resolved and not hidden. The four hidden components are listed with reasons; whether BoltSpring and IgliCoating-5/-6 are real parts is not decided here (together 8.4 g).
- **Group membership** is a rule table by component name (`build_cad01.group_of`), not a kinematic solve. It is checked against the mates and against the Load→Preload motion (rigid within each group to 0.0005 mm).
- **Body reference for Preload → B** is `A. Slider-1/SliderBody_MidPlateV2-1`.
- **Visible-only assembly CoM in Load** is checked against the auditor's SolidWorks read (4 decimals), not against a read of mine. The Preload one is checked against my own read (4e-13 mm), which checks the same composition code.

## Alternatives considered
- **Subassembly rows (finding 2): physical values in the main fields, or SolidWorks values in the main fields with physical ones beside them.** I put the physical values in `mass_g`, `com_B_mm`, `inertia_com_B_gmm2` and moved the SolidWorks row to `including_hidden`. A reader who takes the obvious field then gets the bow, not the phantom body, and the rows sum to the declared assembly mass. Recorded in the decisions log.
- **Meshes in the part frame plus per-configuration transforms, or one mesh per component already in B.** Part frame: one file serves both configurations and every future pose.
- **Moving groups from a pairwise mate-DOF union-find, or from the rule table.** Pairwise rules cannot see multi-body closure, so the rule table with three automatic checks.

## What I did not do or check
- **The Preload suppression state of the mates was not read.** `mates_suppressed_in_Load` says which mates are off in Load; which of them are on in Preload, and which Load mates are off in Preload, is unknown. It needs a Preload switch (CAD-02).
- **The two Preload string meshes stay 1.2–1.3 % low** in volume and inertia. Not re-tessellated.
- **Mesh watertightness.** The auditor found 2 to 20 open or T-junction edges at a 0.001 mm weld in 18 of the 90 STL files. I did not re-measure or repair it. Fine for drawing and volume; not for boolean or contact work.
- **No test under `tests/` reads the pack** (not my path). The builder now fails on its own checks; a request to CORE asks for a pytest that runs them.
- **The motion check is weak for most groups.** Only two poses exist, and between them the carriage, lever, midarm, sliders and closer bushings do not move relative to the body. A third pose (full draw) is CAD-02 work.
- **No full-draw pose was exported.** "Load" is the saved pose with the mechanism stowed.
- **InPlace1–3 (the in-context virtual strings)** cannot be read through IMate2.
- **IgliCoating-2/-3/-4** are suppressed in both configurations: mesh and transforms, no mass.
- **The auditor's out-of-scope CAD observations** (latch parts in 6061-T6, Load cams 0.12 mm lower in z than Preload, limbs 0.10 mm off centre in y, `Coincident3` active while the body floats) are not addressed here: they are CAD content, and this task is read-only. Nut, Sear and Trigger are off limits until TRIG-10. They are passed on below.
- **Interference was not checked.**

## For the next lane
- **VIS-02.**
  - Mesh files are `transforms.json → components[name].mesh`; every part has one. Pose: `p_B = p_part @ R + T` (row vector).
  - Draw a component in a configuration only if `[cfg].suppressed` is false; skip `hidden: true` (HandleStock overlays the handles). Limbs and strings are different components in Load and Preload.
  - `groups.json` joints are the Load state. For the right-hand side use the mirror of the left.
- **Everyone.** Carry masses, CoM and inertias from this pack as `assumed`, never `measured`; read `source.provenance`.
- **BAL-01.**
  - Use `__assembly__.mass_g` = 1889.32 g. Subassembly rows are now physical content; never read `including_hidden` for a model.
  - The inertia is the tensor convention (off-diagonal −∫xy dm).
  - Moving masses: cam 19.168 g each; limb tip hardware 43.89 g per side; each limb part 65.88 g. Preload limb and string properties are in `mass_properties_preload.json`.
- **TRIG.** NutV2, Sear and the triggers are rotationally free in the CAD; do not take their angles from a CAD pose. They carry 6061-T6 in the CAD (nut 1.98 g, sear 3.46 g, `assumed`; 2.06 / 3.61 g in 7075, 5.75 / 10.07 g in 4140): do not use a latch-part mass from this pack until the material is settled. If trigger v3.1 specifies another material, the CAD and these masses are off.
- **STR / CORE** (audit #1 observation, cam z confirmed in `transforms.json`). In the Load pose the cams and the string sit 0.12 mm lower than in Preload (cam origin z 23.279 against 23.400; Load string spans z 23.89–26.89, centre 25.39, where the twin uses 25.5 and underside 24.0). The stow clearance has 0.11 mm less room in Load than assumed.
- **CAD-02.** Ground a body part so that Preload stops floating (−231.72 mm; `Coincident3` A. Slider ↔ PX2 origin is active yet the body moves). Read the mate suppression state in Preload. Export a full-draw pose. Limb CoM y is +68.410 / −68.510: 0.10 mm off centre.
- **Requests filed in this rework:** CORE-1796079944 (a pytest on the pack checks), STR-1796079948 (Load cam and string 0.12 mm low in z), TRIG-1796079951 (latch part material and free angles).
