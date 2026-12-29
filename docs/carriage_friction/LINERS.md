# Carriage liners: tape on the two outer plates only, and cut the spacer last (2026-12-29)

**Decision for Gabriel:** replace the four loose 0.5 mm W300 liners by **thin sliding tape on the inside of the two outer plates**, leave the two inner plates bare, draw the carriage spacer **8.00** instead of 7.80, and cut the real spacer to the measured body for **0.15 mm of side play**.

**Problems first**
- **The four liners can't be made to fit by changing one size.** igus' 0.5 mm film is ±0.1 thick, and two of them share one lane with 0.10 of room. With parts at ±0.05, about 6 builds in 10 jam, with the spacer at 7.80 or at 7.70, and about 5 in 10 even with a fitted spacer (calculated, random sizes inside the tolerances).
- **I found no 0.5 mm W300 sheet, film or tape for sale.** W300 is his choice (12-04), so another material needs his yes.
- **The tape I'd buy (igus A160, 0.31 with its glue) shows no price**, and igus says its glue gets weaker with time. Its limit is 15 MPa; study A found 12 at the liner's top edge, on 0.5 mm W300. Not solved for this tape.

## 1. How they are held now
- **Not decided anywhere**: no glue, tape or screw in the lock, change logs, bench sheet or shopping list. Recorded: W300; cut at the rear so they stop at the spacer plate (CAD-TOUCH); no holes in the outer plates or liner (told to him with the bolt guide, 12-26). I found no decision behind the 0.10 play.
- **Stops, from the 12-27 mesh:** rear edge touches `SliderBody_MidPlate2`, front edge is 0.20 from `FrontSpacer`. **Nothing fixed stops them up or down**, only the moving carriage pins in the slots (about 0.6 mm loose). The drawing also has a separate 10 mm² chip at the front that nothing holds.
- **Loose, no glue: no.** Besides the above, W300 grows more than aluminium: the 0.20 is used up about 16 °C above assembly (189 mm, 9 against 2.4 x 10⁻⁵, damp not counted). Then the sheet bows into a lane with 0.10 to spare.

