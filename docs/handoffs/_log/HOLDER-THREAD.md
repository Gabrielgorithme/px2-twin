# HOLDER-THREAD log

## Session 1 (2026-12-26), as handed over. Superseded: the screw's side load was pushed on as a force; session 2 solves it by the head's travel.


### Result (session 1, 2026-12-26)
Status: continue. Torque set; fatigue and dry fire read for today's screw; the fix is not yet proven in every thread position. No CAD change. Nothing is measured.
- **25 000 shots, today's M4 x 8: u 0.80** (light mesh) and 0.76 (finer), under the 0.85 target. At 4.10 kN the contact flank's sharp
  edge reads 0.90. Not converged: at the thread root the two meshes read 0.80 and
  0.60. Without the cap at the flow stress the light mesh reads 0.88.
- **Dry fire, today's M4 x 8: depends on the thread's friction**, which is assumed. First-thread root mean / riser's face at the thread:
  - friction 0.15, preload 3.1 kN: 0.47 / 0.52
  - friction 0.10, 3.1 kN: 0.71 / 0.98 (finer mesh 0.62 / 0.92)
  - friction 0.10, 4.09 kN (top of the torque range): **0.87 / 1.19, 0.09 % yield at the face. This corner fails.**
- **M4 x 10 alone is better, not enough:** 0.74 / 1.03 in that corner (finer mesh 0.66 / 0.97). In fatigue it changes nothing (0.79).
- **What decides is the thin edge between the face and the first groove.** With the first groove 0.8 mm down instead of 0.45, M4 x 10 reads 0.54 / 0.49 in that
  corner, no yield. A Ø4.4 x 90° countersink on top gives the same (0.54 / 0.57), so the countersink is not what helps.
- A real thread is a helix: the thin edge covers only part of the turn. My rings put it all round, which is hard on the thread.
- The model is hard on the thread: the side load is pushed on as a force; a real thread gives and passes part of it to the pin and the joint.
- **Torque in the order list: 2.4 N·m**, tightened twice, 3.3 kN (2.7-4.1 kN). It may move if the thread needs a lower top end.

### Numbers
Limits: 460 MPa yield, 338 MPa at 0 -> max for 25 000 cycles (7075-T6, rule 24), 276 MPa holder (6061-T6); target u 0.85. Assumed in every row: friction,
thread-root radius 0.05 mm, yield curve, preload. FE = CalculiX, riser within 3 mm of the screw, real M4 x 0.7 rings in contact, driven by HOLDER-CAD's model.
Light mesh 18-24 k nodes, finer 23-31 k. All u here are for the riser. "Bending" is judged on 1.5 x 460.

| Quantity | Friction | Preload | Root mean u | With bending u | Face u | Label |
|---|---|---|---|---|---|---|
| Dry fire, M4 x 8 | 0.15 | 3.10 kN | 0.47 / 0.47 | 0.50 / 0.48 | 0.52 / 0.52 | simulated, 18 k / 46 k nodes |
| Dry fire, M4 x 8 | 0.10 | 3.10 kN | 0.71 / 0.62 | 0.84 / 0.78 | 0.98 / 0.92 | simulated, light / finer |
| Dry fire, M4 x 8 | 0.10 | 4.09 kN | **0.87** | **1.03** | **1.19** | simulated, one density |
| Dry fire, M4 x 10 | 0.10 | 3.10 kN | 0.61 | 0.72 | 0.83 | simulated, one density |
| Dry fire, M4 x 10 | 0.10 | 4.09 kN | 0.74 / 0.66 | 0.88 / 0.83 | 1.03 / 0.97 | simulated, light / finer |
| Dry fire, M4 x 10, countersink Ø4.4 x 90°, first groove 1.0 mm down | 0.10 | 4.09 kN | **0.54** | **0.41** | **0.57** | simulated, one density |
| Dry fire, M4 x 10, first groove 0.8 mm down, no countersink | 0.10 | 4.09 kN | 0.54 | 0.41 | 0.49 | simulated, one density |
| Shot, M4 x 8 | 0.15 / 0.10 | 3.44 kN | 0.50 / 0.50 | 0.54 / 0.60 | 0.56 / 0.66 | simulated, light |
| Shot, M4 x 8 | 0.15 | 4.10 kN | 0.58 | 0.70 | 0.79 | simulated, one density |

