# HANDLE-KEY-SEAT: folded, the key seats and is strong enough once filed to 0.05 mm; handle down, the hook's lip becomes slightly round

## Result (session 4, 2026-12-29)
Status: ready. The key seats on both sides after a ten-minute fitting step folded, and with a slightly round lip handle down.
Stresses simulated, 400 N knock at the toe (assumed), yield 460 MPa, no friction.
- **Springs: yes.** They push the key the extra 0.67 mm with 9 to 17 times the drag (hand calc.; inputs assumed).
- **Folded, 0.05 mm left/right error: links u 0.60, key 0.56, halves 0.52.** The loose side takes only about a tenth; at 0.10 mm nothing.
- **Folded cure, a fitting step:** blue, file the marked flank until a 0.05 feeler no longer goes in, better until both sides mark. No part changes.
- **Down: the lip as drawn is over yield even with no error, u 1.09. Cure: round it slightly, R20 along, R200 across, highest 1.2 mm behind its front end.** At 0.05 mm error: **lip u 0.76, key 0.76 as to be drawn** (one density; its second mesh did not finish, the finer mesh 0.5 nearer and 0.3 farther reads 0.80 and 0.74); lip 0.80, key 0.74 with the high point 0.5 mm nearer the front (two meshes, 3 % apart); lip 0.73, key 0.83 with it 0.5 mm farther back (two meshes, 3 % apart).
- **0.5 mm is about twice the worst real error** (0.25 mm, hand calc., milling errors assumed).
- **For HANDLE-LIP-CAD** (`HandleMiddle`): distances from the front end of the lip's flat, where the R0.4 starts. The high line keeps the drawn height. The lip falls 0.036 at the front end, 0.031 at 2.3 behind it, 0.04 at the side edges. Behind 2.3 nothing touches; join the inner corner as is easiest. Along: part of the hook's outline, same pass. Across: small steps from each side, as the key's crown is cut; no new set-up. Not optional: straight across was 0.91 (at R60). A step where the two sides meet is not solved: start the second side 0.02 shallow and ease it with a file.
- Auditor first: `seat.json` rows `downBr20c200b12_left_5`, `downBr20c200b07_left_5_spot`, `downBr20c200b17_left_5_spot`.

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
| **Lip R20 along, R200 across, 0.05 mm; high point at 0.7: lip / key** | **378 / 353; second mesh 367 / 342** | 460 | **0.82 / 0.77; 0.80 / 0.74** | simulated, two densities (0.24, 0.18 mm), 3 % apart | `downBr20c200b07_left_5`, `_spot` |
| Same, high point at 1.7: lip / key / half | 340 / 370 / 338; second mesh 335 / 381 / 338 | 460 | 0.74 / 0.81 / 0.74; 0.73 / 0.83 / 0.74 | simulated, two meshes; the second is finer at the lip only | `downBr20c200b17_left_5`, `_spot` |
| **Same, at 1.2 (as to be drawn): lip / key / half** | **352 / 349 / 344** | 460 | **0.76 / 0.76 / 0.75** | simulated, first mesh (0.24 mm) | `downBr20c200b12_left_5` |
| **Second mesh at 1.2** (finished after this task closed, read by HANDLE-LIP-CAD 12-29) | **344 / 349 / 332** | 460 | **0.75 / 0.76 / 0.72** | simulated, 0.18 mm at the lip; lip 2.3 % from the first mesh | `downBr20c200b12_left_5_spot` |
| Same, at 0.5 and at 1.5, finer mesh: lip | 411; 339 | 460 | 0.89; 0.74 | one density (0.18 mm) | `downBr20c200b05_left_5_spot`, `b15` |
| Pressed band, R20 x R200, 1700 N on the lip | 2 x 0.56 along, 2 x 2.5 across, 582 MPa | - | model: 587 to 600 on the finer mesh | hand calc. (Hertz) | here |
| Where the high point really lands: error along the lip, R20; R60 | 0.10 usual, 0.25 all errors added; 0.28, 0.64 | tested 0.5 | twice the worst at R20 | hand calc., milling errors assumed | here |
| Drawn lip in one hard knock: plastic strain, no error / 0.05 mm | about 0.1 % / 0.5 % | - | flat mark, microns deep | hand estimate (Neuber), no plastic solve | here |

