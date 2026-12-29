# SHOT-SWING: the string's second swing, read as a crowd

Per side, N, limb E 37 GPa. `simulated` on `assumed` inputs; no shot or dry fire has been measured. 270 runs, none refused.

    python -m docs.dryfire.swing.shot.study 190 170 light 250 400 dry 190stiff lightstiff | lightagain ; .load collect ; .load

STRING-SWING's model (string free to climb, guide and deck in its way, air), its spread of inputs, 30 sets a group, with the tips of 12-29 (41.53 g). Checked: with guide, air and
height off it gives CAD-RESYNC-BOW's 190 gr shot again (cable 1169, axle 1361 N, second swing 646 against 648 N). The cams' files still have the hash the post's row names.
Cord in a shot: EA 170 to 313 kN, drawn too; `stiff`: the same sets at 313. Shots run 50 ms, dry fires 60 (two of 30 lose their energy balance and stop at 24 and 25 ms, after the second swing).

## 1. The post, per bolt
Its stress follows the string: 0.244 MPa per N, 338 MPa from 0 to max at 25 000 pulls. Margin 1.3 is at 1065 N, u 0.85 at 1177 N, yield at 1884 N.

| Bolt | Highest string load of a shot: half under / 9 in 10 / highest of 30 | Margin, every shot at 9 in 10 | Margin, all pulls counted: all runs mixed / 9-in-10 bow | Yield margin at the highest |
|---|---|---|---|---|
| **190 gr** | 733 / **936** / 978 | **1.48** | 1.61 / 1.40 | 1.93 |
| 190 gr, stiffest cord | 825 / 924 / 999 | 1.50 | 1.51 / 1.43 | 1.89 |
| 250 gr | 672 / 770 / 973 | 1.80 | 1.75 / 1.57 | 1.94 |
| 400 gr | 564 / 635 / 684 | 2.18 | 2.10 / 1.92 | 2.75 |
| 170 gr | 790 / 937 / 1152 | 1.48 | 1.48 / 1.39 | 1.64 |
| 154 to 158 gr | 882 / 1040 / 1162 | 1.33 | 1.39 / **1.26** | 1.62 |
| 154 to 158 gr, stiffest cord | 780 / 871 / 907 | 1.59 | 1.57 / 1.45 | 2.08 |

- The 9-in-10 load is known to about 5 to 15 % with 30 runs (190 gr: 798 to 967 N; light: 961 to 1124).
- "All pulls counted": one shot is five or six fading pulls. Each cycle is turned into a pull from 0 (Smith-Watson-Topper), then added by Miner with the project's slope (b -0.143). At the 9-in-10 level this reads 5 to 15 % over the highest pull alone.
  All runs mixed: as if chance alone made the difference between shots. 9-in-10 bow: as if the bow's own inputs did, and every shot was that hard. The truth is between.
- Which one? The five hardest light sets were shot six times more each, string 0.01 to 0.03 mm higher or lower at the nut (`lightagain`). Their average shots still pull 1044 to 1115 N: margin 1.24 on the worst. So a hard shot is partly that bow, not chance only.
- **Bolts to stay above: 170 gr**, the lightest weight run that keeps 1.3 on every count except the single highest shot (1.20). Gabriel's lightest is 190 (12-17), so nothing changes.

## 2. Swing by swing, string at the post (half under / 9 in 10)
| Swing, about | 190 gr | 154 to 158 gr | 250 gr | 400 gr | Dry fire |
|---|---|---|---|---|---|
| 1st, 7 ms (dry 6.3) | 660 / 711 | 745 / 876 | 639 / 731 | 558 / 614 | 2361 / 2518 |
| 2nd, 16 ms (dry 19) | 720 / 936 | 824 / 1040 | 612 / 733 | 425 / 517 | 2458 / 3109 |
| 3rd, 24 ms (dry 31) | 500 / 670 | 644 / 792 | 442 / 584 | 352 / 485 | 1478 / 2147 |
| 4th, 31 ms (dry 42) | 368 / 467 | 480 / 597 | 351 / 450 | 303 / 383 | 1111 / 2336 |

At 190 gr a later swing pulls the string harder than the first in 25 of 30 shots. The axle and limb end keep their highest load in the first swing in all 30, the cable in 26.

## 3. Dry fire, every swing
| | Half under | 9 in 10 | Highest of 30 | Judged at |
|---|---|---|---|---|
| Limb end | 3844 | **4082** | 4353 (second swing) | 3920 -> **4080** |
| Axle | 4478 | 4674 | 4762 | 4750, stands |
| String | 2521 | 3109 | 3211 | 3100, stands |
| Cable at the cam | 5077 | 5162 | 5217 | 5050 (band to 5350), left |

The limb end's highest load comes after the first swing in 4 of 30, the axle's in 5. Parts judged at 3920 N, u in proportion to the load (`load.json` dry_parts_u):

| Part | 3920 | 4080 | 4353 |
|---|---|---|---|
| Riser, window end | 0.78 | **0.81** | 0.87 |
| Upper / lower limb post, pin hole | 0.77 / 0.74 | 0.80 / 0.77 | 0.86 / 0.82 |
| Riser, 10 mm hole | 0.67 | 0.70 | 0.74 |
| Rear holder | 0.58 | 0.60 | 0.64 |
| Clamp, slot wall | 0.60 | 0.63 | 0.67 |
| Front holder | 0.82 / 0.84 | same | same |

The front holder feels the cushions, about 743 N each (interpolated), and was solved at 765. All under 0.85 at the judged load, so no new solve; in the one highest run of 30 all stay under 1.
Not read here: the push on the limb posts in each swing. Their u assumes it grows no faster than the limb end's load.
