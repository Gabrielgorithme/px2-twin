# AXLE-LENGTH-CAD: the cam axle 26.1 mm long in his CAD (was 25)

## Why
AXLE-BEND (audit passed 12-23): DRYFIRE-GAINS made the limb clamps' bores 8.5 deep (8.0 before), so a 25 mm axle leaves 0.6 mm at each end and the clamps can slide onto the cam: touching from full draw on, about 240 N at the 190 gr shot, 2.2 kN in a dry fire (simulated). At 26.1 mm they stay clear (0.25 mm left at a shot, 0.10 in a dry fire). Geometry that adds margin: done without asking, shown after. The axle is not bought yet (P17: cut from an ASP23 punch, Gabriel 12-23 "Ok if it can reasonably be bought").

## Inputs to use, not re-derive
- `docs/handoffs/AXLE-BEND.md` "Next steps", `docs/axle_bend/geometry.json`, `docs/procurement/SHOPPING_LIST.md` P17.

## Lock lines
`run2/DESIGN_LOCK.md` "A short margin is fixed with geometry first"; `run2/lock/2_build.md` (cam axle in harder steel, 12-23); `run2/lock/6_solidworks.md`.

## Files
- Change: `6X25` and `Mirror6X25` in his CAD (length and end rounds only; keep the file names, other files point at them), `docs/cad/AXLE-LENGTH-CAD/`, the build sheet lines below, the handoff
- Must not change: diameter 6.00, clamps, cams, the twin's shapes (CAD-RESYNC-LAST reads them)

## Steps
1. Where the two parts are used (every assembly, his real files) and whether anything else uses `6X25`. If another place does: stop and park, name it.
2. Length 25 -> 26.1, kept centred on the cam, end rounds R0.5 -> R1; backup, hashes, 0 rebuild errors, read-back in both cam assemblies.
3. Gaps read in CAD: axle end to each of the four bore floors (0.05 nominal), to the cap and to the limb; 0 interferences in `A. Cam`, `MirrorA. Cam`.
4. Assembly note where the bow's assembly is described (find the right sheet, `docs/bow_paper` or the bench sheet): before the final grind of each axle, measure the bore depth of its clamps and the cam-to-clamp room, and fit the axle to the measured floor-to-floor distance less 0.1 (26.2 nominal, so 26.1; never under 26.0). The 17 mm by the punch's head are not used.

## Done when
Both axles are 26.1 in his CAD with a backup, gaps read back, the note is in the assembly sheet.

## Size and budget
- Size: 0.7 agent-hours. Test budget: 5 min. Memory class: sw. needs_sw: edit. Audit tier hint: full

## Depends on
- AXLE-BEND: the length and the rounds.

## Out of scope; stop and park if
Any other part has to change.
