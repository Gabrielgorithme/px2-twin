# DRYFIRE-COUNT: how the counts were made

Per side, limb E 37 GPa, cord EA 313 kN, cam t5 as in his CAD, cable mount `w13` (approved, going into the CAD). `simulated` on `assumed` inputs; no dry fire has ever been measured. Rule 28 (one accidental dry fire) is neither changed nor judged again here. Answer table: `answer.md`.

    python -m docs.dryfire.count.ring | cam_cycle | life spots MESH RUN | life | second_density | point | others | answer

`life`, `others` and `answer` need only the JSON files in this folder.

## 1. The ringing (`ring.json`)
DRYFIRE-SETTLE's model, unchanged, run 60 ms instead of 8. The first swing is the same (cable 5050 N). The second swing, at 20 ms, pulls the cable to 3270 N and **the string to 3130 N at its cam post, more than the 2630 N of the first 8 ms**. Finer cords 3160 N, half the time step 3120 N, softer cord 3210 N, high corner 3980 N.
The string passes through the bolt guide's cradle on the way back, a contact this run leaves out. STRING-SWING (`docs/dryfire/swing/README.md`) put it in: the later peak scatters from 2300 to 3460 N, nine in ten dry fires stay under **3100 N**, so the 3130 N used here stands (1 % on the safe side), and the high corner's 3980 N is above every run of the fuller model at EA 313 kN. The spec's low corner (EA 272, loss 0.1) loses its energy balance after the first swing (72 J off) and was refused; EA 272 with loss 0.05 (4740 N) replaces it.

## 2. The cam, pulled again and again (`cam_cycle.json`)
CalculiX, SETTLE's mesh and supports; one dry fire is cable peak, string peak, no load, second-swing string peak, no load.
- **The solver's kinematic hardening is wrong without NLGEOM** (2.22): a cube pulled 2 % reads 252 MPa instead of 650, with no warning. With NLGEOM it follows the hand answer within 0.7 MPa where loaded, 2 MPa unloaded (`check`). All runs here use it.
- Material: 453 MPa + 18 000 MPa x plastic strain, the measured cyclic curve of 7075-T6 (K' 787, n' 0.07, cyclic yield 494) at 0.05 and 0.5 %.
- That rule cannot creep on by itself under repeated loads, so `point.py` asks the question with one that can (Chaboche, Agius's constants), the metal around the spot as a spring taken from the FE.

- Solved on the mid mesh, 2 dry fires. The fine cycle was not solved; `second_density.py` puts the fine linear solves on the mid mesh's residual stress: neck 757 / 756 MPa, 570 / 470 dry fires. The plastic strain itself is on one density.

## 3. Cycles to a crack (`life.json`)
Stress at any instant = what stays after the first fire + string x a + cable x b (`life_in.json`), through every turning point of the ringing, rainflow, Miner. Two readings: `plane` (the direction really pulled open) and `signed` (von Mises, taken as tension even in compression: pessimistic). Five curves; the formulas and constants are at the top of `life.py`.
At 338 MPa from zero the machined-surface curves give 19 900 (NASA) to 12 000 000 cycles (MC, Morrow), against the lock's 25 000: the NASA curve is the one that agrees with his fatigue limit, and it gives most of the low ends.
High corner: elastic stresses of the higher load on the likely load's residual stress, so its peak is overstated.

## 4. The rest (`others.json`, `life.json` parts)
- **Cords:** the only repeated high-load data found is a Dyneema SK78 rope that broke at its clamps, 580 to 1380 MPa of 2010, extended to its own breaking load. Not his cord, not his eye, not his speed. A search for bowstring data found none.
- **Rear limb holders: uncertain.** Their u 0.83 comes from a holder glued to the riser. The joint holds about 2100 N by friction (assumed) against 3920 N, so it slips onto the three M4. The count belongs to the glued model; the M4 get none. HOLDER-SLIP solves the real joint.
- **Cam axle:** 1780 MPa at 4750 N, not the clamp contact solve's 2258. That one is real bending too, not a contact edge, but of a clamp free to lean: by hand F/2 x (21.6 - 1.5) mm gives 2250 MPa. On the bow the limb holds the clamp. The count stays about 1000; 197 would need a limb that gives no help (`others.json` axle).
- **Normal shots:** 91 to 100 % of the cords' damage comes from pulls under 0.29 of the strength, where nobody measured. Read two ways, `line` and `power`: cable 2740 / 3970 shots at 4777 N and 7090 / 24 200 at 7200 N, string 2500 / 5140 at 3091 N and 5250 / 31 400 at 4660 N, each within a factor of 5. So 5000 shots on one set of cords is not shown.
- Clamps: a second dry fire adds 0.2 points of strain in the dent and no depth (CLAMP-BORE, at 4535 N).
- Bearings: load 2.4 x the static rating; the dent rule and the count are guesses.

## Sources
- Meggiolaro & Castro 2004, "Statistical evaluation of strain-life fatigue crack initiation predictions", tables 2, 3: https://web.tecgraf.puc-rio.br/vida/paper/R04_IJF03_Statistical_evaluation.pdf
- NASA CR-2586 (1975), tables 3, 6: https://ntrs.nasa.gov/api/citations/19750024434/downloads/19750024434.pdf
- Agius et al. 2018, table 1: https://researchrepository.ul.ie/server/api/core/bitstreams/9a573b19-15ec-45d3-ba2c-403d505f8d21/content
- Humeau et al. 2018, table 2, fig. 3.3: https://archimer.ifremer.fr/doc/00416/52785/53684.pdf (the printed formula says exp; its line fits only as a power of 10)
- From memory, not read here: Shigley's machined-surface factor (made for steel), VDI 2230's thread fatigue, the bearing dent rule.
