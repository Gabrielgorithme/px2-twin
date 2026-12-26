# DRYFIRE-HITS: the string stays ahead of the bow's rear end, but it knocks the bolt guide out of its pockets

## Result (session 1, 2026-12-26)
Status: ready. `simulated` on `assumed` inputs, 30 sets of inputs, cords whole, no dry fire measured.

**Safety sentence (proposed):** "Never shoot without a bolt: the string whips over and around the front and middle of the bow, up to 10 cm above it, the bolt guide can be thrown upward, and the string or a cable may break; keep face and fingers away from above the bow, from the stowed lever and from the cams. If it happens, replace string and cables, and check the guide, the hold-down arm's screw and the plate edges before the next shot."

- **Reach:** the string gets past the BoltHoldArm in 5 runs of 60 (2 under it, 3 over). Furthest back x -246 mm, 133 mm ahead of the bow's rear end. An unbroken string can never pass x -340, 38 mm ahead of it.
- **Hands and face:** pistol grip 62 mm clear, rear loop 93 mm. A hand on the stowed lever, or anything above the bow, is in its path. **A broken cord's ends are not covered.**
- **New: nothing holds the bolt guide down.** The hits bounce it out of its open pockets in 29 runs of 30, at 1.7 m/s typical, 7.5 at most (8.5 g). It may bend: 110 MPa typical while seated, 484 worst, more once loose, against 276 yield.
- Plates, front lock, hook and arm hold (u 0.75 at most). Not settled: a 1.3 mm web beside the carriage's notch, and the nut, which is not in the model.
- Auditor: check first `docs/dryfire/hits/README.md` 2 and 3, and that `swing/model.py` with its new options off repeats the old run (0.0 N, `runs.json` `same`).

## Numbers
Loads are both sides together; typical / 9 in 10 / worst of 30. How each was found: `docs/dryfire/hits/README.md` 1.

| Part | Load, N | Limit | u | Verdict | Label | Source |
|---|---|---|---|---|---|---|
| Bolt guide, seated | 452 / 955 / 1750 | 276 MPa | 0.40 / 0.96 / 1.75 | inspect, replace if bent | simulated, beam | hits/parts.json |
| Bolt guide, loose | same | 276 MPa | 1.19 / 1.92 / 3.39 | same | simulated, beam, rough | same |
| OutPlateV2, top strip | 363 / 674 / 1610 | 460 MPa | 0.22 / 0.35 / 0.75 | nothing | simulated, beam + FE check | same; hits/fe_check.json |
| IgliCoating, top edge | same | 60 MPa | 0.86 / 1.68 / 2.5 | inspect the edge | hand | README 1 |
| MidPlateV2, top strip | 14 / 234 / 676 | 460 MPa | 0 / 0.07 / 0.15 | nothing | simulated, beam | hits/parts.json |
| MidPlateV2, front horn | 0 / 20 / 1720 | 460 MPa | worst 0.40 | nothing | hand | README 1 |
| FrontLock, taking it alone | 0 / 20 / 1720 | 369 MPa, screw shear | worst 0.52 | nothing | hand, bound | README 1 |
| PlateSliderV3, hook tip | 0 / 333 / 1070 | 460 MPa | worst 0.24 | nothing | hand | README 1 |
| MidPlateV2, notch web | same hits | 460 MPa | not settled | inspect | - | README 1 |
| BoltHoldArm | 280 at most | 460 MPa | worst 0.40 | nothing | simulated, beam | hits/parts.json |
| Its hinge screw M2x10 | same | 640 MPa (8.8 assumed) | worst 0.53 | inspect | hand | same |
| String's furthest back | - | rear end x -378 | x -246 | 133 mm short | simulated | hits/reach.json |
| Same, any unbroken string | - | rear end x -378 | x -340 | 38 mm short | geometry | same |

**Simplest fix, described only:** hold the guide down in its pockets, for example a cross pin or small screw through each pair of lugs and the MidPlates. Compound alone is not shown to hold. No stop is needed for the string: it does not reach the grip or the rear end. A new CAD change, so Gabriel's to accept, and not sized here.

Rule 28 ("no yield, no fracture") is a real limit: the guide breaks it, as STRING-SWING already said (4 draws of 30 over yield there; 3 here while seated, 18 counting the loose guide).

## Decisions
- 2026-12-26 Decided: OutPlateV2 added to the list; its edge, not MidPlateV2's, takes most of the legs' hits.
- 2026-12-26 Decided: guide and top strip allowed to move in the string's way, since both passed u 0.6 when held still (strip 1.53 at worst); alternative a still FE load, which ignores that a hit lasts a fraction of a millisecond.
- 2026-12-26 Decided: `swing/model.py` extended with options off by default rather than copied.
- 2026-12-26 Decided: runs read up to a 2 % energy error (STRING-SWING took 1 % for its peak force); why: reach and part loads need less precision.
- 2026-12-26 Decided: guide's solid FE dropped (its export did not mesh in 8 min); two solves waiting on Winder withdrawn, the strip solved here. No twin field registered.
- 2026-12-26 Decided: face measured against the bow's rear end; no file says where his face is.

## Next steps
None needed to close. Open: the guide's hold-down (new CAD change) and the notch web, which needs OutPlateV2's own outline in the model's deck.
