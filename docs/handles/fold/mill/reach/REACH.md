# How deep his small cutters can go in aluminium

**Final, 12-27, 22:00: every depth now holds over its whole row, not only at one length.** Everything is `simulated` from sourced inputs, except what is marked `assumed`. Nothing here is measured on his mill. The least known input is how stiff it is.

"Out" = how far the cutter stands out of the collet: the depth plus about 1 to 2 mm. 24 000 rpm, 3 teeth, climb cuts, 7075 unless said.

**Set the stick-out to the row, and measure it with calipers.** At some lengths the cutter rings in step with its teeth, and then it breaks without howling first. The worst place starts just past 31 mm.

## The table to use: his own 4 mm cutters
**12 mm flutes, plain 4 mm shank** (his T40, T42, T45). The planned depths hold for flutes of 8 to 12, but never cut deeper than the flutes. Side cuts 0.2 mm wide at 2000 mm/min.

| Out | Verdict | Plan with | Metal | Wall off, at most | Stress, at most | Limit | Unlucky | Full width, 1000 mm/min |
|---|---|---|---|---|---|---|---|---|
| 10 to 15 mm | comfortable | flute length, 8 to 11 deep | 3 to 4 cm3/min | 0.05 | 662 MPa | 11 | 4 | 0.7 |
| 15 to 20 mm | comfortable | 6 deep | 2.4 | 0.04 | 649 | 11 | 0.3 | 0.1 |
| 20 to 25 mm | fine | 6 deep | 2.4 | 0.06 | 659 | 11 | 0.3 | no |
| 25 to 31 mm | fine, listen to it | 4 deep | 1.6 | 0.07 | 557 | 8 | 0.1 | no |
| **31 to 36 mm** | very slow | **0.3 deep** | 0.1 | 0.04 | 499 | 0.5 | 0.1 | no |
| over 36 mm | **don't use** | - | - | - | - | 0.3 | 0 | no |

- **How a depth got in:** it and every smaller depth stay under 800 MPa and within 0.15 mm of wall, at every 0.5 mm of stick-out in the row, with the cutter's own frequency 10 % lower to 10 % higher than calculated (the collet's stiffness is `assumed`). "Limit" is the same for 12 mm flutes, tried every 1 mm: not a depth to plan with.
- **Unlucky** = every unknown on its bad side at once.
- **Finishing, 0.1 wide:** the full flute length (8 to 11 high) to 31 out, at most 661 MPa. From 31 to 36, 0.5 high (663). Over 36, don't.
- 6061 with the same depths: always less stress.
- **On a line, take the shorter row's length:** 31.0 is fine, 32 is not.
- The plain shank rubs on walls deeper than the flutes.
- **Don't slow the feed on a long cutter. Take less width.** Under about 0.02 mm per tooth (1500 mm/min) the edge rubs more than it cuts, and it starts to sing. At exactly 30 mm out a 0.1 mm finishing cut sings at 1000 mm/min and is quiet at 2000.

### Other 4 mm cutters: only if he buys them
Same cuts, same rule. In brackets the highest stress in the row, MPa.

| Out | Slim neck, flutes 11 | Plain shank, flutes 13 to 16 | 17 to 20 | 21 to 26 |
|---|---|---|---|---|
| **Side cut 0.2 wide, plan with** | | | | |
| 10 to 15 mm | flute length, to 11 (566) | flute length, to 11 (759) | same (759) | same (759) |
| 15 to 20 mm | 6 deep (595) | 4 deep (631) | 4 (706) | 4 (706) |
| 20 to 25 mm | 6 (603) | 4 (631) | 1 (748) | **don't use** |
| 25 to 31 mm | 4 (754) | 4 (732) | **don't use** | **don't use** |
| 31 to 36 mm | 0.5 (679) | **don't use** | **don't use** | **don't use** |
| over 36 mm | **don't use** | **don't use** | **don't use** | **don't use** |
| **Finishing 0.1 wide, highest band** | | | | |
| 10 to 15 mm | 11 (386) | 11 (514) | 11 (514) | 11 (514) |
| 15 to 20 mm | 11 (447) | 11 (715) | 8 (684) | 8 (684) |
| 20 to 25 mm | 11 (524) | 11 (739) | **don't use** | **don't use** |
| 25 to 31 mm | 11 (762) | 6 (746) | **don't use** | **don't use** |
| 31 to 36 mm | 0.5 (610) | **don't use** | **don't use** | **don't use** |

