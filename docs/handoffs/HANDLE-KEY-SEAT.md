# HANDLE-KEY-SEAT: folded, the key seats and is strong enough once filed to 0.05 mm; handle down, the hook's lip still needs a shape that forgives where it lands

## Result (session 2, 2026-12-29)
Status: continue: folded is closed, the lip's shape is not. Stresses simulated, 400 N knock at the toe (assumed), yield 460 MPa, no friction.
- **Springs: yes.** They push the key the extra 0.67 mm with 9 to 17 times the drag (hand calc.; springs, friction, masses assumed).
- **Folded, 0.05 mm left/right error, with his saved key: links u 0.60, key 0.56, halves 0.52.** The loose side's slot still touches, but takes only about a tenth. At 0.10 mm it takes nothing.
- **Folded cure, a fitting step:** blue, file the marked flank until a 0.05 feeler no longer goes in, better until both sides mark. No part changes.
- **Corrected from session 1:** (1) "both sides carry, 843 / 242 N at 0.10" was the links' split, not the slots'. (2) Key u 0.96 at 0.20 mm sat on a sharp step the simulated key had; his key has R1.0 there.
- **Down: the hook's lip as drawn is over yield even with no error, u 1.09.** The shape is the main cause.
- **Barrel (R60 along, R100 across, highest 1.6 mm behind the front end): u 0.78, but 1.03 with the high point 0.5 mm nearer the front.** Not final: do not draw it.
- Simpler shapes miss 0.85: R60 along only 0.91, with the long edges round too 0.89.
- Auditor first: `seat.json` rows `foldedK_left_5_spot`, `down_left_0`, `downBb11_left_5`; `flanks.json`.

## Numbers
All rows from `docs/fe/handle_key_seat/seat.json` unless named. Limit 460 MPa, target u 0.85. "One density" = one mesh.
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Springs at 0.67 mm past drawn, against drag | 16.0 N against 0.9 to 1.7 | push > drag | 9 to 17 times | hand calc., inputs assumed | `docs/handles/key_seat/push.json` |
| Same at 1.0 mm past; down, 0.08 past | 15.5 N; 16.9 N | same | 9 to 17 times | same | same |
| **Folded, 0.05 mm, his key: link / key / half** | **274 / 255 / 239 MPa** | 460 | **0.60 / 0.56 / 0.52** | simulated, one density (0.15 mm) | `foldedK_left_5_spot` |
| Loose slot's share, error 0 / 0.05 / 0.10 mm | about half / a tenth / 0 | - | - | simulated; pressure summed roughly, shares only | `flanks.json` |
| Folded, 0.10 mm, plan's key: link / half | 283 / 246 MPa | 460 | 0.62 / 0.53 | one density | `folded_left_10_spot` |
| Folded, 0.20 mm, plan's key: link / half; key away from its step | 347 / 280; 366 MPa | 460 | 0.75 / 0.61; 0.80 | not converged | `folded_left_20_spot` |
| Down, drawn lip, no error: lip / key / half | 502 / 353 / 350 MPa | 460 | 1.09 / 0.77 / 0.76 | one density, lip not converged | `down_left_0` |
| Down, drawn lip, 0.02 mm: lip | 560 | 460 | 1.22 | same | `down_left_2` |
| Down, drawn lip, 0.05 mm: lip | 619 | 460 | 1.35 | same, first version of the script | `down_left_5` |
| Lip R60 along only, 0.05: lip / key | 418 / 359 | 460 | 0.91 / 0.78 | one density | `downA_left_5` |
| Same, long edges R1.0 too | 410 / 354 | 460 | 0.89 / 0.77 | one density | `downA60b16e10_left_5` |
| Lip edges R1.0 only; crowned across R100 only | 602; 603 | 460 | 1.31; 1.31 | one density | `downR_left_5`, `downC_left_5` |
| Barrel, 0.05: lip / key / half | 359 / 352 / 331 | 460 | 0.78 / 0.76 / 0.72 | one density | `downB_left_5` |
| Barrel, 0.10, finer mesh at the lip | 352 / 342 / 331 | 460 | 0.77 / 0.74 / 0.72 | one density | `downB_left_10_spot` |
| **Barrel, 0.05, high point at 1.1 instead of 1.6: lip / key** | **474 / 350** | 460 | **1.03 / 0.76** | one density | `downBb11_left_5` |
| Drawn lip in one hard knock: plastic strain, no error / 0.05 mm | about 0.1 % / 0.5 % | - | flat mark, microns deep | hand estimate (Neuber), no plastic solve | here |

**Does the mark grow?** Hand estimate: no, at the same load. The elastic stress (619 MPa) is under twice yield, so later knocks stay elastic.

**The key's step:** at (-315.3, 5.0, -39.4) the plan's key read 347, then 448 MPa with elements of 0.15, then 0.09 mm (`folded_left_5_spot`, `_spot2`): a sharp inside corner. His key has an R1.0 there and the peak is gone.

**What the model leaves out:** play in the pins, slip between the halves at their screws, the right side as the tight one. The down cases still use the plan's key; the step is at the first bar, which the down model cuts off because it carries nothing there. In `folded_left_20` the pressure on the loose side is one bad spot (`flanks.json` shows an impossible -3400 N); that half reads 0.36.

## Decisions
- 12-29 Decided: folded, fit by blue and file, no change of shape; alternatives both slots cut in one clamping (does not remove all the differences), a rounded flank (not tried); why: ten minutes, no new part.
- 12-29 Decided: 0.05 mm feeler as the bench limit, marks on both sides as the aim; alternative 0.10; why: at 0.10 one slot is bare.
- 12-29 Decided: blue before filing the short link's flat; why: 0.05 mm off a flank costs 0.7 mm of the key's 1 mm.
- 12-29 Decided: his saved key replaces the plan's in the folded model; why: the plan's had a sharp step where the stress was read (`changes.md` lists the difference as harmless, 0.58 mm).
- 12-29 Decided: the barrel with its high point at 1.6 is withdrawn; why: 0.5 mm of setting-up error takes it over yield.
- 12-29 Decided: `downB_left_5 --spot` not solved, its queued request withdrawn after its client hit a time limit; `downB_left_10_spot` has that finer mesh at a larger error.

## Next steps
Order and acceptance from the coordinator (12-29). **Accept a lip when lip and key read 0.85 or less at the drawn place and with the high point 0.5 mm off either way, at 0.05 mm error.** About 13 min per solve on Winder, one at a time.
1. Which position error is realistic? If the lip's curve and the hook's key face are cut in one set-up with one tool, 0.5 mm may be far too much. State the number and why.
2. Barrel further back: `python docs/fe/handle_key_seat/seat.py downBb21_left_5 downBb26_left_5` (1.6 is known: 0.78). The flat is only 2.31 mm long in the model, so at 2.6 the high point lies behind it: check the cut (`lip shaped: mm3 off`) before solving.
3. Beside it, one form whose front end falls away clearly: R25 to R30 along, or R60 with the tip round R1.5 to R2 (now R0.4). Choose by a hand estimate of contact pressure. `downA30b16_left_5` gives R30 along only; a barrel of another radius needs `BARREL` made a parameter, as `BACK` is.
4. The chosen lip on a second mesh (`--spot`), within 5 %.
5. Folded is done. For a number at 0.10 or 0.20 mm with his key: `foldedK_left_10 foldedK_left_20 --spot`. The `folded_` rows are marked superseded for the key in `seat.json`.
6. Then the lip line in `CHANGE_LOG.md` and `changes.md`, the size for HANDLE-LIP-CAD here, Status ready.
