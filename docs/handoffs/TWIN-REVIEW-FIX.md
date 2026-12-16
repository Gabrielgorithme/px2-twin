# TWIN-REVIEW-FIX: what the 12-13 twin review found, fixed

## Plain summary
- **The cam's stress colours are now your edited cam.** The twin's three cam stress fields (latched, 154 gr shot, dry
  fire) are FE-1212's solves on your 12-13 17:02 LeftCam (FE-1212 "trial 13", the same solid as your STEP). Each says
  so in its source line ("FE-1212 on Gabriel's edited LeftCam (12-13 17:02 ...)"). Nothing was re-solved: the solves
  were in the FE cache. Trial 18's step 10 (ledge fill) is **not** in your LeftCam, so the field still has the sharp
  edge 211, marked "not converged" and never quoted as a stress.
- **Effort and FE stress now read the same cam.** The two governing cam rows of the Effort colour (H1 root, post root)
  are re-derived from that same solve. At the 154 gr shot on p2_sized both now say **334.3 MPa, 0.665 of yield**
  (was 0.83 Effort against 1.12 FE). The cam's worst converged spot (352.9 MPa, margin 1.43, floor-end corner) is a
  submodel result named in both source texts.
- **All three of TWIN-MESH's temporary cam exemptions are gone** and the checks pass unchanged: the overlay position
  check (cam p50 **0.0019 mm**, limit 0.01; was 0.018-0.021), the 20-node FE check (**273-748** matching nodes; was
  11-14) and the marker self-check, which runs on the cam again.
- **Bolt speed and bolt energy carry the quiet "≈".** Click it: the shot model has no limb vibration, hysteresis or
  rail friction (an upper estimate); the audited best estimate at 154 gr is 74 % efficiency (66-80 %); the floor
  check's number. The number itself is unchanged.
- **One energy-floor check instead of two**, on the audited best-estimate efficiency. Floor unchanged (11 J).
  RESULT_FLOOR
- **The cocking peak is on the curves.** Draw force, hand force and limb strain now run on past 140.8 mm to the rear
  stop, from the over-travel states the sims already solved. RESULT_OT
- **Stale items removed:** the bolt-spring and guide-wall warnings (that spring left the CAD on 12-06), the "handles
  clash" note (CAD-GAB3 fixed it 12-11), the More → Preset list (presets still open by `?preset=name` and
  `/api/presets`), and the second colour switch (Inspect's copies are hidden on the main page; More's stays).
- **latch_convergence stays FAIL: it is real, not rounding.** RESULT_CONV
- **Trigger pull is now judged against 15-45 N** (it was 5-45). RESULT_TRIG

