# FIRSTSHOTS: the smallest set of measurements that would validate the twin (12-22)

Scope changed by the coordinator on 12-22: twin only. The assembly and first-shots plan is dropped.

## 1. Verdict
Four readings on the finished bow would validate the twin: bolt speed with two bolt weights, the draw force curve, the distance between the two cam axles, and the trigger pull. Three home tests can correct inputs before that: bending the 30 x 5 limb blank, stretching the cord, and weighing what he has. The twin cannot take most of these numbers in yet, and its best speed estimate still assumes plain pins in the cams although they now have needle bearings.

Labels: every prediction is `simulated` on assumed inputs unless marked. "est." is my own hand estimate. **[C]** = `run2_state/twin_build_cache/p2_sized_944e4608a08805432a64201c.json` (build p2_sized, limb E 35, cord EA 222.5 kN).

## 2. On the finished bow: these four validate

| # | Quantity | Tool | Accuracy needed | The twin predicts now | Input it corrects |
|---|---|---|---|---|---|
| B1 | **Bolt speed**, 5 shots each at 400 and 190 gr, every bolt weighed | Chronograph; 0.01 g scale | Speed ±1 % (= ±2 % energy); mass ±0.05 g | **190 gr: 45.3 m/s** as shown, an upper estimate ([C] shot_dynamics.rows). At the audited best efficiency 0.74 (band 0.66-0.80, `px2_twin/core/targets.py:71`): 43.1 m/s (40.7-44.8, est.). 11 J needs 42.3. **400 gr: 33.3 m/s**; at least 12.6 J in the best estimate (`docs/handoffs/SHOT-FLEX.md:11`) = 31.2 m/s (est.) | Launch efficiency. Two weights separate losses that grow with moving mass from friction |
| B2 | **Draw force**, every 10 mm from brace to the latched position, and back down | 50 kg luggage scale checked with 10 L of water; ruler; a puller as wide as the nut (6.6 mm) | Force ±2 %, position ±0.5 mm | At 30 / 70 / 110 / 130 mm: 17 / 72 / 199 / 301 N; 369 N at the latched position (140.6 mm) ([C] draw_force.points). Energy for the shot 15.4 J | Limb stiffness, then the stored energy. The way back gives hysteresis plus friction |
| B3 | **Cam axle to cam axle**, at brace and latched | Ruler fixed in the picture, phone on a stand | ±1 mm | **256.0 mm at brace, 172.3 mm latched** (twice axle y, [C] draw_force) | String and cable lengths, and so limb strain |
| B4 | **Trigger pull and travel**, latched | Same scale, hooked mid-groove (29.1 mm) | ±5 %, ±0.2 mm | 18.9-25.7 N mid-groove; break 3.6-4.25° = 1.8-2.2 mm (`docs/trigger_hw/bench_sheet.md` §3, rest -1.00°) | Friction at the sear and trigger, spring torques |

- **Why B3 is worth adding.** In the twin the geometry sets the strain, not the stiffness (E30-40 changes it by "none", `docs/handoffs/STR-03.md` §5). So the force curve cannot show a strain error, but the axle distance can: near the latch 1 mm is about 0.006 % strain ([C], est.). A cable 1 mm short adds 0.021 %, against 0.735 % latched and the 0.77 % limit.
- **B2 and B3 together** tell a stiff limb (force off, distance right) from a wrong string length (both off).
- **B1 without B2** settles the 11 J goal but not the model: a wrong energy and a wrong efficiency can cancel.
- **How to read B1:** at 0.76 or more the twin's loss model holds; 0.66-0.76 means the missing losses are about as guessed; under 0.62 a large loss is missing (`docs/ballistics/efficiency_gap_2026-12-10.md` §4, set for 154 gr).

## 3. What he can do today
I found no record of which cord, springs or bolts are in the house. The files show two limb blanks and four SKF HK 0608 bearings; one file calls the trigger nut "delivered" (`docs/established/_notes/approximations.md:14`).

