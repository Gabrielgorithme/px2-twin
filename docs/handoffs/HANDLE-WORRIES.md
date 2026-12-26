# HANDLE-WORRIES: eleven things to fix in the folding handle, eight to try on the mock-up, the rest let go

## Result (session 1, 2026-12-26)
Status: ready.
- The page: `docs/handles/fold/worries/README.md`; same text at `C:/PX2work/run2_state/HANDLE_WORRIES.md` for HANDLE-DESIGN-6.
- Three things the HANDLE-DESIGN-5 page has wrong, read from its own shapes: the long links do **not** keep the short link's pins in (folded they cover 0 % and 2 % of them); "ream ears, bones and links in one stack" can't be done, their hole spacings differ; the outer wood has no screw through it, so it is glue only, which the page never says.
- Heaviest fixes: the joint can be opened again (threaded dowels, medium glue), pins glued in, metal spacers instead of wood under the clamp screws, thumb pad flush, red paint for "not locked".
- Nothing redrawn or solved again: each fix's strength is for HANDLE-DESIGN-6 to check, no. 6 (2 mm rounds on the cam) above all.
- The spec allowed 3 subagents, the standing rule one: none used. The three angles were worked through in turn by one session, so they are not independent lists.
- Auditor first: `check_numbers.py`, `numbers.json`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Pins A0 / A covered by the long links, folded | 0 / 2 % | 100 % claimed | - | geometry | numbers.json |
| Core's yearly movement, 8.3 mm maple, 6 points of moisture | 0.09 to 0.18 mm | 0.1 mm gap | none | hand calc., moisture assumed | numbers.json |
| Thumb pad past the grip / past the link | 2.2 / 2.6 mm | 0 | - | geometry | numbers.json |
| Pad from home while in the bad band | 9.0 to 11.1 of 13.4 mm | visible | - | simulated, flat | numbers.json |
| Cam inside a large hand's space | 8.4 mm deep, 112 mm2 | none set | - | geometry | numbers.json |
| Closing torque down, friction 0.15 / 0.3 | 0.34 / 0.26 N m | 0.31 worst, 0.11 level | short at the worst angle, dry | simulated, springs assumed | numbers.json |
| Same, one spring gone | 0.20 / 0.15 N m | 0.11 level | 0.04 | simulated, springs assumed | numbers.json |
| Key face moved by 0.03 mm in every size, folded | 0.09 mm | about 0.1 of spare travel | about none | hand calc. | numbers.json |
| Key tip worn after 5000 shots, dry / greased | 0.4 / 0.004 mm | - | - | hand calc., wear rates assumed, no source found | numbers.json |
| Drop from 1 m on the grip end | 2.3 to 4.4 kN | 400 N design knock | far over | hand calc., give assumed | numbers.json |
| Shot on key and lever | 8.6 N | 17 N of springs | 2 | hand calc., 3 x 204 m/s2 from the catalogue card | numbers.json |

Sources: maple shrinks 4.8 / 9.9 % green to dry ([Oklahoma State](https://extension.okstate.edu/fact-sheets/dimensional-changes-in-wood)); 8x28 dowel with M5 thread is a stock size ([Ganter, DIN 7979](https://www.ganternorm.com/en/products/3.2-Mounting-Positioning-Leveling-with-Retaining-Cables-Screws-Clamping-and-Supporting-Elements/Positioning-elements-Clamping-pads/DIN-7979-Dowel-Pins-Steel-with-Internal-Thread)).

## Decisions
- 12-26 Decided: no subagents; alternative three; why: the standing rule allows one, for searches only, and the list is a judgement.
- 12-26 Decided: glued pins that pull out by their own thread; alternative a screwed-on right link; why: screw heads would add about 3 mm of width.
- 12-26 Decided: spacers for the core; alternative bosses milled on the bones; why: thicker plate and more milling for the same result.
- 12-26 Decided: a drop is accepted with an inspection rule; why: 2 to 4 kN can't be carried at this size.
- 12-26 Decided: stronger springs go to the mock-up, not to "fix"; why: held level they close with margin, and the thumb would pay.

## Next steps
None here. HANDLE-DESIGN-6 answers each "fix" in one line and carries the mock-up list on.
