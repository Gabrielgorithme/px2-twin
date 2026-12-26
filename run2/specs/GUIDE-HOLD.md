# GUIDE-HOLD: the bolt guide stays in the bow in a dry fire

## Why
DRYFIRE-HITS (12-26, simulated): nothing holds the bolt guide down. In a dry fire the loose string throws it out of its open pockets in 29 runs of 30 (8.5 g, 1.7 m/s typical, 7.5 at most), upward, where a face can be; loose, it bends in 18 of 30. Design and picture only: Gabriel decides.

## Inputs to use, not re-derive
- `docs/handoffs/DRYFIRE-HITS.md`, `docs/dryfire/hits/`, `docs/dryfire/swing/`, `docs/cad/BOLT-G_design.md`, today's CAD export

## Lock lines
Rule 28; "geometry first" and his shop in `run2/DESIGN_LOCK.md`; no custom steel parts; bought parts are stock; `run2/lock/6_solidworks.md` BoltGuide line. The bolt's path, the sight of the bolt and the carriage's travel stay free.

## Files
- New: `docs/dryfire/guide_hold/`, `docs/handoffs/GUIDE-HOLD.md`, `docs/cards/GUIDE-HOLD_*.png`
- Must not change: his CAD, the twin

## Steps
1. Two or three ways to hold it down, sketched on today's shape: a small stock cross screw or pin through lugs and plates; lugs that hook under the plate (slide in, then locked); one screw from above. For each: what he machines, whether the guide still comes off, what it weakens in the plates (their thin top strip and the web beside the carriage's notch, which DRYFIRE-HITS left open: settle it).
2. Put the best one in the string model: the load in the hold-down, the guide's bending now that it can't jump. Aim u ≤ 0.85 at the 9-in-10 value, and it stays in the bow at the worst value even if it bends. If the walls are too weak, the simplest thicker or lower shape (a lower guide is hit less).
3. Bolt clearance with vanes, and string clearance in a normal shot, old against new.
4. One picture, two views at most, no codes, plus the question in his template.

## Done when
One recommended way with its numbers, the picture and the question; park for Gabriel.

## Size and budget
- Size: 3 agent-hours. Test budget: 5 min. Memory class: light. needs_sw: none. Audit tier hint: standard. Both PCs restart at 08:30 on 12-26: nothing running past 08:05.

## Out of scope; stop and park if
A CAD edit.
