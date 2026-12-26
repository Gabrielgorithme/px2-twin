# HOLDER-PINHOLE: the 10 mm pin cures the riser's hole; no shape brings the 6061 holder's own hole under 0.85, 7075 would

## Result (session 2, 2026-12-27)
Status: needs_human (the holder's metal). CAD as saved in session 1, unchanged since: stock pin Ø10 x 12, 1.5 mm further back, 0.5 mm out of the holder; outer rear round R1; 0 rebuild errors.
- **Riser's pin hole: under the target.** u 0.48 in a dry fire at the low end of the tightening (2.69 kN), 0.43 at the top (4.1 kN; solved with the 7075 holder), 460 MPa.
- **Holder's pin hole, 6061: not under the target, and session 1's figure was too low.** Finest mesh so far: **271 MPa, u 0.98**, 0.015 % permanent strain at one spot of the edge (low end).
  208 / 233 / 248 / 271 MPa on four meshes: it is still rising, because the pin's push peaks at the edge of the hole, so 0.98 is not a converged number.
- **Four other shapes tried, none enough** (low end): pin 1.0 mm out, 230 where the saved one reads 248; pin cut from longer stock with the cut end outside, 234 there and **250, u 0.90** on the
  finest mesh (best shape found; 224, u 0.81 at the top end); hole mouth rounded R1, 296, yields. A wider chamfer was already worse (HOLDER-CAD).
- **Holder in 7075-T6, the riser's metal, saved shape, solved:** 272 MPa, **u 0.59**, no yield (low end); 246 MPa, u 0.53 (top end).
- CAD checks left over from session 1: done and clean, except the `cad_sync` read (below).
- Not confirmed: that a hardened 10 x 12 is in stock anywhere.

Auditor first: `docs/dryfire/holder_pinhole/results.json` (keys ending `:snug`), then `docs/cad/HOLDER-PINHOLE/CHANGE_LOG.md`.

## Numbers
All simulated; loads simulated; friction 0.1 (0.05 under the heads), preload, yield curves, pin end shape assumed. Limits: 276 MPa (6061-T6), 460 MPa (7075-T6, rule 24); target u 0.85 (rule 23).
Pin in glue that pushes but does not pull. Meshes at the pin hole, mm: A 1.0, B 0.6, C = A with 0.3 at the worst spot, D = B with 0.3 there.

| Dry fire, 2.69 kN | Mesh | Holder's pin hole, MPa | u | Riser's, MPa | Worst elsewhere in the holder |
|---|---|---|---|---|---|
| Ø8 (before this task) | A | 303, 0.1 % strain | 1.10 | 203 | 230 |
| **Saved: Ø10, 0.5 out** | A / B / C / D | 208 / 233 / 248 / **271** | 0.75 / 0.84 / 0.90 / **0.98** | 214 / 214 / 211 / 221 | 231 |
| Ø10, 1.0 out | C | 230 | 0.83 | 212 | 229 |
| Ø10 cut from longer stock, cut end outside, flush | C / D | 234 / **250** | 0.85 / **0.90** | 208 / 214 | 230 |
| the same, hole mouth R1 | B with 0.2 | 296, 0.04 % strain | 1.07 | 228 | 232 |
| **Saved shape, holder 7075** | D | **272** | **0.59** | 220 | 232 (0.50) |

| Dry fire, 4.1 kN | Mesh | Holder's pin hole | Front screw's hole | Riser's pin hole |
|---|---|---|---|---|
| Ø10 cut, flush, holder 6061 | D | 224 (0.81) | 233 (0.845) | 193 |
| Saved shape, holder 7075 | D | **246 (0.53)** | 240 (0.52) | 198 (0.43) |

The saved shape in 6061 was not solved at 4.1 kN with this glue; 7075's 246 MPa would be about 0.89 on 6061's limit; bonded it reads 197 at the pin hole and 236 (0.855) at the front screw's hole (238 before this task).
25 000 shots, pin bonded, one density (`shots.json`): worst u 0.80 in the holder (6061), 0.37 in the riser away from the threads. In 7075 not solved; same stresses against 338 instead of 264 MPa.
Riser metal between the pin hole and the rear thread: at most 167 MPa in the saved shape (dry fire, both ends) against 171 before this task, so HOLDER-THREAD's thread verdict is kept (argued, not re-solved).
Session 1's bonded and trial cases: `docs/handoffs/_log/HOLDER-PINHOLE.md`.

## Decisions
- 2026-12-26 Decided: Ø10 x 12 pin; alternatives a longer Ø8 (no gain), other mouth chamfers (HOLDER-CAD: worse); why: the only one that lowers both holes, and the spec allows it.
- 2026-12-26 Decided: pin 1.5 mm back; alternative 0 or 1.0; why: at the same place the front screw's hole rose from 238 to 247 MPa.
- 2026-12-26 Decided: outer rear round R1; why: the pin's move took the rim behind the rear screw to u 0.85 at 25 000 shots.
- 2026-12-26 Decided: pin 0.5 mm out of the face; why: its 2 mm end taper left 2.2 mm of bearing in the holder, now 2.9; 246 -> 208 MPa on the same mesh.
- 2026-12-26 Decided: judge the holder with glue that only pushes; why: a bond that pulls hides the pin's tilt. Not in the spec: the auditor should weigh it.
- 2026-12-27 Decided: stop looking for a shape; why: 40 % more bearing length bought 8 %, a softer mouth made it worse, and thicker metal does not touch a peak at the hole's edge (that last one reasoned, not solved).
- 2026-12-27 Decided: judge the peak as read, not averaged along the hole; why: averaging would pass it, but it would be a new check written to pass.
- 2026-12-27 Decided: leave the saved CAD as it is; why: the cut pin alone does not reach 0.85 in 6061, and 7075 does not need it.

## Next steps
1. His answer. If yes: material of `RearLimbHolder` to 7075-T6 in the CAD (backup, save, read back), the shots re-solved in 7075, stock line added to the order list (price not read).
2. If no: cut pin with the cut end outside and flush (`p10cut`): dowel chamfers, the two `HolderDowel*_OutOfFace` mates, note, order list; u 0.90 then stays, for him to accept.
3. Then the full `cad_sync` read (`python -m tools.cad_sync cosmetic`); after the audit the coordinator runs
   `python -m tools.cad_sync accept RearLimbHolder "10x12 Dowel" --by HOLDER-PINHOLE --record <the new record>`. HOLDER-CAD's record is out of date for these parts.
4. Confirm a shop for hardened 10 m6 x 12, or cut 10 x 16 or longer to 12. The Excel list is not rebuilt.

## Open for Gabriel
Are you okay for changing the two rear limb holders from 6061 to 7075 aluminium, the riser's metal, so that a dry fire leaves them a real margin? Picture: `docs/cards/HOLDER-PINHOLE_metal.png`.
