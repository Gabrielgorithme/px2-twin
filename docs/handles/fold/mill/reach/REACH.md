# How deep his small cutters can go in aluminium

**Final, 12-27, 18:18; long flutes corrected at 20:20.** It replaces the provisional table of 16:56; what changed is below. Everything is `simulated` from sourced inputs, except what is marked `assumed`. Nothing here is measured on his mill. The least known input is how stiff it is.

"Out" = how far the cutter stands out of the collet: the depth plus about 2 mm. 24 000 rpm, 3 flutes, climb cuts, 7075 unless said.

## The table to use: 4 mm cutter
**For short flutes, 8 to 12 mm** (calculated with 11 and a slim neck). Longer flutes: next table. Side cuts 0.2 mm wide at 2000 mm/min. "Limit" = the deepest cut the model still allows with normal inputs (cutter under 800 MPa, wall within 0.15 mm). "Unlucky" = every unknown on its bad side at once.

| Out | Verdict | Plan with | Metal | Wall after that cut | Limit | Unlucky | Full width |
|---|---|---|---|---|---|---|---|
| 10 to 15 mm | comfortable | flute length, 8 to 11 deep | 3 to 4 cm3/min | 0.05 off | 11 | 4 | 0.7 |
| 20 mm | comfortable | 6 deep | 2.4 | 0.04 | 11 | 0.3 to 1 | 0.1 |
| 25 mm | fine | 6 deep | 2.4 | 0.06 | 11 | 0.3 to 0.5 | 0.1 |
| 30 mm | fine, listen to it | 4 deep | 1.6 | 0.06 | 8 quiet, 11 noisy | 0.1 to 0.3 | no |
| 35 mm | slow | 0.7 deep | 0.3 | 0.05 | 1 | 0.3 | no |
| 40 to 45 mm | finishing and small bits only | 0.5 deep | 0.2 | 0.08 | 0.5 to 0.7 | 0 to 0.1 | no |

- **6061** goes a little deeper: at 30 mm out 11 deep is quiet, at 35 mm out 8 deep; from 40 on it is the same.
- **Plain 4 mm shank and short flutes** (8 to 12): same depths, but the shank rubs a little on the wall above the flutes.
- **Don't slow the feed on a long cutter. Take less width.** Under about 0.02 mm per tooth (1500 mm/min) the edge rubs more than it cuts, and it starts to sing. At 30 mm out a 0.1 mm finishing cut sings at 1000 mm/min and is quiet at 2000.

### Long flutes (over 12 mm): shallower, because the cutter itself is overstressed
Flutes are only about half as thick at the core, so a long fluted part bends hard at its root. Measure the flutes first. 7075, plain 4 mm shank, normal inputs. In brackets the stress; 800 MPa is allowed.

| Out | Flutes 13 to 16 | 17 to 20 | 21 to 26 |
|---|---|---|---|
| **Side cut 0.2 wide, plan with** | | | |
| 10 to 15 mm | flute length, to 11 (759) | same | same |
| 20 mm | 4 deep (573) | 4 (651) | 4 (651) |
| 25 mm | 4 (523) | 4 (662) | **1** (738) |
| 30 mm | 4 (594) | 4 (742) | **0.5** (660) |
| 35 mm | 0.7 (444) | 0.7 (458) | 0.5 (514) |
| 40 to 45 mm | 0.5 (505) | 0.5 (645) | 0.1 (533) |
| **Finishing 0.1 wide, highest band** | | | |
| 20 mm | 11 (under 713) | 8 (684) | 8 (684) |
| 25 mm | 11 (under 742) | 8 (766) | 4 (706) |
| 30 mm | 11 (746) | 8 (788) | 1.5 (602) |

- **There is little room above these depths, and no howl warns of it:** at 20 out with 20 to 26 mm flutes, 6 deep is quiet and already 964 MPa; at 30 out with 26, 0.7 deep is 807.
- Full width: 0.7 to 15 mm out, 0.1 at 20, not beyond. Flutes over 26 mm: not calculated, don't use them past 15 out.
- 6061 with the same depths is always lower.
- The earlier advice "count 5 mm less reach" was wrong: it gave up to 964 MPa.

