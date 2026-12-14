# TWIN-MESH: the twin's meshes from the 12-14 CAD (session 1)

## Plain summary
- **The 12-13 cam is now the twin's cam.** FE-1212's cam edit (+1.13 % mass, Gabriel approved, in his CAD) is accepted
  into the twin's CAD reference. Both shot builds (p2_pick, p2_sized) now read the new cam's mass, inertia and centre
  of mass. Effect on the shot, `simulated`: the bolt is **0.07 % slower** at 154 gr on p2_pick (50.315 → 50.279 m/s)
  and **0.10 %** on p2_sized; 0.01-0.06 % at 250-400 gr; stored energy unchanged (the cam mass does not enter it).
  The tip assembly in the CAD is **69.79 g per side** (69.59 before the cam edit). That is inside the shot model's
  55-70 g band (`assumed`) but only 0.21 g below its top: the next added gram at the tip leaves the band.
- **The mesh refresh is not finished.** The PC's Windows Application Control started blocking `cascadio` (the STEP
  converter of the mesh pipeline) on 12-14: "DLL load failed ... An Application Control policy has blocked this file".
  Its files date from 12-01 and have not changed; the policy did. I added a fallback that meshes the STEP with `gmsh`
  (which still loads), and the pipeline uses it by itself when cascadio is blocked. The first full set came out right
  (231 parts, frame check PASS, every part where the 12-12 set had it within 0.19 mm except the real CAD changes), but
  the cams' part-map fit failed (the holes came out 0.1-0.15 mm under radius at 13 points per circle). A second run at
  32 points per circle is in "Next steps".