- **Longer flutes are weaker:** they are only about half as thick at the core.
- Full width: 0.7 to 15 mm out for all; 0.1 from 15 to 20 with the slim neck only; else no.
- "Don't use" means that less than 1 mm (side) or 2 mm (finishing) holds somewhere in the row. Flutes over 26: not calculated.
- 6061, slim neck: 11 deep still holds to 36 out.

### What changed against the table of 20:20
| | Before | Now |
|---|---|---|
| Rows | exact lengths, 5 mm apart | whole ranges |
| To 31 out, short flutes | 6 / 6 / 4 deep | the same |
| 35 out, short flutes | 0.7 | **0.3** (his), 0.5 (slim neck) |
| 40 to 45 out | 0.5 | **don't use** |
| Full width at 25 out | 0.1 | **no** |
| Flutes 17 to 20 | 4 deep to 30 out | 4 to 20 out, 1 to 25, then don't |
| Flutes 21 to 26 | 4 / 1 / 0.5 deep at 20 / 25 / 30 | 4 to 20 out, then don't |

Why: between the old lengths the stress jumped. With 26 mm flutes, 0.5 deep, it was 660 MPa at 30 out and 1598 at 28.5.

**Run a plan again only if** it stands out more than 31, cuts full width beyond 15 out deeper than 0.1 (beyond 20 at all), or uses flutes over 12.

## Holding a wall within 0.05 or 0.02 mm in one cut (4 mm, short flutes, normal inputs)
Slim neck, flutes 11. Deepest x widest cut with the most metal per minute that is quiet and holds the wall over the whole row, tried every 1 mm. "-": none.

| Out | 7075, 0.05 | 7075, 0.02 | 6061, 0.05 | 6061, 0.02 |
|---|---|---|---|---|
| 10 to 15 | 6 x 0.4 | 6 x 0.1 | 8 x 0.4 | 6 x 0.2 |
| 15 to 20 | 8 x 0.2 | 4 x 0.1 | 6 x 0.4 | 8 x 0.1 |
| 20 to 25 | 8 x 0.1 | 4 x 0.05 | 8 x 0.2 | 8 x 0.05 |
| 25 to 31 | 6 x 0.05 | 0.3 x 0.4 | 8 x 0.1 | 0.5 x 0.4 |
| 31 to 36 | 0.3 x 0.4 | 0.2 x 0.4 | 3 x 0.1 | 0.3 x 0.4 |
| 36 to 45 | - | - | 0.2 x 0.2 | - |

**Finishing pass: leave 0.1, cut it at 2000 mm/min.** What it leaves standing on the wall at most, 7075, **his 12 mm flutes**, after one pass / after a second at the same setting:

| Out | 4 high | 11 high | Sings? |
|---|---|---|---|
| 10 to 15 | 0.013 / 0.004 | 0.026 / 0.011 | no |
| 15 to 20 | 0.016 / 0.007 | 0.031 / 0.015 | no |
| 20 to 25 | 0.021 / 0.009 | 0.040 / 0.021 | no |
| 25 to 31 | 0.033 / 0.012 | 0.052 / 0.030 | first pass no, second yes |

The slim neck is within 0.004 of this, but at 31 out its first pass can sing too. So 0.02 is realistic to 25 mm out and 0.05 to 31. **From 25 mm out don't repeat the same pass: measure the wall, then move the path by what is missing.** The wall is off most where the push is highest and leans, because the tip gives more than the neck.

**4 mm ball, last pass over a slope** (steps 0.15, 0.1 left; hand sum, chatter not checked). Ridges 0.0014. Off by, normal / unlucky: 10 out 0.006 / 0.025; 20 out 0.010 / 0.034; 25 out 0.013 / 0.042; 30 out 0.018 / 0.052; 35 out 0.026 / 0.067; 45 out 0.047 / 0.11 mm.

## 3 mm and 2 mm cutters (7075, normal inputs; unlucky in brackets)
Short flutes only: 8 mm on the 3, 5.5 on the 2, slim neck. Longer flutes not calculated. Same rule as above; in brackets the highest stress.

| Out | 3 mm: side cut 0.15 wide, 1500 mm/min | Unlucky | 3 mm full width | 2 mm: side cut 0.1 wide, 1000 mm/min | Unlucky | 2 mm full width |
|---|---|---|---|---|---|---|
| 10 to 15 | 6 deep (737) | 0.5 | 0.7 (618) | 1.5 deep (740) | 0.1 | no |
| 15 to 20 | 4 (591) | 0.2 | no | 0.5 (725), may sing at 20 | 0 | no |
| 20 to 25 | 3 (553) | 0.1 | no | **don't use** | 0 | no |
| over 25 | **don't use** | 0 | no | **don't use** | 0 | no |