## 2. What can be bought (pages read 12-29; friction on aluminium: given by none)
| Product | Total thickness | Price | Verdict |
|---|---|---|---|
| **[igus A160 tape, A160-T-001-0100-G](https://www.igus.eu/product/241)**, 100 wide | **0.31** (glue 0.21); tolerance not given; the page's text still says 0.5 to 1 | not shown; ships from 24 h | **First choice.** 0.09 to 0.19 on steel |
| [PTFE glass cloth, self-adhesive](https://shop.ptfe-akzent.de/produkt/ptfe-glasgewebefolie-1000-mm-selbstklebend/), 1000 x 100 mm | 0.25; glue included or not: not said | from 2.50 € + shipping, price of the 0.25 not shown | **Fallback.** Closed until 4 January. igus says such cloth wears up to 10 times faster than its tapes |
| [Janus GB423, UHMW-PE](https://ribgmbh.de/janus-gb423-gleitklebeband/), 33 m | 0.30 | from 31.65 € + VAT, + 13.50 € shipping | Works, dear |
| [3M 5423, UHMW-PE](https://www.3market.de/3m-uhmw-polyethylen-gleitklebeband-5423-transparent-16-5-m-dicke-0-28-mm/), 16.5 m | 0.28 | 109.31 € (19 mm wide) | Too dear |
| [igus W160](https://eriks.com/de/de/mp/igus/gleitfolie-tribo-tape-iglidur-w160-pr1725877867427960), 50 wide | [0.5 ±0.1; with glue 0.71 ±0.121](https://igus.com.co/wp-content/uploads/2020/05/Tribo_tape_iglidur.pdf) | 7.72 / 12.95 €/m + VAT | Too thick: tooth to nut falls to 0.29 |
| [Movet UHMW-PE](https://www.movet.eu/en/conveyor-wear-strips/movet-fix-adhesive-wear-strips/14463/movet-sliding-strip-uhmw-natural-fda-20-x-0.5-mm-16-5-m.-1roll), 20 wide, 16.5 m | 0.5 +0.2 | 91.20 € + VAT | No |

Refused or failed: RS, 3M, eBay, Conrad, APSOparts. AliExpress: my searches gave no listing, so no price. POM or PETP at 0.5 mm: no priced page found. A knife cuts every tape above.

## 3. Thickness stack (parts ±0.05)
| Option | Side play, worst cases |
|---|---|
| Drawn: 7.80, four at 0.5 ±0.1 | -0.58 to 0.38 |
| Spacer 7.70, same liners | -0.49 to 0.39 |
| Spacer cut last, same liners | -0.64 to 0.25: the lane itself is too tight |
| Two tapes 0.31, spacer 8.00, **not** fitted | about -0.3 to 0.7 |
| **Two tapes, spacer cut last** | **0.05 to 0.25** (0.15 ±0.10 for measuring, cutting and flatness, assumed) |

Why two are enough: linked, the carriage meets the outer tape after about 0.1 mm either way, while the bare inner plates are 0.70 away. Tape on all four faces also works, but adds nothing.

| Gap per side | Now | Spacer 8.00 |
|---|---|---|
| Tooth to nut / plate to bolt guide | 0.575 / 0.50 | **0.675 / 0.60** |
| Carriage plate to inner plate, bare metal | 0.10 to the liner | 0.70 |
| Tooth to the side of its folding groove | 0.30 | **0.20**, the smallest |
| Closer bushing's overlap on the nut | 0.81 | 0.71, **to check** |

**Spacer screw: the spacer's width does not enter its margin.** The string seat moves out 0.10, so 1.08 stays about 1.07. Thread in the plate 4.7 to 4.5 mm. **Cheap gain:** move the spacer's rear edge back 0.5 mm, only above z_C 23.1 and inside the heads' outline: **1.08 to about 1.31** (CAR-W's hand formula). By my rough check the nut gap is unchanged; the hold arm and the fold need a check in the CAD. More torque is no way out: 0.60 N·m passes the 250 MPa limit under the screw head.

## 4. What to draw
| Part | Feature | Old | New |
|---|---|---|---|
| `SliderSpacer` | `Boss-Extrude1` depth | 7.80 | **8.00** |
| `SliderSpacer` (optional) | rear edge above z_C 23.1 | as is | 0.5 further back |
| `PlateSliderV3`, `_M` | position only, shape and 1.90 untouched | lane at 8.10 to 10.00 from the middle | 8.20 to 10.10 |
| `IgliCoating` | thickness (dimension name not in the logs) | 0.50, W300 | **0.31, A160**; front chip removed; slots 0.5 wider all round so no pin catches the edge |
| `IgliCoating-5`, `-7` (inner) | in the assembly | present | removed |
| `IgliCoating-1`, `-6` (outer) | in the assembly | -6 hidden | both shown, on the outer plates |

**What follows**
- **Twin:** `plate_y_band` (8.1, 10.0) to (8.2, 10.1) in `core/schema.py`, and the same faces in `rear_stop_study.py`; `sliders_edge_y_B` 5.9 to 6.0 in `p2_sized.json`.
- **Checks:** `_read_liners` in `core/drift.py` and `tests/test_drift.py` expect two liners per side; `data/cad_sim_deps.json`. Re-run `spacer_joint.py`, the stow sweep and nut closing.
- **Papers:** `MACHINING_NOTES.md` (liner section), bench sheet steps 9 and 11.
- **Shopping list, new line:** "Sliding tape, igus A160-T-001-0100-G, 100 mm wide, 0.31 with glue, 1 m; two pieces of 189 x 34, rest spare; price to ask".

**Bench step that sets the play** (before step 9: the spacer screw can't be reached once the outer plates are on)
1. Degrease the outer plates, stick the tape, cut the slots out. Measure each plate **over its tape**, and each carriage plate at its full width (6.10).
2. Bolt the body together without the carriage. Measure across the outer plates close to the front spacer and close to the rear spacer plate. Not in the middle: the calipers bend the plate there. Keep the smaller reading.
3. **Spacer = that width - both taped plates - both carriage plates - 0.15** (drawn: 25.00 - 4.62 - 12.20 - 0.15 = 8.03).
4. After step 11, push the carriage to one side; feeler on the other side, from the top, at the front, middle and rear: **0.10 goes in, 0.25 does not**. Too tight: take the difference off the spacer.
5. After 50 cockings, look at the tape's front and top edges, where the carriage folds over them.

*Sources: 12-27 mesh for sizes; `carriage_friction/A`; CAR-W and TWIN-FIX3 for the joint. Nothing here is measured on parts, and nothing was changed in the CAD or the repo.*
