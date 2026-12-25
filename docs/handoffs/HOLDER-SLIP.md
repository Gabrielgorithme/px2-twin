# HOLDER-SLIP: with its real, slipping joint the rear limb holder holds a dry fire except for a thin edge behind the last screw

## Result (session 1, 2026-12-25)
Status: continue (two solves still running; the engineering answer below is complete for his CAD as it is).
**In one line: at 3920 N the joint slips about 0.05 mm, the three M4 hold if they are 12.9 (u 0.60; 8.8 reaches 1.02), the slot corner holds (u 0.84), but the
holder yields a little (0.13 % strain, 0.2-0.3 mm3 in all) at the thin edge where the rear counterbore breaks out through the R5 outer round, and under the shanks.**
- The glued model had this backwards: its 368-391 MPa corners read 94-126 MPa with the real joint (they were an effect of the glue), and the spot behind the rear
  screw, 62 MPa when glued, is the one that yields.
- "No yield" (ledger #28, real limit) is therefore not met on that edge, by a small local amount. It is a mark, not a loss of strength.
- Fix proposed: outer round R5 -> R2 at the rear top edge, so the counterbore no longer cuts into it. Its solve is NOT finished: no result yet.
- The limb pushes the holder's lip AWAY from the riser's rear face (the lip force falls to 0 in the solve): PLATE-FIX's "bears on the riser" does not help here.
Auditor first: `docs/dryfire/holder/model.py` (joint, preload by shrinking the shanks, half model) and force balance: joint friction + screws = 3920 N.

## Numbers
All simulated on assumed friction, preload (3500 N per screw) and yield curves; whole holder, whole screws. Worst case: friction 0.1. "Two sizes": 0.36-0.40 and 0.26-0.28 mm at the spot.
| Quantity | Glued (FIELDS-TODAY) | Real joint | Limit | u | Label | Source |
|---|---|---|---|---|---|---|
| Slot corner | 224 MPa | 227 / 225 / 231 MPa on 3 meshes | 276 | 0.81 -> 0.84 | simulated, two sizes, +2 % | `docs/dryfire/holder/results.json` |
| Former glued corners | 368-391 MPa | 94 / 126 / 101 MPa | 276 | 1.42 -> 0.46 | simulated | same |
| Edge behind the rear screw | 62 MPa | yields, 0.126 / 0.133 / 0.130 % strain | no yield | over 1 | simulated, two sizes | same |
| Hole walls, local line under the shank | - | up to 0.29 % strain; mean bearing 90 MPa | 386 (assumed) | 0.23 on bearing | simulated + hand | same, `hand.json` |
| M4, worst (middle): shear 1175 N, pull 3340 N, bending 0.86 N·m | - | 656 MPa | 1100 (12.9) / 640 (8.8) | **0.60 / 1.02** | simulated forces, nominal section | same |
| Riser threads: pull / sideways (middle) | - | 66 / 276 MPa | 265 / 690 (assumed) | 0.25 / 0.40 | hand | `hand.json` |
| Riser, first thread's rim | - | 0.42-0.54 % strain, 0.1-0.4 mm3 | - | local | simulated; edge of the bonded thread, sharp in the model, not converged | `results.json` |
| Friction carries, 0.2 / 0.1 | all | 1870 / 970 N of 3920 | - | - | simulated | same |
| Movement at full load: along / lip lifts | 0 | 0.05 / 0.07-0.08 mm | - | comes back to under 0.01 mm | simulated, 2 % load left on | same |

| Dry-fire case (coarse mesh, forces only) | front / middle / rear screw shear, N | worst M4 u, 12.9 / 8.8 |
|---|---|---|
| friction 0.2, all three touch | 542 / 811 / 693 | 0.51 / 0.88 |
| friction 0.1, all three touch | 733 / 1173 / 1039 | 0.60 / 1.02 |
| friction 0.2, front touches first (others 0.1 mm play) | 762 / 675 / 513 | 0.56 / 0.97 |
| friction 0.2, rear touches first (others 0.1 mm play) | 527 / 601 / 819 | 0.54 / 0.92 |

The play itself (hole 4.10, up to 0.1 mm) comes on top of the 0.05 mm if the screws sit centred; friction would then leave the holder that far back (reasoned, not solved).
Geometry: holder and riser CAD files' SHA-256 are the ones recorded in `data/cad_sync/derived.json`; riser STEP is FE-RISER's, volume within 0.05 % of the CAD record.

## Decisions
- 2026-12-25 Decided: half model on the plane of symmetry, rear 40 mm of the riser, screws as plain 4.0 mm bars joined to the riser from 0.35 mm down; why: solver time.
- 2026-12-25 Decided: the friction, play and screw-force cases run on a coarse mesh, stresses on finer ones; why: Winder's long lane was taken, and the screw forces differ by under 2 %.
- 2026-12-25 Decided: M4 judged on the thread section (8.78 mm2) with pull, bending and shear together. 12.9 is needed: HW-BUY already lists it. 8.8 is not enough.
- 2026-12-25 Decided: fix is the outer round R2 (R3 as fallback), not dowels; why: one part, same outline box, only more metal, no new hole. Near parts do not move (DRYFIRE-GAINS' clearance list).
- 2026-12-25 Decided: gmsh is not repeatable here, so a finished solve is read back from its folder (`run.py <case>@<folder>`), never re-run.

## Next steps
1. Read the two solves left on Winder's queue (results land in `C:/PX2work/fe_cache/<folder>`):
   `python -m docs.dryfire.holder.run dry:all:0.1:s2:r2@HS_8e9be8fe7f5bb3db` and `python -m docs.dryfire.holder.run shot:all:0.1:c@<HS_ folder holding HS_shot_all_01_c.inp>`.
2. If R2 still yields behind the screw, solve `dry:all:0.1:s2:r3` or move the rear screw 1 mm forward (holder and riser). Then `python -m docs.dryfire.holder.hand`.
3. Normal shot: judge the screws and that edge at 25 000 cycles. Not solved yet: friction 0.2 for the shot, and one screw first at friction 0.1.
4. A follow-up CAD task draws the round and shows him old against new.

## Open for Gabriel
Not asked yet; only once the fix is solved: "Are you okay for changing the rear holder's top edge from a 5 mm to a 2 mm round, so the metal behind the last screw doesn't bend in a dry fire?"
Picture: `docs/cards/HOLDER-SLIP_edge.png`.
