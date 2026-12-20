The new 2.5 mm BackerBar7075 is too weak. In 3D FE it reaches 688.5 MPa at the 600 N shot with the stiffest printed block, against a 460 MPa limit (u 1.50, simulated); the hand check had 387 (u 0.84). The plates' own fields hardly move with pin D, and their export waits for TWIN-MESH-1220.

# FE-PLATES-1219 handoff (session 1, 2026-12-20 04:16-06:20)

Picture: `docs/cards/FE-PLATES-1219_backer.png`.

## A rise in u first: BackerBar7075 (old hand u 0.84 -> new simulated u 1.50)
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
section, a mid support, or material), which is a design choice on an approved part: **question for Gabriel** (card in
the result block).

## Plate fields, old -> new (simulated, MPa; same loads, supports, material, allowable and mesh rule; pin D moved)
New geometry: twin mesh set px2_2026-12-20. For the moving OutPlateV2 study it is the STEP cut from
`PX2_2026-12-20.STEP` (SHA-256 `f69a7104…`, equal to the cad_sync record `2026-12-20_resync1219`).

Checks of that geometry:
- `docs/fe/plates1219/geom1220.py` -> `docs/fe/inputs/fe_move3/SliderBody_OutPlateV2_1220.step`: volume 7 867.48 mm³
  = SolidWorks, every node within 0.025 mm of the twin, pin D cylinder R1.5 at (−210.5, 12.25).
- The 12-20 mesh carries the moved pin D in all six plates: a 52-vertex ring at the new axis and none at the old one.
- The 12-20 mesh has the backer slot in place of the stop-dowel hole in both MidPlateV2.
- `px2_twin.cad_stale`: no live derived file behind its CAD.

**OutPlateV2 supports:** OutPlateV2's studies hold the plate at its rear body holes, and one of them is pin D. That hold
moves to the new hole: `BODY_HOLES_1220`, with the stop-dowel hole kept.

| field | old -> new peak (simulated) | u (allowable) | note |
|---|---|---|---|
| OutPlateV2 rear stop E40 (FE-COCK), solver peak in the registered flank ball | 146.09 -> **140.96** (+5.7 %, not converged, same ball as before) | 0.53 -> 0.51 (276) | key `24b75513765727be` (old `aa3c84f446506585`) |
| the same, flank ball masked | LIMB-TWIN's boss corner 143.7 (+8.8 %) -> **123.55**, converged +3.3 %, at the lever bore B(−228.89, 12.38, 7.12) | 0.52 -> 0.45 | key `08eb0464191e4d95`. Why the boss corner no longer governs is **not yet checked**: next session |
| at the registered governing spot B(−166.42, 12.5, 15.49) | 125.41 -> 108.7 (largest node within 1 mm; different meshes, so read this as "no rise", not as −13 %) | 0.45 -> 0.39 | |
| MidPlate2 latched 517 N μ 0.30 (FE-HANDLE), window-fillet peak (masked on the twin as before) | 139.4 -> **141.06** (+6.1 %, not converged, faceted fillet as before; the round STEP reference stays 108.99) | 0.51 (276) | key `55f96d3ee3620c4a` (old `c9d8dfe195bfe6b2`) |
| at its governing spot B(−199.68, 7.74, 17.77) | 92.76 -> 85.2 (same caveat) | 0.34 -> 0.31 | |
| round pin D (4 mm of the axis), OutPlateV2 / MidPlate2 | 35.5 -> 28.8 / 47.4 -> 46.7 | ≤ 0.17 | the moved hole is in a low-stress zone |
| MidPlateV2 pick case (moving field's study) | solve queued (key `f6565c5271d598c8`) | | next session |
| OutPlateV2 FE-MOVE3 station study | not started (key `9f3bf5e19c4024a4`) | | next session |
| MidPlateV2 backer-in-slot stop case | case written (`backer.plate_stop_case`), not solved | | next session, after the backer share is read |

Two-density checks: each solve above ran tools/fe's built-in check at its governing spot (lines in the table). The
not-converged spots are the same faceted spots that were already registered as not_converged.

Comparison file: `docs/fe/plates1219/compare.json`. Solver results: `plates1219.json` and `backer.json`.

## Not done: export (waiting for TWIN-MESH-1220)
The coordinator (12-20, spec note) said: export only on p2_sized's px2_2026-12-20 after TWIN-MESH-1220 has merged, never
onto 12-17. Nothing is mapped, `data/fe_fields/manifest.d/FE-PLATES-1219.json` is not written, no pin was touched, and no
test was edited.

## Next steps
1. Let the queued solves finish. The checkpoints make the scripts resume from the fe_cache and never relaunch a cached
   solve:
   - `python docs/fe/plates1219/plates1219.py midplateV2_station outplate_station`
   - `python docs/fe/plates1219/backer.py secant200_408 gent111_600 gent111_408 secant200_600_slot`
2. Plate stop case: take the −y slot's share from the backer contact reactions (or the 0.632 F simply supported bound),
   then solve `backer.plate_stop_case(F_plate)`.
3. Moving fields: re-run the station studies on the new keys (`docs/fe/fe_move/stations_midplate.py --move2` and
   `stations_outplate.py`, pointed at the new fe_keys). MidPlateV2's PARDISO ran at 3.85-4.2 GB in LIMB-TWIN, so run it
   alone.
4. After TWIN-MESH-1220 merges:
   - Write `manifest.d/FE-PLATES-1219.json` with the new keys.
   - Remove the four old entries: FE-COCK 0, FE-HANDLE 1, FE-MOVE 0, FE-MOVE3 0.
   - Keep each entry's not_converged balls and add the stop case.
   - Run `export-all`, then the pins under `run2/lock/5_test_edits.md` (12-13 scope).
   - Run `tools/fe/test_fe.py::test_twin_not_converged_masking_and_manifest_staleness`.
   - Remove any TEMPORARY flags TWIN-MESH-1220 lists for this task.
5. Explain the masked OutPlateV2 peak moving from the boss corner (143.7) to the lever bore (123.55).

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