## Review findings, checked one by one
| Review item | Verdict | What was done |
|---|---|---|
| 3a bolt speed is an upper estimate shown as the number; two floor checks disagree | right | ≈ marker on bolt speed and bolt energy; one floor check (Decision 4) |
| 3b cam: Effort 0.83 vs FE 1.12 at 154 gr | right, and both numbers were for the cam before your edit | fields and Effort rows on your edited cam, both 0.665 |
| 3c limbs: Effort 0.972 vs FE 0.992 | right (2 %) | left: the limb fields are LIMB-RESHAPE-CHK's (TWIN-MESH, Gabriel 12-16) |
| 3d rear-stop stretch missing from the curves | right | drawn (Decision 6); the cams and limbs in 3D still hold their full-draw pose there (not in this task's acceptance) |
| 3e bolt spring WARN | right: no BoltSpring in the 12-14 CAD (`meshes/px2_2026-12-14/parts.json` has BoltHoldArm, BoltHoldSpring, BoltGuide) | check removed (Decision 7) |
| 3e guide walls WARN (-1.86 mm) | right: the bolt sim reads the CAD-01 (11-30) guide; BOLT-G's guide gives +0.29 mm (audited) | check removed (Decision 7) |
| 3e "OPEN INTERFERENCE" lever note | right: CAD-GAB3 (audited 12-11) 0.3 mm clearance, 0 clashes in six poses | note now says it is closed, with the 11-29 history |
| 3e lever_full_draw_angle WARN, nut-pivot "verify", "no bolt model yet", provenance text, `_O1_D2` name, index default | not checked against the CAD in this task | left (not in the spec's list) |
| More: Preset list | right | removed from the page; link and API kept |
| Colour switch twice (More and Inspect) | right | Inspect's three copies (Effort colours, FE stress, FE mesh) hidden on the main page |
| Modes: 7 links | (to ask) | left, as the spec says. The links: Presentation 16:9, Trigger, Shot, 4:5, Record tour, Play, Classic workstation, 2D panels (8 today: Play was added). Gabriel: which do you use? |
| 3f latch_convergence "a rounding edge, 3.551 vs 3.551" | **wrong**: the comparison is on unrounded values | stays FAIL, explained below |
| 3g trigger pull lower bound not judged | right | judged on 15-45 N (Decision 9) |
| 4 bolt slider 8.6 s uncached | not touched | idea below |

## The numbers (old vs new)
NUMBERS

## Test changes (each checked something that was wrong or removed)
| Test | Old | New | Why |
|---|---|---|---|
| `px2_twin/web/3d/test_view_mesh.py` | LeftCam/MirrorLeftCam in `KNOWN_GEOMETRY_DIFF` and out of the p50 line | back to TWIN-MESH's parent (all parts) | acceptance: exemption removed |
| `tools/fe/test_fe.py::test_fe_field_demo_export` | approximate tag also read on `mirror_parts` | back to the entry's own part | acceptance |
| `px2_twin/web/3d/ws_v/a/acc_check.js` | steps past a tagged part | back to sample 100, unchanged | acceptance |
| `tests/test_fe_cam.py::test_fe_fields_manifest_and_mirror_files` | fe_key from FE-CAM's `results.json`; not-converged "z=0 R11 hub step" | fe_key from FE-1212's `cam_twin_fields.json`, no accuracy tag, "trial 13" in the source; not-converged "edge 211" | the pre-edit cam's solves and its hub-step corner (R0.5 on your cam) |
| `px2_twin/effort/test_effort.py::test_cad_a_r02_cam_roots` → `test_cam_roots_on_the_edited_cam` | CAD-A R0.2 figures 410 / 1.23, 388 / 1.30, 518 / 0.97 | 340 / 1.48, 312 / 1.61, 430 / 1.17 on the same hand-check loads, plus the FE spot values | rows re-derived on the edited cam |
| `px2_twin/effort/test_effort.py::test_utilisation_governing_and_reference_rows` | cams u 517.7/503 at dry fire EA 300 | 429.9/503 | same |
| `tests/test_twin_consistency.py::test_bc_cam_rows_as_drawn_are_cad_a_r02_figures` → `..._the_edited_cam_figures` | 410/1.23, 388/1.30, 1.87/1.96, 3.09/3.10, 518/0.97 | 340/1.48, 312/1.61, 2.25/2.43, 3.72/3.86, 430/1.17 | same |
| `px2_twin/sims/bolt/test_sim.py::test_plugin_frozen` | the two WARN statuses | the two ids absent; the old-CAD numbers still asserted | checks removed |
| `tests/test_targets.py`, `tests/test_gabriel_limits.py` | "OPEN INTERFERENCE" in the lever note | "CAD-GAB3" in it, "OPEN INTERFERENCE" not | stale note |
| `px2_twin/twin/test_twinchk.py::test_item1_bolt_floor_reads_the_simulated_shot` | value = shot_dynamics KE, simulated; BAL-02 row listed | value = 0.74 x E_shot, assumed; the three bases in the note; BAL-02 row not listed | one floor check |
| `px2_twin/web/3d/ws_v/a/a.js` self-test id list | `preset-3d` | removed | Preset list removed |

## Decisions
1. **No new FE solve: FE-1212's trial-13 solves registered.** Your LeftCam = trial 13 (FE-1212 session 16: same solid,
   OCC volume 6240.43 mm³). The two-density evidence is FE-1212's on that STEP: pass 0 → pass 1 (R4.5 window corner
   334.1 → 338.8 MPa, +1.4 %; H1 root 332.7 → 334.3, +0.5 %), FE-AUTOREF's adaptive loop 332.2 MPa at the H1 root
   (-0.6 %, audited), and the submodel A → B 352.2 → 352.9 at the floor-end corner. Re-solving on Winder would have
   repeated the same cases. Alternative: FE-AUTOREF's adaptive mesh for the shot; rejected because the latched and dry
   fire cases exist only on FE-1212's meshes (Decision 69 of FE-1212: one mesh for shot and latched).
