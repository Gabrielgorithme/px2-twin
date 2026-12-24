# The folded handle: which angle, and is it comfortable

**Keep 150°. Anything from 130° to 165° feels the same. Comfortable: yes, if you close your hands towards each other while pulling, and even then it is at the edge of the limits, not easy.** With the bow upright it is better than today's loop. With the bow on its side, or held at the hip, today's loop is better.

Picture: `docs/cards/HANDLE-ERGO_angle.png`. All numbers: `result.json`. Labels: comfort shares are `simulated` with a static arm model on `assumed` postures; strengths and angle limits are sourced (table at the end); nothing was measured on you.

**How to read "share":** each load or bend divided by its own limit (torque: half of a median man's maximum; bend: DGUV's red limit). The number is the worst of them; 1 = at a limit. It is the best posture a search could find, so real use is a little worse. Search noise: about ±0.05 (0.2 for one point of the stricter runs below).

## Fold angle
| Fold | 110° | 120° | 130° | 140° | **150°** | 160° | 170° | 180° | 190° |
|---|---|---|---|---|---|---|---|---|---|
| Bow level | 0.94 | 0.95 | 0.97 | 0.96 | **0.95** | 0.97 | 0.99 | 1.02 | 1.12 |
| Nose down | 0.90 | 0.92 | 0.93 | 0.93 | **0.94** | 0.96 | 1.00 | 1.05 | 1.08 |
| Nose up | 1.02 | 1.03 | 1.06 | 1.06 | **1.08** | 1.11 | 1.10 | 1.12 | 1.14 |
| On its side | 0.77 | 0.84 | 0.89 | 0.90 | **0.89** | 0.91 | 0.93 | 0.88 | 1.01 |
| At the hip | 1.71 | 1.86 | 1.84 | 1.85 | **1.82** | 1.80 | 1.77 | 1.77 | 1.79 |
| Hand to pulling hand, mm | **0** | 15 | 35 | 54 | **70** | 83 | 93 | 99 | 102 |
| Hand to bow, mm | 37 | 37 | 37 | 31 | **25** | 19 | 12 | 4 | **0** |