### What changed against the provisional table
| | Provisional | Final |
|---|---|---|
| 20 mm out, side | 4 to 6 deep | 6 (limit 11) |
| 25 mm out, side | 2 | 6 |
| 30 mm out, side | 2 | 4 (limit 8) |
| 35 mm out, side | under 1 | 0.7 |
| 40 mm and more, side | finishing only | the same, 0.5 at most |
| **20 mm out, full width** | 0.1 to 0.3 | **0.1; 0.2 already sings** |
| 25 mm out, full width | avoid | 0.1, better avoided |
| up to 15 mm, full width | 0.7 to 1 | 0.7 (limit 1.5; his own proven value) |
| **Finishing feed** | not said | **2000 mm/min, not 1000** |

**Run a plan again only if** it cuts full width at 20 mm out deeper than 0.1, or finishes walls slowly at 25 mm out or more. Everything else only gets faster.

## Holding a wall within 0.05 or 0.02 mm in one cut (4 mm, short flutes, normal inputs)
Deepest x widest cut with the most metal per minute.

| Out | 7075, 0.05 | 7075, 0.02 | 6061, 0.05 | 6061, 0.02 |
|---|---|---|---|---|
| 10 | 8 x 0.4 | 3 x 0.4 | 8 x 0.4 | 4 x 0.4 |
| 15 | 6 x 0.4 | 3 x 0.2 | 8 x 0.4 | 3 x 0.4 |
| 20 | 4 x 0.4 | 4 x 0.1 | 6 x 0.4 | 4 x 0.2 |
| 25 | 4 x 0.2 | 0.7 x 0.4 | 4 x 0.4 | 4 x 0.1 |
| 30 | 4 x 0.1 | 0.5 x 0.4 | 4 x 0.2 | 0.7 x 0.4 |
| 35 | 0.5 x 0.4 | 0.3 x 0.4 | 3 x 0.2 | 3 x 0.05 |
| 40 | 0.1 x 0.4 | 0.3 x 0.05 | 2 x 0.05 | 0.2 x 0.1 |
| 45 | 0.5 x 0.2 | 0.1 x 0.4 | 0.7 x 0.2 | 0.1 x 0.4 |

**Finishing pass: leave 0.1, cut it at 2000 mm/min.** What it leaves standing on the wall, 7075, short flutes, after one pass / after a second at the same setting:

| Out | 4 high | 11 high | Sings? |
|---|---|---|---|
| 15 | 0.013 / 0.004 | 0.026 / 0.011 | no |
| 20 | 0.016 / 0.007 | 0.032 / 0.016 | no |
| 25 | 0.023 / 0.009 | 0.042 / 0.023 | no |
| 30 | 0.034 / - | 0.052 / - | first pass no, second yes |
| 35 and more | - | - | yes, 0.04 to 0.17 of waves |

So 0.02 is realistic to 25 mm out and 0.05 to 30. A pass's third repeat is not worth quoting under 0.005 to 0.015. **At 30 mm out don't repeat the same pass: measure the wall, then move the path by what is missing.** The wall is off most where the push is highest and leans, because the tip gives more than the neck.

**4 mm ball, last pass over a slope** (steps 0.15, 0.1 left; hand sum, chatter not checked). Ridges 0.0014. Off by, normal / unlucky: 10 out 0.006 / 0.025; 20 out 0.010 / 0.034; 25 out 0.013 / 0.042; 30 out 0.018 / 0.052; 35 out 0.026 / 0.067; 45 out 0.047 / 0.11 mm.

## 3 mm and 2 mm cutters (7075, normal inputs; unlucky in brackets)
Short flutes only: 8 mm on the 3, 5.5 on the 2, slim neck. Longer flutes not calculated.

| Out | 3 mm: side cut 0.15 wide, 1500 mm/min | 3 mm full width | 2 mm: side cut 0.1 wide, 1000 mm/min | 2 mm full width |
|---|---|---|---|---|
| 10 | 8 deep (3) | 1 | 2 deep (0.3) | 0.3 |
| 15 | 8 (0.3) | 0.7 | 2 (0.1) | 0.1 |
| 20 | 6 (0.1 to 0.5) | no | 2 (0 to 0.2) | no |
| 25 | 4 (0.1 to 0.3) | no | 0.3 (0) | no |
| 30 | 0.7 (0) | no | 0.1 (0) | no |
| 35 and more | not reasonable | no | not reasonable | no |

