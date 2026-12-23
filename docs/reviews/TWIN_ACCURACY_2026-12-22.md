# ACCURACY: how close the twin's numbers can be to the real crossbow (12-22, read only)

Paths are under `C:/PX2work/main`. **[R]** = a study in the repo. **[M]** = my own estimate or small calculation. Ranges are "likely", about 2 chances in 3, not worst case. Build: p2_sized, limb E 35, cord EA 222.5 kN. Values come from the newest cached build I found (12-19, `scratch/twin_cache/p2_sized_65625bab….json`, simulated). Nothing on PX2 itself has been measured.

## 1. Verdict
The static side (draw force, energy, strain, hand force) should land within about 8-15 %. That is limited by the limbs as made, the string lengths and the slider friction, not by the maths. The weakest numbers are the **loads during a shot**: the repo has two models that differ by 32 % on the cable, and the twin shows one of them with no band. Four simulation jobs are worth doing now (section 4). After them, only a limb test, a cord pull, a scale, a draw curve and a chronograph improve anything.

## 2. Error budget

| Output (twin's value) | What moves it, and by how much | My likely real value |
|---|---|---|
| **Draw force at the latch** (369 N) | Limb E ±2 GPa: ±5.7 % [R, bench]. Limb thickness ±0.05 mm: ±3 % [M, t³]. Cable length: -16 N per mm long [M]. Primary: -6 N per mm long per half [M]; the build rule is 0 to +2 mm [R]. String stretch left out of the draw model: -7 to -8 N [M]. | 361 N (333-388) |
| **Energy for the shot** (15.45 J) | E and thickness as above. Cable: 1.0 J per mm [R `TENS-OPT.md:171`; I get the same from the tensions]. Primary: 0.34 J per mm per half [M]. String stretch: -0.21 to -0.29 J [M; the same formula gives 0.110 J on the old build, STR-11 found 0.109]. Limb root position: under 1 % [R]. | 15.2 J (14.0-16.4) |
| **Limb strain, full draw** (0.737 % with membrane) | Not E. Cable: 0.023 points per mm [R]. Primary: 0.0075 per mm [R]. Thickness: ±1 % [M]. Stretch: -0.01 [M]. | 0.73 % (0.71-0.75) |
| **Bolt speed, 190 gr** (45.3 m/s, 12.65 J) | Energy above: ±8 %. Cord EA 159 to 313 kN: about -4 / +4 % of energy [R at 154 and 250 gr and up to 272 kN; interpolated and extended M]. Four losses the shown shot leaves out: -4.2 % as studied, **-1.9 % with the real bearing** [R + M, finding 2]. Losses nobody models (cam off its path, string on rail, nut release, out of plane, full hysteresis loop): -4.6 % (0 to -12) [`assumed` in SHOT-FLEX, scaled M]. Tip mass ±2 g: ∓0.5 % [R scaled]. String damping, rail friction, limb modes: under 0.6 % [R]. | 43.9 m/s (41.3-46.1), 11.9 J (10.5-13.1) |
| **Cable and string load in a shot** (Ts 1349 N at E 35, 1416 N at the E 37 design case) | String as one lump or as a chain: **Ts +32 % at 154 gr, not converged** [R `BAL-04.md`: 1735 against 1311 N; Tp agrees within 8 %]. E 35 to 37: +5 % [R]. Cord at shot speed (x1.15): +1.6 % [R]. Tip mass: 11.65 g gave +8 %, so ±2 g is ±1.5 % [R]. Better past-brace shapes: -2.5 % [R]. | 0 to +20 % above shown [M] |
| **Dry-fire peak** (Ts 3005 N at EA 222.5, 3481 at 313; E 37) | EA 140 to 340 kN: 2464 to 3654 N [R]. Damping 0.05 is assumed; I found no dry-fire run at another value: 0 to -15 % [M]. Lump or chain: +9 % on an older build [R]. | 2600-3600 N |
| **Trigger pull, creep, hold** (12.4 N, 3.53°, -4.5°) | These rows use the old block and a sear angle 3.08° off; the resync is queued. On the CAD shape: string 331 to 408 N gives pull +17 %; friction 0.05 to 0.30 gives +10 %; tolerance draws -15 % [all R, `TRIG-SELFHOLD`, `TRIG-TOL-REAL`]. Pin friction and sideways tilt are not in the 2D model: up to a few % [M]. | At rest -1.00°: pull 12-20 N, creep 3.3-4.6° |
| **Hand force on the lever** (88 N) | Slider friction 0.1 to 0.3: **80 to 99 N** [M, the twin's own statics re-run on the cached curve]. E and thickness: ±6.5 %. Cable: 5.8 N per mm [R]. Lever and arm pin friction, not modelled: +3 to 4 % [M]. | 91 N (79-105), under 120 |
| **Lever let go from full draw** (24 m/s, 12.2 J) | Friction and inertia: 21-27 m/s, 10.3-14.0 J [R]. | As stated |
| **Stress in a shot or dry fire** | The load rows above come first. Then how the load enters the part: outer plate u 0.571 or 1.007, same mesh, by the share assumed [R `FE-MOVE3.md`]. Mesh: 1-5 % where two were run [R]. Parts treated as if loaded slowly, though the peak lasts well under 1 ms: 0 to +20 % [M]. Bolted seats fused, corners masked: ±10-20 % locally [M]. | Shot ±25 %, latched ±12 % |

## 3. Findings, worst first

1. **Shot loads on the cam, knob, Tensioner and limb clamp have no error band, and the repo says they are "neither confirmed nor bounded".**
   - Evidence: `docs/handoffs/BAL-04.md:77` gives the axle as 1.7 kN "to something above 7 kN if the stiff-cam wave effect is real", and says a tip free to move decides it. That is still only a line in `run2_state/IDEAS.md:81`.
   - Against it: the 7 kN is probably an artefact, because the cam is locked to the limb's slow path in that model. Tp agrees within 8 %, and in a dry fire Ts agrees within 9 %.
   - What it could do: the stronger cam sits at u 0.76 in fatigue (`CAM-STRONGER.md`). At +32 % load it would be at 1.01, so it has just about no margin for this gap; today's cam (1.02) is already over. The +32 % is a 154 gr run; 190 gr was never run, and at 250 gr the chain model gives 5 times the load, plainly unusable.
   - Fix: simulation only (S1). Best done before the cams are cut. Sure of the gap: high. Sure of its size: low.

2. **The largest simulated loss belongs to a part that is not in the build.**
   - The -0.018 "axle friction" (`docs/established/SHOT-FLEX.md`) is a plain Ø6 pin in aluminium, μ 0.15 on r 3.0 (`docs/ballistics/losses.md`, section 2). The cam runs on an HK0608 needle bearing (`run2/lock/2_build.md:22`).
   - With a needle bearing's usual μ of about 0.0025 (from memory, `assumed`) the loss is about 0.0004.
   - The twin's efficiency 0.74 and its band 0.66-0.80 carry the wrong term (`px2_twin/core/targets.py`, `ETA_BEST_154`). They are also 154 gr figures used for the 190 gr bolt; the project already calls that a lower bound.
   - Effect: about +0.3 J. I looked for a later re-run with the bearing and found none.

3. **The shown bolt speed is an upper estimate, with no number beside it.** 45.3 m/s has none of the known losses in it. Play's note says "upper estimate" but quotes 154 gr figures and the wrong axle term (`px2_twin/twin/toy_shot_pack.py:99`). The energy check's band, 10.19-12.36 J, covers efficiency only: limb E and string length are missing. With them it is about 10.0-12.8 J [M]. The 11 J floor is likely met at 190 gr, not certain.

4. **The same cord has two stiffnesses.** The dry fire is judged at 313 kN because the cord stiffens at speed (`docs/dryfire/ea_load/SOURCES.md`). The normal shot is just as fast and still uses 222.5, with the older band 158.9-270.2 (`data/twin/builds/p2_sized.json`, `ea_kN`). At x1.15 the bolt gains 2.1 % energy and the cable 1.6 % load (`docs/dryfire/rejudge/shot_load.json`). Small, but free to fix.

5. **The draw curve assumes strings that do not stretch.** At full draw each cable stretches about 0.40 mm and each string half about 0.27 mm [M]. That takes about 2 % off force and 1.4-1.9 % off energy. STR-11 computed this on the old build; I found no run on p2_sized. If the strings are set by the strain at full draw instead of by length, most of it cancels.

6. **"Limb E measured" is true but thinner than it sounds.** It is one 25 mm blank. Two methods on it gave 32.4 and 35.5 GPa. The 30 mm limb you build with has only a lower bound of 27.7 (`docs/tests/limb_bending_2026-12-09.md`). The ±2 GPa is fair, but the twin's force and energy rows do not show it. Unloading was never recorded, so limb hysteresis is a literature figure stretched 24 times in strain.

## 4. Ranking

**By simulation, now**
- **S1. Shot model with the limb tip and cam free to move, string as a chain, real bearing.** Settles finding 1. Pass = loads stop changing with the number of string pieces.
- **S2. One corrected shot in the twin:** four losses, needle bearing, cord stiffness at speed, efficiency per bolt mass. Show the best estimate; keep today's run as "upper".
- **S3. A likely range for each main output.** Re-run the build once per input (E, thickness, the two lengths, EA, friction, tip mass), store the slopes, show the range on click. This is what makes the twin honest about itself.
- **S4. Stretching strings in the draw model.** Small, and it makes the draw curve comparable with a scale reading.
- **S5. Load entry and speed effects on the parts that matter:** natural frequency of the Tensioner with its knob, the limb clamp and the cam, against the pulse from S1; then one contact model for the outer plate's share.

**Needs a measurement, in order of value for effort**
1. 30 mm limb on the Instron, loading **and unloading**, plus calliper readings of all four limbs. E and thickness drop from ±6.5 % to about ±2 %, and hysteresis becomes real. Can be done before any part is cut.
2. Pull test on one finished cable, 50-600 N, then left loaded for a day (creep). A slow test reads low: x1.15 to 1.4 to reach shot speed.
3. Weigh one tip assembly, one cam and one bolt.
4. On the built bow: draw curve out and back with a luggage scale every 10 mm, and the hand force at the lever (gives the slider friction).
5. Chronograph with two bolt masses. The only thing that sizes the losses nobody models. 47.0 m/s at 154 gr, or **42.3 m/s at 190 gr**, is 11 J whatever the efficiency.

**Not worth it:** finer meshes where u is under 0.6; more limb modes or limb flex (0.001-0.002 of efficiency); rail friction on the bolt's weight, air, string damping for a normal shot; full nonlinear FE for the latched and shot states (the stresses are elastic; keep it for the dry fire); a 3D trigger model before the queued resync.

## 5. Found sound
- Solver error is far below everything above: energy closes to 0.02 mJ at 190 gr, and step and half step agree.
- Limb strain does not depend on E, so the 0.77 % rule is not exposed to finding 6.
- The latch band 331-408 N used for the trigger covers my range for the real force.
- The dry-fire load case (EA 313 kN) sits near the top of my range, as a strength case should.
- The lever-release numbers already carry an honest band.

## 6. Could not judge
- The true size of the shot-load gap: it needs S1.
- Left-right differences (cam timing, unequal cables): every model is symmetric.
- Creep of this cord, and how the string length is really set at assembly.
- Stresses on parts being edited now; I re-checked no FE field.
