# AXLE-BEND: a dry fire bends the cam axle at about 1700 MPa; cut from a hard punch it holds at u 0.54, and it must be 26.1 long, not 25, to keep the clamps off the cam

## Result (session 2, rework 2, 2026-12-23)
Status: ready. No question left. **His CAD still has the 25 mm axle: the edit is queued as AXLE-LENGTH-CAD**. Nothing ordered.
- **Correction:** the first version used the clamp of 12-22 (bore 8.0 deep). His saved clamp is 8.5 deep, which leaves 0.6 mm past each axle end, not 0.1. The axle's ends are what stop the clamps
  sliding onto the cam. Lengths now come from the saved parts' exports, with a test.
- **With the 25 mm axle the clamps touch the cam** (room 0.40 mm, `simulated`): resting on it at full draw, about 240 N at the 190 gr shot, 2.2 kN in a dry fire.
- **Fix: axle 26.1 +-0.1, ends R1.** The clamps move 0.09 / 0.15 / 0.30 mm at full draw / shot / dry fire: no contact. At 26.0: 0.14 / 0.21 / 0.35. Worst stack tried
  (26.0, soft bed, loose bore): 0.25 at the shot, but 0.41 in a dry fire, just touching.
- **Bending, `simulated`:** rest 31, full draw 204, shot 526, **dry fire 1700 MPa** (1620-1860 over the variations). The old 695 MPa used 17.2 mm between the bores; the limbs are 43.2 apart.
- **Steel: ASP23 punch 6.00 h6 x 100, 22.55 EUR** + shipping (Gabriel 12-23: "Ok if it can reasonably be bought"), two axles and a spare. Dry fire **u 0.54** on 3150 MPa bend yield, fracture 0.32,
  25 000 cycles 0.55 on HSS-FATIGUE's 951.6 MPa (M2; that ASP23 does as well is `assumed`).
- **Limb strain at full draw:** at most 0.755 % of 0.77 %. Bearing P30 unchanged, u 0.93. Clamp dent accepted by Gabriel ("Ok", 12-23).
Auditor first: `docs/axle_bend/geometry.json`, `dyn.py` (both stops), `results.json` `today` / `chosen` / `variations`; P17 and P17F.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Clamp bore depth; floor from the cam's middle | 8.5; 13.1 mm | - | - | saved CAD | geometry.json |
| Clamp towards the cam, 25 mm axle, full draw / shot / dry | 0.40 / 0.40 / 0.44 mm | 0.40 | touches | simulated | results.json `today` |
| Same with nothing in the way | 0.59 / 0.76 / 0.96 mm | 0.40 | - | simulated | `options` |
| **Same, 26.1 axle** | 0.09 / 0.15 / 0.30 mm | 0.40 | 0.31 / 0.25 / 0.10 left | simulated, clamp rigid | `chosen` |
| Same, gap 0.15 (bores 0.05 deeper too) | 0.20 / 0.26 / 0.36 mm | 0.40 | 0.04 left at the dry fire | simulated | `variations` |
| Fallback roller 6 x 25.8 | 0.25 / 0.32 / 0.43 mm | 0.40 | touches in a dry fire only | simulated | `options` |
| Axle bending, rest / full draw / shot / dry | 31 / 204 / 526 / 1700 MPa | 3150 yield | dry 0.54 | simulated / maker's plot | `chosen`, SOURCES.md |
| Same, highest single variation (load +10 %) | - / 224 / 575 / 1860 MPa | 3050 (plot -100) | dry 0.61 | simulated | `variations` |
| Fracture, dry fire | 1700 MPa | about 5350 | 0.32 | simulated / maker's plot | SOURCES.md |
| 25 000 cycles, shot (load +10 %) | 526 (575) MPa | 951.6 (M2) | 0.55 (0.60) | simulated / sister steel | hss_fatigue/allowable.json |
| Bending with the 25 mm axle, dry | 1440 MPa (cam carries part) / 1760 (cam left out) | - | - | simulated | `today`, `options` |
| Limb strain, full draw | 0.737 + 0.018 = 0.755 % at most | 0.77 % | 0.98 | simulated | `chosen`, fe_limb_results.json |
| Axle end on the bore's floor, shot / dry | 127 / 743 N, about 35 / 200 MPa | 460 | 0.07 / 0.43 | simulated / hand (3.8 mm2) | `chosen` |
| Needle bearing at the shot; slope against NTN's 1/2000 | 1814 N; 4.4 times | C0 1950 N | 0.93 | catalogue / hand | side.json |
| Strength row, dry fire, old -> new | 1686 -> 1696 MPa | 1300 -> 3150 | 1.30 -> 0.54 | simulated | rejudge/table.md |
| Option: 8 mm axle, dry fire | 713 MPa | 2030 (1400) | 0.35 (0.51) | simulated | `options` |
| Option: clamps tied, 1e6 / 4e6 N mm/rad per clamp | 1160 / 848 MPa | 2030 (1400) | 0.57 / 0.42 (0.83 / 0.61) | simulated | `options` |

