# AXLE-BEND: a dry fire bends the cam axle at about 1690 MPa, not 695; today's steel can't be shown to hold it with margin, a harder pin of the same size can

## Result (session 1, 2026-12-23)
Status: needs_human (one purchase). CAD, limits and allowables unchanged.
- **Axle bending, limbs' twist included, `simulated`** (beam and rod model in time): rest 31, full draw 205, 190 gr shot 534, **dry fire 1690 MPa** (1600-1870 over the
  variations). The old table's 695 MPa used the 17.2 mm between the bores; the load comes from the limbs, 43.2 mm apart.
- **Dry fire against yield: u 0.83 to 1.20.** Sources for this steel read 2030 (60 HRC) and 1400 MPa (lowest). No source gives a bending yield for a needle roller, so
  the 0.85 target can't be shown. At 1400 MPa the bend left is under 1 um across the bearing (hand). Fracture: u 0.39 on a bend test, 0.96 on NTN's working value.
- **25 000 cycles (5000 shots x 5): holds**, u 0.54 on NTN's pulsating stud value, the most cautious source.
- **Side effects.** Limb strain at full draw rises by at most 0.02 points: 0.755 % against 0.77 %. Cam room: the clamp's face comes 0.21 mm nearer at a shot, 0.35 mm in
  a dry fire, of 0.40. Bearing: the axle's slope at the needles' ends is 2 (full draw), 5 (shot) and 16 (dry fire) times NTN's 1/2000 guideline; needle ends carry about
  1.3-1.5 times the mean (`assumed`, hand).
- **Best option:** the same 6 x 25 axle in powder high-speed steel, cut from a stock punch: dry fire u 0.54, nothing else changes.
- The page's axle row now reads 1690 MPa at the dry fire on the unchanged 1300 MPa: u 1.30 (was 0.53, and 1.12 on the CAD's soft steel).
Auditor first: `docs/axle_bend/dyn.py`, `model.py`, `results.json`, `SOURCES.md`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Axle moment, dry fire: no limb stiffness, static | 45 600 Nmm, 2150 MPa (hand equals model) | - | - | hand | results.json `hand_check` |
| Axle bending, rest / full draw / shot / dry | 31 / 205 / 534 / 1690 MPa | 1400-2200 yield | dry 1.20-0.77 | simulated | results.json `today` |
| Same, highest single variation (load +10 %) | - / 225 / 590 / 1860 MPa | same | dry 1.33-0.84 | simulated | `variations` |
| Dry fire, limbs left out / no end stop | 2920 / 1870 MPa | - | - | simulated | `variations` |
| Clamp's lean, shot / dry | 17 / 43 mrad | - | - | simulated | `today` |
| Limb twist, 190 gr shot, static | 0.95 deg | - | - | simulated | `static_large_turns_shot` |
| Limb strain, full draw | 0.737 + 0.018 = 0.755 % at most | 0.77 % | 0.98 | simulated | `today`, fe_limb_results.json |
| Clamp face towards the cam, shot / dry | 0.21 / 0.35 mm | 0.40 mm (CAD) | 0.19 / 0.05 left | simulated, clamp rigid | `today` |
| Needle bearing, mean load, shot | 1814 N | C0 1950 N | 0.93 | catalogue | side.json |
| Option: high-speed steel 6 x 25, dry fire | 1690 MPa | 3150 at 62 HRC | 0.54 | simulated / maker's plot | `options` |
| Option: 8 mm axle, dry fire | 732 MPa | 2030 (1400) | 0.36 (0.52) | simulated | `options` |
| Option: clamps tied, 1e6 / 4e6 N mm/rad per clamp | 1130 / 783 MPa | 2030 (1400) | 0.56 / 0.39 (0.81 / 0.56) | simulated | `options` |

Lengths (sketch `docs/axle_bend/lengths.png`): `PX2_2026-12-22_as_saved.STEP` for axle, cam, limbs, clamps; `LimbClamp_s31.step` for the clamp, whose saved part still has
the hash in `docs/cad/DRYFIRE-GAINS/readback.json` (d8b72cd8). The two limbs of a side are joined only through the clamps and the axle. Not confirmed: the needles' length (6.0, `assumed`).

Options, least disturbance first:
1. Harder steel, same size: +0.1 g; two punches (one makes both axles, one spare), about 20-30 EUR (`assumed`: "from 9.47 EUR" each, exact price not read). Cutting and rounding the ends by hand.
2. Limbs' load nearer the cam: 1 mm nearer takes about 5 % off (hand), and needs new limb holders. The strip can't take the load off its middle without twisting.
3. Clamps tied beyond the cam: the cam reaches about 36 mm from the axle, so four arms of 40 mm or more: roughly 15 g more on each limb tip (hand), slower bolt, new parts, changed look.
4. 8 mm axle: its bearing needs a 12 mm hole, which breaks into a groove of the cam's hub (`docs/reviews/CAM_BEARING_2026-12-14.md`): new cams, clamps and bearings.

How sure: the model was checked against the hand moment (equal), against CLAMP-BORE's 3D solve with the limb left out (lean 49 against 46.7 mrad, stress 2150 against
2160-2240 MPa), and the limb's stiffness against a second formulation (within 0.1 %). The peak comes from the clamp rocking on the axle (about 0.5 ms) as the load rises in 0.25 ms:
damping 0-10 % moves it 1710-1600 MPa. No 3D solve was run for the options: only the steel changes in the best one, so the bending is the same.

## Decisions
- 2026-12-23 Decided: solve in time, not only at rest; the limb's twist is too slow (about 3 ms) to follow a dry fire, so the static answer is not the peak.
- 2026-12-23 Decided: the table keeps its 1300 MPa limit (allowables are Gabriel's); the sourced band is in the row's note. Both 17.2 mm rows are kept as superseded.
- 2026-12-23 Decided: geometry first was tried (options 2-4); each needs new cams, holders or arms. The steel is the smaller change.
- 2026-12-23 Decided: `docs/cards/DRYFIRE-REJUDGE.png` not redrawn: it is the picture of a question already asked.

## Next steps
1. On a yes: confirm price and hardness (60 HRC or more) of the d 6.00 x 71 ASP23 punch, change P17 in the shopping list, then set the row's allowable with Gabriel.
2. CLAMP-BORE's dent can be judged now: the axle's size stays, and its load on the clamp is lower than that solve's (moment 35 800 against 45 600 Nmm).

## Open for Gabriel
Are you okay for changing the cam axle's steel (same 6 x 25 size, cut from a bought punch, about 20-30 EUR), for keeping the axle straight after a dry fire?
Picture: `docs/cards/AXLE-BEND.png`.
