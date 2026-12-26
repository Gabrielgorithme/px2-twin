# GUIDE-HOLD: how the bolt guide is held down, and what it takes

`simulated` on `assumed` inputs: DRYFIRE-HITS' bow and its 30 sets of inputs, limb E 37 GPa, cord EA 313 kN, no bolt. No dry fire measured. Shapes from his CAD's export px2_2026-12-25; the CAD files still have the hashes recorded with it.

    python -m docs.dryfire.guide_hold.shapes | plate_fe | fit | study held | study again | study today 60 | loads | verdict | room | picture      (in this order)

## 1. What changed in the model
DRYFIRE-HITS put the guide on solid ground. It really stands on the two MidPlateV2 strips (z 19.1 to 23), which give 1.0 mm per 100 N at the front lug, because at the front only the 1.3 mm web beside the carriage's notch carries them (`plate_fe.json`). Now guide and strips bend together (`hold.py`), and OutPlateV2 is hit on its own outline, without the notch.
`docs/dryfire/swing/model.py` got one option, `strips`, off by default; off, the likely run repeats to 0.0 N.
Checks: the beam strip follows the plate's solid FE within about 5 % where it moves most; replaying the runs' pushes gives guide bending 102 MPa at 9 in 10 against 106 in the string model itself, 142 against 121 at worst (the higher is used).
Runs: `held` and `again`, 30 draws each to 120 ms (two cut at 53 and 55 ms); `today` 30 draws to 60 ms (three cut at 50 to 52).
**The string's later hits are chaotic:** the same draw with the guide 0.01 mm shallower (`again`) hits other places. One set of 30 is a thin sample (OutPlateV2 at 9 in 10: u 0.95 in one set, 0.65 in the other), so the held guide is read over both, 60 runs. Each set alone is in `verdict.json`, with a third one run on session 1's shape.

## 2. Ways to hold it
| Way | What he machines | Guide comes off | What it weakens | |
|---|---|---|---|---|
| **M2 x 6 set screws from the sides**, two pairs, at x -150 and -27.5 | 2 tapped M2 holes per MidPlateV2, 2 key holes of 1.6 mm per OutPlateV2, 2 holes per liner, 4 blind holes of 2.1 mm in the guide | yes: 0.9 mm hex key from outside, back each screw out 2.1 mm, lift | next to nothing: the holes sit at mid height of the strips | **chosen** |
| Cross pin through plates and guide | 2 reamed holes through three parts | only with an OutPlateV2 off | the same | nothing stops the pin from walking 2.5 mm into the carriage's lane; glued, the guide is no longer removable |
| Lugs hooked under the plate, slid in, then locked | a closed-top pocket in each plate, thinner lugs | yes | pocket deeper in the strip | still needs a screw against sliding (up to 440 N along the bow), with no room for one |
| Screw from above through an ear | ears on the guide, a notch and an edge-on M2 in each strip | yes, easiest | strip 3.9 to 2.4 mm high with a hole in it: about a quarter of its bending strength left | no |
| Post down to the plates' middle | - | - | - | impossible: the carriage's front pin runs across there at z 17 |

## 3. The chosen shape
- Guide, 6061-T6 as today: a new underside, level at z 19.4 from x -171 to -13, so 1.0 mm deeper at the rear and 1.45 at the front; lugs and everything above unchanged. 8.5 to 11.9 g. One more set-up, upside down: a step along both edges, up to the lugs' undersides.
- Screws: M2 x 6 flat or cup point, **plain steel class 45H, not stainless** (needs 845 MPa at the 9-in-10 load; stainless is far below), drop of threadlocker. Tail 0.1 mm inside the plate, 2.0 mm in the guide. Hole heights z 21.35 (rear) and 21.3 (front): 0.90 and 0.85 mm of guide under the holes (session 1 had 0.70 and 0.43), 0.65 and 0.70 mm of strip above them.
- **Lug pockets of MidPlateV2: 0.2 mm radius between floor and end walls** (an end mill with that corner radius; the CAD draws the corner sharp). The lugs stand 0.2 mm off the floor, so they still fit. It takes 18 % off the stress there and makes it a number that converges.
- The liner lies on the right plate and on the left OutPlateV2: 2.2 mm holes on the right, 1.6 mm key holes on the left. Screws go in before the OutPlateV2s; to undo them the carriage must not stand in front of them (stowed is fine).
- OutPlateV2's slot end reads 567 MPa per still 100 N with and without the key holes (solved with them at z 21.2 and 21.3).

