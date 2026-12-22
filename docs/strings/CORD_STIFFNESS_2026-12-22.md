# Cord stiffness: what published data says about Dynaflight 97 (12-22)

No published stiffness exists for Dynaflight 97 itself. But three things close to it have been measured: a finished compound bowstring, single bowstring strands, and SK75 rope. They agree with each other. The first two rows below are new to the repo.

**How they are compared.** Stiffness divided by weight, in kN per g/m, as sold (wax or coating included). This removes the wax guess. Dynaflight 97 weighs 0.2221 g/m per strand (BCY), so strand EA = that number x 0.2221. Twin EA = strand EA x 13.08 (repo).

## Measurements

| Source | What was measured, load, speed | kN per g/m | As a D97 strand, kN | How close to us |
|---|---|---|---|---|
| [Meyer, physics of archery](https://www.pijlenboog.be/images/7/70/HO_Meyer_Applications_of_physiscs_of_archery_1511.02250.pdf), sect. 3.2 | **Finished compound bowstring**, 3.3 g/m, 100 to 2000 N lowered from a crane: 5.6e-6 per N, +-5 % | **54** | **12.0** (11.4-12.7) | Closest: twisted, whole string, 7 to 135 N per D97 strand. Slow. Material "proprietary", probably mostly Dyneema |
| [VirtualBow manual](https://www.virtualbow.org/files/user-manual/model-editor-string.html), tests by the German textile institutes, 2018 | **Single strands** pulled to break: Fastflight Plus, BCY 452X (2/3 SK75) | 62 / 64 | 13.8 / 14.3 | Right product family, no string twist. Average slope to break; speed not given |
| [Davies et al., twist in ropes](https://archimer.ifremer.fr/doc/00346/45696/45354.pdf), table 1; weight from [Samson](https://cdn.shopify.com/s/files/1/0261/0950/9713/files/AmSteel_-Blue.pdf) | **SK75 braid** 18 mm, after 5 bedding cycles, 10-30 % of break: 111.6 kN per % | 56 | 12.5 | Same fibre and load range; braided, so a little soft. Samson's own 1/4 in figure: 64, or 14.2 kN (already in the repo) |
| [Vlasblom et al., mooring rope](https://www.osti.gov/etdeweb/servlets/purl/22073345), tables 3-6 | SK78 rope (same fibre modulus), **fast cycles**, 10-30 % of break: 60 x break load | 82 | 18.3 | Bedded, quick loading, 30 to 90 N per D97 strand. Cycle time not given. Its bare yarn gave 153: a ceiling, not a cord |

**Fibre, load, speed and temperature**
- Fibre: 113 GPa, 1160 cN/dtex (maker's typical value, search excerpt; the sheet refused access). [Zhou 2021](https://spiral.imperial.ac.uk/server/api/core/bitstreams/2fec90de-d153-4136-a901-c72988025ff0/content) measured 117 GPa on SK75 yarn at 25 C.
- Speed: Zhou finds 142 GPa at -20 C and says 10 C colder acts like 10 times faster. That gives **+21 %** at our speed, next to the repo's +15 %. A cold day also stiffens the cord, about 5 % per 10 C (derived).
- Load: a bedded 50 t braid gets stiffer as it is loaded, 317 / 353 / 387 / 409 kN per % at 10 / 20 / 30 / 40 % of break ([Davies 2011](https://archimer.ifremer.fr/doc/00054/16573/14069.pdf), table 3). Yarn does too: 130 GPa nearly slack, 208 GPa near break ([SK76, wave speed](https://www.mdpi.com/2079-6439/5/1/8)).
- Creep: 0.02 % per day at 300 MPa and 30 C (maker, search excerpt). Our latched cable is at about 220 MPa. This moves the tune, not the stiffness.

## 1. Strand EA, step by step (derived; ranges are my judgement)

| Step | kN per strand |
|---|---|
| Fibre alone, straight, 5-8 % wax assumed | 23.7-24.5 |
| Twisted, bedded, slow: the measured cords keep 50-60 % of that | 12.0-14.3 |
| **Slow drawing** | **13 (11-15)**, twin 170 (145-195) |
| x 1.15 to 1.25 for a pull in a millisecond; the fast rope test (18.3) sets the upper side | |
| **Normal shot**, 101 N per strand | **16 (13-19)**, twin 209 (170-250) |
| x about 1.1 for the higher load (Davies 2011: +16 % from 20 to 40 % of break, less for a big swing) | |
| **Dry fire**, 249 N per strand | **17.5 (14.5-21)**, twin 229 (190-275) |

How sure: slow, fairly (four sources within 20 %). Shot, medium. Dry fire, medium to low: no one has tested a cord that fast at that load.

## 2. 222.5 in the shot and 313 in the dry fire

**Not consistent.** 222.5 is a middle value with no speed correction; 313 is the top of the band plus 15 %. The same cord should be about 1.1 times stiffer in the dry fire, not 1.41. Each number is still usable: 222.5 is 6 % above my shot value, well inside its range. 313 (23.9 kN per strand) is above every cord in the table, and 14 % above my top. It is a safe bound, not "his real cord". Physics does not forbid it.

Replacement: **209 shot and 229 dry fire as best values; 250 and 275 to judge parts.** Limb E 37, repo runs, interpolated (* = extrapolated):

| | EA today | Best value | Judging value |
|---|---|---|---|
| Bolt energy, 190 gr | 13.25 J at 222.5 | 13.1 J* (-1 %) | soft end, EA 170: about 12.7 J* (-4 %) |
| Cable, normal shot | 1416 N | 1406 N* (-1 %) | 1434 N at 250 (+1 %) |
| Cable, dry fire | 3481 N at 313 | 3038 N (-13 %) | 3258 N at 275 (-6 %) |

At 275 (interpolated in DRYFIRE-REJUDGE's table): knob lip u 1.01 -> 0.96, limb clamp 0.94 -> 0.88, Tensioner 0.90 -> 0.84. Cams still yield (about 1.77) and stay at their fatigue limit in the normal shot. **He chose the 313 load case himself, so changing it is his call.** Keeping it costs only a little extra strength.

## 3. How to build the strings so the numbers hold

- **Twist: the low end of [BCY's 1/2 to 3/4 turn per inch](https://bcyfibers.com/FAQs.php).** About 10 to 12 turns on the primary, 3 to 4 on each cable.
- Why low: twist itself costs only 1-2 %. But outer strands travel further than centre ones: on the cable up to 0.5 % at 1/2 turn per inch and 1.1 % at 3/4, against 0.35 % stretch when latched (derived, worst case). Too much twist leaves centre strands idle.
- **Pre-stretch: the numbers assume a cord already bedded at its working load.** The repo's 300 N (primary) and 600 N (cable) for 30 min is below the shot load. Rope labs cycle up to about 30 % of break. My suggestion: 5 to 10 slow pulls to the shot load, about 650 N on the primary and 1400 N on each cable, in a closed frame, eyes on smooth pins. Otherwise the first shots do it: expect softer, drifting strings, then re-tune.
- Wind all strands at equal tension.

## 4. What a home test would add

**Not worth doing.** A careful weight test would narrow the slow value to about +-4 %, but not the speed step, which is the larger doubt. The whole shot range moves bolt energy by about 5 %, and a chronograph reads that directly. The only thing it could improve is the dry-fire bound, already on the safe side.

## Close

- **Slow drawing: 13 kN per strand (11-15). Normal shot: 16 (13-19). Dry fire: 17.5 (14.5-21).** In the twin: 170, 209, 229 kN.
- **Question 2:** 222.5 and 313 do not describe the same cord. 222.5 is fine as it is (bolt energy and shot cable load move 1 %). 313 is a safe upper bound; 275 is the best-supported worst case and lowers the dry-fire cable load from 3481 to 3258 N (-6 %).
- **Still uncertain:**
  - Nobody has published a test of Dynaflight 97 or of any cord at dry-fire speed and load.
  - Meyer's string material is not named. If it holds Vectran, Dynaflight 97 would be stiffer than 12.
  - The strand tests are slopes to break, with speed not given.
  - The eyes of a cable only 165 mm long may add stretch no source covers.
  - Values below EA 222.5 in the shot are extrapolated, not simulated.
