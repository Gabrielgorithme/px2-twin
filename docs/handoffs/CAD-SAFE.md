# CAD-SAFE handoff: the manual safety through the trigger's front arm, drawn (2026-12-04)

Status: **ready**. Frame B (mm, deg). Change log: `docs/cad/CAD-SAFE.md`. Snapshot:
`data/cad_snapshots/2026-12-04_CAD-SAFE_safety.json`.

**Labels.** Volumes, positions, interference and angles are design values read from CAD. The break angle, tolerances
and push force are SAFE-NEW's (`simulated` / `assumed`). Nothing measured.

## What was done
- **Plates.** OutPlateV2, MidPlate2 and MidPlateV2 (mirrors follow) each get a Ø4 hole at B(−209.4967, 4.50).
- **+y OutPlateV2 and its mirror.**
  - Detent anchor Ø0.9 at B(−197.50, 5.60).
  - Groove 1.6 × 0.9 deep, with R0.8 ends, running to B(−209.50, 6.57).
- **TriggerLeft.**
  - Tooth: the front-arm top sits 1.70 above the pivot, with R1.1 blends.
  - Keyhole: pocket R2.08 from −14.81 to −13.11°, slot 3.00 to +9.39°, open through the tooth top, R0.3 waist.
- **TriggerRight** (derived): the tooth and the slot only.
- **New parts:**
  - SafetyBolt: Ø4 × 32.0, 2.40 g.
  - SafetyDetentWire: Ø0.8.
- **Mates:** both new parts are mated in A. Slider (concentric plus distance; three plane distances). The bolt is in Fire, its +y end at y 17.50.
- **Not touched:** NutV2 (hash checked), the stop bolt (byte-identical), the trigger stops and the latch contacts.
- **Results:**
  - Zero rebuild errors in every edited part and in A. Slider. PX2 shows only MirrorA. Cam-3's warning, which was there before.
  - Every sketch fully defined.
  - Nothing moved in Load or Preload.
  - STEP exported after the last save.

## Checks against the acceptance

| Item | Result (CAD) | Target |
|---|---|---|
| Lever, α 7.0 → 139.7°, against the bolt (Fire and Safe) and the wire | 0 interference over 17 poses. At stow the bolt clears when moved 5.0 down and touches at 5.5 | clear (SAFE-NEW 5.03) |
| Trigger in Fire, −1.6 → 22.3° | bolt and wire never touched. Other contacts as in CAD-D5 | clean apart from designed contacts |
| Safe stop | **1.074°** | SAFE-NEW 1.034° (decision 4) |
| Margin to the break, worst case (SAFE-NEW tolerances shifted by +0.040°) | **0.85°** | TRIG-HW's old safety ≥ 0.64° |
| Safe engages at rest | −1.6, −0.22, 0, +0.10° | bench window −0.22 … +0.10 |
| Safe refused with the trigger at 2 … 22.09° (also checked at 1.2 and 1.5) | the shoulder meets the jaws after 0.5–0.75 of the 3.0 push | cannot be engaged |
| Sear and nut sweeps against the new parts | no contact. Sear vs TriggerLeft is identical to the pre-edit part | clean |
| New internal corners, lying flat | tooth R1.1, keyhole R2.08 / R1.5, groove ends R0.8 (Ø1.6, strict class). No new FAIL | ≥ R1.1, R0.6 strict |
| Volume change (mm³) | OutPlateV2 −43.81 (and mirror), MidPlate2 −37.70, MidPlateV2 −25.13 (and mirror), TriggerLeft −52.90, TriggerRight −28.58 | from CAD |

## Decisions

1. **Plate hole dimensioned from the plate origin, inside each plate's existing through-cut sketch.**
   - The dimensions are 4.5 / 26.39 from the plate origin. The trigger pivot hole sits at a round (−6, 20) from that origin, so these equal exactly 1.500 below and 6.390 ahead of the pivot hole.
   - Alternative: a dimension to the pivot hole's edge in another feature. That makes a cross-feature reference that breaks if the pivot sketch is redrawn.
   - Why: it is the same choice CAD-D5 made for the bush hole (its decision 8, audited). A plain hole in the existing cut, not a new feature (lock §6: the same reaming pass).
2. **Detent anchor through instead of 2.0 deep.**
   - The +y outer plate is 2.0 thick, so SAFE-NEW's "Ø0.9 × 2.0 deep" is a through hole. Drawn as Through All, which is easier to drill.
   - Alternative: blind 2.0. It is the same hole with a knife-edge floor.
3. **Tooth drawn by editing Sketch1; Fillet1 deleted.**
   - The raised top (1.70 above the pivot, parallel to the old flat) runs through an R1.1 blend straight into the R5 horn arc.
   - So the horn's short wall, and its R0.25 top-edge fillet (Fillet1), no longer exist. Fillet1 had no edge left and was deleted, not left in error.
   - The old R1.05 corner blends of the flat became the tooth's R1.1 blends.
   - Alternative: a separate boss feature for the tooth. Rejected: lock §6, "edit the original sketch".
4. **Safe stop at 1.074° kept (SAFE-NEW: 1.034°).**
   - SAFE-NEW's numeric model (`docs/safe_new/safe_new.py`, `option_a`) cut a sharp waist with polygonised arcs. Its own §4 list asks for R0.3 waist blends, which the CAD has.
   - The rounded waist meets the bolt 0.040° later, which is 0.005 mm at r 6.56.
   - The worst-case margin to the break goes from 0.893° to 0.85°, still well above TRIG-HW's 0.64°.
   - Alternative: shrink the blends or move the pocket cap to hit 1.034. Rejected: it chases a twentieth of the hole and feature tolerance (±0.05 each), for no function.
5. **Bolt mated Concentric + Distance, with its rotation about its own axis left free.** The bolt is axisymmetric; this is the same as CAD-D5's bolts. A third, angular mate would only add a solve. The wire is held by three plane distances, with no Parallel mate (lock §6 crash note).
6. **Files not re-saved after the round-2 checks.**
   - Round 2 made no edit. The dirty flags come from read-only rebuilds and from PX2's configuration switches. PX2's switches also renamed four MirrorA. Cam-3 mirrored screws, at identical transforms.
   - STEP was exported from that unchanged state, which is later than every save.
   - Same as CAD-D5 decision 20.
7. **The interference sweeps rotate body copies, not the components.** Every pose is taken without moving a mate or a transform, so nothing can be left displaced; checks run at 60 s or less each. The frame was checked against CAD-D5's numbers (0.0106 / 0.295 mm³).

## For the tasks after this one
- The bench sheet additions in SAFE-NEW §5 still apply. Check the Safe stop on the bench: at most 1.0 mm of finger travel at the groove (1.95° worst case × 29 mm).
- CAD-R: the plate FAILs listed in the change log were there before this task and are its to fix. The new groove's R0.8 ends are SAFE-NEW's strict class.
