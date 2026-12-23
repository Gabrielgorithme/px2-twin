# SEAR-ROUNDS-DRAFT: both rounds fit; the sear's two weak spots drop to u 0.76 and 0.79, edit script rehearsed

## Result (session 1, 2026-12-23)
Status: ready. Nothing saved in his CAD; all edits were on copies in Winder's `sw_jobs/SEAR-ROUNDS-DRAFT/`.
- **Nose-arm corner R0.75 -> R1.5: 305 -> 258 MPa at the 408 N shot, u 0.90 -> 0.76.**
- **Axle lugs R2.0 -> R2.2: axle bore 290 -> 266 MPa, u 0.86 -> 0.79.** Both converged (h 0.1 to 0.05: +0.7 %, +0.4 %).
  At 600 N: u 0.73 and 0.76. Slightly up: only low spots (outer junction 57 -> 62 MPa, u 0.18; lock-pin
  bore 92 -> 94 MPa, u 0.28).
- **Room over the swing: smallest 0.40 mm** (lug to release block, trigger at rest, sear about latched), 0.55 mm to both trigger
  halves, 1.47 mm to the block dowel; corner 0.69 mm to the nut stop sleeve. Guideline #19 is 0.2 mm.
- **Two differences from the spec's wording** (Decisions 1 to 3): the corner grows on both cheeks, because one mirrored
  sketch makes them; and the lug grows with its trigger-dowel-side flank, in the centre layer too. The flank
  that carries the sear spring's leg does not move.
- `edit.py` passed its rehearsal on a fresh copy: 0 rebuild errors, both sketches fully defined, bores, hook, stop lug and
  spring-side flank unchanged, 952.420 -> 959.171 mm3. Source `Components/Sear.SLDPRT` SHA-256
  `adea466f7b8d51fcd238f094cd31007b1f1e685616a60044381f929b1aae81cb`.
- Auditor, check first: Decisions 1 to 3, and how `room.py` picks reachable states.

## Numbers
Limits: 338 MPa fatigue at 408 N, 460 MPa at 600 N (#24); target u 0.85 (#23, design target). Stresses simulated (CalculiX), stiffest
stop block (98A secant 200 MPa), old and new on the same model. Source: `docs/fe/sear_stop/rounds.json`; old from `stop.json`.

| Spot (vM, MPa) | 408 N, h 0.1: old -> new | 408 N, h 0.05: old -> new | u | margin to 0.85 | 600 N, h 0.1: old -> new | u |
|---|---|---|---|---|---|---|
| nose-arm corner | 299 -> 256 | 305 -> **258** | 0.902 -> **0.762** | +12 % | 395 -> 335 | 0.727 |
| roller-axle bore | 291 -> 265 | 290 -> **266** | 0.858 -> **0.786** | +8 % | 382 -> 351 | 0.763 |
| nose-dowel bore | 259 -> 258 | 263 -> 261 | 0.777 -> 0.772 | +10 % | 342 -> 341 | 0.740 |
| stop-face foot R1.5 | 241 -> 239 | 240 -> 239 | 0.709 -> 0.708 | +20 % | 316 -> 317 | 0.689 |
| axle-lug layer step | 194 -> 189 | 190 -> 186 | 0.562 -> 0.549 | +55 % | 250 -> 242 | 0.525 |

The bore values leave out SEAR-7075B's 1.5 fretting factor, as before (SEAR-EDGE: report it, don't apply it); with it the axle bore
would be u 1.18 (was 1.29). It matters only if the axle is pressed in the cheeks. The latched case (SEAR-EDGE) was not re-solved.

Room (simulated, rigid, in-plane; geometry measured, `docs/cad/SEAR-ROUNDS-CAD/room.json`). Sear -3.5 to 48.5 deg open, trigger 0 to 22 deg,
all pairs with the roller outside the trigger group; nut 0 to 55 deg open at every sear angle.

| Neighbour | Corner, mm | Lugs and flank, mm | Where |
|---|---|---|---|
| TriggerReleaseBlock | 17.1 | **0.40** | sear 0.3 deg open, trigger 0 (same gap for the cheek beside the block) |
| TriggerLeft, TriggerRight | 11.5 | 0.55 | same |
| NutStopSleeve | **0.69** | 9.5 | sear 1.5 deg closed |
| StopBlock98A | 0.92 | 8.2 | sear 48.5 deg open |
| NutV2 | not at the same level | 0.98 | sear 48.5 deg open, nut at any angle |
| TriggerBlockDowel | 19.1 | 1.47 | sear 0.3 deg open, trigger 0 |
| Tensioner | 1.76 | 12.9 | sear 48.5 deg open |
| SearSpring (leg where it touches the sear) | 7.5 | 5.8 | contact flank unchanged |

FE keys: 408 N A/B/C 001816c20445e0cf / c9ce3f3af95506a5 / 0b5e6cb46797dd95; 600 N B 5c97c59e20517ed7.

Files: STEP before `docs/fe/inputs/Sear_2026-12-21.step` (exported from the source hash above), after
`docs/cad/SEAR-ROUNDS-CAD/Sear_rounds_2026-12-23.step`; `edit.py`, `edit.rehearsal.json`, `room.py` beside it; `docs/fe/sear_stop/rounds.py`.

## Decisions
- 2026-12-23 Decided: the corner on both cheeks, by D13, D15 and D19 of `CheekSketch`; alternative a separate -Y feature. Lock: edit the original
  sketch, never stack a patch. +0.08 mm3 per cheek; room checked on both sides. D13 alone tilts the flank, removes
  1.8 mm3 and breaks a fillet: do not type 1.5 into that dimension by itself.
- 2026-12-23 Decided: the spring-side flank stays where it is. With the lug tangent on both sides, the sear spring's leg (which rests on
  that flank) turned 0.39 deg at the latch. Its tangency becomes a 2.0 mm distance to the axle ("SpringFlank", one per
  sketch); the larger arc meets it at an outside corner of 155 deg, so no new inside corner.
- 2026-12-23 Decided: the centre layer follows on the dowel side (D7 of `Sketch1`). Otherwise the cheek stood up to 0.2 mm proud of it, a
  sharp step like those SEAR-EDGE rounded, and a second level to mill. D24, D25, D26, D29, D32 only keep the hook in place.
- 2026-12-23 Decided: not in `data/fe_fields/manifest.d`: the shape is not in his CAD yet, as SEAR-STOP-RESOLVE did for its trial.

## Next steps
For SEAR-ROUNDS-CAD (this PC): close the Sear, then `<mcp python> tools/cad_rehearse.py replay SEAR-ROUNDS-DRAFT docs/cad/SEAR-ROUNDS-CAD/edit.py`.
It needs a zip holding the source hash above. Then read back (959.171 mm3), clearance with the nearby trigger parts, and the picture.
`flat_mill_check` gives the same 12 FAIL as today (the R0.75 layer-step rounds, cut with the bull-nose, SEAR-EDGE).
