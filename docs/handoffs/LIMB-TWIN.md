# LIMB-TWIN: cad_sync reference complete, FE-LIMB re-solved on the crown + TPU root; twin mesh switch blocked by the twin's limb-tip model

## Plain summary

- **Done: the cad_sync reference holds every part of the newest CAD read** (`data/cad_sync/records/2026-12-17_limbpath.json`,
  LIMB-PATH's read, copied there so it is "the newest read"). The guard now passes: 119 parts read, 119 in the reference.
  Each accepted part cites the task that changed it (table below). **NutV2: geometry confirmed unchanged.** The file
  `OneDrive\PX2\Components\NutV2.SLDPRT` has SHA-256 9614f194cbad90b3…, which is the frozen file named in DESIGN_LOCK.
  Its mass, volume, centre of mass and bores are identical in the read. Only its placement changed: SEAR-BUSH's
  Angle3 0.749 → 2.4793°, which the guard read as a 3.02e-2 rad rotation.
- **Done: FE-LIMB re-solved on the crown f_R300e + TPU pad root** at STR-REPOSE's poses (p2_sized, E37, take-up
  0.715 mm). The solve uses draw_force's own root model and elastica (`docs/fe/limb/fe_limb_crown.py`). All five states
  converged. Two-density change at most 0.0012 %. Full draw reproduces STR-REPOSE's pose exactly: axle
  (−65.305, 85.833), crown 742.4 N, pad 221.5 N per limb.
  - **Strain shown in the twin at full draw: 0.7366 %** (simulated: bending 0.729 % plus membrane). It was 0.7640 % on
    the 12-09 rigid clamp. That is u 0.957 against the 0.77 % limit, margin 1.045. The fields are exported on all four
    limbs.