Rule of thumb: 4 mm to 30 out, 3 mm to 25, 2 mm to 20. Finishing 0.1 with the 3 mm: 0.02 off at 20 out, 0.04 at 25. With the 2 mm: 0.03 at 15 out, 0.05 at 20.

## How sure
- **The machine and the edge decide, not the carbide.** One input at a time on its bad side, 30 mm out: metal per minute falls from 4.4 to 1.1 (less rubbing damping), 2.2 or 2.4 (blunter edge) and 3.2 (softer machine). The others change less.
- **His own two proven cuts** (0.2 wide x flute length at 2000; 0.7 full width at 1000) come out fine in the model at 15 mm out. At 20 mm out it says the full-width one sings. If he made it at 20 or more, his mill is better than the normal case and the limits go up.
- The "unlucky" set already forbids those cuts at 15 mm out. So all unknowns bad at once is unlikely: it is a floor, not a forecast.
- An independent second program found the same stiffness and pitch within 3 % and the same quiet depths. That checks the sums, not the inputs.
- Noise is hard to place: a tall cut can be quieter than a low one. Depth limits carry a factor of 2 either way.
- With normal inputs and the depths of the two tables, the cutter stays far from breaking (highest 788 of about 2500 MPa). With every input unlucky it can pass 800 even in a planned cut: 1520 for a short cutter, 20 out, finishing 11 high in 6061. **Long cutters break when they sing, recut chips or hit a corner at full width.**

## How to go deep
1. **Slim-neck cutter** with short flutes. Shorter flutes are stiffer, and nothing rubs above them.
2. **Rough in steps down, with light side cuts** (0.1 to 0.2 wide), never full width under 20 mm out.
3. **Lengthen in stages:** short cutter to 13 deep, then the long one. Every place that a short one reaches is cut with it.
4. **Open the metal first:** a drill in a closed pocket, or enter from an open side. A closed deep slot traps chips.
5. **Slot a bit wider than the cutter:** small loops, 0.1 to 0.2 forward per loop. Seco asks for a slot at least 1.6 cutters wide; 8.4 with a 4 mm is 2.1.
6. **Air on the cut all the time**, a little alcohol or cutting oil. Chips that stay are cut again and break the cutter.
7. **Walls:** take 0.1 in one pass over the height that the flutes cover, then measure and correct. Corners: a path radius larger than the cutter's, or the width of cut jumps.
8. Clean collet, shank in at least 12 mm. Check the run-out: under 0.015 mm at the tip.

## The bow piece's slot
**Yes, a 4 mm cutter with short flutes can make it as drawn, with a slim neck. It is the hardest cut of the part.** The walls only need to miss the short link (0.2 mm free on each side), so 0.05 to 0.1 of error does no harm.

8.4 wide. Times are cutting only, both walls included; 60 % of the programmed speed is `assumed`.

| Way | Depth | Out | Time, normal | Time, unlucky | Wall | Arms bend at most |
|---|---|---|---|---|---|---|
| **As drawn now: from the rear, square** (12-27, 17:54) | 30.2 | 32 | 5 min, layers of 4 | 80 min, layers of 0.2 | 0.05 | 0.03 |
| Older drawing: from behind, tilted 15 degrees | 27.4 | 30 | 4 min | 70 min | 0.05 | 0.02 |
| **From below, square** | 13.9 | 16 | 3 min | 8 min | 0.02 to 0.03 | 0.002 |

