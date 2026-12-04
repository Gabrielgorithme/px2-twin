# TIP-PIN change log: limb tip cross pin (one 3 × 10 dowel per tip) — 2026-12-04

Backup before the first edit (made by the orchestrator): `OneDrive\PX2\_backups\PX2_backup_2026-12-04_TIP-PIN_run2.zip`
(18:16). Snapshot: `data/cad_snapshots/2026-12-04_TIP-PIN_tip_pin.json`. Sizing and decisions: `docs/handoffs/TIP-PIN.md`.
Every value is `from CAD` (SolidWorks 33.5, nominal, read back after saving). No file was renamed or deleted. Each
part was saved right after its feature rebuilt with zero errors. Every sketch created or edited is fully defined.

Part frame of LimbClamp (CAD-B, AS-SIZE-FE): x along the limb (slot floor x 3, exit face x 20, a = −x in Default),
y across the slot (slot ±2.55; tension wall −2.55…−5.55, compression wall 2.55…4.55), z along the limb width (limb −15…15).

## Per part

| Part | Feature | Change |
|---|---|---|
| LimbClamp | **Sketch3** (the existing through-hole sketch of the two M4 holes, Cut-Extrude2 through all along y) | **added a Ø3.0 circle** (`D4@Sketch3` 3.0) at x 10, z 0: centre vertically aligned with the end of construction `Line1` (the sketch's x 10 symmetry line between the M4 holes, also the axle's a) and horizontally aligned with the origin (z 0 = slot and limb width centre). Fully defined. It cuts both walls, nothing else (no material at z 0 outside the walls). Volume Default **4509.193 → 4473.850** (−35.343 = π·1.5²·5.0), Lower 4473.925 |
| same | configurations | x 10 is the part's mid-length, so the one hole is at a −10 in **Default** (slot floor x 3) and in **Lower** (slot floor x 17): 7.0 from the limb's end face in both |
| MirrorLimbClamp, `SDSliderTest\MirrorLimbClamp1` | derived | follow (4473.782; Lower 4473.786), zero errors, saved |
| 25mm Limb | **TipPinHoleSketch** + **TipPinHole** (new, cut through all) | Ø3.2 hole across the thickness, on the tip flat: centre **7.0 from the end-face edge** (`D1`), **12.5 from the flat's long edge = width centre** (`D2`), Ø **3.2** (`D3`). A separate drilling operation (DESIGN_LOCK §6); the swept limb has no sketch it could live in. 41487.222 → 41447.010 (−40.212 = π·1.6²·5.0) |
| 25mm Limb Preload | same two features | same dimensions. 41487.850 → 41447.637 |
| **3x10 Dowel** (new file, `Fasteners\3mm\3x10 Dowel.SLDPRT`) | DowelSketch (Ø3.0 on the origin) + Dowel (extrude mid-plane 10.0) | ISO 8734 3 m6 × 10 hardened dowel. CAD material Alloy Steel like the project's other dowel parts (same density), Description property carries the hardened callout. 70.686 mm³, 0.544 g |

`inventory_diff` against the backup: clean for LimbClamp, 25mm Limb and 25mm Limb Preload (no fillet, chamfer or face
lost). `part_check`: zero errors, no under-defined sketch, in every configuration of every edited part.

## Assembly PX2

| Item | Change |
|---|---|
| 3x10 Dowel-1 … -4 | inserted at the top level, one per LimbClamp: -1 A. Cam-1/LimbClamp-1, -2 A. Cam-1/LimbClamp-2 (Lower), -3 MirrorA. Cam-3/MirrorLimbClamp-1, -4 MirrorA. Cam-3/MirrorLimbClamp1-3 (Lower) |
| Concentric25…28, Coincident19…22 | per pin: concentric to the clamp's Ø3 hole; its end face coincident with the clamp's tension-wall outer face (y −5.55). The pin spans y −5.55…4.45: flush on the tension side, 0.10 inside the 2.0 wall's face |
| Preload | the eight mates came in suppressed in Preload (PX2's configuration option for new mates); unsuppressed there, so the pins follow the clamps in both configurations |

The pins were put in PX2, not in A. Cam: an edit of A. Cam regenerates MirrorA. Cam through PX2's MirrorComponent1
(CAD-B: new mate set, renamed mirror screws).

**Pin vs limb hole** (axis distance; radial clearance 0.10): Load 0.083 (left) / 0.084 (right), Preload 0.050 / 0.053.
No interference. The offset is CAD-09's known 0.08–0.1 mm limb-to-slot seat offset, opposite in sign left and right,
so no single hole position in the limb part can null it. The real limb hole is drilled through the clamp (handoff §4).
Along the limb axis the pin and the limb hole coincide (end face 7.000 from the pin axis, read in the assembly).

**Nothing moved:** `snapshot_positions` in Load and Preload before the first edit and after the last save, 242
components each, tolerance 1e-7 m: **0 moved** in either configuration. (`snapshot_all` stops on PX2's non-IMate2 mate
features, as CAD-STR found; the four `MirrorA. Cam-3/MirrorM4x12-*` instances renumber at every rebuild, before and
after this task, and are matched by position.)

**Rebuild state:** PX2 What's Wrong = the MirrorA. Cam-3 warning only, present before the first edit (CAD-B's
over-defined Coincident20 / Distance4). PX2 saved with Load active.

## Machining (DESIGN_LOCK §6)

`flat_mill_check(LimbClamp, "all")`: the new hole is reported INFO only ("hole Ø3 along y"), the same class as the two
M4 holes it shares Sketch3 with: drilled along the wall normal, through both walls, in the set-up that drills the M4
holes. The FAILs listed (U-bottom R2.55, Fillet1, half-bore, EndWall stadium) are unchanged from the backup and covered
by the LimbClamp two-set-up exception. No internal profile corner was added.

## Not edited

- `SDSliderTest\Mirror25mm Limb.SLDPRT`: an unused mirror derived from 25mm Limb (references an old SliderPlatesAssembly
  plane, pre-existing status 4). It will show the hole when next rebuilt; not opened for edit, not saved.
- STEP exported after the last save: `STEP\LimbClamp.step` (replaces the CAD-B export), `STEP\25mm Limb.step`,
  `STEP\25mm Limb Preload.step`, `STEP\3x10 Dowel.step`.