- **Not done: the twin still shows the 12-14 limb mesh, so the temporary limb check stays.** I built the new mesh set
  (`cad_sync cosmetic`: guard PASS, frame check 0.0002 mm). It cannot be the twin's mesh yet, for two reasons:
  - **Limb tips.** The twin's limb model is the 11-29 snapshot's: rigid grip from s 182, axle 40 mm further.
    LIMB-PATH's CAD limb is held straight from s 212, with the axle 10 mm further (STR-REPOSE's TipGrip). The part map
    cannot place the cam / LimbClamp groups (residual 30 mm, or 240 mm with today's segment finder), so the cams would
    freeze in the twin.
  - **Sear.** The sear moved 0.73 mm (SEAR-BUSH), so it would not animate either.
  - The fix is a twin model change, which LIMB-PATH decision 9 placed outside its task: the twin's draw_force on the
    CAD tip grip and the crown + TPU root. It moves the twin's draw force by +1.4 % and stored energy by +1.9 %.
    **Question for Gabriel / the coordinator below.**
  - On today's 12-14 mesh, the raw limb distance is 5.07 mm against the new line (it was 5.95 against the rigid line).
    The re-centred check passes at 2.64 mm (3.5 mm bound unchanged).
- No CAD edit. No limit or bound changed.

## Question (picture: `docs/cards/LIMB-TWIN_tipgrip.png`)

![tip grip](../cards/LIMB-TWIN_tipgrip.png)

The twin's limb model holds the limb tip rigidly from 182 mm along the limb. The redrawn CAD limb is held from 212 mm
(the simulation LIMB-PATH drew it from). The twin cannot show the new limb until its limb model is updated to match.
That update changes every twin number slightly: draw force +1.4 %, energy +1.9 % (LIMB-PATH's table, simulated; every
limit still holds).

- (a) Update the twin's limb model now: the CAD tip grip and the crown + TPU root, for every build, in a task of its own
  or in this one. Then switch the twin to the new mesh and remove the temporary check. **Recommended.**
- (b) Keep the twin's rigid model and switch the mesh anyway, with the part-map tip check changed to accept the 30 mm
  grip difference. The limb would be drawn up to about 1.3 mm off the CAD near the clamp. This changes a check.
- (c) Leave it as delivered: the new crown + TPU strain colours on the 12-14 limb shape, temporary check kept.

## Decisions

1. **Each CAD change accepted against its own task's handoff, not against LIMB-PATH.** Sources: the subagent's search,
   with the masses and volumes checked against the guard's numbers. Removed parts (DetentWire, DIN6799_EClip_2mm,
   BoltSpring) leave the reference. `accept` now takes a part the read no longer holds. Six parts that share a registry
   entry with refused ones (StopPin2x24, StopDowel3x24, SearSpringSpacerA/B, NutStopSleeve, SearStopSleeve) were
   unchanged, so they were put back to their PINS-SIMPLE entries rather than relabelled.

   | Part(s) | Task (where) |
   |---|---|
   | DetentWire (removed), EccentricBush (D1 6.5 → 6.0), SafetyStopBolt (plain Ø4 × 24), TriggerLeft/Right (channel, keyhole), TriggerPlunger, TriggerSpring | TRIG-STOCK (handoff l.21-22, docs/cad/TRIG-STOCK.md l.11-19, 28); their placements SEAR-BUSH Angle4 / Angle15-16 |
   | Sear (+ STOPS-CAD +11.75 %), SearNeedle, SearRoller, SearRollerAxle, M2 Washer (new), TriggerReleaseBlock / TriggerBlockDowel placement | SEAR-BUSH (docs/cad/SEAR-BUSH.md l.21-26, 94-97) |
   | NutV2 placement only (file = frozen hash) | SEAR-BUSH Angle3 |
   | SearSpring (+2.575 mm), SliderBody_MidPlateV2 / mirror (stop holes, boss z 25.4) | STOPS-CAD (docs/cad/STOPS-CAD.md l.15, 26) + TRIG-STOCK bush hole |
   | SliderBody_MidPlate2, SliderBody_OutPlateV2 / mirror, PlateArm, PlateArm_ M (6061 → 7075) | PLATE-FIX (handoff l.38-44) |
   | LimbClampSpacer / mirror (PLA → POM), Tensioner (T6 wing, 55.56 g) | BOW-CAD (l.29, section 1, decision 6; DRY-FIX's FE margin 1.02 at C E40 stands as an upper bound by containment) |
   | 3x10 Dowel, M4x14 (cam re-pose) | LIMB-PATH decision 12; the A. Slider sear-nose dowel SEAR-BUSH l.95 |
   | DIN6799_EClip_2mm (removed), BoltSpring (suppressed) | PINS-SIMPLE (docs/cad/PINS-SIMPLE.md l.15), CAD-E (docs/cad/CAD-E.md l.23) |

   - The Tensioner's automatic recipe (TENS-ROOT2 FE on its own STEP, Winder) was not run. Alternative: run it here.
     Not done because BOW-CAD showed the CAD part contains DRY-FIX's FE outline, so its margins bound the stress.
2. **Guard fix: bore axes normalised in `_cyl_match`.** The record rounds axes to 5 decimals. The limb's tilted
   tip-pin axis (|d|² = 0.999992) failed the 1e-6 parallel test against itself, so the guard said "5 bores moved" on a
   limb identical to the reference.
3. **The crown + TPU states are captured from draw_force, not re-shot to a target pose.**
   - FE-LIMB fitted a rigid elastica to the sim's axle. Here, draw_force's own root model and end force are read during
     the solve (`_root_diag` wrapped, read-only). The free elastica is re-shot with draw_force's RK4: the axle lands on
     the sim's to 0.0 mm and the moment to 0.0 N mm.
   - Past brace (shot peak, dry fire) uses past_brace's definition: the brace of a longer primary string, found by
     secant to FE-LIMB's beta (−2.66009 / −5.66 mm), |error| ≤ 3.5e-9 mm.
   - Alternative: keep the 12-09 rigid past-brace fields. Rejected: they are a different root model, and the
     brace > shot-peak ordering would no longer hold (crown brace 0.166 % < rigid shot 0.178 %).
4. **The load-case ids keep their 12-09 names** (`latched_E35` …). They name the field files and LIMB-ROOT-TWIN's case
   map. The labels say E37 and crown + TPU. Alternative: rename them to `_E37`, which touches LIMB-ROOT-TWIN, its test
   and every field folder. Left as an idea.
5. **The twin field starts at s 0, as before; the root (s < 0) stays masked.** The twin draws LIMB-ROOT's 2D crown field
   there (s −58..30). The whole-limb profile, with the root segment and the peak, is kept as `field_full`. The pose line
   (`twin_pose_centreline`) now starts at the butt (`s0_mm` −58), because the drawn root is bent up to 1.72 mm off a
   straight extension. `tools/fe/beam.py` and the test take that origin.
6. **Test references changed (old → new) and why:**
   - `test_e40_strain_is_geometry_only`: before, strain equal to 1e-6 and stress ratio 40/35. Now, strain within 0.1 %
     and stress ratio 40/37 × the strain ratio. The TPU pad's force does not scale with E (measured here: 0.7366 vs
     0.7360 %), and E37 is the design case.
   - `test_shot_peak_pose…`: the band 0.175–0.182 % becomes 0.145–0.153 % (new value 0.1491 %). The beta tolerance
     1e-9 becomes 1e-6 mm, because the pose is now solved to that beta (3.5e-9 mm), not copied.
   - `test_fields_on_all_four_limbs`: before, "twin peak within 1 % (a vertex sits at the clamp section)". The peak now
     sits at the crown contact (s 15.4 / 22.0), between vertex rings of the 12-14 mesh. The test now requires twin ≤
     1.01 × beam, and either 1 % or the mapping's own one-element / 5 % check. Brace: 60.38 against 61.44 MPa
     (−1.7 %). The limb position check itself is unchanged (temporary form, 3.5 mm).
   - Flagged for the auditor.
7. **LIMB-ROOT-TWIN's beam stations are the free elastica's 61** (from `model.free_span_start_mm`, 22). The field now
   also holds the root segment's nodes. `twin_limb_root.json` was rebuilt; only its station list changed.
