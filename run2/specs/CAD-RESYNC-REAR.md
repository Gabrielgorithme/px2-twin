# CAD-RESYNC-REAR: the new rear of the handle reaches the twin

## Why
HANDLE-REAR-CAD changes seven handle parts and adds the soft strip `HandleSeal`. The twin shows the old shapes.

Added 1 January, 16:45: HANDLE-SKIN-CAD (clean skin) and SCREW-HEADS-CAD (sunk screws, 1 mm thicker limb holders) go first; this task reads all three at once.

## Inputs to use, not re-derive
- From SCREW-HEADS-CAD's audit: register the three new screw files (`M3x10 Countersunk`, `M3x25 Countersunk`, `M4x10 LowHead`) and read the meshes and rows of the limb holders, the riser's front holes and the outer body plates again. And one line on the cut list (`docs/mfg/CUT_GATE.md`): before the front limb holders are cut and the left outer plate is countersunk, he measures the first bought M3 countersunk screws (head width, height, socket depth); a tall head could stand 0.16 (front) or 0.26 mm (body) out, and filing it shortens the 2 mm socket.
- KNURL-REAL changed the two side woods' grooves (round, 0.8 deep): same read.
- The tensioner is being redrawn (TENS-TOPO): read today's bar (`Default`), no new study on it.
- `docs/handoffs/HANDLE-SKIN-CAD.md`, `docs/handoffs/SCREW-HEADS-CAD.md`; the holders' stress pictures from `docs/screws/`.
- `docs/handoffs/HANDLE-REAR-CAD.md`, `docs/handoffs/TENS-TIP-CONFIG.md`, `docs/handoffs/CAD-RESYNC-TRIM.md` (how the last read was done).

## Steps
1. One read of the bow with the tensioner in today's configuration, refusals closed, new mesh set, masses old against new; list any other shape change.
2. The strip as a soft printed part in the twin, moving with the lower handle. The handle's fold in the twin still runs free.
3. Stress pictures and Effort rows of the changed parts from HANDLE-REAR-LOOK's solves, on the saved shape where it is within 0.05 mm of them; solved again only where it is not.
4. Tests that pin these parts pass, or have their pins shown old against new.

## Done when
The acceptance lines hold.

## Size and budget
- Size: 2 agent-hours. Test budget: 20 min. Memory class: heavy. needs_sw: edit. Audit tier hint: full.

## Depends on
- HANDLE-REAR-CAD, HANDLE-SKIN-CAD, SCREW-HEADS-CAD, KNURL-REAL (the saved parts)

## Out of scope; stop and park if
New studies. A shape change that nobody made on purpose.