| Fatigue, 25 000 shots | u (uncapped) | Label |
|---|---|---|
| M4 x 8, 3.44 kN, friction 0.15 and 0.10 | 0.80 (0.88) at the root, both | simulated, light |
| Same, friction 0.10, finer mesh | 0.60 (0.63) at the root, 0.76 at the flank's edge | simulated; the two meshes are 25 % apart at the root |
| M4 x 8, 4.10 kN, friction 0.15 | 0.80 (0.85) at the root, 0.90 at the flank's edge (a sharp corner of the contact) | simulated, one density |
| M4 x 10, 3.44 kN, friction 0.10 | 0.79 (0.88) | simulated, one density |
| Countersink Ø4.4 x 90°, 3.44 kN, friction 0.15 | 0.84 / 0.88 at the root, up to 1.00 on the flank | simulated, light / finer |
| Friction 0, M4 x 8, 3.44 kN | 1.95: the screw rocks | simulated; not a real case, threadlocker is on the list |

| Joint at the ends of the preload range (`holder_ends.json`, one density unless said) | Value | u |
|---|---|---|
| Holder, dry fire, 2.69 / 4.09 kN (276 MPa) | 234 / 231 MPa | 0.85 (about 0.88 on a fine mesh) / 0.84 |
| Riser's pin hole, dry fire, 2.69 kN (460 MPa) | 386 MPa | 0.84 |
| Preload mostly lost, 1.77 kN: holder / riser's pin hole | 250 / 436 MPa | 0.91 / 0.95 |
| Holder, shot, worst of 1.77 / 3.44 / 4.10 kN | 221 MPa | 0.80 |
| M4 12.9 screw, dry fire, 2.69 / 4.09 kN | - | 0.37 / 0.56 |

Hand check (`hand.json`): 3375 N pull and 326 N side load at the thread in a dry fire; first thread with a third of the pull: 0.55 in shear. Its real share: 14 %.
Torque: K 0.16-0.20 and a wrench within 10 % (assumed) give 2.70-4.13 kN; 8 µm of settling (assumed) would lose 1.95 kN, hence tightening twice.

### Decisions
- 2026-12-26 Decided: 2.4 N·m on both screws, tightened twice; alternatives 2.2-2.8; why: lower loads the pin hole and the holder, higher loads the thread.
- 2026-12-26 Decided: no countersink; why: same dry fire as a plain mouth with the thread 0.8 mm down, no fatigue gain, and its thin edge is crushed.
- 2026-12-26 Decided: judge friction 0.10 too, not only 0.15; why: K 0.16 with threadlocker means about 0.11 on the flanks, and the dry fire doubles there.
- 2026-12-26 Decided: M4 x 10 is the leading fix, not yet recommended; why: 14 % less than M4 x 8 in the same position, but 1.03 with the thin edge all round.
- 2026-12-26 Decided: front screw not solved with real threads; why: about 10 % less pull in the glued model. An argument, not a result.
- Dry-fire solves at friction 0.10 were read at the peak; letting go did not converge (4.09 kN, M4 x 8) or was stopped by me to free Winder.

### Next steps
1. Solve `dry_low4300_L_10`: today's M4 x 8 in the good thread position. Then judge the helix, where the first groove goes from 0 to 0.7 mm down over one turn:
   either a real helix over the first two turns, or the ring with the thin edge only on the loaded half. 1 to 2 h.
2. If it still fails: let the thread give in the full model (soften the riser around the rear screw in `holder_ends.py` to the submodel's side stiffness),
   re-read the screw's side force and moment, solve again. Then the shot at friction 0.10 and 4.10 kN, two densities, and a finer mesh for the governing dry fire.
3. Dimensions if it passes: rear hole Ø3.3 drilled 10.5 mm deep (drawn 8.5; solid metal below), M4 full thread at least 7 mm deep, plain mouth, deburred only,
   screw M4 x 10 12.9 (4 pieces). The tip ends 6 mm into the riser; at the front hole it stays 1 mm inside. The riser's outside is unchanged.
   Then change K22 and its CSV row.
4. A dry fire's peak takes about 4 min; letting go often does not converge and is not needed. Finished solves are cached: `thread.py <case>` re-reads them.
5. Text for the holder's `AssemblyNote`, once final: "Both screws 2.4 N·m, tightened twice: first dry, before the pin hole is milled and reamed; at final
   assembly with wet medium threadlocker, then loosened and tightened again one at a time before it sets. Never without threadlocker."
