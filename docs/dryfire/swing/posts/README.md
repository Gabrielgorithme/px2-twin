# POST-SWING: what the limbs' root pushes on in a dry fire, swing by swing

Per limb, N, limb E 37 GPa, cushion 100 MPa (the hardest, never measured). `simulated` on `assumed` inputs; no dry fire has been measured.

    python -m docs.dryfire.swing.posts.push [again] ; .riser a b ; .gives ; .load collect ; .riser cure R3a R5a R6a R6b R7a ; .load

Needs `scratch/settle` as docs/dryfire/settle/study.py says. SHOT-SWING's 30 dry fires run again; their peaks come back to 1 N.

## 1. Two kinds of peak, never together
The string's pull runs **along** the limb (6.6 and 19.3 ms). Between two pulls the string is slack and the limb whips past its rest: that presses **post, cushion and rear holder** (11.8 ms). At the post's
highest instant the push along the root is under 20 N; at the pull's highest instant the post has 449 N and the rear holder's lift is gone. So a harder pull doesn't mean a harder pushed post.

| Highest of a dry fire, N | half under / 9 in 10 / highest of 30 | swing | judged before |
|---|---|---|---|
| Post | 1512 / **1539** / 1570 | second, in 30 of 30 (first 1390) | 1540 |
| Cushion | 744 / 754 / 756 | second in 24 of 30 | 741, front holder solved at 765 |
| Rear holder, lift | 418 / 429 / 431 | second in 22 | 416 |
| Limb end | 1922 / 2041 / 2176 | first or second | 1960, then 2040 |
| **Push along, at the root** | 2037 / **2221** / 2542 | first in 23, second in 7 | not read: the limb end's was used |

The root gets 9 % more than the limb end: the limb's own weight, stopped too. The same sets run again with a change nobody could measure (`runs_again.json`): 1540, 754, 429, 2250 N at nine in ten.

## 2. The riser
CAD-RESYNC-BOW added both peaks at once: the post's push closes the window and hid part of the pull (311 MPa). Here four solves, one push each, are added up at every instant (`riser.json`, `pulls.json`).
Window end nearest the body: 388 / 422 / 482 MPa; coarse and fine mesh 0.1 % apart. FE-RISER2's whole riser gives 5 % less per newton, 1 % with the 7075's own stiffness.
The 10 mm pin takes 80 % of the push along (3125 of 3920 N, HOLDER-PINHOLE), not the 60 % CAD-RESYNC-BOW wrote: friction and screws had been taken off twice. The window doesn't care (0.1 %).

## 3. Does the riser follow at once? No: it rings (an estimate)
The first pull rises and falls in about 0.7 ms, and riser, holder and limb root together swing at about 1.8 kHz (0.56 ms). `gives.py` lets the root move on the riser's own spring (19 kN/mm from the solve, 150 g, 5 % damping).
The first pull is then the highest in every run, and the riser gets more than the string's pull alone:

| Root on | Riser gets, half under / 9 in 10 / highest | Window u |
|---|---|---|
| a rock (30 runs, section 1) | 2037 / 2221 / 2542 | 0.84 / 0.92 / 1.05 |
| **the riser's spring, 5 % damping (30 runs)** | 2571 / 2628 / 2673 | **1.07 / 1.09 / 1.11** |
| same, 2 % (10 runs) | 2622 / 2689 / 2713 | 1.09 / 1.12 / 1.13 |
| same, 15 % (10) | 2393 / 2440 / 2482 | 0.99 / 1.01 / 1.03 |
| half the stiffness, 5 % (10) | 2534 / 2574 / 2614 | 1.06 / 1.08 / 1.09 |

Checks: energy kept to 0.16 J of 17 in the worst run, 0.03 on a root that stands still, whose first pulls match section 1's. Not in it: friction in the joint, the metal yielding, the body moving. Weight and damping are assumed.
The posts don't change: 1520 N at nine in ten (1580 on half the stiffness).

## 4. Cure, a proposal
The window's corner by the body has R3. A larger one, tangent to the same two walls, solved at the nine-in-ten pull (`riser.json` `cure`, against R3 drawn the same way):

| Corner | MPa | Window u at 9 in 10; highest | Ringing, 9 in 10 (5 %; 2 % damping) | Added metal, one riser half |
|---|---|---|---|---|
| R3, his | 410 | 0.92; 1.05 | 1.09; 1.12 | 0.00 g |
| R5 | 322 | 0.72; 0.83 | 0.86; 0.88 | 0.22 g |
| R6 | 297 | 0.67; 0.76 | 0.79; 0.81 | 0.37 g |
| **R6, finer mesh** | 303 | 0.68; 0.77 | 0.80; 0.83 | 0.37 g |
| R7 | 265 | 0.59; 0.68 | 0.70; 0.72 | 0.54 g |

Its rim is sharp in these solves; the CAD's has 1 mm rounds. Only the handle's nose is near, under the riser's round clearance (R6), which has to be carried on under the new corner.
The highest number in these solves, at the very edge of the held seat, is the support's corner and is not read, as in FE-RISER.
