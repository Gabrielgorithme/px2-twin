# HOLDER-SHARE: the rear limb holder's three screws share the load, whatever the hole play

## Why
HOLDER-SLIP (12-26): the holder 1 mm thicker, 1 mm longer in front, rear round R2 (`t1r2e`) holds a dry fire when the three M4 screws share (worst u 0.77). When one screw touches first (0.1 mm play on the others, friction 0.1) it still yields: its hole 1.1-1.8 % strain, front wall 0.26 %, M4 at u 0.91, riser threads sideways 1.08 on an assumed limit.

## Inputs to use, not re-derive
- `docs/handoffs/HOLDER-SLIP.md`, `docs/dryfire/holder/` (model, `run.py`, `variants.py`), its audit notes

## Lock lines
Rule 28; "geometry first" and his shop in `run2/DESIGN_LOCK.md`; bought parts are stock; no custom steel parts.

## Files
- New: `docs/dryfire/holder_share/`, `docs/handoffs/HOLDER-SHARE.md`
- Must not change: his CAD, `docs/dryfire/holder/`

## Steps
1. What play can his 3-axis shop really give: hole sizes in the CAD, drilled in one set-up, realistic position error. Judge the 0.1 mm case as realistic or extreme, with the reason.
2. By hand first, then solve the best two on `t1r2e`: holes drilled through the holder into the riser together; tighter clearance holes; front hole opened to about 4.3 mm; a stock 4 mm dowel in the middle. The riser's threads and strength stay unharmed.
3. Pick one: worst u ≤ 0.85 in the dry fire and in a normal shot at the realistic play; two mesh densities where u ≥ 0.6. If none reaches it, give the smallest miss and what it means (a mark, or a part that lets go).
4. Exact dimensions for the CAD task, and one line for how he drills it.

## Done when
One shape and one drilling method, numbers old against new, for HOLDER-CAD.

## Size and budget
- Size: 2 agent-hours. Test budget: 5 min. Memory class: light (solves on Winder; none running past 08:05 on 12-26, both PCs restart at 08:30). needs_sw: none. Audit tier hint: standard

## Out of scope; stop and park if
A limit or the riser's outside shape would have to change.
