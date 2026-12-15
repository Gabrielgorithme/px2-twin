# TWIN-MESH: the twin's meshes from the 12-14 CAD (sessions 1-2)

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

## Session 2 (12-14 evening)
| Step | Result | Label |
|---|---|---|
| `tools/step_gmsh.py` `FINE_MM`: a 0.65 mm size cap (2π·3.5/32 = 0.687 mm) on the curved faces and edges of LeftCam / MirrorLeftCam only, through `gmsh.model.mesh.setSizeCallback` | first rebuild: 696 816 triangles, 20.55 MB, cams 0.0004 mm; but `export-all` stopped: "display mesh self-check failed for SliderBody_MidPlateV2#1: corner vertex 0.5023 mm > 0.1 mm from twin surface" | |
| `tol_linear` in the gmsh fallback (Decision 10): every curved curve / surface capped at √(8·r·0.05 mm) from its largest sampled curvature, as cascadio's 0.05 mm chordal deflection | | |
| `cad_sync cosmetic --record data/cad_sync/records/2026-12-14_safesource.json` (final set, commit 8d9f476d) | guard PASS; 231 parts, **811 044 triangles, GLB 23.37 MB** (12-12 cascadio 280 457 / 8.4 MB; gmsh 32/32 everywhere 2.29 M / 60.6 MB); frame check PASS 0.0003 mm; part map: **cam_left 0.0004 / cam_right 0.0006 mm, animated** (12-12: 0.0003), sear 0.0246, nut 0.298, lever 0.0033, midarm / carriage 0, limb tips 0.06, unassigned 0; trigger 1.58 mm not animated (12-12: 1.552, not animated either); viewer: 231 loaded, 0 missing, pose check 0.296 mm, ok | from CAD (mesh) |
| `tools.twin_cushions --mesh px2_2026-12-14` (axis area-weighted, Decision 8) | rear 0.01° / front −103.97° / closer −92.67° (area-weighted on 12-12's mesh: 0.00 / −104.00 / −92.79) | from CAD (mesh) |
| `checks.cam_outline --mesh px2_2026-12-14` | holes R4.995 / R3.493 (CAD R5 / R3.5); build string track vs CAD rim median **0.002 mm**, max 0.010 (12-12: 0.012 / 0.024); cable track vs rim median 0.405 mm (12-12: 0.013), p90 1.932 and max 4.552 unchanged: the 12-13 edit (fillets at the post roots) moved the cable-layer rim, not the string track | from CAD (mesh) |
| `checks.slider_outlines --mesh px2_2026-12-14` | slot extremities within 0.018 mm of 12-12 | from CAD (mesh) |
| `meshes/index.json` | all three builds → `px2_2026-12-14` (Decision 7) | |
| `docs/cad_touch/twin_limb_overlap.py --offset --mesh build` → `docs/twin_mesh/limb_overlap_<build>.json` | p2_sized: **0.000 mm into the retainer crown**, 1.017-1.114 mm into the TPU pads (min 0.780); p2_pick: 0.000 mm, 1.005-1.101 mm (min 0.778). CAD-TOUCH on the old mesh: 0 / 0.76-1.10 | simulated pose on CAD mesh |

### Decisions (session 2)
7. **All three builds on `px2_2026-12-14`.** It is the CAD as it is now for each of them (CAD-SYNC2 and FE-1212 kept
   one set for the three). `tests/test_fe_export.py` `FINAL` follows the default set, as FE-1212 did at the 12-12
   switch: the pinned mesh id is a pinned reference of the acceptance line ("pinned references regenerated").
8. **Cushion axis area-weighted** (`tools/twin_cushions.py`). The vertex PCA leaned with the mesher's vertex density:
   the closer cushion came out −95.99° on cascadio's 12-12 mesh and −90.09° on gmsh's 12-14 mesh of the same solid.
   Triangle centres weighted by area give −92.79° / −92.60° (rear and front agree within 0.02° either way). The
   committed 12-12 map is left as it was (no build uses it any more, no test re-checks it).
10. **The gmsh fallback honours `tol_linear` (0.05 mm), the tolerance cascadio was given.** Without it the set was
   20.6 MB but its big arcs sagged up to 0.5 mm and the FE display self-check (0.1 mm) refused SliderBody_MidPlateV2.
   Loosening that check was not an option (rule 6); 32 points per circle everywhere costs 60 MB. The sag cap costs
   +16 % triangles (697 k → 811 k, 23.4 MB) and brings the slot outlines to 0.018 mm of the cascadio set.
11. **Triangle winding made consistent per body in the gmsh fallback** (`orient_flips`: merge on gmsh's global node
   tags, trimesh `fix_winding` + `fix_inversion`). The 23.4 MB set of commit 8d9f476d had **199 of 231 nodes more
   than 2 % off their CAD volume, many negative** (limbs −9 041 mm³ for +41 393; cascadio's 12-12 set: 1 of 232 over
   2 %, none negative, `docs/twin_mesh/mesh_volume_check.py`). Frame check, part map and viewer self-test do not see
   winding; the FE beam mapping of the limbs did (419 vertices outside the section, a false 111.9 MPa twin peak for
   68.8 MPa). The session-1 sets had the same fault. Commit 8d9f476d's set is superseded by the rerun below.
9. **Cam size cap by product name, not a check change.** The alternative (a twin_partmap hole fit on the section
   vertices that lie on the CAD circle) would change a check; the cap changes only the mesh, and costs +1 % triangles.

## Session 3 (12-15 night)
| Step | Result | Label |
|---|---|---|
| `cad_sync cosmetic ... --date 2026-12-14` (winding-fixed set, commit bb186dee) | guard PASS; 231 parts, frame check PASS 0.0003 mm; cam_left 0.0004 / cam_right 0.0006 mm, sear 0.0246, nut 0.298, limb tips 0.06, unassigned 0; trigger 1.552 mm not animated (as 12-12); viewer 231 loaded, 0 missing, pose check 0.296 mm; `index.json` all three builds on 12-14 | from CAD (mesh) |
| `docs/twin_mesh/mesh_volume_check.py` | 231 compared, **0 negative**, 74 over 2 %, worst DetentWire −6.91 % (1.7 mm³), then SafetyDetentWire −2.82 %, BoltHoldSpring −2.72 % | from CAD (mesh) |
| cushions / cam_outline / slider_outlines | output identical to the committed files (no diff): cushions rear 0.01° / front −103.97° / closer −92.67°; string track vs rim median 0.002 mm | from CAD (mesh) |
| `export-all -X faulthandler` | **not silent**: limbs then `FE error: display mesh self-check failed for 'SliderBody_MidPlateV2#1': corner vertex distance 0.2702 mm > 0.1 mm`. The CLI prints one "FE error" line and exits 1 | |
| why (scratch diagnostics) | 3 FE corner nodes at x −223.5, z 15.7 (R13 cut, 2 mm tall cylinder wall between y 5.5 and 7.5): 0.000 mm from the 12-12 cascadio surface, 0.27 mm from gmsh's. The arcs were fine (9° steps); frontal-Delaunay (algorithm 6) joined interior points 31° apart (6.9 mm edges) across the strip despite the 2.28 mm size cap. MidPlate alone, worst sag at triangle centres / edge mid-points: algorithm 6 **0.471 mm**, Delaunay (5) 0.154 mm, MeshAdapt (1) **0.093 mm** (+4 % triangles) | from CAD (mesh) |
| `cad_sync cosmetic ... --date 2026-12-14` with MeshAdapt (commit after 2a3e1425, **the set to use**) | guard PASS; frame check PASS 0.0003 mm; cam_left 0.0002 / cam_right 0.0000 mm, sear 0.0136, unassigned 0; viewer 231 loaded, 0 missing, pose check 0.296 mm, ok; **1 186 278 triangles, GLB 32.4 MB** (+46 % on 811 k / 23.4 MB; MidPlate alone worst sag 0.054 mm, was 0.471). Volume check: 0 negative, **28** over 2 % (was 74), worst DetentWire −8.7 % (1.6 mm³). Cushions rear −0.005° / front −103.98° / closer −92.65°; string track vs rim median 0.002, max 0.012 mm; slider slot extremities within 0.022 mm of the previous set | from CAD (mesh) |
| beam fields on the 12-14 limbs (`tools/fe/beam.py`, Decision 12) | 0 vertices outside the section (was 419), twin vertex peak 267.9 MPa vs beam 267.4 (latched E35, +0.18 %), brace 68.8 vs 68.8, p95 face mismatch 1.5 %, max 2.0 % (test limit 5 %); pose offset re-centred 3.47 mm (Limb#3/#4 3.56) | simulated (beam) on CAD mesh |

### Decisions (session 3)
12. **Beam re-centring fixed in `tools/fe/beam.py`, not the limb mesh.** The 419 outside-section vertices and the false
   111.9 MPa peak were not the mesher: CAD-TOUCH reshaped the drawn limb (R220 arc toward the TPU pad), and the 12-14
   CAD limb sits up to **3.47 mm** off FE-LIMB's full-draw beam line at s ≈ 30–40 mm (CAD-TOUCH's table: 3.39 mm path
   change). That is more than the half-thickness c = 2.5 mm, so the old re-centring test (vertices on both sides of the
   beam line) dropped those stations. A station now counts when both faces are there (span within 0.5 mm of 2c), and the
   shift is iterated until it settles (< 0.005 mm). Alternatives: cap or structure the limb mesh (would not help: the
   fault is the offset), or move `twin_pose_centreline` to the CAD (it is the simulated shape; changing it changes FE-LIMB's
   keys and physics). Unchanged on the 12-12 limbs (offsets < c).
13. **MeshAdapt on curved faces, at half `tol_linear`** (`tools/step_gmsh.py` `curved_algorithm=1`,
   `curved_tol_factor=0.5`). Algorithm 6 ignores the size cap across thin curved strips; MeshAdapt at the full tolerance
   left 0.093 mm, too near the FE display check's 0.1 mm, so curved faces get √(8·r·0.025). Loosening the check: not
   allowed (rule 6). Plane faces and curves are as before.
14. **`tests/test_fe_limb.py::test_fields_on_all_four_limbs` will fail on the 12-14 set at line 145, and I did not edit
   it** (rule 6: acceptance does not authorise it). Its mirror check measures the raw CAD limb against the beam line with
   `|eta| < 3.5 mm`; the 12-14 limb gives **5.96 mm** (3.46 mm offset + 2.5 mm half-thickness). Every other assertion of
   that test passes (re-centred |eta| < 2.6, 0 outside, peak within 1 %, mismatch ≤ 5 %). This is a downstream change of
   CAD-TOUCH's limb reshape, like the one MAINRED-ANIM handled for the animated limb (cf10abde: measure against the drawn
   offset, report the raw distance beside it). Somebody with the authority must pick: the same treatment here (the
   test measures `|eta|` against the re-centred line and reports the raw 5.96 mm), or keep the test and accept it red.

