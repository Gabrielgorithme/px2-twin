# KNOB-M6X20-CAD: both cable-knob screws are M6x20 countersunk in his CAD, 5.0 mm in the nut

## Result (session 1, 2026-12-22)
Status: ready.
Decided: a new part file `Fasteners/M6/M6x20 Countersunk.SLDPRT` replaces both M6x16 instances in `A. Handles.SLDASM`.
- **Read back from the saved file, after a SolidWorks restart:** both screws are 20.0 mm long, with 5.0 mm in the nut (2.4 mm
  with the M6x16) and the tip 1.4 mm below the nut. 0 rebuild errors, all 64 mates intact, nothing moved against the backup.
- **Whole knob slot, both sides, Load and Preload: nothing touches.** The added length stays 3.9 mm from the Tensioner,
  12.0 mm from the cable and 18.2 mm from the nearest carriage part (SafetyBolt).
- Two CAD files differ out of 303: the new screw and `A. Handles.SLDASM`. Backup:
  `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-22_TRIG-CHEEK-REJUDGE_run2.zip`. Hashes: `docs/cad/KNOB-M6X20/CHANGE_LOG.md`.
- SolidWorks crashed at 10:09, after the save. No file was damaged (hashes equal, then read back).
- **cad_sync does not pass yet:** the next CAD-RESYNC has to accept `M6x16 Countersunk` as removed (command below).
- **Left open in SolidWorks, unsaved:** PX2 and two scratch copies. I made no edit in them
  after the save. Auto mode blocked a script that closed all documents without saving, so closing them is left to Gabriel.
- Auditor, check first: `docs/cad/KNOB-M6X20/readback.json`, `clearance.json`.

## Numbers
z in frame B, mm. Both screws read the same.

| Quantity | M6x16 (before) | M6x20 (now) | Label | Source file |
|---|---|---|---|---|
| Screw length | 16.0 | 20.0 | CAD read | readback.json |
| Head top / tip z | 22.5 / 6.5 | 22.5 / 2.5 | CAD read | readback.json |
| Nut z | 3.9 to 8.9 | 3.9 to 8.9 | CAD read | readback.json |
| Thread in the nut | 2.4 | **5.0** | CAD read | readback.json |
| Tip past the nut's lower face | -2.6 (inside) | +1.4 | CAD read | readback.json |
| Overlap with the nut (thread drawn as plain cylinders) | 20.2 mm3 | 42.2 mm3 | CAD read | readback.json |
| Overlap with Tensioner, washer, knob | 0 | 0 | CAD read | readback.json |

Smallest gap with the knob anywhere in its slot, both sides, Load and Preload (`simulated`, CAD tessellation; guideline #19 is
0.2 mm between moving outlines):

| Part | Added length (z 2.5-6.5) | Whole shank | Nut |
|---|---|---|---|
| Tensioner (clamped, does not slide in use) | 3.9 | 0.05 nominal in its slot, as with the M6x16 | 1.5 (the washer) |
| Cable | 12.0 | 3.2, today's place only: the cable follows its knob | 9.6 |
| Carriage, nearest part (SafetyBolt) | 18.2 | 18.2 | 15.4 |
| Arm plates | 20.0 | 20.0 | 17.9 |
| Riser, limbs | over 20 | over 20 (limb 39.9 at today's place) | over 17.9 |

- **Carriage stroke:** the widest carriage or arm part at this height reaches |y| 21.7; the screw starts at |y| 34.6. That
  leaves 12.9 mm in plan wherever the carriage is. (One stray part is left out: see Decisions, last line.)
- **Limits of the check:** limbs and cables were checked in the CAD's Load and Preload positions, not at every step of the draw.
- **Strength:** nothing re-solved. The M6x16 rows (`docs/as_size/hand_checks.json`) do not use the length, and thread, head and
  grade are the same. Tightening for the M6x20 is in `docs/established/BOW-PAPER.md`.

## Decisions
- 2026-12-22 Decided: a new file named M6x20; alternative: lengthening `M6x16 Countersunk.SLDPRT` in place, which would leave
  a wrong name. The old file stays, unused.
- 2026-12-22 Decided: `PX2.SLDASM` not saved; it needs no change.
- 2026-12-22 Decided: `M6x20 Countersunk` added beside M6x16 in `data/cad_sim_deps.json` and in three name patterns of
  `px2_twin/effort/rows.json`, so the twin keeps the screw's stress rows after the next resync. No number changed.
- 2026-12-22 Seen, not touched: in Load, `BackerFlatHSS2x4-1` sits at y -94 to -109, far from the sear (y -5 to 5). It was
  there in the first positions read, before the edit. `A. Slider.SLDASM` was not saved here.

## Next steps
For the next CAD-RESYNC, after its read: `python -m tools.cad_sync accept "M6x16 Countersunk" "M6x20 Countersunk" --by <task>
--record <its record>`. On a trial reference the guard refuses only "M6x16 no longer in the CAD"; the M6x20 is recognised.
