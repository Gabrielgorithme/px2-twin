# SHOT-SWING: the cam's string post is fine for years of 190 gr shots, margin 1.48 against 1.3

## Result (session 1, 2026-12-29)
Status: ready. All loads per side, `simulated` on `assumed` inputs, limb E 37 GPa; 270 runs, 30 sets of inputs a group.
- **190 gr (his lightest bolt): nine shots in ten pull the string under 936 N. Post margin 1.48, limit 1.3.** With every pull of every swing counted, in a bow among the hardest tenth: 1.40. Highest single load 999 N, 1.89 under yield.
- 250 gr 1.80, 400 gr 2.18 (counted 1.57 and 1.92). **154 to 158 gr: 1.33, but 1.24 to 1.26, under his 1.3, when all pulls are counted in an unlucky bow.** Stay at 170 gr or more; he makes none lighter than 190 (Gabriel 12-17), so no shape change.
- **Dry fire, every swing:** limb end 4080 N (nine in ten; highest 4353) instead of 3920. Axle 4674 and string 3109: 4750 and 3100 stand. Parts at the new load, scaled: riser window 0.81, upper post 0.80, front holder 0.84 unchanged, the rest lower. None passes 0.85. In the one highest run of 30: riser 0.87, post 0.86.
- **Effort table:** design shot's string 880 -> 940 N (cams u 0.64 -> 0.68), dry fire's limb end 3920 -> 4080 N (riser 0.78 -> 0.81, rear holder 0.58 -> 0.60).

Auditor first: `docs/dryfire/swing/shot/load.py` (`one_pull`, `humps`), `study.py` `case`; the choice of 4080 N; the test edits below.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Post, 190 gr, every shot at the 9-in-10 load, 936 N | 229 MPa | 338 MPa, margin 1.3 | 1.48 (u 0.68) | simulated | docs/dryfire/swing/shot/load.json `190` |
| Same, all pulls counted, 9-in-10 bow | 989 N as one pull | 1065 N at margin 1.3 | 1.40 | simulated | same |
| Post, 170 gr | 937 N; counted 993 | same | 1.48; 1.39 | simulated | same `170` |
| Post, 154 to 158 gr | 1040 N; counted 1097 | same | 1.33; 1.26 | simulated | same `light` |
| Same, hardest five bows shot again, worst average shot | 1115 N as one pull | same | 1.24 | simulated | same `hardest_sets_shot_again` |
| Post, 250 / 400 gr | 770 / 635 N | same | 1.80 / 2.18 | simulated | same `250`, `400` |
| Highest load of 60 shots at 190 gr | 999 N | 1884 N, yield | 1.89 | simulated | same `190stiff` |
| Dry fire, limb end | 4082 N, highest 4353 | judged at 3920 -> 4080 | riser window u 0.81 | simulated | same `dry` |
| Dry fire, axle | 4674 N, highest 4762 | judged at 4750 | stands | simulated | same |
| Dry fire, cable at the cam | 5162 N, median 5077 | judged at 5050, band to 5350 | left: 2 % | simulated | same |

The 9-in-10 loads are known to about 5 to 15 % with 30 runs. Method, swing by swing, all parts: `docs/dryfire/swing/shot/README.md`.

**If a lighter bolt ever came back:** the only cure already solved is CAM-FEET's shape n1: neck about 3 mm wider, string seat R3.25 instead of R2.5, smaller window, cable post's hole filled. It takes the string side from 640 to 487 MPa at the same load (one density), so 1.33 would become about 1.75; +1.8 g, -0.14 J, another look. Not proposed now.

**Proposed text for rule 28** (the coordinator's file): "limb end 3920 N" -> "limb end 4080 N (nine dry fires in ten, every swing: SHOT-SWING 12-29; it replaces 3920 N)". The stress pictures solved at 3920 N are not redone.

**Test edits, old -> new** (loads changed by these runs, no limit touched): `test_effort.py` post margin 1.57 at 880 N -> 1.47 at the design case's 940 N; cams u 0.64 -> 0.68; rear holder's dry fire 0.58 -> 0.60, riser 0.81 now pinned too; the design loads' test reads the string (shot) and the limb end (dry fire) from this task's `load.json`, and asserts neither is under the older studies' value. Two comments: `test_build.py`, `test_effort_timeline.py`. `effort_src.py` of CAD-RESYNC-LAST and -MOUNT read the new loads; the three `effort_src.json` were made again by their own scripts.

## Decisions
- 12-29 Decided: the post is judged with every shot at the nine-in-ten load, as the spec offers, and the counted cycles are shown beside it; why: the count needs to know how much of a hard shot is the bow and how much is chance, tested only on the light bolts. 190 gr passes either way.
- 12-29 Decided: the shot's cord is drawn over 170 to 313 kN, and the same sets run at 313; why: SHOT-CORD's likely range and its stiffest.
- 12-29 Decided: 154 to 158 gr is one crowd with the weight drawn too; 170 gr added to find the weight to stay above.
- 12-29 Decided: the design shot's string is 940 N, the higher of the two 190 gr crowds; cable, axle and limb end of that set stay, above every 190 gr run here.
- 12-29 Decided: the dry fire's limb end is the nine-in-ten value, as STRING-SWING did for the string; alternatives: keep 3920 (one likely run; the median is 3844), the highest 4353. The cable stays at 5050: 2 % is inside its band.

## Next steps
None needed.