- Low end: below about 125° the two hands meet at the end of the stroke (large hand, concept's own functions). High end: from 170° the lever hand needs your full 120 N, and the hand gets close to the bow.
- Forearms (40 mm half thickness, assumed) stay clear of limbs, cams and body in the best poses at 150°.
- 60 to 105° was run too: the hands (and below 100° the grip and the arm) collide, so it is out.
- If a design needs another angle, go lower rather than higher. **One stop is enough:** two or three would change nothing you can feel.
- Thumb at the pin instead of at the free end: worse in every upright posture (1.17 to 1.58 at 150°).

## Postures (all assumed) and people
- **Best trick:** lean the top of the bow 40 to 60° towards the holding arm: 0.83 to 0.87 instead of 0.95. The hip is worst because the lever arm has to reach across the body.
- Left or right hand: the bow is symmetric, so the numbers mirror. The lever arm alone uses 0.82, the holding arm alone 0.54 (level). So the stronger hand belongs on the lever; manuals of similar pistols are split.
- Large strong man (95th percentile): 0.81 to 0.93 at 150°. **Small weak man (5th): 1.25 to 1.36, over the limits at every angle in the band** (1.12 to 1.41, hip apart).
- Stricter forearm-turn limits (DGUV 40/55° instead of my 60°): at 150°, 1.08 level, 1.06 nose down, 1.28 nose up, 0.91 on its side; no trend from 130 to 165° (level 1.08 to 1.15 with one stray point of 1.30, nose down 0.95 to 1.09). Today's loop: 1.39, 1.50, 1.34, 0.73. With all-day wrist limits nothing upright passes (1.24).

## How to pull
- **Pulled square: nobody holds it** (1.45 level, 1.51 nose down; today's loop 1.80 and 1.89). The wrist would see 19.1 N·m; a man's sideways maximum is about 8.
- The best pull starts about 60° off square, passes 30 to 47° around the peak and ends square. A steady 30 to 40° gives 1.17. Lever hand: 100 to 109 N (120 N nose up).
- That presses 57 to 73 N **along** the grip towards the folding pin (89 N nose up). The grip needs a small shelf there, or the hand must squeeze.

## Against the other ways to hold it
| Share, median man | Folded 150° | Today's loop | Plain bar across | Front of the bow |
|---|---|---|---|---|
| Level | **0.95** | 1.32 | 1.34 | 1.45 |
| Nose down | **0.94** | 1.39 | 1.40 | 1.35 |
| Nose up | **1.08** | 1.17 | 1.19 | 1.36 |
| On its side | 0.89 | **0.73** | 0.78 | 1.32 |
| At the hip | 1.82 | **1.61** | 1.72 | 2.52 |

Why: a bar across the bow turns the forearm palm-down when the bow is upright. This gap depends on how much turn you accept: at 80° instead of 60°, level is 0.95 against 1.09; at 100°, 0.89 against 0.99. It shrinks but does not reverse.

## What helps besides the angle (at 155°, level / nose down; no change = 0.98 / 0.96)
| Change | Share | Verdict |
|---|---|---|
| Pin 15 or 30 mm lower | 0.98 / 0.93, 0.96 / 0.94 | small gain; lock load 19.8 or 18.0 instead of 21.5 N·m, but hands only 41 or 12 mm apart (at 150°) |
| Pin 30 mm back / forward | 1.10 / 0.99, 1.02 / 1.13 | worse; forward also hits the bow |
| Grip leaned ±20°, hand ±15 mm along it | 0.96 to 1.00 | nothing |
| Pin tilted sideways 10° | 0.96 / 0.95 one way, 1.01 / 0.96 the other | nothing; 20° the wrong way 1.09 / 1.10 |

**None is worth a change.** How you pull and how you tilt the bow matter more.

**Grip shape:** the same oval works in both positions, because the load tips the nose down in both. Flat-sided, about 1 : 1.5, 95 to 117 mm round (28 × 42 mm fits). Folded, palm and fingers swap sides: round the front and the back equally, no finger grooves.

## The lock
**The angle does not change its cocking load.** The turning load at the pin is the lever hand's force times its distance to the pin: 15.8 N·m pulled square, 21.5 for the same stroke scaled to a 120 N peak, at any fold. The bow's own weight is left out (it adds a little when the bow is level), and so is a jammed lever (higher, in the concept's `interface.json`). Closing the hands lowers it to 8 to 11 N·m (upright and on its side). The 55 N·m knock is the same too. The concept's sizes hold. Grip to the arm's sweep: 30.1 mm from 120 to 200°.

## Down position
18° of rake stays. Aiming level with the forearm rising 0 to 10°, the wrist is 2° to the thumb side up to 8° to the little-finger side (green: 10° each way); 14 to 22° also works. The weight puts 2.6 N·m on the wrist, about a third of a median man's maximum: fine for a shot, tiring to hold one-handed. Reach (76 mm) is assumed. A rake of 22° would want 4° less fold.

## 20 minutes at home (optional)
Screw a scrap-wood grip (28 × 42 × 115 mm) to a board with one bolt so its angle can be set, weight the board to 2 kg, balance point 18 cm ahead of the hand. Put a stick where the lever is, 90° down. Pull stick and grip towards each other, hard, at 130, 150 and 165°, ten times each; then with the bow leaned over 45°.
- Feel for: wrist bending sideways, the hand sliding towards the pin, the two hands touching.
- **Change the angle only if** 130° is clearly better (then take 135 to 140°). If the hand slides, make the shelf bigger.

## What could be wrong
Postures, arm thickness and arm weight are assumed; elbow angle was not judged; sideways wrist strength differs between studies (5.8 to 11 N·m, moves 130 to 150° by 0.02). Natural grip angle 78° instead of 70° adds 0.1 and favours 170° slightly when level. At 120 N square (a heavier stroke) nothing passes (1.28 to 1.44). A separate reviewer checked signs, balance and geometry and found no error; the review cut "better than today" down to "with the bow upright".

## Sources
| Used for | Source | Read |
|---|---|---|
| Arm and hand sizes | ANSUR II 2012, 4 082 men, percentiles computed from the [public table](https://calmcode.io/datasets/ergonomics) | data file |
| Angle limits, green and red | [DGUV/IFA 2015](https://www.dguv.de/medien/ifa/en/fac/ergonomie/pdf/evaluation_of_physical_work_load.pdf), p. 4-5 | full |
| Wrist strength: 11.0 thumb side, 9.5 little finger, 12.2 / 7.1 flexion / extension | [Delp 1996](https://pubmed.ncbi.nlm.nih.gov/8884484/), 10 men | abstract |
| Thumb side as low as 5.8; I use 8.0 (and 7.5 to the little finger) | [review quoting Plewa 2016, La Delfa 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC10725665/) | quoted (catalogue's research) |
| Elbow 75.1 / 52.8, shoulder 58.1 N·m | [Saul 2015](https://mobl.wordpress.ncsu.edu/files/2018/06/Saul2015Middle-aged.pdf), table 2, only 5 middle-aged men | full |
| Forearm turn 13.5 / 16.2 N·m | [O'Sullivan's studies](https://pure.ul.ie/en/publications/forearm-torque-strengths-and-discomfort-profiles-in-pronation-and/) | search summary only |
| Half of the maximum, 3 s a minute (gives 51 %) | Potvin 2012, equation quoted in [Rempel and Potvin 2022](https://stacks.cdc.gov/view/cdc/248561/cdc_248561_DS1.pdf), eq. 7 | quoted |
| Grip to forearm 70° (65 ± 7 measured, 31 people pushing) | [Young 2013](https://pubmed.ncbi.nlm.nih.gov/23510164/); Tichauer | abstract; catalogue's research |
| Bend to the thumb side worse than to the little finger | [Drury 1985](https://stacks.cdc.gov/view/cdc/184999/cdc_184999_DS1.pdf), 30 people | summary read |
| Oval shape and girth | [Cochran and Riley 1986](https://stacks.cdc.gov/view/cdc/184881/cdc_184881_DS1.pdf), 36 handles | part read |
| Rake of common pistols, 18 to 22° | [American Rifleman](https://www.americanrifleman.org/content/all-in-the-grip-angles-contours-texturing-in-modern-handguns/) | full |

No study was found of one hand holding a free tool while the other swings a lever. The wider source list is the catalogue's `ERGO_SOURCES.md` (scratch, not in the repo).

Files: `arms.py` the model, `run.py` the cases (`cases.json` to `cases5.json`), `ergo.py` the tables, `clearance.py` the room with the concept's functions, `picture.py`.