### FE of the holes and pockets (`plate_fe.json`, two densities within 5 % unless said; factors in `fit.json`)
| Spot, still 100 N | MPa | Used as |
|---|---|---|
| Guide, screws press down on the metal under the holes (it wants up), rear / front pair | 39.5 / 41.8 | 0.279 / 0.418 MPa per N of the pair |
| Guide, screws press up, rear / front | 26.0 / 22.7 | 0.260 / 0.227 |
| Guide bending at the holes, FE over beam, rear / front | - | 1.11 / 1.44 |
| MidPlateV2, one screw pressing up in its hole, rear / front | 154 / 284 | 0.672 per N plus 1.22 / 2.06 x beam |
| MidPlateV2, front lug pocket, load in it: 0.2 mm radius / sharp as drawn | 406 / 500, sharp not converged (+14 % on halving) | 2.52 / 3.11 x beam |
| MidPlateV2, rear lug pocket, load at mid-span: 0.2 mm radius / sharp | 480 / 586, sharp not converged (+7 %) | 2.18 x beam + 0.837 per N on the lug |

The screws press as a round pin does (bearing load, no node held in the hole), downwards on 50 degrees of the hole, with the guide held 8 mm either side. That short span bends too (11.6 MPa by hand at the rear); it is already in the beams, so it is taken off where the peak lies on the underside (rear, up) and left in elsewhere. Session 1's 0.30 MPa per N held the hole in space and was too low.

## 4. Loads and stresses, typical / 9 in 10 / worst (`loads.json`, `verdict.json`)
Held: 60 runs; today: 30. "Play" is 0.05 mm at the screws, as drilled.

| | held, no play | held, with play | today, loose |
|---|---|---|---|
| Guide leaves its pockets | 0 of 60 | 0 of 60 | 30 of 30, at 22 to 36 ms |
| Most it lifts at the front end, mm | 0.10 / 0.16 / 0.20 | 0.23 / 0.28 / 0.34 | up to 190 in 60 ms |
| Load on one screw, N | 118 / 191 / 279 | 144 / 249 / 316 | - |
| Screw, bending and shear, u of 1100 MPa (assumed) | 0.36 / 0.59 / 0.86 | 0.44 / **0.77** / 0.98 | - |
| Guide bending, u of 276 | 0.26 / 0.38 / 0.51 | 0.30 / 0.46 / 0.52 | 0.92 / 1.83 / 2.07 |
| Guide at the front screw holes, u | 0.51 / **0.85** / 1.11 | 0.51 / **0.74** / 1.15 | - |
| Guide at the rear screw holes, u | 0.34 / 0.62 / 0.70 | 0.38 / 0.68 / 0.85 | - |
| MidPlateV2 strip, front lug pocket (0.2 mm radius), u of 460 | 0.36 / 0.55 / 0.72 | 0.35 / 0.54 / 0.77 | 0.25 / 0.44 / 0.54 |
| MidPlateV2 strip, rear lug pocket (0.2 mm radius), u of 460 | 0.41 / 0.67 / 0.81 | 0.40 / 0.65 / 1.00 | 0.36 / 0.59 / 0.72 |
| MidPlateV2 strip at its slot's rear end, u of 460 | 0.40 / 0.71 / 0.86 | 0.37 / 0.67 / 0.82 | 0.23 / 0.38 / 0.48 |
| MidPlateV2 strip at its screw holes, u of 460 | 0.39 / 0.61 / 0.90 | 0.38 / 0.61 / 1.00 | - |
| OutPlateV2 strip at its slot's rear end, u of 460 | 0.37 / **0.70** / 1.06 | same pushes | 0.24 / 0.44 / 0.51 |
| MidPlateV2 web, on its sharp edge, u of 460 | 0.86 / 1.27 / 1.66 | 0.87 / **1.29** / 1.84 | 0.55 / 0.90 / 1.30 until it jumps |
| Same, 0.8 mm from the edge | 0.51 / 0.76 / 1.00 | 0.52 / 0.78 / 1.10 | 0.33 / 0.54 / 0.78 |

