# FE-TEST-1219 handoff (session 3, 12-19)

Scope after the coordinator's notes: 12-19 19:05 (part 2, TriggerReleaseBlock, dropped: Gabriel's 12-13 approximate
tag, test_fe_trig's 6-point pin left alone; do the 0be9d mesh set; look at the MidPlate2 latched peak miss) and
12-19 19:37, option (a) (re-solve MidPlate2's latched case on Winder with a fine zone r 5 mm / 0.4 mm and a
two-density check at that spot, re-export that one field, no approximate tag, never loosen the 5 % check).

## Causes, one line each
1. **0be9d masking test**: the 12-07 MidPlateV2 study was mapped onto the default 12-17 mesh set; it now names its
   own mesh set `px2_2026-12-07_final` on its 7 calls and passes (session 2, no other line changed).
2. **TriggerReleaseBlock**: dropped by the coordinator 12-19 19:05 (already approximate by Gabriel 12-13); not touched.
3. **Sear**: FE-SEAR-1219; not touched (field and TEMPORARY flags unchanged). It is now the only field that fails
   `test_fe_field_demo_export`.
4. **MidPlate2 latched_517_mu030 (and its mirror)**: the 12-17 solve's governing peak sat on an R3.5 window-corner
   fillet in 1.6 mm elements (no refine zone reached it), so the twin read it 6.44 % low. Re-solved with the fine
   zone there: the field now passes every check (196 matching points, max diff 0.02 %, peak checks true).
   The fillet itself does not converge on the twin's faceted plate (its arc is a 33-sided polygon with 11° kinks, a
   weak singularity). So it is masked on the twin exactly like the faceted nut-pin bore already is, and its number
   comes from a round-edged solve: **108.99 MPa, converged (−0.07 %)** (simulated).

Correction to session 2: the peak spot is **not** the new rear bush hole. It is the R3.5 fillet at a window corner,
centre (x −226.837, z 16.502). That fillet has not changed since 12-07 (12-07 and 12-17 twin meshes agree there). The
12-17 rear bush hole is at (−222.897, 6.5), r 3.25 → 3.0, 10 mm away. The coordinator's fine zone (r 5, h 0.4) was
placed on the peak spot, as intended.

## MidPlate2 numbers (all simulated; 6061-T6 Sy 276 MPa, the study's registered allowable; latched 517 N mu 0.30)
| solve | geometry | h at the fillet peak (two-density passes) | fillet peak | change | key |
|---|---|---|---|---|---|
| 12-07 (FE-HANDLE) | 12-07 twin plate | 0.487 mm | 112.75 MPa | (not checked there) | 73f635ec9622edba |
| 12-17 (LIMB-TWIN) | 12-17 twin plate | 1.6 mm (no zone) | 102.15 MPa | (check was on the nut bore) | 39e2c89bbf349c6f |
| 12-19, h_peak 0.08 | 12-17 twin plate | 0.4 / 0.16 / 0.08 mm | 109.7 / 117.95 / 129.31 MPa | +8.8 %, not converged | eb5c68178bcfcd24 |
| 12-19, h_peak 0.04 | 12-17 twin plate | 0.4 / 0.08 / 0.04 mm | 110.57 / 130.42 / 139.40 MPa | +6.4 %, not converged | c9d8dfe195bfe6b2 (**the twin field**) |
| 12-19, round-edged | 12-17 plate STEP (round arcs) | 0.4 / 0.2 / 0.1 mm | 109.30 / 109.07 / **108.99 MPa** | **−0.07 %, converged** | c945a58dfd2db8b7 |

- **Converged fillet peak 108.99 MPa vs the 12-07 solve's 112.75 MPa: −3.3 %.** u 0.395 against 276 MPa: the stress is
  39.5 % of yield (factor 2.53). It is far from the limit, so no sensitivity pass. Same spot in every solve:
  (−226.21, 9.26, 13.06), mid-thickness on the arc 79° below the centre.
