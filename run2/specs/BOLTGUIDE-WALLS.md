# BOLTGUIDE-WALLS: the bolt guide's front walls go below the string line, so a dry fire's rebound does not cut into them

## Why
Allowed by the lock already (`run2/lock/6_solidworks.md`: "BoltGuide walls cut below the string line (BAL-05): allowed, low stakes, done last"). New reason: DRYFIRE-RING computed the motion past brace. The front cradle was shaped on a string never passing x -25.6 mm; on the rebound the nock reaches x +112 mm and the string crosses the cradle walls 1.34 mm deep (simulated; x -25.1 to -12.9, y about +-4.2; not the 0.89 of the first round). An edit, not a study.

## Inputs to use, not re-derive
- `docs/handoffs/DRYFIRE-RING.md` (depth, x range, string path); `px2_twin/sims/bolt/guide_g.py` (zone B, `ZONE_B_X = -24`); `docs/handoffs/BOLT-G.md` (what the cradle does for the bolt).

## Lock lines
`run2/lock/6_solidworks.md` (that line, and the edit rules).

## Files
- Read: above
- Change: `BoltGuide.SLDPRT`, `guide_g.py` zone B only if it draws the walls, `docs/cad/BOLTGUIDE-WALLS/`, `docs/cards/BOLTGUIDE-WALLS_done.png`, `docs/handoffs/BOLTGUIDE-WALLS.md`
- Must not change: the bolt's seat and trough, any other part; `cad_sync` accepts

## Numeric rules
- Ledger #19, guideline: 0.2 mm between moving outlines (string radius included)

## Changed 12-22 by the coordinator (replaces "the string clears the guide")
No wall height both clears the string and holds the bolt (session 1: 0.24 mm against 1.35 mm needed). The bolt's hold comes first. So: the walls keep their height in the middle, and BOTH ends of the front cradle get a slope that only removes metal, because the string goes over it forward and comes back. The string may still touch in a dry fire; it must meet a slope, not a square edge. One attempt. If the bolt's hold (BOLT-G's check on the shorter cradle) fails, the guide stays as it is and the handoff says a dry fire can mark guide and string: that is a valid result, ready, not parked.
Done when: hold as BOLT-G asks, no square edge or knife edge in the string's path in either direction, only BoltGuide changed; or the guide kept, with that sentence.
SolidWorks may still hold documents of KNOB-M6X20-CAD that only Gabriel closes: never close or save them, save only `BoltGuide.SLDPRT`.

## Steps
1. Read the part back; the wall height that clears the rebound path by 0.2 mm, over its x range. Output: old and new height.
2. Check the bolt is still held sideways as before at rest and at launch (BOLT-G's own check). Output: old and new.
3. Edit on a copy, then his CAD: backup path, hashes, 0 rebuild errors, read-back.
4. One picture, old against new, in the builder prompt's quick style.

## Done when
The string clears the guide over the whole dry-fire motion, the bolt sits as before, only BoltGuide changed.

## Size and budget
- Size: 0.75 agent-hours.
- Test budget: 5 min.
- Memory class: sw
- needs_sw: edit (this PC only; the orchestrator makes the backup)
- Audit tier hint: full

## Depends on
- DRYFIRE-RING: the corrected depth and path.

## Out of scope; stop and park if
The bolt would lose its sideways hold: stop before the edit, give the height that keeps it and what the string still touches.
