# HOLDER-PINHOLE: a 10 mm pin is in his CAD and much better than the 8 mm one, but the holder's pin hole is not yet shown under 0.85

## Result (session 1, 2026-12-26)
Status: continue. **CAD saved, 0 rebuild errors, both sides:** stock pin Ø10 x 12 instead of Ø8 x 12, 1.5 mm further back, 0.5 mm out of the holder's face; holder's outer rear round R1 (was R2).
- **Riser's pin hole: done.** u 0.90 -> 0.63-0.71 with the pin bonded (one step before the final shape), 0.46-0.47 with contact (dry fire, low end of the tightening, 2.69 kN).
- **Holder's pin hole: open.** With the pin bonded to the riser, as every earlier task assumed, u 0.91 -> 0.81. That assumption flatters the holder: glue that pushes but does not
  pull lets the pin tilt. In that stricter state the old pin yields (303 MPa, 0.1 % strain, u 1.10); the new one gives 208 / 233 / **248 MPa, u 0.75 / 0.84 / 0.90** on three finer
  and finer meshes. No yield, but still rising and over the target.
- Shots, 25 000: worst u 0.80 in the holder (0.85 on the peak alone), 0.37 in the riser away from the threads.
- Top of the tightening (4.1 kN), dry fire: the front screw's hole reads 236 MPa, **u 0.855**, at 238 MPa (0.86) today. Not worse, not cured. The final pin height was not solved there.
- **A mistake of mine, undone:** the first save put both holders 1.5 mm too far forward. Restored and redone; positions now checked (change log).
- Order list source updated (P43). **That a hardened 10 x 12 is in stock anywhere is not confirmed.**

Auditor first: `docs/cad/HOLDER-PINHOLE/CHANGE_LOG.md`, then `docs/dryfire/holder_pinhole/results.json`. Picture: `docs/cad/HOLDER-PINHOLE/old_new.png`.

## Numbers
All simulated; loads simulated; friction 0.1, preload, yield curves, pin end shape assumed. Limits 276 MPa (6061-T6), 460 MPa (7075-T6), target u 0.85. Meshes: coarse 1.0 mm, fine 0.6 mm at the
pin hole, patch = coarse with 0.3 mm at the worst point. Head friction 0.05 (`mu50`, HOLDER-THREAD's real-thread side load). Keys in `results.json`.

| Dry fire, 2.69 kN | Pin in the riser | Holder's pin hole, MPa | Riser's, MPa | Worst elsewhere in the holder |
|---|---|---|---|---|
| Ø8 today (HOLDER-THREAD) | bonded | 250 coarse | 416 | 223 |
| Ø8, 14 long | bonded | 251 coarse | 426 | 224 |
| Ø10, same place | bonded | 230 / 233 coarse / fine | 295 / 267 | 227 / 228 |
| Ø10, 1.5 mm back | bonded | 187 / 224 | 326 / 290 | 230 / 230 |
| Ø8 today | glue only pushes | **303, 0.1 % strain**, coarse | 203 | 230 |
| Ø10, 1.5 mm back, pin 0.2 under the face | glue only pushes | 246 coarse | 225 | 240 |
| same, no glue, 0.009 mm play on the diameter | loose | 247 coarse | 248 | 241 |
| **Saved shape: R1, pin 0.5 out** | glue only pushes | **208 / 233 / 248** coarse / fine / patch | 214 / 214 / 211 | 230 / 230 / 231 |

| Dry fire, 4.1 kN, bonded | Holder's pin hole | Front screw's hole | Riser's pin hole |
|---|---|---|---|
| Ø8 today, coarse | 232 | 238 | 366 |
| Ø10, same place, coarse / fine | 205 / 208 | 247 / 245 | 253 / 227 |
| Ø10, 1.0 mm back, coarse | 194 | 237 | 218 |
| Ø10, 1.5 mm back, coarse / fine | 168 / 198 | 231 / 233 | 186 / 250 |
| same with R1, fine | 197 | **236** | 242 |

| 25 000 shots (`shots.json`, one density, bonded) | Worst u in the holder | Peak / 264 MPa | Riser |
|---|---|---|---|
| R2, 2.69 kN: rim behind the rear screw | 0.85 | 0.86 | 0.25 |
| R1, 2.69 kN, pin 0.2 under | **0.80** | 0.82 | 0.37 |
| Saved shape, 4.1 kN: front screw's hole | **0.79** | 0.85 | 0.32 |

Riser metal between pin hole and rear thread, 4.1 kN dry fire: 134-159 MPa against 171 today, so HOLDER-THREAD's thread verdict is kept (argument, not re-solved).

## Decisions
- 2026-12-26 Decided: Ø10 x 12 pin; alternatives a longer Ø8 (no gain), other mouth chamfers (HOLDER-CAD: worse); why: the only one that lowers both holes, and the spec allows it.
- 2026-12-26 Decided: pin 1.5 mm back; alternative 0 or 1.0; why: at the same place the front screw's hole rose from 238 to 247 MPa.
- 2026-12-26 Decided: outer rear round R1; why: the pin's move took the rim behind the rear screw to u 0.85 at 25 000 shots.
- 2026-12-26 Decided: pin 0.5 mm out of the face; why: its 2 mm end taper left 2.2 mm of bearing in the holder, now 2.9; 246 -> 208 MPa on the same mesh. HOLDER-CAD had it 0.2 under.
- 2026-12-26 Decided: judge the holder with glue that only pushes; why: a bond that pulls hides the pin's tilt. Not in the spec: the auditor should weigh it.

## Next steps
1. Settle the holder's pin hole: `python -m docs.dryfire.holder_pinhole.run dry:2600:p10new:60LR20B30:mu50:snug`, then B20 (cached: 100L, 60L, 100L with B30). Then 4300 in the same state.
2. If it stays over 0.85, geometry left to try: pin about 1.0 mm out (3.4 mm of bearing); holder locally thicker round the pin. Pass or fail also hangs on the real pin's end taper (2.0 mm assumed).
3. If geometry can't: park with the question of 7075 for the holder (248 MPa would be u 0.54 on 460). Not asked yet, so there is no card.
4. CAD checks not done: list in the change log. The `cad_sync` read is missing, so there is no record to accept from. After a full read (`python -m tools.cad_sync cosmetic`), the coordinator runs:
   `python -m tools.cad_sync accept RearLimbHolder "10x12 Dowel" --by HOLDER-PINHOLE --record <the new record>`. HOLDER-CAD's record `2026-12-26_holdercad.json` is out of date for these parts.
5. Confirm a shop for hardened 10 m6 x 12, or use 10 x 16 cut to 12. The Excel list is not rebuilt.
