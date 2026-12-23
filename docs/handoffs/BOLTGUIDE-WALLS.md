# BOLTGUIDE-WALLS: both ends of the bolt guide's front cradle now slope at 20 degrees; the bolt is still held

## Result (session 2, 2026-12-22)
Status: ready.
Decided (coordinator, option (a) widened): keep the wall height in the middle, slope both ends, remove metal only. Done in his CAD.
- **The string still touches the guide in a dry fire** and still has to rise 1.34 mm over it (simulated path). What changed is what it meets: going forward it met a face at 49 deg that steepened to 69 deg, now 20 deg all the way; coming back 39 deg, now 20 deg.
- **The bolt's hold passes BOLT-G's check.** The wall is still 1.78 mm at its top. The length of cradle that stops the bolt rolling out (wall 1.35 mm or more) goes from 9.4 to 6.0 mm, with its middle 0.1 mm from where it was.
- Only `BoltGuide.SLDPRT` changed (the 208 other CAD files equal the backup); no metal added; 0 rebuild errors; `A. Slider`'s mates to the guide hold and nothing interferes with it.
- Backup: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-22_TRIG-CHEEK-REJUDGE_run2_round2.zip`.
- Not computed: the force of the string on the slope, its up-and-down vibration, and wear. A dry fire can still mark guide and string.
- The twin and `STEP/BoltGuide.step` show the old guide until CAD-RESYNC-NEXT.
Auditor first: `docs/cad/BOLTGUIDE-WALLS.md`, then `docs/cad/BOLTGUIDE-WALLS/check_slope.py` (it needs a STEP of the old and of the new guide). `height.py` is session 1's: it now stops on its CAD-hash check, as it should.

Picture, old against new: `docs/cards/BOLTGUIDE-WALLS_done.png`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Side force over bolt weight that rolls it out, full wall | none before, none after (2.25 if already leaning on the wall, both) | as before | same | simulated, frictionless | `slope.json` |
| Cradle length with wall 1.35 mm or more | 9.44 -> 6.04 mm | more than 0 | passes | CAD geometry | same |
| Cradle length at full height | 7.4 -> 2.5 mm | - | - | CAD geometry | same |
| Slope the string meets, going forward (first / steepest) | 49 / 69 -> 20 / 20 deg | no square edge | met | string height simulated | same |
| Same, coming back | 39 / 39 -> 20 / 20 deg | no square edge | met | same | same |
| Rise of the string over the guide | 1.34 mm, unchanged | - | touches | simulated | same |
| Foot of the front slope below the string | 0.24 mm | 0.2 mm (guideline, ledger #19) | 0.04 mm | string height simulated | same, `height.json` |
| Volume | 3147.4 -> 3139.1 mm3, none added | removes only | met | cad_read | `docs/cad/BOLTGUIDE-WALLS.md` |

## Decisions
- 2026-12-22 (session 1, superseded) Decided: stop before cutting the walls to 0.24 mm, the bolt's sideways hold would be lost. The coordinator chose the slopes instead.
- 2026-12-22 Decided: 20 deg at both ends; alternative 15 deg; why: 15 deg leaves under 1 mm of full wall between the slopes, and the hold comes first.
- 2026-12-22 Decided: both slopes in the guide's own top-cut sketch, with his R5 and R2 fillets moved to the new edges; alternative a separate cut; why: the lock's "edit the original sketch". His 0.3 mm chamfer went with the edge it was on.
- 2026-12-22 Decided: the rear slope starts at X 147.6, not 147.5: at 147.5 it would have added up to 0.02 mm of metal at its foot.
- 2026-12-22 Decided: `guide_g.py` gets a comment only; its profile is BOLT-G's design study.
- 2026-12-22 SolidWorks had no document loaded at the start (KNOB-M6X20-CAD's were already gone), so his file could be saved alone.

## Next steps
None for this task. CAD-RESYNC-NEXT reads the new guide (mesh, STEP, hash).