- **How, from the rear:** 4 mm short to 13 deep; then the long one, from the open lower side, loops with 0.2 between them, layers of 4 (start with 1). 0.2 left on the walls, then 0.1 passes 8 high.
- **The cutter must have at least 30.5 mm of slim neck**, or a plain 4 mm shank, **flutes of 8 to 12**, and an R1 corner for the round along the slot's floor. The Gühring one stops at 30: too short by a hair, its 6 mm shank would touch the wall. A slot 1 to 2 mm shallower brings it inside.
- **Plain 4 mm shank, 32 out, roughing only:** flutes 11: layers of 4, 4 min (550 MPa). Flutes 16: the same, but at 787 MPa, no room left. Flutes 20 or 26: loops with half the step or less (0.05), layers of 4 or 3, 16 to 22 min (732 and 655 MPa). So a long-flute cutter is the wrong one here.
- **From below is the calm way:** half the depth and nothing to fear even if unlucky. It costs one more set-up, and the seat's slope then has to come from somewhere else. **Keep the drawing. Go to the way from below if the test cut sings at 30 out with layers of 1.**
- The arms are 5 mm thick. They are backed by the metal over the slot, so the real bend is less than in the table.

## A test cut that settles it (an hour, one piece of scrap)
Any 7075 or 6061 offcut, about 60 x 40 x 25. The numbers below are for 6061 and **a 4 mm cutter with short flutes (8 to 12 mm)**, first 20 mm out, then 30. **Stop at the first howl.**

**Measure the flutes first. If they are longer than 12, stop at these depths, howl or not:** deeper is over 800 MPa in the cutter.

| Flutes | Side steps, 20 out | Side steps, 30 out | Finish 0.1, at most | If the scrap is 7075 |
|---|---|---|---|---|
| 13 to 16 | 11 (751 MPa) | 8 (676) | 11 high | 4 at both |
| 17 to 20 | 8 (728) | 4 (542) | 11 high | 4 at both; finish 8 high |
| 21 to 26 | 8 (728) | **1** (655) | 11 high at 20 out, 8 at 30 | 4 at 20 out, **0.5** at 30; finish 8 and 1.5 high |

With flutes over 12, skip the full-width step. Over 26: use another cutter.

1. **Push test, 2 minutes, no cutting.** Spindle off. Pull the cutter's tip sideways with a luggage scale at 10 N (1 kg), read the move on a dial gauge.

| Out | Kind | Normal | Unlucky |
|---|---|---|---|
| 20 mm | 0.008 | 0.013 | 0.025 |
| 30 mm | 0.019 | 0.025 | 0.038 |

2. **Side steps.** 0.2 wide, 2000 mm/min, one pass each 0.5, 1, 2, 4, 8 and 11 deep, 20 mm long. How far off the wall should be:

| Deep | 20 out normal | 20 out unlucky | 30 out normal | 30 out unlucky |
|---|---|---|---|---|
| 1 | 0.011 | sings a little | 0.031 | sings |
| 4 | 0.018 | sings | 0.038 | sings |
| 11 | 0.041 | 0.17 | 0.079 | sings |

3. **Full width**, 1000 mm/min: 0.2, 0.4, 0.7 deep. Normal at 20 out: 0.2 quiet, 0.4 sings. Kind: all quiet. At 30 out even the kind case sings at 0.2: skip it.
4. **Finish** 0.1, 11 high, once, 2000 mm/min. Should leave 0.022 at 20 out, 0.038 at 30.

**Measure:** each wall with the 3D probe (or calipers from the back face) at 1 mm under the top, in the middle and 1 mm over the floor; a photo of the wall; a phone recording.

**Read it:** 4 deep quiet at 30 out: use the table as it is. All quiet including 0.7 full width at 20 out, with short flutes: use twice the depths, up to the flutes' length. Sings at 1 deep at 30 out: a tenth of the depths from 25 out on, and make the slot from below.

**Long flutes read differently.** The push test at 10 N gives, with 26 mm flutes, 0.017 at 20 out and 0.037 at 30 (normal). Walls (normal): 4 deep at 20 out 0.023, 1 deep at 30 out 0.040. Quiet only means that the long-flute table holds. It never allows more, because the limit there is the cutter's strength, not the noise.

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
`reach.json`: every width and depth, three input sets, 4, 3 and 2 mm, 10 to 45 out. `guide.json`: the first two tables (long flutes: keys ending in "flutes 11", 16, 20, 26). `reach.json` has the 26 mm flutes too, as "long". `slot.json`: slot and test cut. Made by `reach.py`, `guide_table.py`, `slot_and_test.py`, with `chatter_sim.py`; `measure_slot.py` reads the slot from the solid. Tools worth buying: `TOOLS.md`.
