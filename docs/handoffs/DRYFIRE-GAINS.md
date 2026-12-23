# DRYFIRE-GAINS: the dry-fire shape gains are in his CAD, all four limb clamps included; the judged spots are under yield

## Result (session 2, 2026-12-23)
Status: ready.
Decided: the easy clamp fix Gabriel asked for works and is applied: limb slot 0.10 mm further from the cam axle. All u at the real cord's dry fire (cable 3481 N), `simulated`.
- **Limb clamp:** slot face over the axle bore u 1.03 -> 1.02 (session 1) -> **0.98** (449 MPa on two meshes, yield 460). Wall 1.00 -> 0.95, bore end 1.09 -> 0.65-0.74.
  Under yield by only 2 %, above the 0.85 target; Gabriel had already accepted a small permanent strain there. The pressed mark under the pin's end stays.
- **Session 1 error, fixed:** its clamp edit reached two of the four clamps (`LimbClamp` has a second configuration, `Lower`). All four now have the new shape.
- **Bow:** brace and draw +0.006 mm, peak pull +1.1 N, limb strain +0.002 points. Axle to limb centre 7.75 -> 7.85 mm.
- **Knob lip** 1.01 -> **0.77** (rope wrap), 1.20 -> **0.95** (cos law, not converged). **Rear limb holder** 0.87 -> **0.79**. **Tensioner** corner 0.87 -> **0.79**; its slot edge stays **0.88**.
- **Cams:** R0.2 on the groove's end corner, u 0.40 (190 gr shot); judged spots keep margin **1.32**. **Knob screws:** 5.4-6.0 N·m, 12.9, replaced after a dry fire.
- Backups in `C:/Users/gabri/OneDrive/PX2/_backups/`: `PX2_backup_2026-12-23_DRYFIRE-GAINS_run2_round2.zip` (this session), `..._run2.zip` (before session 1).
Pictures: `docs/cards/DRYFIRE-GAINS_clamp.png`, `DRYFIRE-GAINS_done.png`. Auditor first: `docs/cad/DRYFIRE-GAINS/CHANGE_LOG.md`, `docs/dryfire/gains/clamp_shift.json`.

## Numbers
Yield 460 MPa (7075-T6, ledger #24), 276 (holder, 6061-T6). Target u 0.85 (#23), fail line 1. Old and new in the same model.

| Quantity | Old | New | Label | Source |
|---|---|---|---|---|
| Knob lip, rope wrap / cos law, clamp 5.83 kN | 463 / 553 MPa, u 1.01 / 1.20 | 354 / 436, **0.77 / 0.95** | simulated, two meshes; cos law not converged (388 / 436) | `docs/dryfire/gains/knob.json` |
| Knob, lower edge of the cone under the head, same | 578 / 654 | 731 / 855 | simulated, not converged (sharp contact edge) | same, `lower_ring_MPa` |
| Rear holder, inner corner | 240, 0.87 | 218, **0.79** | simulated, converged | `docs/dryfire/gains/results.json` |
| Tensioner, rear corner | 398, 0.87 | 366, **0.79** | simulated; new on one mesh pass | same |
| Tensioner, knob slot edge | 407, 0.88 | unchanged, **0.88** | simulated | same |
| Clamp, axle bore end, tension | 502, 1.09 | 341 / 300, **0.74 / 0.65** | simulated, two meshes, not within 5 % | `docs/dryfire/gains/clamp_shift.json` |
| Clamp, wall by the slot | 459, 1.00 | 437 / 433, **0.95** | simulated, converged | same |
| Clamp, slot face over the bore, elastic | 472, 1.03 (session 1: 452-473) | 449 / 449, **0.98** | simulated, converged (h 0.25 / 0.15) | same |
| Brace / draw / peak pull with the axle 0.10 mm further out | - | +0.006 mm / +0.006 mm / +1.1 N | simulated, limb E 35 | `docs/dryfire/gains/clamp_shift_bow.json` |
| Session 1's clamp (superseded), elastic-plastic: permanent strain at 0 / 0.02-0.15 / 0.15-0.3 / over 0.3 mm | - | 0.10 / 0.02 / 0.02 / 0 % | simulated, one density | `clamp_ep.json` |
| Session 1's clamp, same mesh, elastic, as a check of it | - | 473 (468 on the finer mesh, 1 % apart) | simulated | same |
| Clamp, bore under the pin's end (the known pressed mark), session 1's clamp | - | 1.8 % at the wall, up to 0.6 mm deep over 0.1 % | simulated, one density | same |
| Cam, groove end corner, 190 gr shot | 185-265 MPa, rising | 135, u **0.40** (limit 338) | simulated, one density (h 0.025) | `cam_groove_end.json` |
| Cam, judged spots: floor end / hub / post foot | 255 / 253 / 250 | 255 / 252 / 251, margin **1.32** (1.3 asked) | simulated, h 0.06 | same |

**Knob screw at 3481 N** (hand model of BOW-PAPER, K 0.16-0.20, all `assumed`; `docs/dryfire/rejudge/rejudge.py` functions):

| Torque | Clamp | Friction needed to keep the head seated (4432 N without) | 12.9 at the 190 gr shot | Bending through in a dry fire, 12.9 |
|---|---|---|---|---|
| 5.0-5.6 N·m (old) | 4.17-5.83 kN | 0.03 at the low end | 1.35 | 1.34 |
| **5.4-6.0 N·m (new)** | 4.50-6.25 kN | **none** as tightened; 0.2 still holds it at 2.95 kN | 1.31 | 1.32 |

At 6.25 kN the lip reads at most 365 MPa (0.79), 447 (0.97) on the cos law, and the cone's lower edge about 760 / 885 MPa (extrapolated from the 4.17 and 5.83 kN
cases). That edge will bed in, and a short screw loses clamp when it does: 8-13 um of settling would cost about 1.2-2 kN (hand estimate, assumed stiffness),
which would lean on friction again. Hence "tighten, take out, tighten again", and "check the knob seat" after a dry fire.

