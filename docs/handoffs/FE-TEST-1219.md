# FE-TEST-1219 handoff (session 2, 12-19)

Scope after the coordinator's 12-19 19:05 note: part 2 (TriggerReleaseBlock) dropped (Gabriel's 12-13 approximate tag,
test_fe_trig's 6-point pin left alone); still do the 0be9d mesh set, and look at the MidPlate2 latched peak miss.

## Causes, one line each
1. **0be9d masking test**: the 12-07 MidPlateV2 study was mapped onto the default 12-17 mesh set; it now names its own
   mesh set `px2_2026-12-07_final` on its 7 calls and passes (no other line changed).
2. **TriggerReleaseBlock**: dropped by the coordinator 12-19 19:05 (already approximate by Gabriel 12-13); not touched.
3. **Sear**: FE-SEAR-1219, not touched (field and TEMPORARY flags unchanged).
4. **MidPlate2 `latched_517_mu030` (and its mirror `MidPlate2_2`)**: the 12-17 re-solve's governing peak sits at the
   bottom of the new rear bush hole (centre (-226.837, z 16.502), r 3.5 mm), which no refinement ball covers: 1.6 mm
   elements in the 3 mm plate. The peak node (102.15 MPa, simulated) is a mid-thickness node 1.026 mm from the nearest
   twin vertex, 26 um past the 1.0 mm carry rule, so the twin shows 95.57 MPa (-6.44 %, check 5 %). Not a mapping or
   export bug: only a re-solve with a fine zone on that hole fixes it honestly. **Parked** (coordinator: "If only a
   re-solve would fix it, park with the numbers"). Card: `docs/cards/FE-TEST-1219_midplate2.png`.

## What changed
- `tools/fe/test_fe.py::test_twin_not_converged_masking_and_manifest_staleness`: `mesh_set="px2_2026-12-07_final"`
  on `twin.part_mesh`, both `fe.map_to_twin` and the four `fe.export_all` calls, with the comment and Gabriel's 12-12
  quote: "You can change stuff like that if it doesn't change the safety/intent of the project". No assertion,
  tolerance or distance rule changed. Passes.
- Merged `run2/MAINRED-1219` (f0dbfbae) into this branch first, as the coordinator asked ("First bring in main"):
  it was queued to merge but not yet on main.
- No field file rewritten. No re-export, no solve.

## test_fe_field_demo_export without the Sear folder (scratch copy, not committed)
`scratch/nosear/test_nosear.py` = the unchanged test body with `"Sear"` added to the skipped folder names. It fails:
`assert c["peak_within_one_element"] and c["peak_value_within_5pct"]` -> `assert (True and False)`. A per-field scan
(same checks, all fields, `scratch/chk_fields.py`) lists exactly three failing fields:

| field | mesh set | failing check |
|---|---|---|
| Sear/L2_latched_600N_mu030_4140 | px2_2026-12-17 | 0 matching points (FE-SEAR-1219) |
| SliderBody_MidPlate2/latched_517_mu030 | px2_2026-12-17 | peak value -6.44 % (within one element: true) |
| SliderBody_MidPlate2_2/latched_517_mu030 | px2_2026-12-17 | same (mirror) |

So the acceptance line "fails on the Sear field only" is **not met** while the MidPlate2 field waits for a re-solve.

## MidPlate2 numbers (all simulated, fe_key 39e2c89bbf349c6f, 172 720 nodes)
- Governing peak (outside the not-converged nut-bore ball): 102.15 MPa at B (-226.505, 8.47, 13.032), element 1.604 mm.
  FE nodes through the wall at that spot: 102.15 / 101.56 / 100.28 MPa (y 8.47 / 8.97 / 9.47); on the twin-vertex
  column next to it 93.78 / 93.58 / 97.02.
- Twin: rim vertices 92.99 MPa (y 7.5, 1.026 mm) and 95.57 MPa (y 10.5, 2.057 mm, the reported twin peak), u 0.3463
  against 6061-T6 Sy 276 MPa: margin 65 %. Far from the limit even if a refined solve raises the peak by 10-20 %.
- The 12-07 solve (73f635ec, older plate) had its governing peak at the same corner region with 0.487 mm elements:
  112.75 MPa. The 12-17 value is 9.4 % lower, consistent with the coarser mesh at the new hole: the FE number itself
  is not converged there, not only the twin's sampling of it.
- `docs/fe/cocking/plates1217.py` says the 12-17 changes (rear bush hole x -226 .. -220) "lie away" from the bores, so
  `midplate2_case` was reused unchanged; its refine balls (nut, sear, trigger, lever, bolts) do not reach this hole
  (lever ball centre 7.8 mm away, r 3.5).

## Decisions
1. **Merged MAINRED-1219 into the branch** rather than waiting for main: the coordinator asked to bring it in first;
   it was approved and queued. Its fix only runs for fields with a display mesh; MidPlate2 has `display_mesh: false`
   (FE-COCK decision 12), so it does not change this field (by code: the new branch needs `dm is not None`, `tools/fe/twin.py` map_to_twin).
2. **Parked MidPlate2, no code change.** Alternatives: widen the 1.0 mm carry rule (a distance rule, forbidden and it
   would hide an unconverged FE value); give the field a display mesh so MAINRED's fallback runs (changes FE-COCK's
   self-test-budget decision, and the peak node is still unconverged); re-solve with a refine ball on the rear bush
   hole (the honest fix, reserved by the coordinator's note). Recommended re-solve: `midplate2_case_1217` plus
   `dict(at=[-226.837, 9.0, 16.502], r=5.0, h=0.4)` and a `peak_in` / two-density check reaching that hole, then
   `export_all` of the one manifest entry.
3. Kept the original targeted `--deselect` of `test_fe_field_demo_export` (it still fails on Sear and MidPlate2); the
   masking test was never deselected in the targeted list and now passes.

## Question for Gabriel
Re-solve MidPlate2's latched case with a fine mesh zone on the new rear bush hole (one Winder solve),
or tag that one field "approximate" until then? Picture: `docs/cards/FE-TEST-1219_midplate2.png`.
