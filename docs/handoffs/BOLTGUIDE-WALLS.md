# BOLTGUIDE-WALLS: not cut; clearing the string would take away the bolt's sideways hold

## Result (session 1, 2026-12-22)
Status: needs_human. **His CAD is untouched and no copy was edited**: the spec's stop condition applies ("the bolt would lose its sideways hold: stop before the edit").
- The rebounding string passes at one height over the whole front cradle: its underside is at z 23.99, the wall top at z 25.33, so it overlaps 1.34 mm (simulated path on current CAD). This reproduces DRYFIRE-RING.
- To clear it by 0.2 mm the walls go from **1.78 to 0.24 mm** above the trough bottom, over the cradle's whole length. The bolt then rolls out sideways at 0.48 times its own weight (BOLT-G's check). Today the walls stop that roll.
- BOLT-G's hold needs walls of at least 1.35 mm; the string still goes 0.91 mm into those. Even walls that just touch the string (0.44 mm) let the bolt out at 0.69 times its weight. No height does both.
- In a shot the bolt's nose lifts 0.13-0.31 mm (BOLT-G, simulated), as much as the 0.24 mm wall that would be left.
- Shots with a bolt never bring the string to the cradle: it stops at x -32.6 (190 gr) and -33.6 (250 gr), the cradle starts at about x -25.5. Only a dry fire does, about 12 times before it settles.
Auditor first: `docs/cad/BOLTGUIDE-WALLS/height.py` (1 min, no SolidWorks), then `height.json`.

## Numbers
At x -20, frame B. The string path is p2_sized, EA 222.5 kN, string 1.895 mm.

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Wall above trough bottom, now | 1.78 mm | - | - | CAD export, hash equal to his file | `height.json` |
| String into the wall, now | 1.34 mm | 0.2 mm clear (guideline, ledger #19) | crosses | simulated | same |
| Wall that clears by 0.2 mm | 0.24 mm | bolt held as before | hold lost | simulated | same |
| Side force over bolt weight that rolls it out, now | none (wall reaches the shaft's side); 2.25 if already leaning on the wall | as today | - | simulated, frictionless | same |
| Same, wall 0.24 mm | 0.48 (0.43 leaning) | as today | lost | simulated, frictionless | same |
| Same, wall 0.88 mm | 1.18 (1.00 leaning) | as today | string 0.44 mm in | simulated, frictionless | same |
| Lowest wall that passes BOLT-G's check | 1.35 mm | as today | string 0.91 mm in | simulated | same |
| `BoltGuide.SLDPRT` SHA-256 | d9d1640d... | unchanged | equal to the 12-21 read | read | same |

Not modelled: the string's up-and-down vibration, and what the contact does to string or guide.

## Decisions
- 2026-12-22 Decided: stop before the edit, copy included; alternative cut to 0.24 mm on the lock's "walls cut below the string line: allowed"; why: the acceptance also asks that the bolt be held as before, and the two exclude each other.
- 2026-12-22 Decided: geometry from the mesh set `px2_2026-12-21`, whose recorded CAD hash matches his file today, instead of a new SolidWorks read. The documents KNOB-M6X20-CAD left open in SolidWorks were neither closed nor saved.
- Backup, unused: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-22_BOLTGUIDE-WALLS_run2.zip`.

## Next steps
- (a) Slope: in the zone A to B step's own sketch and fillet, replace the square step by a ramp that only removes metal, for example from z 23.79 at x -25.5 to the wall top at x -18 (about 12 deg); this leaves about 5 mm of full cradle. It is a proposal, not checked: check the bolt's hold on the shorter cradle, the string's way back over the front end, and the string's load on the ramp. It does not meet this task's "string clears", so the acceptance line changes with it.
- (b) Cut: lower the zone B top to z 23.79 over its whole length, remove the step and its fillet, then set `WALL_H` in `guide_g.py` and re-run BOLT-G's checks.
- (a) and (b): save only once SolidWorks is clean of the other task's documents; then a cad_sync read.

## Open for Gabriel
Are you okay for keeping the bolt guide's front walls and giving them a sloped rear edge, for the purpose of holding the bolt while a dry fire's string slides over instead of hitting a square edge? Picture: `docs/cards/BOLTGUIDE-WALLS_hold.png`.