Rule of thumb: 4 mm to 31 out, 3 mm to 25, 2 mm to 20. Finishing with the 3 mm, 0.075 wide: 8 high to 20 out (619), 6 to 25 (719), wall within 0.05 and 0.07. With the 2 mm, 0.05 wide: 3 high to 15 out (751), 0.5 to 20 (766, may sing), wall within 0.04.

## How sure
- **The machine and the edge decide, not the carbide.** One input at a time on its bad side, slim neck, at exactly 30 mm out: metal per minute falls from 4.4 to 1.1 (less rubbing damping), 2.2 or 2.4 (blunter edge) and 3.2 (softer machine). The others change less.
- **His own two proven cuts** (0.2 wide x flute length at 2000; 0.7 full width at 1000) come out fine in the model at 15 mm out. At 20 mm out it says the full-width one sings. If he made it at 20 or more, his mill is better than the normal case and the limits go up.
- The "unlucky" set already forbids those cuts at 15 mm out. So all unknowns bad at once is unlikely: it is a floor, not a forecast.
- An independent second program found the same stiffness and pitch within 3 % and the same quiet depths. That checks the sums, not the inputs.
- Noise is hard to place: a tall cut can be quieter than a low one. Depth limits carry a factor of 2 either way.
- With normal inputs and the planned depths, the cutter stays far from breaking: at most 780 of about 2500 MPa over all rows, the slot and the test cut, with its frequency 10 % off either way.
- **With every input unlucky even a planned cut can break it:** his 12 mm flutes, finishing 4 high in 6061, reach 1920 MPa at 20 out and 2560 at 30. That case also howls. So make the test cut first, wear eye protection, and stop at the first howl.
- **Cutters also break when they recut chips or hit a corner at full width.**

## How to go deep
1. **Short flutes.** They are stiffer. With a slim neck nothing rubs above them.
2. **Rough in steps down, with light side cuts** (0.1 to 0.2 wide), never full width beyond 20 mm out.
3. **Lengthen in stages:** short cutter to 13 deep, then the long one. Every place that a short one reaches is cut with it.
4. **Open the metal first:** a drill in a closed pocket, or enter from an open side. A closed deep slot traps chips.
5. **Slot a bit wider than the cutter:** small loops, 0.1 to 0.2 forward per loop. Seco asks for a slot at least 1.6 cutters wide; 8.4 with a 4 mm is 2.1.
6. **Air on the cut all the time**, a little alcohol or cutting oil. Chips that stay are cut again and break the cutter.
7. **Walls:** take 0.1 in one pass over the height that the flutes cover, then measure and correct. Corners: a path radius larger than the cutter's, or the width of cut jumps.
8. Clean collet, shank in at least 12 mm. Check the run-out: under 0.015 mm at the tip.

## The bow piece's slot
**Yes, a 4 mm cutter with short flutes can make it as drawn, set to 31 out. It is the hardest cut of the part.** The walls only need to miss the short link (0.2 mm free on each side), so 0.05 to 0.1 of error does no harm.

8.4 wide. Times are cutting only, both walls included; 60 % of the programmed speed is `assumed`. Slim neck, flutes 11; the worst over the lengths given.

| Way | Depth | Out | Time, normal | Time, unlucky | Wall | Arms bend at most |
|---|---|---|---|---|---|---|
| **As drawn now: from the rear, square** (12-27, 17:54) | 30.2 | **30.7 to 31.5** | 5 min, layers of 4 (705 MPa) | 5 h, layers of 0.1 | 0.05 | 0.03 |
| Older drawing: from behind, tilted 15 degrees | 27.4 | 28 to 30 | 4 min, layers of 4 (590) | 2 h, layers of 0.1 | 0.05 | 0.02 |
| **From below, square** | 13.9 | 15 to 17 | 3 min, layers of 6 (742) | 18 min, layers of 0.7 | 0.03 | 0.002 |

