No slider-plate stress rose: the plates re-solved with pin D moved stay where they were (OutPlateV2 cycle peak u 0.950 as before, rear stop 0.45 -> 0.42, MidPlate2 0.34 -> 0.33); OutPlateV2 and MidPlate2 are now final on px2_2026-12-20, MidPlateV2 stays TEMPORARY for CAD-RESYNC-1220, and the old BackerBar7075 (u 1.50) is superseded by the HSS flat.

# FE-PLATES-1219 handoff (session 1 2026-12-20 04:16-06:20, session 2 13:25-)

Pictures: `docs/cards/FE-PLATES-1219_backer.png` (the superseded bar, session 1).

## A rise in u first
- **None among the plate fields** (table below). Every u is equal or lower.
- **OutPlateV2 cycle peak stays above the 0.85 line**: u 0.950 (262.3 MPa against 276, 6061-T6), at the front slot's round
  rear end (-165.78, 11.02, 15.06), sample 94 latch/close (simulated, stations x solved loads, share 0.5 a bound). Same
  as 12-17 (0.950) and 12-12 (0.953). Not new, not caused by this change, reported plainly (MARGIN-SWEEP's line).
- **BackerBar7075 (superseded): old hand u 0.84 -> simulated u 1.50** (688.5 MPa at 600 N / secant 200, limit 460). The
  part was replaced by the bought HSS flat BackerFlatHSS2x4 (SEAR-BACKER); its numbers are SEAR-BACKER's and
  HSS-FATIGUE's. No backer field exported. Record kept below.

## Plate fields, old -> new (simulated, MPa; same loads, supports, material, allowable and mesh rule; pin D moved)
Twin figures are the exported governing peaks on px2_2026-12-20 (meta `governing_peak`); solver figures from the
fe_cache. Each solve ran tools/fe's two-density check at its own governing spot.

| field | old -> new peak (simulated) | u old -> new (allowable) | two-density / note | status |
|---|---|---|---|---|
| OutPlateV2 + mirror, rear stop E40 (FE-COCK), twin governing peak | 125.41 -> **114.85** (FE 117.47) | 0.454 -> **0.416** (276) | governing spot moved from the front-flank load-patch edge (12-17: 125.4; on the new mesh 108.7, mesh-dependent patch edge, pin D 44 mm away) to the lever bore (-228.89, 11.10, 7.12); masked study `08eb0464` there 117.5 / 119.5 / 123.6, **converged +3.3 %** | final, `24b75513765727be` (was `aa3c84f4`) |
| same field, masked rear-slot-flank ball | 146.09 -> 140.96 (131.7 / 133.0 / 141.0) | 0.53 -> 0.51 | +5.7 %, not converged, faceted GLB flank, masked as before; the governing finite peak stays FE-COCK's STEP 137.86 (converged) | ball values re-recorded |
| same field, boss corner beside the held stop hole (inside clamp_skip 2.5 mm) | 143.7 -> 138.5 | 0.52 -> 0.50 | the corner sits in the held zone in both solves; that is why it never governed (session 1's open question, answered) | |
| OutPlateV2 + mirror, moving cocking (FE-MOVE3), cycle peak through the stations | u 0.950 -> **0.950** (262.1 -> 262.3) | (276) | station study `9f3bf5e19c4024a4`: 150.33 -> 151.54 at the boss corner (+7.5 %, not converged; 12-17 +4.0 %), inside the clamp zone; in-house stations vs CalculiX -0.21 % (12-17: -0.34 %); rear stop through the stations 150.9 vs CalculiX 151.5 (-0.41 %, far field du 0.011) | final, stations `moving_outplate_v4` (was `384dd522`, v3); **TEMPORARY flag removed** |
| MidPlate2 #1/#2, latched 517 N mu 0.30 (FE-HANDLE), twin governing | 92.76 -> **90.85** | 0.336 -> **0.329** (276) | window-fillet ball (masked as before) 116.7 / 132.5 / 141.1, +6.1 % (was 110.6 / 130.4 / 139.4); nut-bore ball 133.8 / 128.8 / 132.8; round STEP fillet 108.99 stays the quoted value | final, `55f96d3ee3620c4a` (was `c9d8dfe1`) |
| MidPlateV2 + mirror, MID-BR pick (FE-MOVE) | study peak 135.78 (`37470a4b`, 12-17 plate) vs **122.51** on the 12-20 plate (`f6565c5271d598c8`) | 0.298 vs 0.269 (455) | same groove-edge singular corner (2.34, 6.20, 10.77): +10.1 % (12-17: +19.6 %), the value follows the mesh; 203 mm from the change | **exported TEMPORARY, owner CAD-RESYNC-1220**, field stays `37470a4b` (decision 8) |
| round pin D zone (4 mm of the axis), OutPlateV2 / MidPlate2 | 35.5 -> 28.8 / 47.4 -> 46.7 | <= 0.17 | the moved hole is in a low-stress zone | |

Geometry (session 1, read back): - `docs/fe/plates1219/geom1220.py` -> `docs/fe/inputs/fe_move3/SliderBody_OutPlateV2_1220.step`: volume 7 867.48 mm³
  = SolidWorks, every node within 0.025 mm of the twin, pin D cylinder R1.5 at (−210.5, 12.25).
- The 12-20 mesh carries the moved pin D in all six plates: a 52-vertex ring at the new axis and none at the old one.
- The 12-20 mesh has the backer slot in place of the stop-dowel hole in both MidPlateV2.
- `px2_twin.cad_stale`: no live derived file behind its CAD.

Export: `python -m tools.fe export-all` on px2_2026-12-20 (6 plate fields exported, 85 skipped unchanged), the MidPlateV2
pair re-exported alone with `force` for its new note (only that line changed after `export-bc`), `python -m tools.fe
export-bc`, `python -m tools.fe.mesh_edges` (overlay). Every self-check passed: OutPlateV2 rear stop 127 matching points
0.00 %, twin peak -2.2 % of FE within one element; moving OutPlateV2 88 points 0.00 %; MidPlate2 182 points 0.00 %.

Registration (`docs/fe/plates1219/register1220.py`): in place, in the files that held each entry (FE-COCK, FE-HANDLE,
FE-MOVE3, FE-MOVE); `data/fe_fields/manifest.d/FE-PLATES-1219.json` lists them (old -> new key) with no entry of its own
(decision 7). `fe_cock_results.json` / `fe_handle_results.json` record the 12-20 solves, the previous records kept under
`superseded_12_17` / `superseded_12_19`.

## Pinned values (run2/lock/5_test_edits.md, 12-13 "Yes, if shown")
One pin, regenerated by the register script that writes the note, quoted in commit a08dd13b:
- `tests/test_fe_cock.py::test_outplate_governing_peak_is_the_converged_rear_flank`: peak_note `12-17 plate
  (aa3c84f446506585)` + `125.4 MPa` -> `12-20 plate (24b75513765727be)` + `117.5 MPa`. Count 1; change -6.3 %; why: the
  re-solve on the 12-20 plate, the governing spot outside the masked flank and held zones moved to the lever bore.
No other pin moved: the MidPlateV2 pins (135.78 in test_fe_move, the dmesh counts, fe_key 37470a4b) stay because the
field stays (decision 8). No check, tolerance, distance rule or matching-point count touched.

## Temporary measures (owner CAD-RESYNC-1220)
Same flag, same scope as TWIN-MESH-1220 set them; owner and reason changed (coordinator 12-20 ~11:30 option B):
- `data/fe_fields/manifest.d/FE-MOVE.json` (SliderBody_MidPlateV2#1 + mirror): `allow_cad_mismatch`,
  `cad_mismatch_regions` (unchanged box [-212.5, 5.0, 10.0]..[-200.5, 8.0, 16.2]: pin D and slot), `cad_mismatch_note`
  and the accuracy-note prefix now read "TEMPORARY until CAD-RESYNC-1220 re-solves it on the saved slot". Exempts the
  display-mesh 0.1 mm corner check inside the box only.
- `tools/fe/twin.py:1522`: the display mesh for a flagged field with regions (comment names CAD-RESYNC-1220).
- `px2_twin/web/3d/test_view_mesh.py::_plates_on_earlier_cad` / `test_fe_mesh_counts_and_positions`: the MidPlateV2
  overlay position is reported, not asserted; the helper asserts flag, note and tag naming CAD-RESYNC-1220.
- `tests/test_fe_dmesh.py::test_export_all_dmesh_idempotent_and_v11_preserved`: flag, note and tag naming
  CAD-RESYNC-1220 asserted, `max_corner_outside_regions_mm <= 0.1`.
- Removed (owner FE-PLATES-1219): FE-MOVE3.json's flag on OutPlateV2 + mirror (allow_cad_mismatch, regions, note,
  accuracy prefix). OutPlateV2 / MidPlate2 stay in `KNOWN_GEOMETRY_DIFF` as before TWIN-MESH-1220 (FE-EXPORT's entries).

## Open: BackerBar7075 (superseded; owned by SEAR-MARGIN / SEAR-BACKER)
Recorded as superseded; no field exported. Model `docs/fe/plates1219/backer.py`, results `backer.json`.
Model `docs/fe/plates1219/backer.py` + `backer_geom.py`. CalculiX via tools/fe on Winder, contact, nonlinear, nothing
scaled. Geometry is the twin mesh set px2_2026-12-20 (CAD-RESYNC-1219's guard-PASS read):
- **Bar:** BackerBar7075#1, 8-sided, 9.375 mm², 14.8 mm long. It is moved across its 0.05 mm fit onto the two seat faces
  away from the block (`geom/geom.json`: seat gap 0.000 mm, block side 0.115 mm).
- **Plates:** both MidPlateV2, cut round the slot (box x −215..−193, z 6..20). Measured fact: the plate is only 2.0 mm
  thick there, at |y| 5.5..7.5, so the bar spans about 11 mm between the slot inner edges, not the hand's 9.35 mm.
- **Contact and supports:** frictionless contact bar to slot walls. The cut faces are held. One bar node is held in y
  (stabilizer, 0.3 % of the load).
- **Load:** the block force F along the lug-face normal −(0.766, 0, 0.643), spread over the bar's block-side faces where
  StopBlock98A sits (y −5.5..+2.6). SEAR-ASM put the block against the −y plate, so the load is off-centre. Equilibrium
  error is 1e-13 %.

| case (SEAR-CAD F) | hand (SEAR-CAD Part C) | 3D FE, bar mid-span peak (simulated) | limit | u | status |
|---|---|---|---|---|---|
| secant 200 MPa, 600 N shot, F 1140.9 N | 387.0 MPa, u 0.84 | **688.5 MPa** at B(−205.11, −0.47, 14.19), block-side corner; 688.1 / 688.5 / 688.5 over the passes, −0.0 % (h 0.12 -> 0.06 mm), converged, key `b4c8b03f2e2e6e25`, 161 740 nodes | 460 | **1.50** | solved |
| secant 200, 408 N, F 866.1 N | 293.8 MPa, u 0.79 | not solved yet (queued, key `aa6ec105ff326549`); a linear estimate is 523 MPa, u 1.41 | 369.8 | ~1.41 (estimate) | next session |
| Gent 111, 600 N, F 850.0 N | 288.3 MPa, u 0.63 | estimate 513 MPa, u 1.12 | 460 | ~1.12 (estimate) | next session |
| Gent 111, 408 N, F 645.2 N | 218.9 MPa, u 0.59 | estimate 389 MPa, u 1.05 | 369.8 | ~1.05 (estimate) | next session |

The estimates scale the 1140.9 N solve by F (assumed). The contact is closed from the start, so it is nearly linear, but
this has not been checked. The queued solves replace them.

**Why the FE is about 1.8 times the hand value.** Three causes, each shown by a hand check on the bar's real section
(not a rectangle):
1. The span is about 11 mm (slot inner edges at the 2 mm plate pocket), not 9.35.
2. The block load is off-centre (y −5.5..+2.6). M/F is 1.617 against 1.325.
3. The section is the 8-sided outline. Its extreme fibre is a corner 2.46 mm out, Z about 3.48 mm³ against 3.91, and it
   bends unsymmetrically (I_uv 6.05 against I 8.57 mm⁴).

On real supports the hand check gives 530 MPa (simply supported at the inner edges). The FE adds the twist from the
unsymmetric section.

**Slot edges** (same solve; sharp contact edges, not converged, reported only):
- Bar at the −y slot's inner edge: 1029 MPa, B(−203.39, −5.71, 10.74).
- −y MidPlateV2 slot edge: 1210 MPa, B(−206.82, −5.67, 11.69).
- +y slot edge: 912 MPa.

The −y plate takes the larger share (simply supported 0.63 F). At these loads the edges would bed in and yield locally.
That would lengthen the span a little, so it does not help the bar.

**What it means:** at the stiff end of the 98A band (secant 200 MPa) the bar would yield at a 600 N shot. At Gent 111 it
is above the 0.85 line at both shots (estimates). Nothing has been lowered. Fixing it means changing a CAD part (bar
section, a mid support, or material), which is a design choice on an approved part. Answered 12-20: the coordinator moved the finding to SEAR-MARGIN
(06:20) and the part was replaced by the HSS flat BackerFlatHSS2x4 (SEAR-BACKER, option B ~11:30).

## Tests (session 2, 12-20 ~14:30-15:00)
- `python -m pytest -q tests/test_fe_cock.py tests/test_fe_handle.py tests/test_fe_dmesh.py tools/fe/test_fe.py::test_twin_not_converged_masking_and_manifest_staleness`:
  34 passed. The staleness test the spec names passes.
- Targeted: `python -m pytest -q tests/test_line_endings.py tests/test_fe_move.py tools/fe/test_fe.py tests/test_fe_export.py px2_twin/web/3d/test_view_mesh.py::test_fe_mesh_counts_and_positions`:
  163 passed, 4 skipped, 1 failed. The failure is `tools/fe/test_fe.py::test_fe_field_demo_export` on
  `Sear/L2_latched_600N_mu030_4140.json` (0 coinciding points). That is the sear field TWIN-MESH-1220 held on
  px2_2026-12-17 (TEMPORARY, owner FE-SEAR-1219). Its files, its manifest entry and the test are byte-identical to main,
  so it fails there too. Not a plate field, not touched here; FE-SEAR-1219 owns it.

## Decisions
1. **Plate geometry from the 12-20 twin mesh and a STEP cut from the 12-20 assembly STEP**, not CAD-RESYNC's
   `*_frameB_2026-12-20.step` copies. The registered studies were built on the twin parts and on a STEP cut from the
   assembly. The frameB copies have a different box (z down to −18.1) and no MidPlateV2. Same method, current CAD.
2. **OutPlateV2's pin D support follows the hole.** The study holds the plate at its body holes, so leaving the hold at
   the old place would hold solid material. The alternative was dropping that hold, which would change the study.
3. **No sear-spring load on pin D.** Pin D was not loaded in any registered case. The new spring's reaction is a few N
   shared by six plates, against pin loads of 600-1000 N (assumed, hand). Negligible, and the pin D zone sits at
   29-47 MPa.
4. **The backer modelled with contact in the real slots, not as the hand's simply supported beam.** It is the only model
   that sees the 2 mm plate pocket, the off-centre block and the 8-sided section, and it gives the slot edges.
   Frictionless, so there is no end restraint (conservative). The alternative, a clamped bar, would hide the tilt the
   0.05 mm fit allows.
5. **The backer result is reported, not fixed.** The fix is a design change on Gabriel's approved part, which is
   SolidWorks work outside a needs_sw: false task. SEAR-CAD's sensitivity says a thicker bar eats block room: a 3.0 mm
   bar drops the soft-end ratio to 1.17, under 1.25.
6. **Export held back** (coordinator 12-20): fields go onto px2_2026-12-20 after TWIN-MESH-1220, never onto 12-17.
7. **Registered in place, recorded in FE-PLATES-1219.json.** A (part, load_case) can be registered only once
   (`manifest_entries` raises), and test_fe_cock / test_fe_handle read FE-COCK.json / FE-HANDLE.json and pin their part
   sets. Moving the entries would have meant editing those tests' file and part-set checks. In place is what LIMB-TWIN
   and FE-TEST-1219 did for the same fields. FE-PLATES-1219.json carries the list (old -> new keys), no entries.
8. **MidPlateV2 field kept on 37470a4b with the flag moved to CAD-RESYNC-1220**, not swapped for the 12-20 re-solve
   f6565c52. The coordinator's note asks for the same flag, same scope; the slot changes again in CAD-RESYNC-1220, which
   must re-solve this field anyway. Swapping now would move the MidPlateV2 corner pin (135.78 -> 122.51, a singular
   corner whose value follows the mesh), which the spec says no rule covers (needs_human), and would need MidPlateV2's
   local stations at about 4 GB, over the 3 GB rule. The 12-20 solve is recorded (note, table) and shows no rise.
9. **FE-MOVE3's slow-slide frames not re-run.** Pin D moved 20.9 mm from the governing spot; the stations reproduce
   CalculiX on the new mesh (-0.21 %, rear stop -0.41 %, far field du 0.011) and the cycle peak is unchanged (0.950).
   The 12-17 slow-slide notes stay in the accuracy note with a 12-20 line.
10. **No not_converged ball added for the OutPlateV2 station study's boss corner** (+7.5 %): it lies in the 2.5 mm held
    zone and the entry had none before; adding one would be a new exemption.