- **The strip's weak spots are four, close together:** both lug pockets, the slot's rear end and the screw holes, u 0.54 to 0.71 at 9 in 10. With the pockets left sharp as drawn the front one would read about 1.23 times higher (0.67 at 9 in 10, 0.95 at worst, not converged).
- The guide's front screw holes sit on the 0.85 target, not well under it: 0.74 with play and 0.85 without over 60 runs, and 0.88 with play in the second set of 30 alone.
- **At the worst load some spots yield a little:** the guide at a front hole (u up to 1.15) and OutPlateV2's slot end (1.06, 3 runs of 60). MidPlateV2's rear pocket and front screw holes just reach yield (1.00).
- **The guide stays in even then.** The hardest upward pull on one hole is 294 N at the rear and 272 N at the front; the metal under it carries about 426 and 380 N once yielded right through (hand, plastic hinges, no hardening): 0.69 and 0.72 of that.
- The guide bends far less than when it was on solid ground because the strips give and the OutPlateV2s then catch the string.
- Lug undersides: 572 N on the front pair at 9 in 10 is about 320 MPa on 0.9 mm2 each (hand), under 6061's bearing yield of about 390 (assumed, handbook order); 890 N at worst may leave a small dent, which harms nothing.
- String peak at the cam post 2830 / 3120 / 3500 N held: the 9-in-10 value is rule 28's 3100 N; one run of 60 goes above its band (3460).

## 5. The web beside the carriage's notch: settled
**It can yield in a dry fire, today already, and more often with the guide held.** Over 460 MPa on the sharp edge at x 2.2 to 2.7, z 10.7, |y| 6.2 to 6.4: 2 runs of 30 today before the guide jumps out, 21 of 60 held, 20 of 60 with play. A held guide keeps passing the later hits on, where today it has jumped out.
- The peak grows 14 to 16 % at each halving of the mesh: a sharp inside corner, so the number is "about", not converged. At 0.8 mm from it the stress is 0.6 of the peak, under yield at the 9-in-10 load. Expect a small local set, not a break; no elastic-plastic run was made.
- If a web did break, the guide would still hang on both strips by its screws.
- Rule 28 (no yield in one dry fire, a real limit) is not met there. MID-BR found no room to reshape the web; a rounded floor edge in the notch was not tried. Not part of this change.
- DRYFIRE-HITS' OutPlateV2 u 0.75 came from the beam alone; its FE used the twin's faceted mesh (349 MPa per 100 N). On the CAD solid the slot's end reads 567, 1.39 times the beam. The table has that factor.

## 6. Room (`room.json`), old against new
| | today | new |
|---|---|---|
| Bolt with vanes to guide; string to guide in a normal shot; carriage swinging over the guide | 1.72 / 0.47 / 0.69 mm (established) | the same: nothing above today's underside moves, and the screws end inside the plates |
| Carriage's pin under the guide | 1.90 mm | 0.91 mm |
| Top edge of the plates' slot, where the sliders run, to the underside | 1.29 mm rear | 0.30 mm all along |
| Nut when it turns | 1.09 mm | 1.09 (the new corner: 1.93) |