8. **The new mesh set was not committed or made the default** (question above). It is in `scratch/limb_twin/meshset_px2_2026-12-17/`
   and can be rebuilt with one command (Next steps).
9. **FE-LIMB's caveat re-worded, still temporary.** It now says the stress model is crown + TPU on the 12-14 limb shape.
   It goes when the twin shows LIMB-PATH's limb.

## Old → new (FE-LIMB twin limb fields; simulated, E35 rigid p2_pick 12-09 → E37 crown + TPU p2_sized)

| State (load case) | Old peak strain %, at s | New peak strain %, at s | New fibre stress MPa, u vs 0.77 % | Crown / pad N per limb |
|---|---|---|---|---|
| latched (`latched_E35`) | 0.7640 at 0 (clamp edge) | **0.7366** at 22.0 (crown) | 272.5, u 0.957 (margin 1.045) | 742.4 / 221.5 |
| latched E40 (`latched_E40`) | 0.7640 at 0, 305.6 MPa | 0.7360 at 22.0 | 294.4, u 0.956 | 787.6 / 222.0 |
| brace (`brace_E35`) | 0.1966 at 0 | 0.1661 at 15.4 | 61.4, u 0.216 | 330.8 / 186.4 |
| shot peak 154 gr (`shot_peak_154gr_E35`) | 0.1783 at 0 | 0.1491 at 15.4 | 55.2, u 0.194 | 314.3 / 185.5 |
| dry fire (`dry_fire_EA300_E35`) | 0.1576 at 0 | 0.1298 at 15.4 | 48.0, u 0.169 | 295.4 / 184.5 |
| dynamic membrane bound, shot 154 gr / dry fire 3789 N | 0.1927 / 0.1950 | 0.1627 / 0.1652 | u 0.211 / 0.215 | |

- **Two-density** (root elements halved and RK4 steps doubled): −0.0011 %, −0.00008 %, −0.0011 %, −0.0012 % change.
- **Rows elsewhere: none change.**
  - The 0.77 % rule is judged on draw_force's rigid-clamp strain: 0.749 % (LIMB-PATH table), unchanged.
  - The bench sheet, margins and CUT-READY do not read FE-LIMB's fields.
- **CalculiX check:** FE-LIMB's NLGEOM check is kept as the check of the shared free-span elastica (on the 12-09 rigid
  latched state, in `rigid_12_09`). The root segment's FE cross-check is LIMB-CROWN2's 2D FE with the TPU (−0.695 %
  compression face).

## Next steps (after the answer)

1. Option (a): put the twin's draw_force on `TipGrip` and the crown + TPU `RootOption` for the builds (STR-REPOSE's
   call, `docs/str_repose/solve.py run_pose`), or give the builds a snapshot with the CAD tip grip. Then:
   - fix `tools/twin_partmap.limb_tip_segment`: it needs edges of at least 10 mm, but the 17 mm tip straight is split by
     the pin hole;
   - rebuild the mesh: `python -m tools.cad_sync cosmetic --record data/cad_sync/records/2026-12-17_limbpath.json --date 2026-12-17`
     (the viewer check timed out once on a busy PC: rerun);
   - put all builds on `px2_2026-12-17` in `meshes/index.json`, then run `twin_cushions`, `checks.cam_outline`,
     `checks.slider_outlines`, `tools.fe.mesh_edges` and `export_all` as TWIN-MESH did;
   - put `test_fields_on_all_four_limbs` back to the raw line (`place_on_centreline` + `s0_mm`, 3.5 mm) and drop the
     accuracy block (`ACCURACY` in `docs/fe/limb/fe_limb.py`).
2. Sear part-map residual 0.73 mm on the new set (SEAR-BUSH's sear pose): the sear will not animate until the twin's
   latch geometry follows SEAR-BUSH.
3. Re-run the FE: `python docs/fe/limb/fe_limb_crown.py base e40 fine past_shot past_dry past_shot_fine past_dry_fine`
   (one process per case, about 4-15 min each), then `assemble`, `python docs/fe/limb/fe_limb.py register`,
   `python -m tools.fe.limb_root_twin`, and `export_all`.

## Files
- `docs/fe/limb/fe_limb_crown.py`: the crown + TPU solve and `assemble`. `docs/fe/limb/fe_limb_results.json`: states,
  `field_full`, `rigid_12_09`.
- `data/fe_fields/manifest.d/FE-LIMB.json` and `data/fe_fields/25mm_Limb*/`: re-registered and exported fields.
- `data/cad_sync/reference.json`, `data/cad_sync/records/2026-12-17_limbpath.json`, `tools/cad_sync.py`.
- `tools/fe/beam.py` (field origin), `tools/fe/limb_root_twin.py` and `data/fe_fields/limb_root/twin_limb_root.json`.
- `docs/limb_twin/plot_card.py` → `docs/cards/LIMB-TWIN_tipgrip.png`.
