# BOLT-GUIDE-REAL: the bolt stays in its guide, checked on today's guide and with room for his machining

## Why
SHOT-REGISTRY-REAUDIT's auditor, 12-22: the bolt simulation still reads the guide from the 11-30 export; today's floor is 0.04 to 0.06 mm higher and the trough about 3 mm longer, which raises the simulated nose lift about 14 %. The side wall needs 1.35 mm; the worst lift leaves about 1.37 mm, less where the end slopes start. That margin is smaller than his machining tolerance (0.03 to 0.05 mm).

## Inputs to use, not re-derive
- SHOT-REGISTRY-REAUDIT handoff and audit; `docs/established/BOLT-G.md` (`GuideProfile.lateral_escape`); BOLTGUIDE-WALLS (today's walls); `px2_twin/cad_outline.py`.
- SHOT-REGISTRY-REAUDIT's rework of 12-22 20:53: worst lift 0.412 mm and exit +0.74 deg on today's guide (floor 23.614 + 0.003196 x); wall left 1.41 mm by the builder, about 1.37 by the auditor: settle which and where.

## Lock lines
DESIGN_LOCK "CAD read-back first"; "A sim outline of a CAD part is generated from the CAD export"; "A short margin is fixed with geometry first ... without asking"; the look locked.

## Files
- Change: `px2_twin/sims/bolt/` (guide source and tests), `docs/bolt/guide_real/`, `docs/handoffs/BOLT-GUIDE-REAL.md`
- Must not change: his CAD, the 1.35 mm need unless the check itself shows another value, limits

## Numeric rules
- The 1.35 mm wall: trace its source in `run2/lock/0_rules_and_sources.md` and BOLT-G first: real need or guideline.

## Steps
1. Guide profile cut from today's CAD export, tested within 0.05 mm. Output: old against new floor, wall, length.
2. Nose lift, pitch and exit angle at 190, 250 and 400 gr, limb E 37. Output: old beside new, simulated.
3. Roll-out check with the bolt lifted and pitched, along the whole trough including the end slopes, friction low and high. Output: smallest margin and where.
4. Margin under 0.2 mm with his tolerance taken off: the smallest wall or slope change that gives it, clear of string, arm and carriage over the cycle. Output: exact dimensions for a CAD task, old against new picture.

## Done when
The margin is stated on today's guide at its worst spot, with the CAD change if one is needed.

## Size and budget
- Size: 2 agent-hours.
- Test budget: 15 min.
- Memory class: light
- Audit tier hint: full

## Depends on
- CAD-RESYNC-NEXT: today's guide mesh. SHOT-REGISTRY-REAUDIT: same simulator files.

## Out of scope; stop and park if
No wall change fits, or it would show from outside.
