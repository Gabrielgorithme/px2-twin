# TOY-STOP: what the stop, the cushions and the lever see when the lever is let go

## In plain words
Let go of the lever at full draw and it is back in the stowed position in about 33 ms, with the grip moving at about
25 m/s and about 12 J in the lever. The carriage's own stop (the iglidur slider noses in the slot ends) hardly slows
it. In the stowed position the crank and the midarm are almost in line (12° apart), so the carriage moves very little
when the lever turns. The carriage stop takes in only about 0.06 J. Then the lever turns 0.45° further and its top
edge near the grip end hits the underside of the slider body (MidPlateV2, OutPlateV2 and the IgliCoating, at
B x -7.7 to -6.3). **That is the real stop.**

By my estimate the lever's plates (6061) start to bend for good at about **1.2 J** arriving [1.1-1.3]. A full-draw
release brings 12.2 J, about ten times that. The lever would take a permanent bend just outboard of the crank pin
(elastic peak 971 MPa against 276 MPa). It would also dent the plates where it lands (about 18 kN there). The midarm
(1074 MPa against 503) and the slider noses (114 MPa against 60) are also past their limits. The dowels are not
(0.62 of their limit). A release from 70° (1.05 J) is just under the limit. From 100° (5.9 J) or more, the bow gets
damaged.

Normal cocking has a smaller version of this. If you let go of the lever once the nut has caught, the string's
hand-over pushes the lever home with 1.0-1.5 J. That sits right at the edge (0.92-1.14 of first yield). Do it often
and expect the lever to bend a little or dent the body. **Lower the lever by hand after cocking.**

Fingers, by speed and energy only: from full draw the grip closes onto the body at 22-28 m/s with 10-14 J. That is
about a 0.5 kg hammer swung hard. A finger between the lever and the body would be badly hurt. The hand-over kick
(about 1.3 J, grip about 8 m/s) is a hard pinch.

Cheapest changes, all for Gabriel (nothing changed here):
1. **Free:** a rule and a note on the bow: never let go of the lever while cocking, and lower it by hand after the
   catch.
2. **Prevent the full-draw release.** Cushions cannot absorb 12 J within the lever's strength. With 3 mm more room and
   a soft pad, or the lever plates in 7075, the parts survive only about 2.0-2.2 J, and then the midarm gives first.
   So a big release has to be prevented, not absorbed: a pawl or ratchet that holds the lever under string load until
   you press it. This is a design task.
3. **For the hand-over kick (1.0-1.5 J):** the PlateArm pair in 7075-T6 (same shape) lifts the first-yield energy from
   1.2 to 2.2 J. Or a soft pad (about 100 N/mm) on the lever's top edge near the grip, with about 3 mm more clearance,
   lifts it to 2.0 J. Either covers the kick.

Play: the "not modelled" marker stays (Decision 1). The impact model is in `docs/toy_stop/` for the marker's
explanation.