- **Looks:** the risers, the outer tip clamps and the cable knobs are 7075-T6 in the CAD since CAD-TOUCH. The twin now
  shows them in the 7075 shade. Strings already show Dyneema. The limb-clamp spacers are black (PLA black in the CAD;
  BOW-PAPER's black POM is not in the CAD yet).

## What was done
| Step | Result | Label |
|---|---|---|
| Guard on the current CAD record (`2026-12-14_safesource`, CAD-TOUCH + SAFE-SOURCE) | refused only for LeftCam/MirrorLeftCam (+1.13 %) and placement round-off of ArmSpacer, M4x14 (x4), PlateArm (+M), PlateMidarmV2 (+M): ≤ 0.2 µm, ≤ 1.6e-4 rad | measured from CAD |
| `cad_sync accept LeftCam MirrorLeftCam --by TWIN-MESH` and the round-off parts | guard **PASS** | |
| New cam record `data/cad_exports/2026-12-14_TWIN-MESH_cam/cam_mass_properties.json` | 17.5355 g, I about the axle 6568.546 g·mm² (was 6556.898), CoM (−6.902, 1.716) mm (was (−6.423, 1.380)) | assumed (CAD volume × 2.81 g/cm³) |
| p2_pick, p2_sized `cam_mass_properties` → the new record | tip_assembly_total in the shot model 61.232 → 61.428 g | assumed |
| `docs/twin_mesh/cam_rerun.py` → `cam_rerun.json` (shot_dynamics old vs new on identical upstream outputs) | p2_pick v: −0.071 / −0.040 / −0.014 % at 154 / 250 / 400 gr; p2_sized: −0.099 / −0.057 / −0.027 %; efficiency −0.03 to −0.20 %; E_shot 0 % | simulated |
| CAD tip assembly per side (cad_sync tip_mass recipe) | 69.59 → **69.79 g**, band 55-70 g: PASS, 0.21 g (0.3 %) below the top | measured from CAD (masses assumed) |
| `tools/step_gmsh.py` + `tools/mesh_pipeline.py` fallback | first set: 231 occurrences, 585 588 triangles (12-12: 232, 280 457), bbox vs 12-12 ≤ 0.19 mm except IgliCoating (−9.353 mm, CAD-TOUCH's trim); frame check PASS; part map: lever, midarm, carriage, nut, sear, limb tips fit as before; **cams failed** (hole radius) | |
| looks.js 7075 rule | + RiserLeft/Right, (Mirror)ExtLimbClamp, CableKnob | display |

Tests: `tests/test_cad_sync.py tests/test_line_endings.py` 27 passed; `px2_twin/twin/test_build.py -k "cam_record or
drawn_cam or cad01"` 3 passed. `tests/test_twin_consistency.py` not run yet (it needs the builds warm; see Next steps).

### Test references changed (DESIGN_LOCK §5, old vs new)
| Test | Old | New | Why |
|---|---|---|---|
| `px2_twin/twin/test_build.py::test_pick_uses_the_drawn_cam` | reads TWIN-1C's 12-04 record (17.3395 g) | reads the 12-14 record named by p2_pick (17.5355 g, +1.13 %) and checks p2_pick names it | the accepted cam edit |
| `px2_twin/web/3d/ws_v/a/test_va_look.py` expected keys | ExtLimbClamp al6061 | ExtLimbClamp, MirrorExtLimbClamp, RiserLeft, RiserRight, CableKnob al7075 (1 changed, 4 added) | CAD-TOUCH set them 7075-T6 |
`test_cam_record_left_and_mirror_agree` still checks TWIN-1C's record, which stays in the repo unchanged.

## Decisions
1. **Record used: `2026-12-14_safesource`, not `2026-12-14_cadtouch`.** The spec names the CAD-TOUCH record, but
   SAFE-SOURCE edited the SafetyBolt after it and accepted its own read; the guard on the CAD-TOUCH record refuses the
   SafetyBolt (accepting it would put the old bolt back in the reference). The newer record is the CAD as it is now,
   with its STEP (`PX2_2026-12-14_b.STEP`). Its only extra refusals are placement round-off of six parts (≤ 0.2 µm,
   ≤ 1.6e-4 rad, the same kind of noise CAD-SYNC2's coordinator accepted for M4x14 and SearNeedle); I accepted them
   with that reason in the reference.
2. **Cam record: a new dated file, not an edit of TWIN-1C's.** TWIN-1C's 12-04 record stays as it was (its test still
   reads it). The new record holds what the build reads (mass, CoM, I about the axle). FE-1212 measured only Izz about
   the axle, so there is no full inertia tensor; the mirror's I is LeftCam's (volumes equal to 1.1e-6).
3. **Old vs new by running shot_dynamics twice inside one build**, not four full builds: shot_dynamics is the only sim
   of the build that reads the cam overrides, so the second call on the same upstream outputs isolates the cam change
   and costs one build per name (~10 min each on this busy PC instead of ~50 min total).
4. **cascadio blocked: gmsh fallback in the pipeline**, rather than asking for the policy to be lifted (not mine to
   change), running on Winder (not an FE solve; Winder's queue is for those) or SolidWorks glTF export (needs SolidWorks
   and a node mapping). gmsh labels each solid with its STEP occurrence path (NAUO ids), so the part names, groups and
   part map stay what the pipeline makes from cascadio. Unlabelled solids (the Sear's three bodies) go to the one
   unnamed occurrence between their neighbours; more than one candidate is an error, never a guess.
5. **cad_sync's cam recipe compares against the record p2_pick names** (it hard-coded TWIN-1C's path); the registry's
   text points to the new record.
6. **Looks follow the CAD materials only.** DESIGN_LOCK's "all plates 7075" (12-14) waits for PLATE-FIX to set the CAD;
   the plates keep their 6061 look until then. The spacers stay the PLA-black look the CAD names.

## Next steps
Done and committed: the cam accept, both builds switched, the cam re-run, the gmsh fallback, the looks. Left:
1. **Mesh set with the cam fit, at a sane size.** Session 1 ran the gmsh set twice more:
   - 32 points per circle for both `MinimumCirclePoints` and `MeshSizeFromCurvature`: **cams fit** (residual 0.0001 /
     0.0008 mm; 12-12: 0.0003), sear 0.0104 mm, nut 0.298, lever 0.0033, midarm/carriage 0, limb tips 0.06, unassigned
     nodes 0, frame check PASS (0.0003 mm). But **2 294 044 triangles, GLB 60.6 MB** (12-12 cascadio: 280 457, 8.4 MB):
     too heavy to commit (two copies in git) or to draw. Not committed.
   - 32 points on circle edges only, surface curvature at 13 (the setting now in the code): 687 994 triangles, GLB
     20.3 MB, frame check PASS, sear 0.0405 mm, nut 0.294, but **the cam fit fails again** (hole circles off radius in
     the section: the cylinder interiors still follow the 13-point curvature size).
   - Meshing everything at 13 and then `gmsh.model.mesh.clear` + `generate(2)` on the cam bodies only: gmsh crashed
     (access violation). Reverted.
   - **Next to try:** a per-volume size field (gmsh `Field` "Constant" with `VolumesList` = the two cam volumes,
     `VIn` ≈ 2π·3.5/32 ≈ 0.7 mm, combined with the curvature size by a "Min" field set as background mesh; or
     `gmsh.model.mesh.setSizeCallback` returning the smaller size inside the cams' boxes), so the cams get 32 points
     per circle and the rest stays at the 20 MB setting. Or, cheaper still, refit only: twin_partmap's hole fit could
     use the section's vertices that lie on the CAD circle, but that is a check change and not authorised here.
   Run
   `python -m tools.cad_sync cosmetic --record data/cad_sync/records/2026-12-14_safesource.json` (≈ 15 min meshing,
   one thread; ~1.5 GB). Check `cam_left` / `cam_right` residual ≈ 0.0003 mm and `animated True` as in
   `partmap_px2_2026-12-12.json`, unassigned nodes 0, frame check PASS. Session 1 left `data/meshes/px2_2026-12-14/`,
   its web mirror, `partmap_px2_2026-12-14.json` and `data/cad_snapshots/2026-12-14_CAD-SYNC_export.json` uncommitted
   (the 20 MB set without the cam fit); the next run overwrites them. Each run is ~4-5 min at the 20 MB setting
   (~12 min at 32/32), one thread, ~1.5 GB. Always use `--record data/cad_sync/records/2026-12-14_safesource.json`
   (the newest file by name, which `accept` defaults to, is that record too, but be explicit).
2. **CAD-SYNC2's phase-2 files for the new set.** The 12-12 set got, after the cad_sync run (`git show bd748123
   --stat`, `docs/cad/CAD-SYNC2/phase2_mesh_checks.py`): the cushions in the part map (`cushion_rear/front/closer`,
   residual 0; None in the new map), `cam_outline_<mesh>.json` (the new cam shape the viewer draws) and
   `slider_outlines_<mesh>.json`, plus an animate.js hook. Redo them for `px2_2026-12-14`, then switch index.json's
   `builds` to it (cad_sync's mirror does that; session 1 reverted it because the cam fit had failed).
3. **Viewer check.** The first run timed out warming p2_pick (600 s) with p2_sized building beside it at 100 % CPU.
   The p2_pick and p2_sized builds are now in `scratch/twin_cache` of this worktree (cache keys of commit 1b0affee);
   run the viewer check on a quiet PC.
4. `python docs/cad_touch/twin_limb_overlap.py --offset --mesh build --build p2_sized` (and `--build p2_pick`): the
   `--mesh build` option added here reads the set index.json maps the build to. Expect 0 mm into the crown, 0.76-1.10 mm
   into the TPU (CAD-TOUCH, old mesh).
5. `px2_twin/web/3d/test_limb_root_twin.py` alone on a quiet PC; then `tests/test_twin_consistency.py`.
6. Visual check by numbers (colour keys from looks.js per product in the new parts.json; cam outline vs the record's
   box), one screenshot for the acceptance line, pinned references regenerated by their own code (mesh-pinned tests:
   `px2_twin/web/3d/test_view_mesh.py` and the parts.json readers), old vs new in this file.
7. Note: gmsh's set has 2.1× the triangles of cascadio's (586k vs 280k at 13 points per circle; more at 32). If
   `test_perf` objects, raise `size_max_mm` or lower `circle_points` only as far as the cam fit allows.
