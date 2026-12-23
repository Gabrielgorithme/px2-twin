# DRYFIRE-GAINS: the four dry-fire shape gains and the cams' groove round are in his CAD; one spot in the limb clamp still yields a little

## Result (session 1, 2026-12-23)
Status: needs_human, for one question (last section). Everything else is done.
Decided: one new shape per part, the draft's, saved in his CAD with 0 rebuild errors. All u at the real cord's dry fire (cable 3481 N), `simulated`.
- **Cable knob lip:** u 1.01 -> **0.77** (rope wrap, main case), 1.20 -> **0.95** (cos law, upper band, not converged). Under 1 on both.
- **Rear limb holder:** 0.87 -> **0.79**. **Tensioner rear corner:** 0.87 -> **0.79** (0.83 on the draft audit's more cautious reading).
- **Tensioner knob slot edge stays at 0.88:** a longer nose only moves the peak. The higher knob clamp below takes about 0.01 off it (estimate).
- **Limb clamp:** bore end 1.09 -> 0.68-0.75, wall 1.00 -> 0.95; **the limb slot's face over the axle bore stays over yield, 1.03 -> 1.02.** No cheap shape
  helps there (Decisions). Elastic-plastic at yield 460: **0.10 % permanent strain at the surface, none below 0.3 mm**, over 1.4 x 1.0 mm.
- **Cams (added by the coordinator 12-23):** R0.2 round on the cable groove's sharp end corner, both cams. It reads 135 MPa at the 190 gr shot, u 0.40; the judged
  spots keep margin **1.32**.
- **Knob screws: 5.4-6.0 N·m (aim 5.7), 12.9 only, tightened twice, replaced after any dry fire** (was 5.0-5.6). `SHOPPING_LIST.md` and its CSVs updated.
- Backup: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-23_DRYFIRE-GAINS_run2.zip`; 7 of 208 CAD files differ from it.
Picture, old against new: `docs/cards/DRYFIRE-GAINS_done.png`. Auditor first: `docs/cad/DRYFIRE-GAINS/CHANGE_LOG.md`, `readback.json`, `docs/dryfire/gains/clamp_ep.json`.

## Numbers
Yield 460 MPa (7075-T6, ledger #24), 276 (holder, 6061-T6). Target u 0.85 (#23), fail line 1. Old and new in the same model.

| Quantity | Old | New | Label | Source |
|---|---|---|---|---|
| Knob lip, rope wrap / cos law, clamp 5.83 kN | 463 / 553 MPa, u 1.01 / 1.20 | 354 / 436, **0.77 / 0.95** | simulated, two meshes; cos law not converged (388 / 436) | `docs/dryfire/gains/knob.json` |
| Knob, lower edge of the cone under the head, same | 578 / 654 | 731 / 855 | simulated, not converged (sharp contact edge) | same, `lower_ring_MPa` |
| Rear holder, inner corner | 240, 0.87 | 218, **0.79** | simulated, converged | `docs/dryfire/gains/results.json` |
| Tensioner, rear corner | 398, 0.87 | 366, **0.79** | simulated; new on one mesh pass | same |
| Tensioner, knob slot edge | 407, 0.88 | unchanged, **0.88** | simulated | same |
| Clamp, axle bore end, tension | 502, 1.09 | 312-343, **0.68-0.75** | simulated, two meshes | same |
| Clamp, wall by the slot | 459, 1.00 | 437, **0.95** | simulated, two meshes | same |
| Clamp, slot face over the bore, elastic | 472, 1.03 | 468, **1.02** | simulated, two meshes (452 / 468) | same |
| Same, elastic-plastic: permanent strain at 0 / 0.02-0.15 / 0.15-0.3 / over 0.3 mm | - | 0.10 / 0.02 / 0.02 / 0 % | simulated, one density | `clamp_ep.json` |
| Same mesh, elastic, as a check of it | - | 473 (468 on the finer mesh, 1 % apart) | simulated | same |
| Clamp, bore under the pin's end (the known pressed mark) | - | 1.8 % at the wall, up to 0.6 mm deep over 0.1 % | simulated, one density | same |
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
- 2026-12-23 Decided: the clamp's slot face gets no further shape. The 2.2 mm of metal there is set by the axle's line, the 6 mm axle and the 5.00 mm limb in its
  5.10 slot; the R3 -> R8 round and the deeper bore moved it by 4 MPa; relieving the bore's end would shorten the axle's grip and raise the push there (reasoned, not solved).
- 2026-12-23 Decided: torque window up by 0.4 N·m, not friction; the thicker lip leaves the room for it. 10.9 screws are out: 1.08 against bending through.
- 2026-12-23 Decided: `MirrorLimbClamp` and `MirrorLeftCam` rebuilt from their originals and saved. Assemblies checked, not saved.
- 2026-12-23 Decided: cam round as its own feature, R0.2 (the largest asked), tried on a copy first and applied before its solve; the solve then confirmed it. It stands 0.2 mm
  below z -0.6 against the end wall only, as any round in that corner must; the cutter's rim needs a radius of 0.2 mm or more there (change log).
- 2026-12-23 Decided: no torque line in `docs/trigger_hw/bench_sheet.md`: it has none for the knob; the assembly note in `SHOPPING_LIST.md` carries it.

## Next steps
Coordinator: the seven parts need the next cad_sync read and accept (CAD-RESYNC-LAST), and the Excel copy of the shopping list needs `make_xlsx.py`. No `cad_sync` read was
made here: it opens the full PX2.

## Open for Gabriel
**Are you okay for letting the limb clamps keep a tiny permanent stretch after a dry fire, so that they stay the size they are?** Picture: `docs/cards/DRYFIRE-GAINS_clamp.png`.
(a) Yes: nothing changes; after a dry fire you also look at the four clamps. (b) No: a task moves the limb slot about 0.2 mm away from the axle (u about 0.85,
estimate), which shifts the limbs by as much and needs the bow's geometry checked again. Recommended: (a).