**The key's 0.76 to 0.83 is read at its hook's root, on elements the second mesh did not make finer** (0.35 mm on the tight side, 0.6 on the loose one). The loose side gives the highest number (381) on a few single nodes; 0.2 mm elements there took the same spot from 352 to 295 (`downB_left_5` against `downB_left_10_spot`, whose error is also larger, 0.10). On the tight side: 356 to 370, u 0.77 to 0.80. So 0.83 is more likely high than low.

**The 866 and 906 MPa contact pressure at 1.7** is not on the lip (507 there): it is a few coarse nodes in the loose half's slot, at (-297.9, -5.3, -32.4). That half reads 335 MPa at its peak on both meshes.

**Does the mark grow?** Hand estimate: no, at the same load. The elastic stress (619 MPa) is under twice yield, so later knocks stay elastic.

**How far off can it land?** Lip and key face are flat against round, so they touch where they are parallel. If the whole hook outline is cut in one pass, the place along the lip is good to 0.05 mm, but every angle error moves the touch by radius x angle. Assumed: 0.05 mm on the lip's angle over 40 mm, on the bow piece's face over 30, on the stop face over 28; 0.03 on the pin holes over 14.3 and on the key over 10. Together 0.26 degrees usually, 0.56 if all add up.

**Why not farther back:** the key's hook face is flat only to 1.93 mm behind the lip's front end, then falls away with R2.4 (read from the model). With R60 the band is 2.3 mm long: no place is 0.5 mm clear at both ends.

**The key's step:** at (-315.3, 5.0, -39.4) the plan's key read 347, then 448 MPa with elements of 0.15, then 0.09 mm (`folded_left_5_spot`, `_spot2`): a sharp inside corner. His key has an R1.0 there and the peak is gone.

**What the model leaves out:** the key is kept from sliding or swinging sideways by two soft points (about 63 N each, opposite ways) where the halves' walls would guide it; play in the pins, slip between the halves at their screws, the right side as the tight one. The down cases still use the plan's key; the step is at the first bar, which the down model cuts off because it carries nothing there. In `folded_left_20` the pressure on the loose side is one bad spot (`flanks.json` shows an impossible -3400 N); that half reads 0.36.

## Decisions
- 12-29 Decided: folded, fit by blue and file, no change of shape; alternatives both slots cut in one clamping (does not remove all the differences), a rounded flank (not tried); why: ten minutes, no new part.
- 12-29 Decided: 0.05 mm feeler as the bench limit, marks on both sides as the aim; alternative 0.10; why: at 0.10 one slot is bare.
- 12-29 Decided: blue before filing the short link's flat; why: 0.05 mm off a flank costs 0.7 mm of the key's 1 mm.
- 12-29 Decided: his saved key replaces the plan's in the folded model; why: the plan's had a sharp step where the stress was read (`changes.md` lists the difference as harmless, 0.58 mm).
- 12-29 Decided: the barrel with its high point at 1.6 is withdrawn; why: 0.5 mm of setting-up error takes it over yield.
- 12-29 Decided: R20 along, R200 across, highest at 1.2; alternatives R60 at 2.1 or 2.6 (not solved: past the end of the key's flat, `downBb21`, `downBb26`), R25 to R30 (band too long for 0.5 mm), high point at 1.0 (0.89 when 0.5 nearer the front); why: the shorter band stays on the lip.
- 12-29 Decided: the acceptance's 0.5 mm is kept although R20 needs only about 0.25; why: it costs nothing.
- 12-29 Checked: HANDLE-LOOK-CAD changed the halves, the lever and the key on main after these solves began: bevels off the pressed faces (its half with bevels reads 0.67 as before). `HandleMiddle`, which carries the lip, is unchanged. Not solved again here.
- 12-29 Decided: closed without the second mesh at 1.2 (`downBr20c200b12_left_5 --spot`, key `1e7ae5c093aa460e`): 50 minutes on Winder and not done at the end of the session's budget, so its client was stopped; no result is kept. Why it can wait: on the same finer mesh the lip reads 367 MPa at 0.7 and 339 at 1.5, either side of the 352 at 1.2, and the two places solved on both meshes moved by 3 % or less; the target leaves 11 %.
- 12-29 Decided: `downB_left_5 --spot` not solved, its queued request withdrawn after its client hit a time limit; `downB_left_10_spot` has that finer mesh at a larger error.

## Next steps
None here. HANDLE-LIP-CAD draws the lip (R20 along, R200 across, highest 1.2 behind the front end).