| # | Test | Accuracy needed | The twin's value now | What it corrects |
|---|---|---|---|---|
| T1 | **Bend the 30 x 5 blank**: two supports 400 mm apart, 1 to 5 kg at the middle, dial gauge. Measure its thickness in five places | Deflection ±2 % (0.1 mm in 6.4); thickness ±0.02 mm (0.05 mm is 3 % of stiffness) | **1.28 mm per kg** (est. from E 35 and I 291.1 mm⁴); 1.36 at E33, 1.21 at E37. 5 kg is only 0.12 % strain, so it does no harm | Limb stiffness of the section really used. Only the 25 x 5 blank has a valid bending test (`docs/tests/limb_bending_2026-12-09.md`). All forces and energy follow it 1:1 |
| T2 | **Weigh and measure the same blank** | 1 % | 1.90 g/cm³ `assumed` (`docs/ballistics/masses.md:46`) = 27.5 g per 100 mm (est.) | Moving mass of the limbs |
| T3 | **Stretch the cord** (needs the spool). His sheet exists: `OneDrive/PX2/Tests/PX2_test_string_stiffness.html` | ±10 % on stiffness: 0.15 mm over 30 kg, so a dial gauge, not a ruler | 14-strand cable, 1500 mm: **0.31 mm per 5 kg** (0.25-0.43); 10 strands: 0.43 (est. from `data/string_spec.json`, 17.0 kN per strand, `assumed`) | Cord stiffness. Over its band, shot energy moves 10.7-11.6 J at 154 gr (`SHOT-FLEX.md` §1) and it sets every dry-fire load |
| T4 | **Weigh** a bearing, and any bolts and tip parts he has | 0.1 g | Bearing 3.10 g in the CAD, "a real one is about 2 g"; tip assembly 73.08 g per side; cam 17.5 g (`data/twin/builds/p2_sized.json`, all `assumed`) | Moving mass, hence speed |
| T5 | **Springs**, if bought: the bench sheet's scale tests (§2 step 3, §5 item 8) | ±5 % | Sear spring 41.8 N·mm (band 40.5-43.1), trigger spring 150 N·mm, both `assumed` | Trigger pull and hold |
| T6 | **Nut catch height**, if the nut is there: bench sheet §1 item 4 | ±0.03 mm | 2.04 mm ±0.05 (drawing) | The latch model's nut |

**If only one:** T1. It is free, takes half an hour, and moves every force in the twin.
**Fix the T3 sheet first:** it still expects 0.25 mm per 5 kg at EA 300 kN. The sized strings are 238 kN (cable) and 170 kN (string).
**Not worth doing:** limb hysteresis on a blank (the model loses about 0.4 points of efficiency to it, too small to read at home); a low-load slider friction test (the real pressure is far higher).

## 4. What the twin should show but does not
Worst first. I searched the viewer code (`px2_twin/web/3d`), not the running page.

1. **The best speed estimate still has plain cam pins.** The 0.74 includes axle friction 0.15, "steel pin in an aluminium bore" (`px2_twin/sims/shot_dynamics/losses.py:67`), from SHOT-FLEX on 12-12. His cams have HK0608 needle bearings (coordinator note 12-14, `docs/reviews/BUILD_READINESS_2026-12-14.md`; `run2/lock/2_build.md:22-24`). At 154 gr friction 0.05 already gives +0.012 (`SHOT-FLEX.md:69`), none at all about +0.018, so roughly 0.75-0.76 (est.). Fix: re-run the loss model at 190 / 250 / 400 gr with bearing friction. Sure of the mismatch; the size is an estimate.
2. **No best-estimate speed.** The page shows 45.3 m/s, the upper estimate, and gives the best estimate only as energy (11.43 J, `ws/panels.js:84`). A chronograph reads speed, so a healthy bow at 43 m/s would look 5 % wrong. Show 43.1 (40.7-44.8) beside it, for each bolt.
3. **Nowhere to put a measurement.** `data/twin/measured_inputs.json` holds three records and "nothing here is read by a simulation" (`px2_twin/twin/measured.py`). Needed: a small file of measured points, drawn over the predicted curve, with the difference in %.
4. **No axle-to-axle distance** as a readout. The numbers are already in the results (B3).
5. **The strings do not stretch while drawing.** `draw_force` treats them as rigid (`docs/strings/cad_string_path.md:160`). From brace to latch each cable would stretch about 0.35 mm and each string half about 0.23 mm. With STR-03's sensitivities that is about 2 % less stored energy and 0.01 % less strain (est.). It is the size of the error B2 looks for, so include it before comparing.
6. **No range on the predictions.** Limb E ±2 GPa alone is ±6 % on force: 369 N means about 348-390 N (est.). Without a range he cannot tell a good match from a bad one.
7. **No let-down curve on the timeline.** The return force exists only in Play, for the lever (`toy/mode.js:649`).

## 5. What I could not judge
- Whether the cord, springs, nut and bolts are at home. One question to Gabriel settles T3 to T6.
- How the axle distance reacts to string length exactly: my short run of the draw model did not finish within the one-minute limit, so B3's sensitivity is read along the draw curve.
- The loss model at 190 gr: the 0.74 was audited at 154 gr only.
