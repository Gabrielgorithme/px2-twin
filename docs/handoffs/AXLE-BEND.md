# AXLE-BEND: a dry fire bends the cam axle at about 1690 MPa, not 695; the axle is now cut from a hard punch and holds at u 0.54

## Result (session 2, 2026-12-23)
Status: ready. No question left. CAD unchanged; nothing ordered.
- **Gabriel 12-23 ~19:05 on the harder steel: "Ok if it can reasonably be bought".** It can: one ASP23 punch, 6.00 h6 x 100, No. 63814, **22.55 EUR** with VAT at Scholz
  Mechanik (Germany), shipping not shown (price read by the coordinator 12-23). It gives both 6 x 25 axles and a spare.
- **Axle bending, limbs' twist included, `simulated`:** rest 31, full draw 205, 190 gr shot 534, **dry fire 1690 MPa** (1600-1870 over the variations). The old 695 MPa
  used the 17.2 mm between the bores; the load comes from the limbs, 43.2 mm apart.
- **Dry fire with the new steel: u 0.54 on yield** (3150 MPa at 62 HRC, the low end of the punch's 64 +-2, read off the steel maker's plot, +-100); worst variation 0.61.
  Fracture 0.32 (about 5350 MPa, same plot). Old roller: 1.30 on the table's 1300 MPa, 0.83-1.20 on sourced yields.
- **25 000 cycles: u 0.56** on 951.6 MPa (0 to max), HSS-FATIGUE's sourced value for M2 high-speed steel at about 63 HRC. No figure for ASP23 itself was found; that the powder grade does as well is `assumed`.
- **Side effects (same for both steels):** limb strain at full draw at most 0.755 % of 0.77 %; the clamp comes 0.21 mm (shot) and 0.35 mm (dry fire) nearer the cam, of 0.40;
  the axle's slope at the needles is 2 / 5 / 16 times NTN's 1/2000 guideline (full draw / shot / dry fire). The bearing P30 stays, u 0.93 at the shot.
- **Clamp dent in a dry fire: he accepted it ("Ok", 12-23)**, about 0.02 mm (CLAMP-BORE).
- Changed: P17 in the shopping list (cutting note, roller kept as fallback P17F, counted total 187.24 -> 209.79 EUR), the axle's strength row, `SOURCES.md`.
Auditor first: `test_effort.py`'s list of allowables gained 3150 (Decisions); then `docs/axle_bend/dyn.py`, `model.py`, `SOURCES.md`.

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
| **Chosen: ASP23 6 x 25, dry fire, yield** | 1690 MPa | 3150 at 62 HRC | **0.54** | simulated / maker's plot | `options`, SOURCES.md |
| Same, fracture | 1690 MPa | about 5350 | 0.32 | simulated / maker's plot | SOURCES.md |
| Same, 190 gr shot, 25 000 cycles | 534 MPa | 951.6 (M2, HSS-FATIGUE) | 0.56 | simulated / sister steel's value | hss_fatigue/allowable.json |
| Strength row, dry fire, old -> new | 1690 MPa | 1300 -> 3150 | 1.30 -> 0.54 | simulated | rejudge/table.md |
| Option: 8 mm axle, dry fire | 732 MPa | 2030 (1400) | 0.36 (0.52) | simulated | `options` |
| Option: clamps tied, 1e6 / 4e6 N mm/rad per clamp | 1130 / 783 MPa | 2030 (1400) | 0.56 / 0.39 (0.81 / 0.56) | simulated | `options` |

Lengths (sketch `docs/axle_bend/lengths.png`): `PX2_2026-12-22_as_saved.STEP` for axle, cam, limbs, clamps; `LimbClamp_s31.step` for the clamp, whose saved part still has
the hash in `docs/cad/DRYFIRE-GAINS/readback.json` (d8b72cd8). The two limbs of a side are joined only through the clamps and the axle. Not confirmed: the needles' length (6.0, `assumed`).

Options, least disturbance first:
1. **Chosen.** Harder steel, same size: +0.1 g; one 100 mm punch, 22.55 EUR + shipping. Three cuts and rounded ends by hand.
2. Limbs' load nearer the cam: 1 mm nearer takes about 5 % off (hand), and needs new limb holders. The strip can't take the load off its middle without twisting.
3. Clamps tied beyond the cam: the cam reaches about 36 mm from the axle, so four arms of 40 mm or more: roughly 15 g more on each limb tip (hand), slower bolt, new parts, changed look.
4. 8 mm axle: its bearing needs a 12 mm hole, which breaks into a groove of the cam's hub (`docs/reviews/CAM_BEARING_2026-12-14.md`): new cams, clamps and bearings.

How sure: the model was checked against the hand moment (equal), against CLAMP-BORE's 3D solve with the limb left out (lean 49 against 46.7 mrad, stress 2150 against
2160-2240 MPa), and the limb's stiffness against a second formulation (within 0.1 %). The peak comes from the clamp rocking on the axle (about 0.5 ms) as the load rises in 0.25 ms:
damping 0-10 % moves it 1710-1600 MPa. No 3D solve was run for the options: only the steel changes in the best one, so the bending is the same.

## Decisions
- 2026-12-23 Decided: solve in time, not only at rest; the limb's twist is too slow (about 3 ms) to follow a dry fire, so the static answer is not the peak.
- 2026-12-23 Decided: both 17.2 mm rows are kept as superseded.
- 2026-12-23 Decided: geometry first was tried (options 2-4); each needs new cams, holders or arms. The steel is the smaller change.
- 2026-12-23 Decided: `docs/cards/DRYFIRE-REJUDGE.png` not redrawn: it is the picture of a question already asked.
- 2026-12-23 Decided (Gabriel, "Ok if it can reasonably be bought"): P17 is the ASP23 punch. The 100 mm rather than the 71: 6.41 EUR more buys the spare.
- 2026-12-23 Decided: 20 mm by the head is thrown away, not 10. The maker gives the head as 45-55 HRC and 2.2 mm long but not how far the soft zone runs; three cuts need only 80 mm.
- 2026-12-23 Decided: axle row 1300 -> 3150 MPa, the low end of the hardness band. 3150 is added to the approved allowables listed in `test_table_has_no_threshold_of_its_own`, with its source,
  as HSS-FATIGUE did for 951.6: the note for this session orders the value. No check is loosened; the coordinator should confirm this line.
- 2026-12-23 Decided: the superseded value is kept in the row's note, not as a second row: the page must show the worst "Axle pin" row, and that would be the old steel.

## Next steps
None. After the merge the Excel copy in OneDrive can be rebuilt: `python docs/procurement/make_xlsx.py` (a trial copy matched every price, total 209.79).