## Next steps
State at the end of session 3 (12-15 ~02:00). Committed: winding-fixed set (bb186dee, superseded by the rerun below
once it is committed), beam re-centring (409ed01a), MeshAdapt on curved faces (2a3e1425). The MeshAdapt set is
committed (session-3 table, first MeshAdapt row): step 1 below is done; start at step 2. Left, in order (all with `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`):
1. If the 2a3e1425 set is not committed: `python -X faulthandler -u -m tools.cad_sync cosmetic --record
   data/cad_sync/records/2026-12-14_safesource.json --date 2026-12-14` (≈ 15–20 min, background, log). Check: frame
   check PASS, cams < 0.001 mm, unassigned 0, triangle count / GLB size (811 k / 23.4 MB before MeshAdapt), then
   `python docs/twin_mesh/mesh_volume_check.py` (0 negative), `python -m tools.twin_cushions --mesh px2_2026-12-14
   --build p2_pick`, `python -m px2_twin.web.3d.checks.cam_outline --mesh px2_2026-12-14`,
   `python -m px2_twin.web.3d.checks.slider_outlines --mesh px2_2026-12-14`. Commit.
2. `python -X faulthandler -u -m tools.fe export-all > scratch/logs/export.log` (background; ≈ 20 min to the
   MidPlate; every line is one field). On failure it prints `FE error: ...` and exits. Check the MidPlateV2 self-check
   passes; if a corner node is still > 0.1 mm, `scratch/mpdiag2.py` (in this worktree's scratch, may be gone) printed
   the nodes: rebuild it from Decision 13's description. Then `tests/test_fe_export.py` with `FINAL = "px2_2026-12-14"`
   (Decision 7) and `tests/test_fe_limb.py` (Decision 14: expect line 145 red only).
3. `python docs/cad_touch/twin_limb_overlap.py --offset --mesh build --build p2_sized --out
   docs/twin_mesh/limb_overlap_p2_sized.json` and `--build p2_pick` (wound set: 0.000 mm crown, 1.005–1.114 mm TPU).
4. `px2_twin/web/3d/test_limb_root_twin.py`, `tests/test_twin_consistency.py`, `tests/test_line_endings.py
   tests/test_cad_sync.py tests/test_twin_partmap.py`, `px2_twin/web/3d/ws_v/a/test_va_look.py`.
5. Visual check by numbers and one screenshot (session 1 item 6), old vs new in this file.