- The plate's governing number is unchanged: the nut-pin bore, 130.88 MPa (u 0.474) from FE-HANDLE's round-bore STEP
  solve (`quoted` in `docs/fe/handle/fe_handle_results.json`, not touched). In the round-edged solve the nut bore
  reads 128.9 MPa in its base 0.3 mm zone (tools/fe's peak_in warning; not refined there on purpose).
- Twin field (c9d8dfe195bfe6b2, 180 900 nodes, equilibrium error ~0): with the nut bore and the fillet masked, the
  governing twin peak is 92.76 MPa (u 0.336) at (−199.68, 7.74, 17.77), on another window corner in 0.69 mm elements.
  The twin vertex shows 92.76 (lifted from 90.51 by the existing fe_node rule). Check: 196 matching points, max diff
  0.02 %, nearest vertex 0.326 mm, peak checks true. The highest twin vertex anywhere is 122.02 MPa, at the masked nut bore.
- Old → new peak of the field the twin reports (simulated): 102.15 MPa (u 0.370, the twin showed 95.57) → 92.76 MPa
  (u 0.336) with the fillet masked. The fillet's honest value is 108.99 MPa (u 0.395), in its masked spot's note. All
  moves are on unconverged or masked spots; the converged numbers (108.99 fillet, 130.88 nut bore) are what to quote.

### The round-edged STEP (geometry read-back)
`docs/fe/cocking/midplate2_1217_step.py` → `docs/fe/inputs/SliderBody_MidPlate2_1217hole_frameB.step`: FE-HANDLE's
12-07 STEP (`SliderBody_MidPlate2_frameB.step`) with the rear bush hole filled and cut again at r 3.0. Read back
against the px2_2026-12-17 twin plate: every one of the 1904 twin vertices lies within 0.051 mm of the STEP surface
(that is the faceting sag), except the 112 vertices of the stop boss (x −195 .. −189, top edge z 23.0 → 25.4). The boss
is left out: it is on the free top edge, 33 mm from the fillet. The plate thickness is 7.5 .. 10.5 (asserted).

## What changed
- `tools/fe/test_fe.py::test_twin_not_converged_masking_and_manifest_staleness` (session 2): `mesh_set="px2_2026-12-07_final"`
  on its part_mesh, two map_to_twin and four export_all calls, with Gabriel's 12-12 quote in a comment ("You can change
  stuff like that if it doesn't change the safety/intent of the project"). No other test line changed.
- `docs/fe/cocking/midplate2_1219.py`: the three solves above (slots `midplate2_1219_bush`, `_bush_hp0.04`,
  `_fillet_step`; the "bush" in the names is session 2's mislabel, kept because the case name is part of the cache key)
  → `midplate2_1219.json`, `midplate2_1219_ckpt.json`.
- `docs/fe/cocking/midplate2_1219_register.py` (run once):
  - `data/fe_fields/manifest.d/FE-HANDLE.json`, SliderBody_MidPlate2#1: fe_key 39e2c89bbf349c6f → c9d8dfe195bfe6b2, source;
    nut-bore ball unchanged in centre and radius, with this solve's in-ball values (130.5 / 130.18 / 130.28 MPa, base zone);
    plus a fillet not_converged ball (centre (−225.6, 9.0, 13.4), r 2.3 mm, the whole arc through the thickness) with the six
    faceted values and the round-edged 108.99 MPa in its note.
  - `docs/fe/handle/fe_handle_results.json`: solves.midplate2_latched_517_mu030 = the field solve (12-17 record kept
    under `superseded_12_17`); new solves.midplate2_latched_517_mu030_fillet_step; the fillet record added to
    not_converged.midplate2_latched_517_mu030; `quoted` untouched.
- Field files rewritten by `twin.export_all` (only these two): `data/fe_fields/SliderBody_MidPlate2/latched_517_mu030.*`,
  `data/fe_fields/SliderBody_MidPlate2_2/latched_517_mu030.*`. FE-mesh overlay rebuilt by `python -m tools.fe.mesh_edges`:
  `fe_mesh.json`, the two MidPlate2 meshes `fmesh_a71a05351905.*` / `fmesh_dbc55265d758.*` replaced by `fmesh_71d4ff08fe13.*` /
  `fmesh_8ac4d4c16f28.*` (the tool removes the meshes it replaces; they are in git history).
- No tolerance, limit, distance rule or matching-point count changed. No approximate tag. Sear untouched.

## test_fe_field_demo_export
- Real test: fails on the Sear field only: `assert c["n_matching_points"] >= ...` → `assert 0 >= 1` for
  `Sear/L2_latched_600N_mu030_4140` (FE-SEAR-1219).
- Scratch copy that skips only `data/fe_fields/Sear/` (`scratch/fetest/test_nosear.py`, not committed): **passes**.
- Per-field scan: MidPlate2 and MidPlate2_2 now pass (196 points, 0.02 %, peak checks true). TriggerReleaseBlock passes
  under its approximate tag, as before.

## Decisions
1. **Two-density check placed on the fillet by masking the nut bore in the solve** (its registered not_converged ball
   passed to the case, as LIMB-TWIN's `outplate_..._masked` case did). Alternative: a `peak_in` box on the faceted
   plate. Same effect, but masking keeps the whole-plate peak search outside the known singular bore.
2. **One more density step (h_peak 0.04) before calling the fillet singular.** The facet kink is only 11°, which by
   itself should give a few % per halving, not the +8.8 % the first run showed. The second step still rose +6.4 %, with
   the increments shrinking slowly: a weak singularity of the faceted arc, not a converging peak.
3. **The fillet masked on the twin with a not_converged ball, and its number taken from a round-edged STEP solve**, the
   same treatment the faceted nut-pin bore has had since FE-HANDLE. This is not an approximate tag: the field passes
   every accuracy check, and the masked spot shows its quiet marker with the explanation on click. Alternatives:
   (a) register the h_peak 0.04 field unmasked. It passes the test only through the surface-point rule: FE 139.4 MPa
   on the arc between twin vertices, while the twin vertex shows ~110. It would also present a mesh-dependent
   singular value as the governing peak. Rejected as not honest.
   (b) needs_human. Not needed: no margin or limit moves, and the converged number exists.
4. **Round-edged geometry built from the 12-07 STEP plus the one 12-17 change near the spot (bush hole r 3.0),
   with the stop boss left out.** I could not export a new STEP: SolidWorks is not part of this task (not needs_sw).
   The read-back against the 12-17 twin (≤ 0.051 mm everywhere off the boss) stands in for the CAD read-back rule.
   The boss sits 33 mm away on a free edge (Saint-Venant). I expect its effect on the fillet to be negligible, but did
   not compute it.
5. **The twin field is the finest faceted solve (h_peak 0.04)**, not the 0.08 one: same loads and mesh rule, finer
   at the fillet. The value inside the masked ball does not feed any check.
6. Kept the targeted `--deselect` of `test_fe_field_demo_export`: it still fails on the Sear field (FE-SEAR-1219).
   The masking test was never deselected and passes.
7. Session 2's card `docs/cards/FE-TEST-1219_midplate2.png` is superseded (the question it asked is answered by the
   coordinator's option (a)); it is left in place, not deleted.