**Clearances after the edit** (CAD): screw head to cable 1.55 mm (1.26 before), to the Tensioner 2.05 (1.74); nothing else within 8 mm; tip 1.0 mm past the nut, 5.0 mm
of thread. The head is 0.4 mm higher. These replace the draft's 1.00 / 4.05, which measured the added cone metal, not the head. Clamp to cam 0.40, holder and clamp hits: only
the screws' threads and the limb seats, none at the new metal.

**Bolt guide, step 5:** the string pushes the guide's wall with 140 N going forward (113-166 over string mass and tension) and 88 N coming back (71-105); the wall pushes back
on the string as hard. `simulated`, done by BOLT-GUIDE-WALL-CAD on the current 1.98 mm wall, so not redone by hand.

**Bearings, step 7:** axle 1814 N: Koyo HK0608 u 0.93 (C0 1.95 kN), SKF 1.05 (C0 1.73 kN, distributor listings; SKF's own sheet not read), so the SKF is dropped as a spare.

## Decisions
- 2026-12-23 Decided (replaces session 1's "no further shape"): limb slot 0.10 mm further from the axle, one dimension (`D3@Sketch1` 3.0 -> 3.1), which also thickens the
  wall on the axle's side. The far wall (2.0 mm, 222 MPa) needs nothing. The gain is 4-5 %, less than session 1's estimate suggested; no second step, as the coordinator set.
- 2026-12-23 Decided: Gabriel's acceptance ("if there's an easy for apply it, otherwise it's fine") stays on record for that spot: 2 % is less than the load's uncertainty.
- 2026-12-23 Decided: `Lower` and `MirrorLimbClamp1` get the same shape: the same approved change, on the clamps session 1 missed.
- 2026-12-23 Decided: `A. Cam` and `MirrorA. Cam` saved; eight fixed parts in `MirrorA. Cam` moved 0.1 mm with their clamp, else it cut into its cap and the axle.
- 2026-12-23 Decided: torque window up by 0.4 N·m, not friction; the thicker lip leaves the room for it. 10.9 screws are out: 1.08 against bending through.
- 2026-12-23 Decided: `MirrorLimbClamp` and `MirrorLeftCam` rebuilt from their originals and saved.
- 2026-12-23 Decided: cam round as its own feature, R0.2 (the largest asked), tried on a copy first and applied before its solve; the solve then confirmed it. It stands 0.2 mm
  below z -0.6 against the end wall only, as any round in that corner must; the cutter's rim needs a radius of 0.2 mm or more there (change log).
- 2026-12-23 Decided: no torque line in `docs/trigger_hw/bench_sheet.md`: it has none for the knob; the assembly note in `SHOPPING_LIST.md` carries it.

## Next steps
Coordinator: the next cad_sync read and accept (CAD-RESYNC-LAST) covers eight parts and two assemblies, and should carry the axle offset 7.76 -> 7.86 mm of the
draw model (`TipGrip`, snapshot); until then the twin's brace is 0.006 mm off. The Excel copy of the shopping list needs `make_xlsx.py`.
The full PX2 was not opened here (it has crashed SolidWorks); its mates (read 12-07) hold the clamp's slot on the limb.