- **Unlucky, the walls sing in every way,** so no wall figure is given for that case.
- **How, from the rear:** 4 mm short to 13 deep; then the long one, from the open lower side, loops with 0.2 between them, layers of 4 (start with 1). 0.2 left on the walls, then 0.1 passes 8 high.
- **The cutter must have at least 30.5 mm of slim neck**, or a plain 4 mm shank, **flutes of 8 to 12**, and an R1 corner for the round along the slot's floor (his have at most R0.5). The Gühring one stops at 30: too short by a hair, its 6 mm shank would touch the wall. A slot 1 to 2 mm shallower brings it inside.
- **Don't set the slim neck to 32:** the same layers are then over 800 MPa; it needs loops of 0.05.
- **Plain 4 mm shank, 30.7 to 31.5 out, roughing only:** flutes 10 or 12: layers of 4, 4 min (614 and 681 MPa; at 31.5 to 32.5 still 645 and 759). Flutes 16: loops of 0.05, 16 min (750). Flutes 20: layers of 0.5, 31 min (780), and no finishing pass holds. So a long-flute cutter is the wrong one here.
- **From below is the calm way:** half the depth. His own 12 mm flutes do it too: 4 min (614 MPa), 25 if unlucky. It costs one more set-up, and the seat's slope then has to come from somewhere else. **Keep the drawing. Go to the way from below if the test cut sings at 30 out with layers of 1.**
- The arms are 5 mm thick. They are backed by the metal over the slot, so the real bend is less than in the table.

## A test cut that settles it (an hour, one piece of scrap)
Any 7075 or 6061 offcut, about 60 x 40 x 25. The numbers are for 6061 and **his 4 mm with 12 mm flutes**, first 20 mm out, then 30. **Set the stick-out within 1 mm, measured. Eye protection on. Stop at the first howl.** All depths hold from 1 mm shorter to 1 mm longer, with the frequency 10 % off either way.

**Never deeper than this, howl or not:**

| Flutes | Side steps, 20 out | Side steps, 30 out | Finish 0.1, at most | If the scrap is 7075 |
|---|---|---|---|---|
| **8 to 12 (his)** | flute length, to 11 (536 MPa) | 8 (562) | flute length, 8 to 11 high (472) | 6 at 20 out, 4 at 30; finish the same |
| 13 to 16 | 11 (752) | 8 (746) | 11 high (617) | 4 at both; finish 11 high at 20 out, 6 at 30 |
| 17 to 20 | 8 (776) | **don't** | 8 high at 20 out (505) | 4 at 20 out; finish 8 high |
| 21 to 26 | 8 (776) | **don't** | 8 high at 20 out (505) | 4 at 20 out; finish 8 high |

With flutes over 12, skip the full-width step. Over 26: use another cutter.

1. **Push test, 2 minutes, no cutting.** Spindle off. Pull the cutter's tip sideways with a luggage scale at 10 N (1 kg), read the move on a dial gauge.

| Out | Kind | Normal | Unlucky |
|---|---|---|---|
| 20 mm | 0.008 | 0.013 | 0.025 |
| 30 mm | 0.017 | 0.023 | 0.036 |

2. **Side steps.** 0.2 wide, 2000 mm/min, one pass each 0.5, 1, 2, 4, 8 and (20 out only) 11 deep, 20 mm long. How far off the wall should be, exact length / worst within 1 mm:

| Deep | 20 out normal | 20 out unlucky | 30 out normal | 30 out unlucky |
|---|---|---|---|---|
| 0.5 | 0.004 / 0.005 | sings | 0.013 / 0.020 | sings |
| 1 | 0.011 / 0.012 | sings, over 800 MPa | 0.026 / 0.033 | stop before |
| 4 | 0.018 / 0.019 | stop before | 0.034 / 0.039 | stop before |
| 8 | 0.031 / 0.033 | stop before | 0.057 / 0.061 | stop before |
| 11 | 0.040 / 0.042 | stop before | don't | don't |

3. **Full width**, 1000 mm/min, 20 out only: 0.1, then 0.2 deep, not more (0.3 can reach 1020 MPa). Normal: 0.1 quiet, 0.2 may sing (at most 649 MPa).
4. **Finish** 0.1, 11 high, once, 2000 mm/min, only if the side steps were quiet. Wall off by 0.025 at 20 out, 0.046 at 30.

**Measure:** each wall with the 3D probe (or calipers from the back face) at 1 mm under the top, in the middle and 1 mm over the floor; a photo of the wall; a phone recording.

**Read it:** 4 deep quiet at 30 out: use the table as it is. Sings at 1 deep or less at 30 out: a tenth of the depths from 25 out on, and make the slot from below. **Quiet never allows more than the table,** because at some lengths the limit is the cutter's strength, not the noise.

## Sources
Opened and read, except those marked (s) = only seen in a search result, and (h) = read by a helper, not checked again.