## What was done
- `docs/toy_stop/cad_contacts.py` -> `cad_contacts.json` (from CAD): stowed contacts and the lever over-rotation sweep.
- `docs/toy_stop/cad_sections.py` -> `cad_sections.json` (from CAD): sections of the lever arm and midarm, every 2 mm.
- `docs/toy_stop/stop_study.py` -> `stop_study.json`: reads TOY-LEVER-REF's lever pack (`get_pack("p2_sized",
  "lever")`, unchanged). Contains the impact model, the checks, sensitivity, energy limits and the fixes.
  Run: `python docs/toy_stop/stop_study.py` (4 workers, about 35 min).
- No change to px2_twin, the pack, any sim, CAD or other task.

## 1. Arrival at the catch and the stow stop (simulated, TOY-LEVER-REF's model and pack, p2_sized)
The numbers in brackets are the band over mu 0.1-0.3 and inertia x0.9-1.1. Time is from the release to the stow
stop. Grip speed = sqrt(2E/I_stow) x 216.77 mm, with I_stow = 1.8524e-3 kg m^2.

| release | energy at the catch | energy at the stow stop | grip speed at the stow stop | time to the stow stop |
|---|---|---|---|---|
| 45° | 0.058 J | 0.058 J [0.047-0.069] | 1.7 m/s [1.5-2.0] | 102 ms [89-119] |
| 70° | 1.05 J | 1.05 J [0.88-1.22] | 7.3 m/s [6.4-8.3] | 44 ms [39-50] |
| 100° | 5.91 J | 5.90 J [5.02-6.72] | 17.3 m/s [15.2-19.5] | 30 ms [27-34] |
| 134° (full draw) | 12.22 J | 12.19 J [10.30-14.00] | 24.9 m/s [21.8-28.1] | 33 ms [29-38] |
| 139.69° (rear stop) | 12.93 J | 12.90 J [10.87-14.84] | 25.6 m/s [22.4-28.9] | 35 ms [31-40] |
| hand-over kick (let go at the rear stop with the sear in) | — | 1.25 J [1.02-1.48] | 7.9 m/s [7.1-8.6] | — |

The kick is the string's work on the carriage during the hand-over: 1.714 J (TOY-LATCH-TAB, established). From that I
take off the slot friction while the hooks still carry the string. I use the friction share of the hooks table over
123.25-139.69° (Qf/|Qc| = 0.134 / 0.269 / 0.405 for mu 0.1 / 0.2 / 0.3). This is simulated with a reduced model.
After the teeth let go, the lever coasts with no string load, so friction is about zero. Gravity is not in the toy:
over the coast, assuming any orientation, it is at most about ±0.2 J.

## 2. The load path at the stop (from CAD, display meshes at the Load = stowed pose)
1. **Carriage stop.** The rear-pin sliders touch first. Each slider nose is a 4.3x0 in MidPlateV2 or its mirror, or a
   2x2 RearPin_D5 in OutPlateV2 or its mirror. The noses are W300 stadiums 9.1 x 6.1 with the Ø5 bore at the back.
   They sit in the R3.1 end cap of the 6.2 mm slot. The section overlap there is 0.05 mm², which is a touch. The
   front-pin sliders (2x1 and 2x2 on the stow arc) are 0.011 mm behind. Engaged W300: 2 x (4.0 + 2.0) mm.
2. **The toggle.** In the stowed pose the crank and the midarm are 11.8° apart. dx_R/dθ = 17.76 mm/rad, which matches
   the lever pack's `sp` of 0.017762 m/rad. So a slot-stop force F holds the lever back with only F x 17.8 mm. The
   whole chain, referred to the lever angle, is k_θ = 1969 N m/rad.
3. **The lever lands on the body.** I turned the lever past stow with the carriage held, in 0.01° steps. At 0.45° it
   touches. The contact is the top edge of the PlateArm pair near the grip end, B x -7.7 to -6.3, z 0, about 222 mm
   from the pivot. It lands on the underside of MidPlateV2, OutPlateV2 and IgliCoating, on both sides at once. By
   0.5° the contact runs back to x -15. Next would be PlateSliderV3 at 0.85°. The chain stores only
   ½ k_θ (0.45°)² = **0.061 J** before this contact, so for any release above about 45° the lever's own landing
   carries the stop. The CAD's 0.03 mm² overlap at the pivot is the pivot dowel in its bore, not a contact.

## 3. The impact estimate (simulated, reduced model; inputs labelled in `stop_study.py` INPUTS)
**The model.**
- **Lever.** An Euler-Bernoulli beam pinned at the pivot, 90 elements. Sections come from the CAD every 2 mm. The
  6061 mass is scaled x1.161 so the moment about the pivot matches the CAD's 1.6827e-3 kg m², which accounts for the
  steel dowels and screws.
- **Chain.** One compression-only spring at the crank pin with tangential stiffness c_β² k_axis. Here
  c_β = cos(midarm) (dx_R/dθ) / r = 0.205 and k_axis = 6285 N/mm. k_axis is these stiffnesses in series:
  - midarm 9274 (Castigliano on its sections: the midarm is curved, up to 24.7 mm off its pin line, so bending
    dominates);
  - W300 noses 65 890 (Winkler columns, E 3500);
  - rear pin 180 000, crank pin 90 000, pivot 90 000, frame 120 000 (these four are assumed).
- **Midarm and carriage.** Lumped on the crank node: (I_stow - I_lever) / r².
- **Body contact.** A spring at 222 mm, 60 kN/mm (assumed), with a 0.45° gap.
- **Integration.** Explicit, no damping, so the peaks are conservative.
- **Convergence.** The lever stress at 30 / 45 / 60 / 90 / 112 elements is 912 / 1088 / 969 / 1020 / 1041 MPa in a
  first two-zone run. From 90 to 112 elements it changes by 2 %.
- **Fast mesh.** Sensitivity and the bisections run on 45 elements. Each limit is then corrected to the 90-element
  mesh and checked: worst ratio 0.997-1.006 at the corrected energy.

**Full-draw release (12.19 J), nominal. These are elastic peaks, the measure of overload, not the stress the part
would actually reach.**

| part | elastic peak | allowable (assumed) | ratio | where |
|---|---|---|---|---|
| PlateArm pair (6061-T6) bending | 971 MPa [890-1043] | 276 MPa yield | **3.52** | 95 mm from the pivot, just outboard of the crank boss |
| PlateMidarmV2 pair (7075-T6), compression + eccentric bending | 1074 MPa (6855 N) | 503 MPa | **2.13** | s 105 mm from the crank pin (e 11.1 mm, I 451 mm⁴) |
| W300 slider noses (rear pin carries all) | 114 MPa | 60 MPa (igus maximum surface pressure) | **1.90** | the nose against the slot cap |
| crank pin 3x27, pivot pin 3x33 (2 planes) | 485 MPa | 780 MPa (0.6 Rm 1300) | 0.62 | — |
| rear pin 5x33 | 175 MPa | 780 MPa | 0.22 | — |
| lever on the body | 17.9 kN [16.4-19.2] | — | — | a contact of a few mm²: dents in MidPlateV2, OutPlateV2, IgliCoating and the lever edge |

Contact lasts 1.2 ms. The elastic rebound is -0.80 of the arrival speed. That is undamped, so it is an upper bound.

**Per release (nominal [band]):**

| release | lever bending / 276 MPa | midarm force | lever-on-body force | worst part |
|---|---|---|---|---|
| 45° | 59 MPa (x0.21) | 740 N | 954 N | all inside, worst x0.23 (midarm) |
| 70° | 258 MPa [232-281] (x0.93) | 2348 N | 5307 N | lever x0.93, band top x1.02 |
| 100° | 664 MPa [609-711] (x2.40) | 4927 N | 12 429 N | lever x2.40 |
| 134° | 971 MPa [890-1043] (x3.52) | 6855 N | 17 881 N | lever x3.52 |
| 139.69° | 1000 MPa [915-1075] (x3.62) | 7036 N | 18 393 N | lever x3.62 |
| kick, mu 0.1 / 0.2 / 0.3 | 313 / 285 / 253 MPa (x1.14 / 1.03 / 0.92) | 2708 / 2523 / 2316 N | 6273 / 5774 / 5223 N | lever |
| kick, friction ignored (1.714 J) | 340 MPa (x1.23) | — | — | lever |

**Energy at which the first part reaches its allowable** (bisection, corrected to the 90-element mesh): **1.18 J**,
band **1.09-1.28 J** (over-rotation 0.30 / 0.60°: 1.09 / 1.28; contact 20 / 200 kN/mm: 1.20 / 1.11). The lever's
bending governs in every case.

**Sensitivity (rule 2; each input once, change of the worst ratio at 12.19 J / at 1.714 J).**
- Body-contact stiffness 20-200 kN/mm: -0.6/+4.4 % and +1.9/+9.5 %.
- Over-rotation 0.30-0.60°: +1.4/-1.5 % and +3.9/-4.3 %.
- Midarm stiffness x0.7-1.3: +3.3/-2.6 % and +5.1/-4.0 %. The midarm force itself moves -20/+15 %.
- W300 E 2.5-4.5 GPa, noses x2 (front pin sharing), and the rear-pin, crank-pin, pivot and frame stiffnesses
  x0.5-2: within ±1.5 % each (negligible, checked).
- Inertia x0.9-1.1 at the same energy: 0.0 %, since the peaks depend on the energy only. It enters through the
  release band of section 1.
- If the lever had room to over-rotate (no body contact), the midarm becomes the worst part, at 3.57 / 1.34.

These inputs sit within 10 % of a limit and went into the bands: body contact, over-rotation and the midarm (the kick
is at 0.92-1.14).

Not modelled, and it would move the numbers:
- plasticity: above first yield the parts take energy by bending for good, so the elastic peaks overstate the
  stress and understate the permanent damage;
- the lever's torsion, and the two plates sharing load unevenly;
- the 3D stress raisers at the crank boss;
- the strain rate (6061 and 7075 hardly change with it; assumed);
- the slot play of ±0.05 mm, beyond the over-rotation band.

A 3D FE of the lever landing would replace the beam. The spec allows no FE solve here.

## 4. What fixes would do (simulated, same model; study only)
| change | energy at first allowable | governs then |
|---|---|---|
| as drawn | 1.18 J [1.09-1.28] | lever bending |
| PlateArm pair in 7075-T6 (same shape, 503 MPa) | 2.22 J | midarm |
| soft pad 100 N/mm on the lever's top edge at the grip, touching at stow, 3 mm / 8 mm more clearance at the tip | 2.03 / 2.17 J | midarm |
| same pad with no extra clearance | 1.19 J | lever (the pad bottoms within 0.45°) |
| pad 1000 N/mm, 0 / 3 / 8 mm | 1.66 J | lever |

None reaches 12 J. To take 12 J at the grip with the lever's bending limit you would need a stop with about 70 mm of
travel at the grip (estimate: a peak force of about 330 N at the grip keeps the arm under yield, and E = ½ F d gives
d of about 70 mm). That does not fit a pistol. So the full-draw release has to be prevented (a pawl or ratchet that
holds the lever under load, or the rule), and the kick can be covered by the 7075 lever or the pad. A pad would be
stock TPU or rubber sheet glued on (hobby rule). Both changes go to Gabriel through the coordinator.

## 5. The stop in Play (acceptance 4): the marker stays
See Decision 1. The pack and `px2_twin` are unchanged.

## Decisions
1. **No stop model added to the lever pack; the "not modelled" marker stays.**
   - Every release from above about 70° arrives with more energy than the first-yield energy, 1.18 J [1.09-1.28].
     Past that the real outcome is a bent lever and dented plates. An elastic bounce would show something that does
     not happen.
   - Below it, the bounce depends on the damping of the contact, which nobody has measured. The model gives only the
     undamped upper bound (rebound 0.75-0.80 of the arrival speed), with no lower bound.
   - So there is no stop model with a bound. Rejected: restitution 0.8 with a "damage" flag above 1.18 J. It would
     need a `px2_twin` change and a re-bake (about 30 min) for a number with no lower bound.
   - The marker's explanation can cite this handoff: "arrives with X J; above about 1.2 J the lever would bend".
     That is TOY-LEVER's to word.
2. **The stop is the lever landing on the body, not the slider noses.** The CAD sweep shows the noses touching first,
   but the toggle makes them so soft at the lever (k_θ 1969 N m/rad) that they hold only 0.061 J before the lever
   lands 0.45° further on. Both are in the model; the landing governs.
3. **Beam model of the lever instead of 3D FE.** The spec says no FE solve. The beam uses the CAD sections, is
   converged within 2 % (90 vs 112 elements), and its mass is matched to the CAD moment. It is a quick estimate, and
   the handoff says so.
4. **Elastic, undamped, with first-yield energy as the verdict.** Elastic peaks above yield are reported as overload
   ratios, not as stresses. The threshold "energy at which a part first reaches its allowable" does not depend on
   plastic modelling. Allowables are static handbook values (assumed): 6061-T6 276, 7075-T6 503, dowels 0.6 x 1300,
   W300 60 MPa.
5. **First run corrected: one body-contact zone, not two.** The first sweep reported a second contact at x -62. It
   was the pivot dowel's fit overlap pulling the centroid. Re-checked: the new overlap at 0.45° is only at x -7.7 to
   -6.3. The run was redone with one zone.
6. **Kick friction from the hooks table's Qf/|Qc| over the hand-over stretch.** This is a reduced model: friction is
   taken as scaling with the hooks' share of the string. The 1.714 J without friction is shown as the upper bound.
7. **Rear pin carries all the nose load** in the W300 check. This is conservative; the front pin, 0.011 mm behind,
   would share it (x2 nose stiffness: within ±1 % of the result).
8. **Study code lives in `docs/toy_stop/`, not `px2_twin/`.** Any `.py` change under px2_twin changes the build key
   and forces a 30-minute re-bake of the lever pack for every test run. Nothing in the twin uses this code.

## Tests
`python -m pytest px2_twin/sims/toy_dynamics/test_lever_model.py` on the freshly baked pack (this worktree, code
unchanged): 28 passed (28 dots, exit 0). `tests/test_line_endings.py`: see the result block.

## Ideas (not acted on)
- A 3D FE (CalculiX) of the lever landing on the body, with plasticity, to replace the beam estimate.
- A lever pawl or ratchet design task (the only fix that covers a full-draw release).
- TOY-LEVER: the marker's explanation could quote the arrival energy against 1.2 J.
