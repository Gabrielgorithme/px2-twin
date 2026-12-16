# PINS-SIMPLE change log (2026-12-15)

Backup checked before the first save: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-15_PINS-SIMPLE_run2.zip`
(225 files, `testzip` clean; every file saved below was in it with the live size). Free commit before the saves:
23.1 GB (`mem_guard --once`). Every part: `quiet()` edit of the existing sketch dimension (no new feature),
`part_check` clean, `inventory_diff` read, `save_verified` 0 errors / 0 warnings, STEP after the last save.

| File | Edit | Volume mm³ (before → after) | inventory_diff |
|---|---|---|---|
| `Components/StopPin2x24.SLDPRT` | Sketch1 D2 12 → 12.5, D3 12 → 12.5, D6 23.6 → 24.6: Ø2 x 25 as bought, 0.2 chamfers kept, centred on the part origin (ends B y ±12.5) | 75.164 → 78.305 | clean |
| `Components/TriggerBlockDowel.SLDPRT` | Dowel D1 9.3 → 9.2 (mid-plane): Ø1.0 music-wire pin. Material left as Alloy Steel (same density as C85 wire) | 7.304 → 7.226 | clean |
| `Components/BoltHoldArm.SLDPRT` | Sketch_Profile D3 pivot hole Ø2.0 → Ø2.1 (12-15), **back to Ø2.0 on 12-16** (round 2, Decision 3) | 636.601 → 635.635 → 636.601 | 12-16: `concave R1.050 faces 1 -> 0` (the R1.000 hole is back, the file is as before PINS-SIMPLE) |
| `Components/BoltHoldBracket.SLDPRT` | Sketch_EarHoles D3 pivot hole Ø2.0 → Ø1.6 (M2 tap drill; "tap M2" is a drawing note, as on the arm's `Cut-M2TapHole`) | 1220.054 → 1222.882 | `concave R1.000 faces 2 -> 1`: the ear pivot hole is now R0.8 (intended); the Ø2 stop hole stays |
| `Fasteners/M2/M2x10.SLDPRT` (new) | Copy of M2x8 (`SaveAs` copy, M2x8 untouched), Sketch1 D2 8 → 10, Alloy Steel | 53.085 | new |
| `Assemblies/A. Handles.SLDASM` | M2x10-1 added: `Concentric_M2_Piv` (shank to ear hole), `Distance_M2Head_Arm` 0.2 (head to the arm's outer face, as the e-clip was), `Concentric_Arm_M2` (arm hole to shank). `2x10 Dowel-1` (pivot) and `DIN6799_EClip_2mm-1` deleted from the assembly (files kept) with their mates | - | 64 mates, 0 errors |
| `Assemblies/PX2.SLDASM` | saved after the rebuild (no edit of its own) | - | - |

flat_mill_check BoltHoldArm "all": best axis y, 0 FAIL (1 INFO, the Ø1.6 tap hole), as CAD-E.

## Checks (PX2, frame B)

- What's Wrong: nothing (PX2 Load). `nothing_moved` against the pre-edit snapshot of all 261 instances, Load and
  Preload: only the two deleted components are reported (gone). A. Handles: the same.
- Interference (Load and Preload, coincident faces not counted), lines touching the changed parts:
  - new: `BoltHoldBracket-1` / `M2x10-1` 2.8274 mm³ = π(1² − 0.8²)·2.5, the screw in its tap-drill hole (modelled thread);
  - pre-existing, not this task: `BoltHoldArm-1` / `M2x4 SetScrew-1` 3.2191 (CAD-E), `Bolt_B250-1` / `BoltHoldArm-1`
    1.2781 (Load only; the arm did not move); `BoltHoldBracket-1` / `2x10 Dowel-2` 0.0000.
  - nothing for `StopPin2x24-3` or `TriggerBlockDowel-1`.
- Screw M2x10-1 spans B y −8.35 … +3.65 (head +1.65 … +3.65, 0.8 mm past the ear's outer face). Minimum distances:
  Bolt_B250 23.68, BoltGuide 34.25, BoltHoldSpring 0.46, stop pin 2x10 Dowel-2 0.91, M2x4 set screw 0.97,
  Tensioner 10.5 mm.
- Arm rocking on the thread crests (12-15, superseded): the ±0.045 rad check below understated the Ø2.1 hole's rock,
  which is ±c/L = ±0.081 rad each way (worst). Round 2 (12-16) went back to the Ø2.0 H7 hole and checked its worst
  rock instead.
- **12-16, Ø2.0 H7 arm hole, worst rock ±0.0413 rad** (0.124 / 3.0): BoltHoldArm turned ±0.0413 rad about z and about
  x through the bore centre B(−206.0, −0.05, 35.5), PX2 Load, transform restored to 2.2e-16 (nothing saved):
  - pad's flat bottom line (R3 pad, flat y −1.35 … +1.25 at rest, bolt axis y 0): about z y −3.139 … −0.542 and
    +0.442 … +3.039, so the crown is at most 0.542 past the flat's end: contact on the R0.2 edge 11.6° off the top
    (hand 11.8°, 17.3° if the bolt also sits 0.25 the other way in its nut groove);
  - about x: pad low point 27.709 → 27.662 (tang top 27.559: gap 0.150 → 0.103, still passes);
  - `ClosestDistance` to the 27 neighbours: stop pin 2x10 Dowel-2 0.639 (0.700 at rest), BoltFletch 2.121, bracket
    3.295, BoltGuide 4.284, MidPlateV2 4.722, string 6.494 mm; zero only for the screw (bearing), the M2x4 set screw,
    the spring and the bolt (designed, also zero at rest);
  - interference at rest with the Ø2.0 hole: M2x10 none (Ø2.0 on the Ø2.0 modelled shank, coincident), set screw
    3.2191 and bolt 1.2781 (pre-existing, CAD-E / BOLT-G), bracket, spring, stop pin none.
  - Saved: `BoltHoldArm.SLDPRT` only (`save_verified` 0/0) and its STEP. The assemblies were not saved: an
    `EditRebuild3` of PX2 moved `A. Slider-1/SearNeedle-1` 0.70 mm and spun the free M4x30 screws (not this task),
    so the documents were closed without saving; the arm's mates do not depend on the hole size.
  Backup checked before the save: `_backups/PX2_backup_2026-12-16_PINS-SIMPLE_run2_round2.zip` (226 files, `testzip`
  clean, BoltHoldArm / BoltHoldBracket / M2x10 / A. Handles / PX2 at their live sizes). Free commit 20.7 GB.
- Lever sweep vs pin C (25 long): A. Arm-1 turned about its pivot B(−229.887, 6.0), −135 … +135° from stow in 15°
  steps (the real travel α 7 → 139.7° is the + side): PlateArm / PlateArm_ M ≥ 9.71 mm from the pin over the whole
  real travel. Only an impossible −60 … −105° (lever up through the bow) brings the crank plates over the pin end, at
  the 0.1 mm plate-face gap. Transform restored to 2.8e-17. Other neighbours of the pin: Tensioner 1.40, handles 4.72,
  DetentWire 2.96, trigger halves 2.20; SearSpring 0.016 (leg S2 under pin C by design, mid-span).

STEP (after the last save): `OneDrive/PX2/STEP/` StopPin2x24, TriggerBlockDowel (new file), BoltHoldArm,
BoltHoldBracket.

Twin re-read: `python -m tools.cad_sync cosmetic --tag pinssimple --no-mesh --no-step` (read-only: 174 CAD files
identical before and after, rebuild OK, 119 parts). Accepted: `python -m tools.cad_sync accept StopPin2x24
TriggerBlockDowel BoltHoldArm M2x10 --by PINS-SIMPLE --record data/cad_sync/records/2026-12-15_pinssimple.json`.
The guard's other refusals (LeftCam, plates, Tensioner, Sear, STOPS-CAD's new parts) belong to BOW-CAD, PLATE-FIX and
STOPS-CAD and were left for them; the mesh set is not rebuilt.
