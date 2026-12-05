# CAD-GAB2C handoff: midarm pocket and strings subassembly (2026-12-05)

Change log with every number: `docs/cad/CAD-GAB2C.md`. Snapshot: `data/cad_snapshots/2026-12-05_CAD-GAB2C_midarm_strings.json`.
Backups: `OneDrive\PX2\_backups\PX2_backup_2026-12-05_CAD-GAB2C_run2.zip` (before any edit) and `..._run2_round2.zip`.
All geometry is `from CAD`. Clearances are `simulated` (a sweep of the CAD bodies). The stress is an `assumed` model on a
`simulated` load.

## For Gabriel

**Midarm pocket.** The midarm plates now have a pocket on their inner face where the trigger sits when the lever is fully
open (carriage at the rear stop). Before, the midarm ran through the trigger there. Now the closest approach over the
trigger's whole travel (rest to fully pulled, and the Safe position) is **0.53 mm**. It happens at the rear stop with the
trigger at rest. Each plate loses about 3 g, and the worst section goes from 54 to 102 MPa at the rear-stop load: a fifth
of the 7075 yield. The pocket is cut from the same face as the old recess, so it needs no new set-up: corners are R1.5 or
larger (Ø2 mill), with no undercut.

**One thing to watch at assembly:** the gap closes quickly if the carriage goes past its stop. It touches after about
0.28 mm of extra travel. Today's estimate of what can happen is about 0.2 mm: the iglidur nose crushing a little plus
machining tolerances. If you see or hear the midarm rub the trigger at full cock, the stop is long or the cushion has
crushed.

**Strings.** The six string and cable parts are now in their own subassembly, `A. Strings`, with a Load and a Preload
configuration. They behave as before: the Load strings show in Load, the Preload strings in Preload. The old greyed-out
virtual strings are gone from the assembly. They were never files, so nothing was deleted on disk. STR-MODEL regenerates
these parts in `Assemblies\A. Strings.SLDASM` (HOWTO updated).

## Functions table

| Function | Before | After |
|---|---|---|
| Midarm clear of the trigger, carriage at the rear stop | overlap (67 mm² per 1.25 mm band) | 0.525 mm minimum over trigger 0…20.51° and Safe |
| Midarm clear of the safety bolt, stop bolt, pins, plunger | – | > 9 mm |
| Midarm strength (shank, 645 N) | 53.9 MPa | 101.8 MPa, u 0.20 |
| Midarm eye, crank eye, Tilt/screw holes | unchanged | unchanged (pocket outside them; bore 5.1 wall unchanged) |
| Strings: Load set in Load, Preload set in Preload | 6 top-level parts | same 6 parts in A. Strings, same positions |
| PX2 rebuild | 0 errors | 0 errors, 0 mate errors in Load and Preload |

## Decisions

1. **Kept round 1's pocket design and fixed only what failed.** Round 1 drew the pocket as two regions sized for 0.5 mm.
   Its top line stopped at the plate edge, which left the edge in contact with the trigger at the rear stop (0.0).
   - Round 2 raised the top line to 12.1 from the eye centre, added an R1.5 corner, and grew the scallop arc R14 → R14.1
     (0.457 → 0.525).
   - Alternatives: redraw the pocket from scratch, or cut the plate's outline in Sketch1.
   - Why: each of those disturbs more of what is done. Sketch1 also drives the outer layer, which the trigger never reaches.
2. **Stated clearance 0.5 mm at the designed stop, not more.** Holding 0.5 mm to 0.3 mm past the stop would mean redrawing
   four arcs and removing the bridge between the two pocket regions, next to the worst section (s ≈ 90–105 mm).
   - The carriage reaches contact only 0.28 mm past the stop. The assumed reachable over-travel is about 0.2 mm:
     - iglidur W300 nose crush about 0.06 mm at 60 MPa;
     - ±0.05 each on the slot end, the slider and the pocket.
   - Alternative: 0.5 mm to 0.3 mm past the stop, which costs more midarm section.
   - Carriage travel now belongs to CAD-CARW, so the 0.28 mm margin is handed to it.
3. **Pocket as a separate feature, not a Sketch1 edit.** It is a pocket at another depth (5.5 of 6.45, the 0.96
   Boss-Extrude2 layer stays as the floor), a separate machining operation (DESIGN_LOCK §6). The inner face already had
   a recess under the outer layer, so the plate's set-up count is unchanged.
4. **Strings: kept round 1's A. Strings subassembly.** The six parts span cams, nut and knobs, so no moving subassembly
   owns them. A fixed subassembly with the same two configurations keeps the Load/Preload behaviour with no new mate.
   - Alternatives: put each string in A. Cam / MirrorA. Cam. That would split a cord between two assemblies, because a
     cable runs knob to cam.
   - Or leave them at the top level, which the spec rules out.
5. **PX2 not re-saved in round 2.** Round 1 saved it with A. Strings. Round 2 changed only the two midarm parts, which PX2
   picks up on open. A configuration switch re-solves the left A. Cam in Preload by 3.1° in memory: a known
   under-definition (CAD-GND), not this task's.
6. **No STEP export:** the midarm plates have no STEP in `OneDrive\PX2\STEP`.

## Not done here, for later

- The twin's `midarm_shank` and `midarm_rear_eye_bearing` rows (docs/twin/hand_rows.py) still read the pre-pocket outline
  from `2026-11-30_trigger_zone_envelope.json`. With the pocket, the worst station is 105.05 mm and σ is 101.8 MPa at 645 N.
- The left A. Cam is still under-defined in Preload.