2. **Entries replaced in `manifest.d/FE-CAM.json`, not a new `manifest.d/TWIN-REVIEW-FIX.json`.** `export-all` refuses
   a part/case registered twice, and `tests/test_fe_cam.py` reads the cam entries from FE-CAM.json. Script:
   `docs/twin_review/register_cam.py` (dry run maps into scratch; `--apply`). The old rigid shift (`translate_B`) is
   kept: without it 0 FE nodes coincide with twin vertices; with it 273-748 do.
3. **Edge 211 marked not converged with four r 0.3 mm balls along it**, not one 1 mm ball: one large ball would also
   hide the floor-end corner, the converged worst spot (0.40 mm away). Values 271 → 287.5 → 443.9 MPa (h 0.108 → 0.075
   → 0.031 mm), then 371.6 / 351.3 (FE-AUTOREF, unresolved at h_min).
4. **One floor check: `bolt_energy_floor_target` on SHOT-FLEX's audited best-estimate efficiency** (0.74 at 154 gr,
   band 0.66-0.80) times the build's energy for the shot. The idealised shot (the bolt speed shown) and the North
   Star's 65 % (`shot_energy_bolt_floor`, BAL-02) are named in its note; the BAL-02 row is still computed (its sim and
   tests unchanged) but no longer listed (`px2_twin/core/engine.py`). Alternatives: keep the 65 % row (a pre-simulation
   assumption, not the best estimate) or keep the idealised row (the upper estimate). The floor stays 11 J; WARN, never
   FAIL, as before. The efficiency band is SHOT-FLEX's for 154 gr on p2_sized; it is applied to each build's own energy
   for the shot.
5. **The ≈ note is text, no number computed in the page** (the page's rule: display arithmetic only). It shows the
   shot's own efficiency, the audited band and the floor check's value from the answer.
6. **The over-travel stretch uses its own scalar names** (`draw_mm_overtravel`, `string_force_overtravel_N`,
   `carriage_hand_overtravel_N`, beside TWIN-GAB5's `limb_strain_overtravel_pct`), read by the curves only where the
   main field is absent. Putting them in the main fields would change the Effort peaks and the HUD, which TWIN-GAB5
   kept off on purpose.
7. **Bolt spring and guide-wall checks removed, not re-measured on the new CAD.** Both read the CAD-01 export (11-30);
   the spring is not in the CAD since BOLT-G (12-06) and BOLT-G's audited guide clears the string by +0.29 mm.
   Re-reading the 12-14 BoltGuide into the bolt sim is a sim change (idea below). The old numbers stay in the output.
8. **latch_convergence: comparison not changed.** See below.
9. **Trigger pull: PASS window 15-45 N** (was 5-45). The 15 N floor is in DESIGN_LOCK 3 (12-03 "trigger pull window
   15-45 N"; 12-14 "the 15 N floor stays"). FAIL limits unchanged (above 70 N or zero). The result is shown as it is.
10. **Duplicate colour switch: hidden by CSS on the main page only**, not deleted: Inspect's overlay checkboxes are the
   switches scripts and checks click (`overlays.js`), and the classic workstation still uses them.

## latch_convergence, with the unrounded numbers
CONV_DETAIL

## Trigger pull: why the twin differs from TRIG-HW
TRIG_DETAIL

## Tests run
TESTS
