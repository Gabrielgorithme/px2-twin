# POST-SWING: what the limbs' root pushes on in a dry fire, swing by swing

Per limb, N, limb E 37 GPa, cushion 100 MPa (the hardest, never measured). `simulated` on `assumed` inputs; no dry fire has been measured.

    python -m docs.dryfire.swing.posts.push [again] ; .riser a b c d ; .gives ; .load collect ; .riser cure R3a R5a R6a R6b R7a R3c R6c R6d ; .load

Needs `scratch/settle` as docs/dryfire/settle/study.py says. SHOT-SWING's 30 dry fires run again. On several threads their peaks came back to the last digit (e5d3e7311); these runs are on one, first pulls within 3 %.

## 1. Two kinds of peak, never together
The string's pull runs **along** the limb (6.6 and 19.3 ms). Between two pulls the string is slack and the limb whips past its rest: that presses **post, cushion and rear holder** (11.8 ms). At the post's
highest instant the push along the root is under 20 N; at the pull's highest instant the post has 449 N and the rear holder's lift is gone. So a harder pull doesn't mean a harder pushed post.

| Highest of a dry fire, N | half under / 9 in 10 / highest of 30 | swing | judged before |
|---|---|---|---|
| Post | 1512 / **1540** / 1581 | second, in 30 of 30 (first 1390) | 1540 |
| Cushion | 743 / 754 / 756 | second in 23 of 30 | 741, front holder solved at 765 |
| Rear holder, lift | 418 / 429 / 431 | second in 23 | 416 |
| Limb end | 1918 / 2029 / 2127 | first in 24, second in 6 | 1960, then 2040 |
| **Push along, at the root** | 2013 / **2190** / 2443 | first in 21, second in 9 | not read: the limb end's was used |

The root gets 8 % more than the limb end: the limb's own weight, stopped too. The same sets run again with a change nobody could measure (`runs_again.json`): 1535, 754, 429, 2192 N at nine in ten, 2341 highest.

## 2. The riser
CAD-RESYNC-BOW added both peaks at once: the post's push closes the window and hid part of the pull (311 MPa). Here four solves, one push each, are added up at every instant (`riser.json`, `pulls.json`).
Window end nearest the body: 384 / 418 / 462 MPa; coarse and fine mesh 0.1 % apart. FE-RISER2's whole riser gives 5 % less per newton, 1 % with the 7075's own stiffness.
The 10 mm pin takes 80 % of the push along (3125 of 3920 N, HOLDER-PINHOLE), not the 60 % CAD-RESYNC-BOW wrote: friction and screws had been taken off twice. The window doesn't care (0.1 %).
Across the same neck, the neighbour window's corner (-278.4, 23.6, z 26) is in tension: 350 / 379 / 413 MPa, 0.2 % apart on 0.25 and 0.16 mm. Per newton of pull it has 166 MPa per 1000 N against the first corner's 193.

## 3. Does the riser follow at once? No: it rings (an estimate)
The first pull rises and falls in about 0.7 ms, and riser, holder and limb root together swing at about 1.8 kHz (0.56 ms). `gives.py` lets the root move on the riser's own spring (19 kN/mm from the solve, 150 g, 5 % damping).
The first pull is then the highest in every run, and the riser gets more than the string's pull alone:

| Root on | Riser gets, half under / 9 in 10 / highest | Window u | Neighbour's corner u |
|---|---|---|---|
| a rock (30 runs, section 1) | 2013 / 2190 / 2443 | 0.83 / 0.91 / 1.00 | 0.76 / 0.82 / 0.90 |
| **the riser's spring, 5 % damping (30 runs)** | 2571 / 2628 / 2673 | **1.07 / 1.09 / 1.11** | 0.96 / 0.98 / 1.00 |
| same, 2 % (10 runs) | 2622 / 2689 / 2713 | 1.09 / 1.12 / 1.13 | 0.98 / 1.00 / 1.01 |
| same, 15 % (10) | 2393 / 2440 / 2482 | 0.99 / 1.01 / 1.03 | 0.89 / 0.91 / 0.93 |
| half the stiffness, 5 % (10) | 2534 / 2574 / 2614 | 1.06 / 1.08 / 1.09 | 0.95 / 0.97 / 0.98 |

Checks: energy kept to 0.16 J of 17 in the worst run, 0.03 on a root that stands still, whose first pulls match section 1's. Not in it: friction in the joint, the metal yielding, the body moving. Weight and damping are assumed.
**The body is held still in all of these.** The independent check varied damping 1 to 15 %, weight 100 to 300 g and stiffness from a third to twice: 0.99 to 1.20. With a body of 0.8 to 2 kg free to move behind the risers, a two-weight
estimate gives about 0.81 to 0.94: a hand-held bow is freer, so the factor is probably lower. A direction, not a result: that weight is not in the files.
The posts don't change: 1522 N at nine in ten (1578 on half the stiffness).

## 4. Cure, a proposal
The window's corner by the body has R3. A larger one, tangent to the same two walls, solved at one pull (`riser.AT`: 2221 N per limb, the first reading of nine in ten; the model is linear). MPa as solved there; u at today's 2190 N: the first corner
against R3 drawn the same way, the neighbour's against today's riser.

| Corner | Spot read | MPa at 2221 N | u at 9 in 10; highest | Ringing, body held still, 9 in 10 (5 %; 2 % damping) | Added metal, one riser half |
|---|---|---|---|---|---|
| R3, his | window corner, pressed | 410 | 0.91; 1.00 | 1.09; 1.12 | 0.00 g |
| R3, his | neighbour's corner, tension | 383 | 0.82; 0.90 | 0.98; 1.00 | |
| R5 | window corner | 322 | 0.71; 0.79 | 0.86; 0.88 | 0.22 g |
| R6, 0.3 mm | window corner | 297 | 0.66; 0.73 | 0.79; 0.81 | 0.37 g |
| **R6, 0.2 mm** | window corner | 303 | 0.67; 0.74 | 0.81; 0.82 | 0.37 g |
| **R6, 0.25 and 0.16 mm** | **neighbour's corner** | **310, 310** | **0.67; 0.73** | **0.79; 0.81** | |
| R7 | window corner | 265 | 0.59; 0.65 | 0.71; 0.72 | 0.54 g |

The first corner's R6 also takes 19 % off the neighbour's, the neck being thicker. From R6 on the neighbour's corner governs, by a hair in MPa, and it is the one in tension. R7 was not read finely there.
Its rim is sharp in these solves; the CAD's has 1 mm rounds. Only the handle's nose is near, under the riser's round clearance (R6), which has to be carried on under the new corner.
The highest number in these solves, at the very edge of the held seat, is the support's corner and is not read, as in FE-RISER; the solver's warnings that say so are kept with each cure in `riser.json`.