| What | Value used (kind to bad) | Where from |
|---|---|---|
| Cutting force 6061 | 820 N/mm2 along, 375 across; edge 9 and 9 N/mm (6 to 23) | [Rubeo and Schmitz](https://mtrc.utk.edu/wp-content/uploads/sites/45/2019/09/mechanistic_force_model_comparison.pdf), [NAMRC paper](https://mtrc.utk.edu/wp-content/uploads/sites/45/2022/10/Feed-rate-scheduling-NAMRC.pdf), [Merdol's thesis](https://collectionscanada.ca/obj/s4/f2/dsk3/BVAU/TC-BVAU-658.pdf) |
| Cutting force 7075 | 900 (796 to 970) along, 250 across; edge 14 and 16 N/mm (7 to 31) | Merdol's thesis; [PCD end mill tests](https://www.mdpi.com/2504-4494/10/12/539) |
| Rubbing damping | 1.4e5 N/m (0.5 to 1.7e5) | NAMRC paper; [Tyler's thesis](https://ninercommons.charlotte.edu/record/421/files/Tyler_uncc_0694D_10765.pdf) |
| Damping of the cutter | 2 % (1 to 3) | about 2 % in [Gomez](https://www.osti.gov/pages/servlets/purl/1649315); range `assumed` |
| Carbide | 585 GPa, 14.5 g/cm3 | [tool length paper](https://mtrc.utk.edu/wp-content/uploads/sites/45/2019/09/tool_length_stability.pdf) |
| Carbide breaks at | 2500 MPa; 800 allowed | 2560 to 4230 MPa (s); the 800 is `assumed`, for fatigue and cheap carbide |
| Fluted part bends like a rod of | 0.76 D (0.70 to 0.80) | [Mitsubishi](https://www.mmc-carbide.com/permanent/courses/70/cutting-edge-classification.html): 0.7 to 0.8 |
| Core of 4 mm cutters | 0.55 D | **not found, `assumed`** |
| Mill, sideways | 1500 N/mm (600 to 4000) | **his is `assumed`.** Others measured: [LongMill](https://sienci.com/wp-content/uploads/2022/09/Stiffness-Rating-with-Commentary.pdf) about 130 to 180 at 10 N, [home-made ball-screw gantry](https://www.mycncuk.com/threads/7155-stiffness-measurements-cnc-mk3) 1000 to 1250, [Nomad](https://community.carbide3d.com/t/nomad-with-deep-doc-shallow-woc/26038) about 500 (h) |
| Collet tilt | 4e6 N mm/rad (2e6 to 1e7) | `assumed` |
| Run-out | 0.015 mm | `assumed` |

**4 mm cutters really sold**
| | Flutes | Slim neck to | Total | Shank |
|---|---|---|---|---|
| [Gühring 8242/8243](https://guehring.com/wp-content/downloads/EN/Milling/GUE_Prospekt-Alu-Fraeser_EN.pdf), 3 flutes, neck 3.8 | 11 | 18, 26 or 30 | 57, 65, 75 | 6 |
| [RobbJack MTL-303-04](https://robbjack.com/tools/MTL-303-04) | 26 | none | 75 | 4 |
| [HMN ALC-3F](https://www.hmntool.com/carbide-end-milll-with-dlc-coating-for-aluminum.html) | 16 or 20 | none | 75, 100 | 4 |
| Garant 202247, neck 3.7 (s) | 6.5 | 24 | 80 | 6 |

Gühring also has 3 mm (neck to 15 or 27) and 2 mm (to 10).

**What makers advise.** [Datron](https://shop.datron.com/wp-content/uploads/2020/03/DATRON-High-Speed-Cutting-Guide.pdf), 4 mm single flute, 20 mm flutes: side cut 19 deep x 0.20 wide at 1520 mm/min, slot 0.40 deep. [Harvey](https://ecomm.productivity.com/customer/docs/skudocs/HAT2_Speeds_Feeds_795322.pdf), 8 diameters of reach: side 0.4 D wide x 0.5 to 1 D deep, finish 0.1 D, slot 0.4 D; at 10 and 15 diameters about 0.3 and 0.24 D in the slot, finish 0.07 and 0.05 D (h). Both are for stiff machines. The model's side cuts agree with them. Its slots are more careful.

**Hobby machines:** no report found of a 3 or 4 mm cutter clearly past 20 mm out, and nobody published a wall error (h). That is why the test cut matters.

## Files
**`range.json`: use this one.** All tables above: `rows` (planned depth, limit, highest stress), finishing, and the ladder of depths at each stick-out. Made by `range_table.py`. `slot.json`: slot and test cut, by `slot_and_test.py` with the same method. `reach.json` (every width and depth, three input sets, 4, 3 and 2 mm) and `guide.json` are exact lengths 5 mm apart: **don't plan from them, the stress can jump in between.** Made by `reach.py` and `guide_table.py`. All use `chatter_sim.py`; `measure_slot.py` reads the slot from the solid. Tools worth buying: `TOOLS.md`.
