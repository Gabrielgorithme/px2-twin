# Spec for SAFE-NEW: a manual safety placed outside the cocking lever's footprint

Added 2026-12-04 09:00 by the coordinator, from Gabriel's decision on CAD-D5 (option (a)).

## Why
CAD-D5 found that the cross-bolt safety from TRIG-HW (§2, §8) can't work: its push-through ends sit inside the cocking lever's crank plates (PlateArm / PlateArm_ M at |y| 12.6-16.9; the R5.0 boss around the lever pivot B(-229.887, 6.0) and, at stow, the lever's straight edge, 0.86 deep). Gabriel chose (a): the bolt becomes a fixed stop only (25 mm, flush at y ±12.5, rest and overtravel stops and the eccentric adjustment kept). PX2 has **no manual safety** until this task. Pictures: `C:\PX2work\visuals\CAD-D5\` (04_three_options.png); CAD-D5's handoff `docs/handoffs/CAD-D5.md`.

## Work (design study, no SolidWorks edits)
1. List what the old safety did (TRIG-HW §2, §8): what it blocks (trigger, sear or nut), in which states (cocked, loading, decocking), how it's felt and seen (detent, red band), loads it must hold. Keep every one of those functions (CLAUDE.md 8a) or say plainly which can't be kept and why.
2. Find 2-3 candidate places and mechanisms outside the lever's swept footprint over its full travel (stowed to fully open) and away from the hand's grip, measured from the CAD-D5 STEP export or the frame-B tables. Read-only CAD measurement through a briefed SolidWorks session is allowed only if the STEP isn't enough.
3. For each: what it blocks, the travel and force to operate it, the parts changed, machinable lying flat (DESIGN_LOCK §6 / 22a: internal corners >= R1.1, no side milling), strength at the trigger-pull and dry-fire loads it can see, and how it fits the trigger halves without moving the stops or the latch geometry checked in TRIG-CHK1/2.
4. Recommend one (simplest that keeps the functions), with a frame-B CAD change list (design-intent dimensions) for a later CAD task.

## Fixed (the nut is ordered)
The trigger nut is ordered and frozen (DESIGN_LOCK §3, 12-04): the safety must not change the nut in any way. It may act on the trigger, the sear or a new part only.

## Output
`docs/handoffs/SAFE-NEW.md`: functions table, options table, recommendation, CAD change list, `## Decisions`. Write the handoff early and keep it current.
