# HOLDER-PINHOLE: 7075 holders and a 10 mm pin; both pin holes under the target at both ends of the tightening

## Result (session 3, 2026-12-27)
Status: ready. Gabriel 12-27: "Yes, 7075 for the two holders". **Saved in his CAD**, 0 rebuild errors, read back from disk.
- **Dry fire, the pin as he makes it, holder 7075-T6 (simulated):** holder's pin hole **u 0.58** (267 MPa) at the low end of the tightening, **u 0.52** (238 MPa) at the top;
  riser's pin hole u 0.48 and 0.43. Limit 460 MPa, target 0.85. No yield.
- **25 000 shots:** worst spot of the holder u 0.61, of the riser 0.33 (simulated).
- **Pin:** hardened 10 m6 x 16 cut to 12, maker's end in the riser, cut end outside, 0.5 mm out. The holder's note says how to cut it.
- **Found and fixed:** the two mates that hold the pins' depth were off in the Preload pose. On now in both; no part moved.
- **Cable knob washer:** an ordinary 200 HV 24 x 2 holds in a dry fire (0.1 to 0.2 % strain at one edge, no dent; simulated, its curve assumed). The 453 MPa behind "300 HV only" sat at a sharp corner of a one-piece nut and washer.
- **Seen on the way, not settled:** the arm's lower hole edge under that washer reads 306 to 377 MPa on four meshes and still rises (sharp 0.3 mm edge, assumed; pull taken high, 9.2 kN of clamp for 7.8 at most). MOUNT-TAKEUP read 212 to 235 at that hole with nut and washer in one piece. The washer's grade should not change it (argued: it stays elastic there but for one edge).
- **FE clamp fault (FE-CYL-PLANE):** not in these cases. They only have plane fixes, no `cyl` fix; three solved decks checked, no `*TRANSFORM`.
- **Not found:** a price for 12 mm 7075 plate. Amazon refused the page, the other shops opened don't list 12 mm.

Auditor first: `docs/cad/HOLDER-PINHOLE/CHANGE_LOG.md` (second edit), then `results.json` keys with `p10fin`.

## Numbers
Loads simulated; friction 0.1 (0.05 under the heads), preload, yield curves, pin end shape assumed. Limits 460 MPa (rule 24), fatigue 338 MPa 0 -> max; target u 0.85 (rule 23).
Mesh at the pin hole, mm: C = 1.0 with 0.3 at the worst spot, D = 0.6 with 0.3 there.

| Quantity | Value | u | Label | Source |
|---|---|---|---|---|
| Holder's pin hole, dry fire, 2.69 kN, mesh C / D | 256 / 267 MPa | 0.58 | simulated, two densities | `docs/dryfire/holder_pinhole/results.json` |
| Holder's pin hole, dry fire, 4.1 kN, mesh D | 238 MPa | 0.52 | simulated, one density | same |
| Worst elsewhere in the holder, 2.69 / 4.1 kN | 231 / 239 MPa | 0.50 / 0.52 | simulated, one density | same |
| Riser's pin hole, 2.69 / 4.1 kN | 221 / 199 MPa | 0.48 / 0.43 | simulated, one density | same |
| Riser metal between pin hole and rear thread, dry fire | 171 MPa (171 before this task) | - | simulated, one density | `shots.json` |
| Holder, 25 000 shots, 2.69 kN (two meshes) / 4.1 kN | rear rim | 0.61, 0.61 / 0.59 | simulated, two densities at 2.69 kN | `shots.json` |
| Riser, 25 000 shots, away from the threads | - | 0.33 | simulated, one density | `shots.json` |
| Saved pin before today (taper at both ends), 7075, 2.69 / 4.1 kN | 272 / 246 MPa | 0.59 / 0.53 | simulated | `results.json`, `p10new` |
| Washer 200 HV, 1.8 thick, 13 650 N: worst local plastic strain, four meshes | 0.09 / 0.09 / 0.14 / 0.18 % | - | simulated, curve assumed | `docs/dryfire/parts/washer.json` |
| Arm, lower edge of the knob's hole under that washer, four meshes | 306 / 332 / 347 / 377 MPa, still rising | 0.67 to 0.82 | simulated, **not converged**; 0.3 mm beside it 289 to 318 | `washer.json` |
| Pin to limbs / rear screw / front screw | 1.60 / 1.50 / 4.50 mm | park at 0.5 | measured in CAD | CHANGE_LOG |
| Holder mass | 34.76 -> 36.18 g | - | measured in CAD | CHANGE_LOG |

The 6061 results that led to the question, and session 1's trials: `docs/handoffs/_log/HOLDER-PINHOLE.md`.

## Decisions
- 2026-12-26 Decided: Ø10 x 12 pin; alternatives a longer Ø8 (no gain), other mouth chamfers (HOLDER-CAD: worse); why: the only one that lowers both holes, and the spec allows it.
- 2026-12-26 Decided: pin 1.5 mm back; alternative 0 or 1.0; why: at the same place the front screw's hole rose from 238 to 247 MPa.
- 2026-12-26 Decided: outer rear round R1; why: the pin's move took the rim behind the rear screw to u 0.85 at 25 000 shots.
- 2026-12-26 Decided: pin 0.5 mm out of the face; why: its 2 mm end taper left 2.2 mm of bearing in the holder, now 2.9; 246 -> 208 MPa on the same mesh.
- 2026-12-26 Decided: judge the holder with glue that only pushes; why: a bond that pulls hides the pin's tilt. Not in the spec: the auditor should weigh it.
- 2026-12-27 Decided: stop looking for a shape; why: 40 % more bearing length bought 8 %, a softer mouth made it worse, and thicker metal does not touch a peak at the hole's edge (that last one reasoned, not solved).
- 2026-12-27 Decided: judge the peak as read, not averaged along the hole; why: averaging would pass it, but it would be a new check written to pass.
- 2026-12-27 Decided (Gabriel): both holders in 7075-T6.
- 2026-12-27 Decided: pin cut from 10 x 16, maker's end in the riser, cut end outside, still 0.5 mm out; alternative flush; why: the mates, the riser's side and the room stay as they were, the holder bears on its whole thickness, and ±0.1 on the length does not matter.
- 2026-12-27 Decided: A. Riser saved with the two pin mates on in Preload; why: they were off there and nothing held the pins' depth.
- 2026-12-27 Decided: 200 HV washer under the cable knob's nut; alternatives flange nut, DIN 6340; why: it holds and is easy to buy.
- 2026-12-27 Decided: the full `cad_sync` read is left to CAD-RESYNC-MOUNT; why: it waits for this task, reads these parts, and one read covers all pending edits.

## Next steps
None for this task. For the coordinator:
1. CAD-RESYNC-MOUNT reads the parts (its step 6 names the holders: metal now 7075-T6, pin 10 x 12). After its read:
   `python -m tools.cad_sync accept RearLimbHolder "10x12 Dowel" --by HOLDER-PINHOLE --record <its record>`. HOLDER-CAD's record is out of date for these parts.
2. Rebuild his Excel order list (`docs/procurement/make_xlsx.py`); a test build to scratch passes (total 209.79 EUR unchanged). P43, K23 changed, P45 (the plate) is new.
3. The plate's price and temper, and the pin's 0.62 EUR (your reading of 12-27, page not reopened here), are to be read in the basket.
