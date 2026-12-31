# CAD-HASH-2027: the records know the CAD saved by SolidWorks 2027; all 212 files have the same shape as before

## Result (session 3, 2026-12-31)
Status: ready.
Every CAD file of 30 December was compared, old copy against today's file, in SolidWorks 2027, read-only: **212 of 212 same, 0 not
compared** (204 parts, 8 assemblies; the 81 that the 31 December read did not measure are listed one by one in `docs/cad/CAD-HASH-2027/evidence.md`).
1323 sources in `derived.json` and 121 in `px2_twin/effort/geometry.json` took the new hash, each with a `restamped` note holding the start of
the old one. 586 sources were refused; all sit in rows that are pinned or superseded.
Session 3: two export records that tests compare with `derived.json` still held the old hashes, so two tests failed at the merge. They now follow by
the same rule (`restamp_exports.py`), with the hash at export kept beside the new one: the latch export (17 parts, 19 sources) and the 12-29 STEP
copies (14 of 17, `LeftCam` among them). No test, stress number, STEP or mesh changed.
`cad_stale`: 20 stale files, 1 governing row and 74 effort rows before; 0, 0 and 0 after, exit code 0. The nut's red line
is gone too: Gabriel said yes on 31 December to the file SolidWorks 2027 saved (902ab505...), and main (`9020ace81`, merged here) holds it as
the frozen hash. This task changed neither the nut nor its frozen hash. The nut's comparison is on its own page, `docs/cad/CAD-HASH-2027/NUT.md` (53 of 53 faces the same).
No CAD file changed: all 242 have the size, time and SHA-256 of the 31 December read, checked after the last SolidWorks call.
Check first: the cam's hash in `sw_export.json` (Decisions), then the three dropped tree entries of `A. Handles` (Decisions).

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Largest volume gap, any part | 1.5e-11 mm3 | 1e-4 (rounding of the records) | - | measured from CAD | `evidence.json` |
| Largest area gap, whole part or one face | 1.4e-12 mm2 | 1e-4 | - | measured from CAD | `evidence.json` |
| Largest centre of mass / box gap | 5.7e-14 / 3.6e-15 mm | 1e-5 / 1e-4 | - | measured from CAD | `evidence.json` |
| Largest component move, Load and Preload (233 components) | 1.0e-7 mm | 1e-5 | - | measured from CAD | `evidence.json` |
| Mates compared, each state | 432 | same type, side, parts, geometry | - | measured from CAD | `evidence.json` |
| `cad_stale` before: stale / governing / effort / frozen | 20 / 1 / 74 / 1 | - | - | - | `cad_stale_before.json` |
| `cad_stale` after: stale / governing / effort / frozen | 0 / 0 / 0 / 0 | - | - | - | `cad_stale_after.json` |
| Export records re-stamped: latch parts / latch sources / STEP copies | 17 / 19 / 14 | - | - | - | `restamp_exports.py` |
| STEP copies refused (Tensioner, RiserLeft, RiserRight: edited after that export) | 3 | - | - | - | `restamp_exports.py` |
| Sources refused: older read / no hash recorded | 511 / 75 | - | - | - | `refused.json` |

Files are in `docs/cad/CAD-HASH-2027/`. The archive passed its zip check, its `.sha256` list (271 files) and all 212 hashes of 30 December.
Order: `unpack.py`, `read_parts.py` / `read_asm.py` / `read_sketches.py` (inside SolidWorks), `compare.py`, `restamp.py`, `restamp_exports.py`. The raw reads and the
unpacked archive stay in `C:/PX2work/sw_jobs/CAD-HASH-2027/`.

What stays stale (as before): 6 pinned rows and 58 superseded rows, named with their sources in `cad_stale_after.json`.

What the comparison can't show: feature trees and sketches inside parts were read only for the two parts without a body
(`HandleLayout`, `SliderBody_SlotMaster`: every dimension, sketch point and segment identical). For the other 202 parts it is the finished shape,
in every configuration. Assemblies were read as saved, with no rebuild asked for.

## Decisions
- 2026-12-31 Decided: all 212 files measured, not only the 81; the 31 December read holds no area and no face count, which the spec's "same shape" asks for.
- 2026-12-31 Decided: `A. Handles` counts as the same. Its tree lost three top-level entries (M4x30-2, -4, -5), but none of them is a component in
  either file, and the 65 components, 147 mates and all places are equal. A separate trial save of a copy in 2027 (`C:/PX2work/sw_jobs/SW2027/PX2`,
  02:44 that night) drops the same three, so the conversion did it, not an edit. `compare.py` accepts only such entries and names them.
- 2026-12-31 Decided: faces are compared sorted by kind and area. My first version compared them in SolidWorks' order and flagged six parts
  (`HandleWoodLeft` and five strings); their faces are the same with a gap of 0, only listed in another order. A study that picks a face of these
  by its number must pick it again. The nut's faces are compared in order, one by one.
- 2026-12-31 Decided: rows read from the nut take its new hash like any other source (the three conditions hold); this task left `FROZEN_CAD` alone.
- 2026-12-31 Gabriel: "Yes, update it" to the nut's lock (`run2/lock/3_trigger.md`). The change came from main; here only `cad_stale_after.json`, `NUT.md` and the
  text `compare.py` writes into it follow it.
- 2026-12-31 Decided: superseded and pinned rows follow the same rule source by source; none became current.
- 2026-12-31 Decided: `LeftCam`'s hash in `docs/cad/CAD-RESYNC-BOW/sw_export.json` goes abcaf9cf... -> 218bd933.... `test_bolt190_cad_cam_fatigue_factor` says
  "Another cam turns this red until its own FE is in; re-solve it then, do not re-pin the hash." I read that as another shape. Here the file the FE's STEP
  came from (abcaf9cf...) is itself the "before" file of the comparison: 153 of 153 faces, volume, area, centre of mass and box all differ by 0. The STEP
  hash, the FE and the margin check (>= 1.3) are untouched. If the auditor reads the sentence as covering any new file, this is the one line to refuse.
- `compare.py` first runs 10 controls (one small change each: a screw moved 0.00002 mm, a mate deleted...); all 10 are caught. `restamp.py`
  first runs 8 cases that must be refused.

## Next steps
None.