Lengths (sketch `docs/axle_bend/lengths.png`): `geometry.py` measures `LimbClamp_s31.step` and `LeftCam_gr02.step` (the parts saved 12-23) and takes the axle and the clamps' place along it from
the 12-22 CAD. The cam's flat faces are taken as reaching under all four corners of the clamp's face (safe side). Friction in the bores is left out: it would slow the slide, not stop it reliably.
Not confirmed: the needles' length (6.0, `assumed`).

Options, least disturbance first:
1. **Chosen.** Harder steel, 1.1 mm longer: +0.3 g; one 100 mm punch, 22.55 EUR + shipping. Three cuts and rounded ends by hand.
2. Limbs' load nearer the cam: 1 mm nearer takes about 5 % off (hand), and needs new limb holders. The strip can't take the load off its middle without twisting.
3. Clamps tied beyond the cam: the cam reaches about 36 mm from the axle, so four arms of 40 mm or more: roughly 15 g more on each limb tip (hand), slower bolt, new parts, changed look.
4. 8 mm axle: its bearing needs a 12 mm hole, which breaks into a groove of the cam's hub (`docs/reviews/CAM_BEARING_2026-12-14.md`): new cams, clamps and bearings.

How sure: with no limb stiffness the model equals the hand moment, and is near CLAMP-BORE's 3D solve (lean 49 against 46.7 mrad, stress 2150 against 2160-2240 MPa); the limb's
stiffness agrees with a second formulation (0.1 %). With the old 0.1 mm gap the changed code gives the old numbers back. Damping 0-10 % moves the dry-fire peak 1710-1620 MPa.
The push on the cam depends on an assumed contact stiffness; that it touches does not.

## Decisions
- 2026-12-23 Decided: solve in time, not only at rest; the limb's twist is too slow (about 3 ms) to follow a dry fire, so the static answer is not the peak.
- 2026-12-23 Decided: both 17.2 mm rows are kept as superseded.
- 2026-12-23 Decided: geometry first was tried (options 2-4); each needs new cams, holders or arms. The steel is the smaller change.
- 2026-12-23 Decided: `docs/cards/DRYFIRE-REJUDGE.png` not redrawn: it is the picture of a question already asked.
- 2026-12-23 Decided (Gabriel, "Ok if it can reasonably be bought"): P17 is the ASP23 punch. The 100 mm rather than the 71: 6.41 EUR more buys the spare.
- 2026-12-23 Decided: 17 mm by the head is thrown away, not 10. The maker gives the head as 45-55 HRC and 2.2 mm long but not how far the soft zone runs; three cuts need 83 mm.
- 2026-12-23 Decided: axle row 1300 -> 3150 MPa, the low end of the hardness band. 3150 is added to the approved allowables listed in `test_table_has_no_threshold_of_its_own`, with its source,
  as HSS-FATIGUE did for 951.6: the note for this session orders the value. No check is loosened; confirmed by the coordinator 12-23.
- 2026-12-23 Decided: the superseded value is kept in the row's note, not as a second row: the page must show the worst "Axle pin" row, and that would be the old steel.
- 2026-12-23 Decided (rework): axle 26.1 +-0.1 instead of 25, ends rounded R1. Alternatives: bores back to 8.0 deep (undoes DRYFIRE-GAINS), washers in the bores (more parts). The axle isn't cut
  yet, so its length costs nothing. R1 keeps the end of its straight part at 12.05 mm from the cam's middle, as in CLAMP-BORE's solve (12.0), so the dent he accepted stands; no new solve.
- 2026-12-23 Decided (rework): his CAD is not edited here (the spec forbids it). The length is geometry that adds margin (lock, Gabriel 12-21: done without asking), so it goes to a CAD worker.
- 2026-12-23 Decided (rework 2): `geometry.py` puts the Windows PATH back after gmsh (the repo's existing helper), with a test: gmsh had left later tests in the same process without git. No number changed.

## Next steps
AXLE-LENGTH-CAD (queued by the coordinator): `6X25` and `Mirror6X25`: length 25 -> 26.1, kept centred on the cam, end rounds R0.5 -> R1. Free space at the new ends: 0.5 mm to the cap, 2.7 to the limb.
After the merge the Excel copy in OneDrive can be rebuilt: `python docs/procurement/make_xlsx.py` (a trial copy matched every price, total 209.79).
