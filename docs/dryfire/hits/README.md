# DRYFIRE-HITS: what the loose string hits in a dry fire, and how far back it gets

`simulated` on `assumed` inputs, limb E 37 GPa, cord EA 313 kN, no bolt, nothing measured. STRING-SWING's bow and its 30 sets of inputs, run to 120 ms (it stopped at 60). Parts from his CAD's export px2_2026-12-25.

    python -m docs.dryfire.hits.study same | draws | gives     then  .parts ; .reach ; .fe_check

- `behind.py`: the hold-down arm on its hinge and spring, and the fixed parts behind x -178, cut from the export. `study.py`: the runs. `parts.py`: stresses. `reach.py`: distances.
- `draws`: guide and plates stand still. `gives`: the guide can bend and lift, and the outer plate's top strip can bend. Loads and stresses are read from `gives` where a part's own movement matters.
- `docs/dryfire/swing/model.py` got two options, `behind` and `gives`, both off by default. With them off the likely run repeats to 0.0 N (`runs.json`, `same`).

## 1. What is hit
| Part | Load, both sides: typical / 9 in 10 / worst | Contact of the cord, per side | Stress, u: typical / 9 in 10 / worst | Verdict |
|---|---|---|---|---|
| Bolt guide, in its pockets | 452 / 955 / 1750 N | 2 walls, 0.66 mm each | bending 110 / 266 / 484 MPa of 276: 0.40 / 0.96 / 1.75 | see next row |
| Bolt guide, once it has jumped out (29 of 30) | same | same | 328 / 529 / 937 MPa: 1.19 / 1.92 / 3.39, elastic, rough | **inspect after every dry fire; replace if bent** |
| OutPlateV2, strip above the slot | 363 / 674 / 1610 N | 2.0 mm (2.5 with the liner) | bending 99 / 162 / 346 MPa of 460: 0.22 / 0.35 / 0.75 | nothing |
| IgliCoating, top edge | shares the line above | 0.5 mm beside the plate | 52 / 101 / 152 MPa of 60: 0.86 / 1.68 / 2.5 | inspect the edge |
| MidPlateV2, strip above the slot | 14 / 234 / 676 N | 4.0 mm | bending 0 / 32 / 71 MPa: 0 / 0.07 / 0.15 | nothing |
| MidPlateV2, front horn (string swung ahead of the bow, 3 runs of 30) | 0 / 20 / 1720 N | 4.0 mm | bending 185 MPa at worst: 0.40 | nothing |
| FrontLock, if it took that hit alone | 0 / 20 / 1720 N | 7.0 mm | upper M3 screw shear 190 MPa of 369: 0.52; body 233 MPa: 0.51 | nothing |
| PlateSliderV3, hook tip | 0 / 333 / 1070 N | up to 5.9 mm | 110 MPa at worst: 0.24 | nothing |
| MidPlateV2, 1.3 mm web beside the carriage's notch | same hits as the hook | 1.3 mm | not settled, see below | inspect |
| BoltHoldArm (2 runs of 30 in `draws`, 1 in `gives`) | 280 N at most | 3.0 mm | 185 MPa: 0.40 | nothing |
| Its hinge screw M2x10 | same | - | 336 MPa of 640: 0.53 | inspect: straight, arm swings freely |
| Stop dowel and sleeve under the nut (2 runs in `draws`) | 501 N at most | sleeve | 331 MPa of the dowel's 1500 or more: 0.22 | nothing |
| NutV2 | not in the model | - | - | not judged; 2 runs of 60 send the string across its place at 20 m/s |

How each was found:
- **Strip**: 3.9 mm high and 2.0 mm thick, about 150 mm between its ends, so it is springy. Hit as if it stood still, the hand beam gives 148 / 331 / 706 MPa. Letting it move (0.3 mm typical, 1.1 at most) gives the table's values. Solid FE under a still 100 N: 349 MPa at the slot's end (two densities, 2.8 % apart) against 409 by the beam: the corner adds nothing.
- **Guide**: beam with the CAD's own section. Solid FE was tried and did not mesh in time; the stress is the beam's.
- **Horn**: 860 N per side at z 21, 6.8 to 8.1 mm deep and 4 mm thick below. **FrontLock**: the string's middle, between the plates, was not followed there, so the lock is given the plates' whole push. Screw class 8.8 assumed.
- **Liner edge**: push over 2.5 mm of plate and liner and a cord flattened to 1.9 mm; iglidur W300 60 MPa. A dent there touches no sliding face.
- **Hook tip**: 535 N per side, 2.8 mm above a 5.9 x 4.3 mm section is 82 MPa; 110 with the lever at 3.8 mm.
- **Web**: a still 535 N in its middle would pass yield (u about 1.4). But that hit comes from an outline STRING-SWING used for all the plates, which gives OutPlateV2 the notch too. It has none, and its edge at z 23 holds the string's centre above about 24.3, where the 1067 N run has it at 22.5. So the push is too high by an unknown amount.

## 2. The bolt guide jumps out of its pockets
Nothing holds the guide down: its four lugs stand 2.2 to 2.6 mm deep in open pockets, and a drop of retaining compound was optional (docs/cad/BOLT-G_design.md). Hit in the middle, it bends, springs back and lifts more than 2.6 mm in **29 of 30** runs, mostly about 22 ms after the shot, at 1.7 m/s typical, 2.9 in 9 of 10, 7.5 at most (8.5 g, 0.24 J). Rising freely, the worst run reaches 0.7 m. The model lets it move up and turn only. It leaves out friction in the pockets and the arm's foot, about 4 mm above its rear end, which may stop it. The bolt's own light hold-down does not press on it.

## 3. How far back the string gets
| | Value |
|---|---|
| Runs whose string gets behind x -170 / -200 | 6 / 3 of 60; at 46 to 59 ms |
| Way past the arm | 2 under it, 3 over it, 1 with a leg only: the arm does not stop the string |
| Furthest back | x -246 mm, 133 mm ahead of the bow's rear end (x -378) |
| Its speed back there | up to 54 m/s (fastest point of the string, not always moving rearward) |
| Highest / lowest / furthest forward | z 124, about 100 mm above the plates / z -26 / x +77 |
| Limit for any unbroken string, no run needed | x -340, 38 mm ahead of the rear end |

The limit is half the string (230 mm, stretched 2 %) from its post, with the cam and limb at their furthest back and in of all runs.

| Place | Closest | Can it be touched |
|---|---|---|
| Hand on the pistol grip | 62 mm, plates and riser between | no |
| Hand on the rear loop | 93 mm | no |
| Hand on the lever's end, stowed | inside the string's path | **yes** |
| Same, lever at 20° | 15 mm | nearly |
| Same, lever at 45° or more | 100 mm | no |
| Face behind the bow's rear end | 133 mm in the runs, 38 mm at the limit | no |
| Face or fingers over the bow, or beside the cams | inside the string's path | **yes** |

Hand sizes are assumed. The face has no recorded place, so it is given against the rear end. **Not covered: a broken string or cable.** Rule 28 says either may break at the first dry fire, and a free end is not held by this limit.

## 4. Limits of this
- Later swings are chaotic: the counts out of 30 are a crowd's, good to a few runs either way.
- The energy balance is within 2 % in all that is read. Runs cut there: `draws` 02 at 49.7, 07 at 30.7, 25 at 58.9 ms (1 % rule); `gives` 08 at 112.5, 25 at 59.4 ms.
- Left out behind: nut, sear and the bracket's upright ear, so the string gets as far back as it can or further. The arm is stiff; its spring's 66 N mm is the design value. It lifted 2° at most.
